"""Learned policy, iteration 6: an afterstate value V_after and Q(candidate) = V_after(the unit on that spot).

    python scripts/policy/study6.py --out DIR --batches B010 B011 B012 B020 --step seekers|trees|ablation|net
        [--pilots G..] [--threads 2]

Afterstate of a decision (seat S, unit u): the stored position (study5.PublicView: public information only)
with u standing where the answer put it -- its landing point (post_landed_x/z) for a played move / charge, a
candidate's recorded spot for a hypothetical one, unchanged for a no-move kind -- and the AP left after the
answer (the candidate's recorded f_ap_after). Inputs:
  v_*       study5.position_features of that position: RECOMPUTED per candidate (u's coordinates enter the husk
            distances / husk margin / husks-closer; health, worth, mastery, hands, the other units do not change)
  f_*       the candidate's own recorded features (exist for every candidate, the pilot's own spot included)
  d_*       the decision's features, d_ap replaced by the AP after the answer
  k_*       the candidate's kind (move / charge / shift / end / attack / skill / spell / other)
  s_*       the Seeker pair (own and opponent's Seeker, one-hot)            joined per seat at fit time
  p_*       deck profiles (own: the seat's standard Seeker deck; opponent: its Seeker's standard profile, its exact
            list being hidden -- the harness and the console play the standard decks, so they coincide here)
  net only  the unit set (study5_nn.unit_rows) of the moved position (every unit's axis position and nearest-enemy
            distance recomputed per candidate)
Targets: remain (the final mastery difference minus the current one) and won, from the afterstate's seat. Q
compares move / charge / end candidates (an attack / skill / spell outcome is not in the afterstate; a decision
whose bot answer is one of those stays with the bot).

Lean: features go into float32 matrices game by game (a growing column registry), the Seeker one-hots and the
profiles are joined per row from two small tables at fit time, and the process checks its own resident memory
after loading and at each stage, exiting cleanly above MEM_LIMIT.
"""

from __future__ import annotations

import argparse
import ctypes
import gc
import json
import os
import re
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import imitate  # noqa: E402
import offline_eval  # noqa: E402
import study5  # noqa: E402
import train as T  # noqa: E402

MCE = ("move", "charge", "end")
KINDS = ("move", "charge", "shift", "end", "attack", "skill", "spell", "other")
MOVEISH = ("move", "charge", "shift")
MARGIN = 1.0  # fixed in advance (mastery points)
MEM_LIMIT = 2.5e9
PILOT_WON = dict(study5.PILOT_WON, g16=False, g17=True, g18=False, g19=True)
PILOT_FLAG = {"g05": "technical win", "g16": "console loop died and was revived"}
TREE_PARAMS = dict(T.PARAMS, num_leaves=31, min_data_in_leaf=100)
TREE_ROUNDS = 400


def rss() -> float:
    """This process's resident memory in bytes (Windows: GetProcessMemoryInfo; elsewhere ru_maxrss)."""
    try:

        class PMC(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_ulong),
                ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t),
            ]

        pmc = PMC()
        pmc.cb = ctypes.sizeof(PMC)
        k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
        if not psapi.GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(pmc), pmc.cb):
            raise OSError("GetProcessMemoryInfo failed")
        return float(pmc.WorkingSetSize)
    except (AttributeError, OSError):
        import resource

        return float(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss) * 1024


def mem_check(stage: str) -> None:
    m = rss()
    print(f"[mem] {stage}: {m / 1e9:.2f} GB", flush=True)
    if m > MEM_LIMIT:
        print(f"STOP: resident memory {m / 1e9:.2f} GB above {MEM_LIMIT / 1e9:.1f} GB at {stage}", flush=True)
        sys.exit(3)


# ---------------------------------------------------------------------------
# Deck profiles and Seekers.
# ---------------------------------------------------------------------------


def _cards() -> dict[str, dict]:
    db = json.loads((ROOT / "data" / "card_database.json").read_text(encoding="utf-8"))
    return {c["name"]: c for c in db["cards"]}


def deck_lists() -> dict[str, list[str]]:
    src_ids = (ROOT / "lua" / "card_id_map.lua").read_text("utf-8")
    ids = {int(a): b for a, b in re.findall(r'\[(\d+)\] = "((?:[^"\\]|\\.)*)"', src_ids)}
    src = (ROOT / "scripts" / "bot_match" / "seeker_decks.lua").read_text(encoding="utf-8")
    out = {}
    for m in re.finditer(r"\n    (\w+) = \{(.*?)\n    \},", src, re.S):
        cid = re.search(r"card_ids = \{(.*?)\}", m.group(2), re.S)
        if cid:
            out[m.group(1)] = [ids[int(x)] for x in re.findall(r"\d+", cid.group(1)) if int(x) in ids]
    return out


def profile(names: list[str], cards: dict) -> dict:
    cs = [cards[n] for n in names if n in cards]
    units = [c for c in cs if c["card_type"] == "unit"]
    seeker = next((c for c in cs if c["card_type"] == "seeker"), None)

    def text(c):
        return (c.get("ability_text") or "").lower() + " " + " ".join(s["name"].lower() for s in c.get("skills") or [])

    def cost(c):
        try:
            return float(c.get("echo_cost"))
        except (TypeError, ValueError):
            return np.nan

    spells = [c for c in cs if c["card_type"] in ("channel", "swift")]
    st = (seeker or {}).get("stats") or {}
    return {
        "units": float(len(units)),
        "unit_cost": float(np.nanmean([cost(c) for c in units])) if units else np.nan,
        "ranged_share": float(np.mean([(c.get("stats") or {}).get("range", 0) > 0 for c in units])) if units else 0.0,
        "unit_speed": float(np.mean([(c.get("stats") or {}).get("speed", 0) for c in units])) if units else 0.0,
        "fliers": float(sum("flying" in text(c) for c in units)),
        "healing": float(sum(any(w in text(c) for w in ("heal", "regenerat", "restore")) for c in cs)),
        "prevention": float(sum(any(w in text(c) for w in ("prevent", "protection", "resistance")) for c in cs)),
        "damage_spells": float(sum("damage" in text(c) for c in spells)),
        "counters": float(sum(any(w in text(c) for w in ("counter", "negate", "cancel")) for c in spells)),
        "draw": float(sum("draw" in text(c) for c in cs)),
        "spells": float(len(spells)),
        "seeker_hp": float(st.get("health") or 0),
        "seeker_def": float(st.get("defense") or 0),
        "seeker_spd": float(st.get("speed") or 0),
        "seeker_rng": float(st.get("range") or 0),
        "seeker_acc": float(st.get("accuracy") or 0),
    }


CARDS = _cards()
DECKS = deck_lists()
SEEKERS = sorted(DECKS)
PROFILES = {k: profile(v, CARDS) for k, v in DECKS.items()}
PROF_KEYS = list(next(iter(PROFILES.values())))


def seat_seekers(game_row: dict) -> dict[str, str]:
    return {pk: str(game_row.get(k) or "").split(":")[0] for pk, k in (("player1", "p1"), ("player2", "p2"))}


def extra_block(meta: pd.DataFrame, which: str) -> tuple[np.ndarray, list[str]]:
    """The per-seat columns joined at fit time: `ids` (Seeker one-hots) or `profiles`."""
    if which == "ids":
        cols = [f"s_own_{s}" for s in SEEKERS] + [f"s_opp_{s}" for s in SEEKERS]
        own = meta["own_seeker"].map({s: i for i, s in enumerate(SEEKERS)}).fillna(-1).astype(int).to_numpy()
        opp = meta["opp_seeker"].map({s: i for i, s in enumerate(SEEKERS)}).fillna(-1).astype(int).to_numpy()
        x = np.zeros((len(meta), 2 * len(SEEKERS)), np.float32)
        ok = own >= 0
        x[np.arange(len(meta))[ok], own[ok]] = 1
        ok = opp >= 0
        x[np.arange(len(meta))[ok], len(SEEKERS) + opp[ok]] = 1
        return x, cols
    cols = [f"p_own_{k}" for k in PROF_KEYS] + [f"p_opp_{k}" for k in PROF_KEYS]
    tab = {s: np.array([PROFILES[s][k] for k in PROF_KEYS], np.float32) for s in SEEKERS}
    nan = np.full(len(PROF_KEYS), np.nan, np.float32)
    own = np.stack([tab.get(s, nan) for s in meta["own_seeker"]])
    opp = np.stack([tab.get(s, nan) for s in meta["opp_seeker"]])
    return np.concatenate([own, opp], 1), cols


# ---------------------------------------------------------------------------
# Afterstates, lean.
# ---------------------------------------------------------------------------


class Matrix:
    """Rows of {column: value} into float32 blocks, game by game; columns registered as they appear."""

    def __init__(self, registry: tuple[list, dict] | None = None):
        # a shared registry keeps two matrices in one column order (the afterstates and the candidates)
        self.cols, self.index = registry if registry is not None else ([], {})
        self.blocks: list[np.ndarray] = []
        self.meta: list[pd.DataFrame] = []

    def add(self, rows: list[dict], metas: list[dict]) -> None:
        if not rows:
            return
        for r in rows:
            for k in r:
                if k not in self.index:
                    self.index[k] = len(self.cols)
                    self.cols.append(k)
        m = np.full((len(rows), len(self.cols)), np.nan, np.float32)
        for i, r in enumerate(rows):
            for k, v in r.items():
                m[i, self.index[k]] = v if v is not None else np.nan
        self.blocks.append(m)
        self.meta.append(pd.DataFrame(metas))

    def done(self) -> tuple[np.ndarray, list[str], pd.DataFrame]:
        n = len(self.cols)
        x = np.vstack([np.pad(b, ((0, 0), (0, n - b.shape[1])), constant_values=np.nan) for b in self.blocks])
        self.blocks = []
        for c in [i for i, c in enumerate(self.cols) if c.startswith(("d_role_", "k_"))]:
            col = x[:, c]
            col[np.isnan(col)] = 0
        meta = pd.concat(self.meta, ignore_index=True)
        self.meta = []
        return x, list(self.cols), meta


def moved(position: dict, uid: str, x: float, z: float) -> dict:
    p = dict(position)
    p["units"] = [dict(u, x=x, z=z) if u.get("id") == uid else u for u in position.get("units") or []]
    return p


def base_features(d, pos, cand, worth, claims, zero, after: bool) -> dict:
    view = study5.PublicView(pos, d["seat"])
    f = study5.position_features(view, worth, claims)
    for k, v in (d.get("dfeat") or {}).items():
        f[f"d_{k}"] = float(v) if isinstance(v, int | float) else np.nan
    if not after:
        return f
    for k in zero:
        f[f"f_{k}"] = 0.0
    for k, v in (cand.get("f") or {}).items():
        f[f"f_{k}"] = float(v) if isinstance(v, int | float) else (1.0 if v is True else np.nan)
    if "f_ap_after" in f:
        f["d_ap"] = f["f_ap_after"]
    for k in KINDS:
        f[f"k_{k}"] = 1.0 if cand.get("kind") == k else 0.0
    return f


def game_pass(rows: list[dict], want_cands: bool, units: bool = False):
    """One game: per decision the BEFORE row (V), the played AFTERSTATE row (V_after) and, if want_cands, one row
    per move / charge / end candidate (Q). Returns (before, after, cands) as (rows, metas[, units]) triples."""
    import study5_nn

    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    zero = list(game.get("zero_default") or [])
    seekers = seat_seekers(game)
    result = next((r for r in rows if r.get("kind") == "result"), None)
    final = {pk: float((v or {}).get("mastery") or 0) for pk, v in (result or {}).get("seats", {}).items()}
    winner = result.get("winner") if result and result.get("outcome") == "win" else None
    uacts = [r for r in rows if r.get("kind") == "uact"]
    worth = {r["unit"]: float(r["worth"]) for r in uacts if r.get("worth") is not None}
    claims = [r for r in rows if r.get("kind") == "claim"]
    out = {"before": ([], [], []), "after": ([], [], []), "cands": ([], [], [])}
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat, s, uid = d["seat"], d.get("menu_seq", d["seq"]), d.get("unit")
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
        }
        pos = d.get("position") or {}
        dfeat = d.get("dfeat") or {}
        diff_now = float(dfeat.get("mastery_own") or 0) - float(dfeat.get("mastery_opp") or 0)
        meta = {
            "decision_id": f"{d.get('run')}/{d.get('game')}/{d.get('n')}",
            "game": str(d.get("game")),
            "seat": seat,
            "own_seeker": seekers.get(seat),
            "opp_seeker": seekers.get(build_table.other(seat)),
            "remain": (final[seat] - final[build_table.other(seat)] - diff_now) if final else np.nan,
            "won": (1.0 if winner == seat else 0.0) if winner else np.nan,
            "chosen": d.get("chosen"),
            "explored": bool(d.get("explored")) and not d.get("post_refused"),
        }
        out["before"][0].append(base_features(d, pos, {}, worth, cl, zero, False))
        out["before"][1].append(meta)
        cands = d.get("candidates") or []
        ch = next((c for c in cands if c.get("i") == d.get("chosen")), None)
        if ch is not None and not build_table.is_dead_cand(ch):
            p2 = pos
            if ch.get("kind") in MOVEISH:
                x, z = d.get("post_landed_x", ch.get("x")), d.get("post_landed_z", ch.get("z"))
                if x is not None and z is not None:
                    p2 = moved(pos, uid, x, z)
            out["after"][0].append(base_features(d, p2, ch, worth, cl, zero, True))
            out["after"][1].append(dict(meta, cand_i=ch.get("i"), kind=ch.get("kind")))
            if units:
                out["after"][2].append(study5_nn.unit_rows(study5.PublicView(p2, seat), worth, uid))
        if want_cands:
            for c in cands:
                if c.get("kind") not in MCE or build_table.is_dead_cand(c):
                    continue
                p2 = moved(pos, uid, c["x"], c["z"]) if c.get("kind") in MOVEISH else pos
                out["cands"][0].append(base_features(d, p2, c, worth, cl, zero, True))
                out["cands"][1].append(dict(meta, cand_i=c.get("i"), kind=c.get("kind")))
                if units:
                    out["cands"][2].append(study5_nn.unit_rows(study5.PublicView(p2, seat), worth, uid))
    return out


def holdout_nums(batch: Path, first: bool) -> set[int]:
    nums = sorted(int(p.name.split("_")[1].split(".")[0]) for p in build_table.find_games(batch))
    return set(nums[-(100 if first else 60) :])


def load(batches: list[Path], want_before: bool = True, units: bool = False):
    shared = ([], {})
    mats = {"before": Matrix(), "after": Matrix(shared), "cands": Matrix(shared)}
    uset = {"after": [], "cands": []}
    for i, b in enumerate(batches):
        hold = holdout_nums(b, i == 0)
        for p in build_table.find_games(b):
            no = int(p.name.split("_")[1].split(".")[0])
            g = game_pass(build_table.read_game(p), no in hold, units)
            for k in mats:
                if k == "before" and not want_before:
                    continue
                rows, metas, us = g[k]
                for m in metas:
                    m.update(batch=b.name, game_no=no, hold=no in hold)
                mats[k].add(rows, metas)
                if units and k in uset:
                    uset[k].extend(us)
        print("loaded", b.name, flush=True)
        mem_check(f"loaded {b.name}")
    res = {}
    for k, m in mats.items():
        if not m.blocks:
            continue
        x, cols, meta = m.done()
        meta["game_key"] = meta["batch"] + "/" + meta["game"]
        res[k] = (x, cols, meta)
        gc.collect()
    mem_check("matrices built")
    return res, uset


def design(x, cols, meta, extras: tuple[str, ...]) -> tuple[np.ndarray, list[str]]:
    blocks, names = [x], list(cols)
    for e in extras:
        b, c = extra_block(meta, e)
        blocks.append(b)
        names += c
    return (np.concatenate(blocks, 1) if len(blocks) > 1 else x), names


def fit_tree(x: np.ndarray, y: np.ndarray, names: list[str], won: bool) -> lgb.Booster:
    ok = ~np.isnan(y)
    p = dict(TREE_PARAMS, objective="binary") if won else TREE_PARAMS
    ds = lgb.Dataset(x[ok], label=y[ok], feature_name=names, free_raw_data=True)
    return lgb.train(p, ds, TREE_ROUNDS)


def realign(x: np.ndarray, cols: list[str], names: list[str]) -> np.ndarray:
    """A matrix with columns `cols` re-ordered to `names` (missing ones NaN)."""
    idx = {c: i for i, c in enumerate(cols)}
    out = np.full((len(x), len(names)), np.nan, np.float32)
    for j, n in enumerate(names):
        if n in idx:
            out[:, j] = x[:, idx[n]]
    return out


# ---------------------------------------------------------------------------
# Judges.
# ---------------------------------------------------------------------------


def separation(meta: pd.DataFrame, q: np.ndarray) -> dict:
    """Within-decision spread of Q; on explored decisions (the played candidate drawn at random by the explore
    step, within the same decision) Q(played) - mean Q against the realised remain - mean Q."""
    d = meta[["decision_id", "cand_i", "chosen", "explored", "remain"]].assign(q=q)
    g = d.groupby("decision_id")["q"]
    d["q_mean"] = g.transform("mean")
    d["q_dev"] = d["q"] - d["q_mean"]
    n = g.transform("size")
    multi = d[n >= 2]
    spread = multi.groupby("decision_id")["q"].agg(lambda s: s.max() - s.min())
    out = {
        "decisions": int(d["decision_id"].nunique()),
        "multi_candidate_decisions": int(multi["decision_id"].nunique()),
        "spread_median": round(float(spread.median()), 3),
        "spread_p90": round(float(spread.quantile(0.9)), 3),
    }
    pl = multi[(multi["cand_i"] == multi["chosen"]) & multi["remain"].notna()]
    for name, sel in (("explored", pl["explored"]), ("bot_picks", ~pl["explored"])):
        x = pl[sel]
        r = (x["remain"] - x["q_mean"]).to_numpy()
        res = {"decisions": int(len(x)), "spearman_qdev_realised": round(T.spearman(x["q_dev"].to_numpy(), r), 4)}
        if len(x) > 50:
            res["slope"] = round(float(np.polyfit(x["q_dev"].to_numpy(), r, 1)[0]), 3)
            qq = pd.qcut(x["q_dev"], 5, duplicates="drop")
            res["by_quintile"] = {
                str(k): round(float(v), 3)
                for k, v in pd.Series(r, index=x.index).groupby(qq, observed=True).mean().items()
            }
            # bootstrap by game of the Spearman
            games = x["decision_id"].str.rsplit("/", n=1).str[0].to_numpy()
            ug = np.unique(games)
            rng = np.random.default_rng(T.SEED)
            bs = []
            gi = {gk: np.where(games == gk)[0] for gk in ug}
            for _ in range(300):
                pick = np.concatenate([gi[gk] for gk in rng.choice(ug, size=len(ug))])
                bs.append(T.spearman(x["q_dev"].to_numpy()[pick], r[pick]))
            res["spearman_ci95"] = [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)]
        out[name] = res
    return out


def offline(batches: list[Path], q_of: dict) -> dict:
    frames = []
    for i, b in enumerate(batches):
        hold = holdout_nums(b, i == 0)
        explore = T.batch_explore([b])
        for p in build_table.find_games(b):
            if int(p.name.split("_")[1].split(".")[0]) not in hold:
                continue
            got, _ = build_table.label_game(build_table.read_game(p))
            keep = [
                "decision_id",
                "game",
                "cand_i",
                "kind",
                "group",
                "bot_rank",
                "chosen",
                "explored",
                "post_explore_pick",
                "post_refused",
                "won",
                "mastery_swing_2",
                "rec_group_size",
                "rec_live_groups",
                "rec_n",
            ]
            f = pd.DataFrame(got)[keep].assign(batch=b.name)
            f["explored"] = f["explored"].map(build_table._flag)
            frames.append(T.add_propensity(f, explore))
    d = pd.concat(frames, ignore_index=True)
    d["game_key"] = d["batch"] + "/" + d["game"].astype(str)
    d["Q"] = [q_of.get((a, b), np.nan) for a, b in zip(d["decision_id"], d["cand_i"], strict=True)]
    rows = []
    for did, g in d.groupby("decision_id", sort=False):
        bot = g[g["is_bot"]].iloc[0] if g["is_bot"].any() else g.iloc[0]
        ch = g[g["chosen"]]
        if not len(ch):
            continue
        ch = ch.iloc[0]
        drawn = (
            int(ch["post_explore_pick"]) if ch["explored"] and pd.notna(ch["post_explore_pick"]) else int(ch["cand_i"])
        )
        qd = g.loc[g["cand_i"] == drawn, "q"]
        live = g[g["Q"].notna()]
        if bot["kind"] in MCE and len(live) and pd.notna(bot["Q"]):
            top = live.loc[live["Q"].idxmax()]
            arg, s_arg, s_bot, q_arg = int(top["cand_i"]), float(top["Q"]), float(bot["Q"]), float(top["q"])
        else:
            arg, s_arg, s_bot, q_arg = int(bot["cand_i"]), 0.0, 0.0, float(bot["q"])
        rows.append(
            {
                "decision_id": did,
                "game": ch["game_key"],
                "explored": bool(ch["explored"]),
                "refused": bool(ch["refused_any"]),
                "played": drawn,
                "q_played": float(qd.iloc[0]) if len(qd) else np.nan,
                "argmax": arg,
                "q_argmax": q_arg,
                "s_argmax": s_arg,
                "bot": int(bot["cand_i"]),
                "q_bot": float(bot["q"]),
                "s_bot": s_bot,
                "won": ch["won"],
                "mastery_swing_2": ch["mastery_swing_2"],
            }
        )
    h = pd.DataFrame(rows)
    out = {}
    for y in ("won", "mastery_swing_2"):
        out[y] = {}
        for m in (0.0, MARGIN):
            r = offline_eval.value(h, y, m)
            out[y][str(m)] = {
                "snips": r["snips"],
                "bot_mean": r["bot_mean"]["value"],
                "matches": r["matches"],
                "override": r["override_share"],
            }
    return out


def pilot_judges(pilots: list[Path], score) -> dict:
    """Within each pilot decision (same game, same seat, same menu): Q of the pilot's pick minus Q of the bot's
    first answer (both move / charge / end); and the graded metrics of the Q pick (the bot's answer where its
    kind is not move / charge / end)."""
    out = {"games": {}}
    graded = {0.0: [], MARGIN: []}
    for d in pilots:
        rows = build_table.read_game(build_table.find_games(d)[0])
        g = game_pass(rows, True)
        m = Matrix()
        m.add(g["cands"][0], g["cands"][1])
        x, cols, meta = m.done()
        q = score(x, cols, meta)
        q_of = dict(zip(zip(meta["decision_id"], meta["cand_i"], strict=True), q, strict=True))
        df, _, _, _ = imitate.load([d], None)
        raw = {f"{r.get('run')}/{r.get('game')}/{r.get('n')}": r for r in rows if r.get("kind") == "decision"}
        dif = []
        for did, gg in df.groupby("decision_id", sort=False):
            qq = np.array([q_of.get((did, i), np.nan) for i in gg["cand_i"]])
            order = np.lexsort((gg["cand_i"].to_numpy(), gg["bot_rank"].fillna(1e9).to_numpy()))
            bi = int(order[0])
            bk = gg["kind"].iloc[bi]
            r = raw.get(did)
            pc = next((c for c in r["candidates"] if c.get("i") == r.get("chosen")), None) if r else None
            if pc is not None and pc.get("kind") in MCE and bk in MCE and not np.isnan(qq[bi]):
                qp = q_of.get((did, pc["i"]))
                if qp is not None and not np.isnan(qp):
                    dif.append(qp - qq[bi])
            for mg in graded:
                s = np.full(len(gg), -np.inf)
                s[bi] = 0.0
                if bk in MCE and not np.isnan(qq[bi]) and (~np.isnan(qq)).any():
                    j = int(np.nanargmax(qq))
                    if qq[j] - qq[bi] >= mg and j != bi:
                        s[j] = 1.0
                graded[mg].append(imitate.decision_metrics(gg, s))
        out["games"][d.name] = {
            "won": PILOT_WON.get(d.name),
            "flag": PILOT_FLAG.get(d.name),
            "decisions": len(dif),
            "mean_q_pilot_minus_bot": round(float(np.mean(dif)), 4) if dif else None,
            "share_pilot_higher": round(float(np.mean(np.array(dif) > 0)), 4) if dif else None,
        }
    gt = pd.DataFrame(out["games"]).T
    gt = gt[gt["mean_q_pilot_minus_bot"].notna()]
    vals = gt["mean_q_pilot_minus_bot"].astype(float)
    for name, sel in (("winners", gt["won"] == True), ("losers", gt["won"] == False)):  # noqa: E712
        out[name] = {"games": int(sel.sum()), "mean": round(float(vals[sel].mean()), 4)}
    out["games_pilot_above_bot"] = int((vals > 0).sum())
    for mg, rr in graded.items():
        s = imitate.summarise(pd.DataFrame(rr), boot=300)
        out[f"graded_margin_{mg:g}"] = {
            k: s.get(k) for k in ("decisions", "model_kind", "bot_kind", "model_top1", "bot_top1", "model_w3", "bot_w3")
        }
    return out


def seeker_table(batches: list[Path]) -> dict:
    seats_out = []
    for b in batches:
        for p in build_table.find_games(b):
            g = build_table.read_game(p)
            first = g[0] if g and g[0].get("kind") == "game" else {}
            res = next((r for r in g if r.get("kind") == "result"), None)
            if not res or res.get("outcome") != "win":
                continue
            seats = {"player1": first.get("p1", ""), "player2": first.get("p2", "")}
            for pk, s in seats.items():
                sk, lv = (s.split(":") + [""])[:2]
                ok, olv = (seats[build_table.other(pk)].split(":") + [""])[:2]
                if lv == "hard":
                    seats_out.append({"own": sk, "opp": ok, "opp_level": olv, "won": float(res.get("winner") == pk)})
    t = pd.DataFrame(seats_out)
    by_own = t.groupby("own")["won"].agg(["mean", "size"]).round(3)
    pair = t[t["opp_level"] == "hard"].groupby(["own", "opp"])["won"].agg(["mean", "size"]).round(3)
    return {
        "hard_seats": int(len(t)),
        "by_own_seeker": {k: {"win": float(v["mean"]), "n": int(v["size"])} for k, v in by_own.iterrows()},
        "by_opp_level": {
            k: {"win": round(float(v.mean()), 3), "n": int(len(v))} for k, v in t.groupby("opp_level")["won"]
        },
        "hard_vs_hard_pairs": {
            f"{a} v {b}": {"win": float(v["mean"]), "n": int(v["size"])} for (a, b), v in pair.iterrows()
        },
        "profiles": PROFILES,
    }


# ---------------------------------------------------------------------------
# Stages.
# ---------------------------------------------------------------------------

EXTRAS = ("ids", "profiles")


def step_trees(args) -> dict:
    data, _ = load(args.batches, want_before=False)
    xa, ca, ma = data["after"]
    xc, cc, mc = data["cands"]
    trm = ~ma["hold"].to_numpy()
    X, names = design(xa, ca, ma, EXTRAS)
    del xa
    gc.collect()
    mem_check("design")
    out = {"features": len(names), "train_rows": int(trm.sum()), "holdout_rows": int((~trm).sum())}
    first = {b.name for b in args.batches[:3]}
    y = ma["remain"].to_numpy(float)
    hold = ~trm
    okh = hold & ~np.isnan(y)
    assert cc == ca, "the candidates share the afterstates' columns"
    Xc, _ = design(xc, ca, mc, EXTRAS)
    del xc
    gc.collect()
    mem_check("candidate design")
    curve = {}
    for name, sel in (("010-012", trm & ma["batch"].isin(first).to_numpy()), ("010-012+020", trm)):
        m = fit_tree(X[sel], y[sel], names, False)
        p = m.predict(X[okh])
        q = m.predict(Xc)
        sep = separation(mc, q)
        curve[name] = {
            "train_games": int(ma.loc[sel, "game_key"].nunique()),
            "rmse_remain": round(T.rmse(p, y[okh]), 3),
            "rmse_zero": round(T.rmse(np.zeros(okh.sum()), y[okh]), 3),
            "spearman_remain": round(T.spearman(p, y[okh]), 4),
            "separation_explored": sep["explored"],
            "spread_median": sep["spread_median"],
        }
        print(name, curve[name], flush=True)
        mem_check(f"trees {name}")
    out["curve"] = curve
    out["separation"] = sep
    q_of = dict(zip(zip(mc["decision_id"], mc["cand_i"], strict=True), q, strict=True))
    out["offline"] = offline(args.batches, q_of)
    mem_check("offline")
    if args.pilots:

        def score(x, cols, meta):
            Xp, _ = design(realign(x, cols, ca), ca, meta, EXTRAS)
            return m.predict(Xp)

        out["pilots"] = pilot_judges(args.pilots, score)
    gain = m.feature_importance(importance_type="gain")
    out["top"] = [f for f, _ in sorted(zip(names, gain, strict=True), key=lambda t: -t[1])][:20]
    m.save_model(str(args.out / "vafter_trees.txt"))
    return out


def step_ablation(args) -> dict:
    data, _ = load(args.batches, want_before=True)
    out = {}
    for key in ("before", "after"):
        x, cols, meta = data.pop(key)
        trm = ~meta["hold"].to_numpy()
        y = meta["remain"].to_numpy(float)
        w = meta["won"].to_numpy(float)
        okh = ~trm & ~np.isnan(y)
        okw = ~trm & ~np.isnan(w)
        out[key] = {}
        for name, extras in (("base", ()), ("seeker_ids", ("ids",)), ("profiles", ("profiles",)), ("both", EXTRAS)):
            X, names = design(x, cols, meta, extras)
            m = fit_tree(X[trm], y[trm], names, False)
            mw = fit_tree(X[trm], w[trm], names, True)
            p = m.predict(X[okh])
            pw = mw.predict(X[okw])
            out[key][name] = {
                "features": len(names),
                "rmse_remain": round(T.rmse(p, y[okh]), 3),
                "spearman_remain": round(T.spearman(p, y[okh]), 4),
                "won_auc": round(study5._auc(w[okw].astype(int), pw), 4),
                "won_brier": round(float(np.mean((pw - w[okw]) ** 2)), 4),
            }
            print(key, name, out[key][name], flush=True)
            del X
            gc.collect()
            mem_check(f"ablation {key} {name}")
        del x
        gc.collect()
    return out


def step_net(args) -> dict:
    import study5_nn
    import torch

    torch.set_num_threads(args.threads)
    data, uset = load(args.batches, want_before=False, units=True)
    xa, ca, ma = data["after"]
    X, names = design(xa, ca, ma, EXTRAS)
    del xa
    df = pd.DataFrame(X, columns=names)
    del X
    for c in ("remain", "won", "game_key", "hold", "batch"):
        df[c] = ma[c].to_numpy()
    units = [u for u, _ in uset["after"]]
    cards = [c for _, c in uset["after"]]
    gc.collect()
    mem_check("net data")
    out = {}
    first = {b.name for b in args.batches[:3]}
    hidx = df.index[df["hold"]].to_numpy()
    for name, sel in (("010-012", ~df["hold"] & df["batch"].isin(first)), ("010-012+020", ~df["hold"])):
        idx = df.index[sel].to_numpy()
        m = study5_nn.fit(df, units, cards, names, idx)
        rem, pw = study5_nn.predict(m, df, units, cards, names, hidx)
        ok = df.loc[hidx, "remain"].notna().to_numpy()
        w = df.loc[hidx, "won"].to_numpy(float)
        okw = ~np.isnan(w)
        out[name] = {
            "train_games": int(df.loc[idx, "game_key"].nunique()),
            "epochs": m["epochs"],
            "rmse_remain": round(T.rmse(rem[ok], df.loc[hidx, "remain"].to_numpy(float)[ok]), 3),
            "spearman_remain": round(T.spearman(rem[ok], df.loc[hidx, "remain"].to_numpy(float)[ok]), 4),
            "won_auc": round(study5._auc(w[okw].astype(int), pw[okw]), 4),
        }
        print("net", name, out[name], flush=True)
        mem_check(f"net {name}")
    xc, cc, mc = data["cands"]
    Xc, _ = design(xc, ca, mc, EXTRAS)
    dc = pd.DataFrame(Xc, columns=names)
    del Xc, xc
    for c in ("remain", "won"):
        dc[c] = mc[c].to_numpy()
    q = np.zeros(len(dc))
    uc = [u for u, _ in uset["cands"]]
    kc = [c for _, c in uset["cands"]]
    for s in range(0, len(dc), 20000):
        idx = dc.index[s : s + 20000].to_numpy()
        q[idx], _ = study5_nn.predict(m, dc, uc, kc, names, idx)
    out["separation"] = separation(mc, q)
    q_of = dict(zip(zip(mc["decision_id"], mc["cand_i"], strict=True), q, strict=True))
    out["offline"] = offline(args.batches, q_of)
    torch.save(m["net"].state_dict(), args.out / "vafter_net.pt")
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--batches", nargs="+", type=Path, required=True)
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--step", required=True, choices=("seekers", "trees", "ablation", "net"))
    ap.add_argument("--threads", type=int, default=2)
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    res = {"seekers": seeker_table, "trees": step_trees, "ablation": step_ablation, "net": step_net}[args.step](
        args.batches if args.step == "seekers" else args
    )
    res["wall_s"] = round(time.time() - t0)
    res["peak_rss_gb"] = round(rss() / 1e9, 2)
    (args.out / f"{args.step}.json").write_text(json.dumps(res, indent=2, default=str))
    print("wall", res["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
