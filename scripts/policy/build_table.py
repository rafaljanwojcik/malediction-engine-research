"""Learned policy, stage 0: turn a recorded harness run into one flat training table.

Reads <run>/decisions/game_*.jsonl (or .jsonl.gz), written by `python scripts/bot_match.py --record`
(scripts/bot_match/recorder.lua), joins every "where does this unit end up" decision with the game's
outcome trail (round ends, defeats, the result) and writes ONE ROW PER (decision, candidate). The schema,
every feature and the label definitions: scripts/policy/README.md.

    ids        run, game, seed, p1, p2, seat, level, round, n, decision_id, unit, card, ap, from_x, from_z
    candidate  cand_i, kind, no_move, source, group, x, z, the bot's rank / reason fields, n_candidates
    target     chosen (this candidate was played), chosen_index
    features   f_* per candidate, d_* per decision -- the ONLY columns a model may read
               (summary.json "feature_columns")
    explore    explored, explore_prob (the probability of the explored pick; for reweighting)
    post_*     what happened after the choice (landing, the delivered label, refusals, the explore pick):
               never features
    labels     mastery_swing_1/2, own_lost_1/2, enemy_lost_1/2, window_1/2_complete, unit_survived_1, won,
               result_score

Labels are computed here, never in Lua, from the decision's MENU-time sequence number (menu_seq): every
defeat after the menu counts, including those inside the deciding unit's own activation.

Output: <out>/decisions.parquet (pyarrow), <out>/sample.csv (the first --sample rows) and <out>/summary.json.
Default <out> = <run>/table.

Usage:
    python scripts/policy/build_table.py <run dir>
    python scripts/policy/build_table.py <run dir> --out <dir> --sample 500
    python scripts/policy/build_table.py --selftest
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

CAND_FIELDS = (
    "kind",
    "no_move",
    "source",
    "group",
    "x",
    "z",
    "path_len",
    "target",
    "bot_rank",
    "offer_rank",
    "label",
    "in_raw",
    "duplicates",
    "progress",
    "remaining",
    "routed",
    "retreat",
    "reposition",
    "least_bad",
    "deny",
    "hazard",
    "bot_reason",
)
DECISION_FIELDS = (
    "run",
    "game",
    "seed",
    "p1",
    "p2",
    "seat",
    "level",
    "round",
    "n",
    "menu_seq",
    "unit",
    "card",
    "ap",
    "from_x",
    "from_z",
    "goal_kind",
    "explored",
    "explore_prob",
    "pilot",
    "pilot_match",
    "pilot_match_inches",
    "scope",
)
POST_FIELDS = (
    "post_delivered",
    "post_landed_x",
    "post_landed_z",
    "post_landed_charge",
    "post_landed_shift",
    "post_died_in_activation",
    "post_explore_pick",
    "post_explore_group",
)
LABELS = (
    "mastery_swing_1",
    "mastery_swing_2",
    "own_lost_1",
    "own_lost_2",
    "enemy_lost_1",
    "enemy_lost_2",
    "window_1_complete",
    "window_2_complete",
    "unit_survived_1",
    "won",
    "result_score",
    "result_reason",
    "u_window_complete",
    "u_dealt",
    "u_taken",
    "u_dealt_value",
    "u_taken_value",
    "u_kills",
    "u_kill_worth",
    "u_died",
    "u_worth_lost",
    "u_claim_pts",
    "u_value",
)
FLAGS = (
    "no_move",
    "in_raw",
    "routed",
    "retreat",
    "reposition",
    "least_bad",
    "deny",
    "explored",
    "post_landed_charge",
    "post_landed_shift",
    "post_died_in_activation",
    "is_pilot_decision",
)


def other(seat: str) -> str:
    return "player2" if seat == "player1" else "player1"


def read_game(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    rows = []
    with opener(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    rows.sort(key=lambda r: r.get("seq", 0))
    return rows


def margin(seats: dict, seat: str) -> float:
    own = (seats.get(seat) or {}).get("mastery") or 0
    opp = (seats.get(other(seat)) or {}).get("mastery") or 0
    return float(own - opp)


# the bot's generic fallback answers (recorder.lua R.DEAD_LABELS); only "first target" occurs in batches
# recorded before the recorder stopped building them
DEAD_LABELS = frozenset({"first target", "first target (list)", "first option", "first unit", "battlefield centre"})
# the record formats this table reads (recorder.lua R.FORMAT): 1 before commit 313b37c, 2 from it, 3 from the
# activation trail (its new row kinds -- answer, attack, spell, skill, deploy, equip, terrain -- are not read
# here; a decision row gains `act` and `plays`, a candidate the feature loe_enemies)
FORMATS = (1, 2, 3)
# candidates dropped on load (is_dead_cand), over this process: the recorder stopped building them (S-round 4)
DEAD_DROPPED = [0]


def is_dead_cand(c: dict) -> bool:
    """The bot's generic fallback answer (recorder.lua R.is_dead_answer): refused on every explored draw."""
    return c.get("kind") == "other" and c.get("label") in DEAD_LABELS


def label_game(rows: list[dict], keep_dead: bool = False) -> tuple[list[dict], list[str]]:
    """One dict per (decision, candidate) for one game's rows, and the game's zero-default features. The dead
    fallback candidate (is_dead_cand) is dropped and counted in DEAD_DROPPED, unless keep_dead (a parity
    check of the seat's own filter)."""
    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    if int(game.get("format") or 1) not in FORMATS:
        raise ValueError(f"record format {game.get('format')} is not one of {FORMATS} (recorder.lua R.FORMAT)")
    result = next((r for r in rows if r.get("kind") == "result"), None)
    round_ends = {r["round"]: r for r in rows if r.get("kind") == "round_end"}
    defeats = [r for r in rows if r.get("kind") == "defeat"]
    uacts = [r for r in rows if r.get("kind") == "uact"]
    dmgs = [r for r in rows if r.get("kind") == "dmg"]
    claims = [r for r in rows if r.get("kind") == "claim"]
    has_trail = bool(uacts)  # batches recorded before the unit trail have none: u_* stay empty
    worth_of = {}
    for r in uacts:
        worth_of[r["unit"]] = (r.get("worth"), r.get("max_hp"))
    decided = result is not None and result.get("outcome") == "win" and result.get("winner") is not None
    winner = result.get("winner") if decided else None
    out = []
    for d in (r for r in rows if r.get("kind") == "decision"):
        # the menu-time sequence number: the row itself is written later (at its activation's end), after
        # any defeat inside that activation
        seat, s, rd = d["seat"], d.get("menu_seq", d["seq"]), d.get("round") or 0
        df = d.get("dfeat") or {}
        now = float((df.get("mastery_own") or 0) - (df.get("mastery_opp") or 0))
        lab: dict = {}
        for w in (1, 2):
            end = round_ends.get(rd + w - 1)
            if end is not None and end["seq"] > s:
                end_seq, seats, complete = end["seq"], end.get("seats") or {}, 1
            elif decided:
                end_seq, seats, complete = result["seq"], result.get("seats") or {}, 1
            else:
                end_seq, seats, complete = None, None, 0
            lab[f"window_{w}_complete"] = complete
            if complete:
                lab[f"mastery_swing_{w}"] = margin(seats, seat) - now
                inside = [x for x in defeats if s < x["seq"] <= end_seq]
                lab[f"own_lost_{w}"] = sum(1 for x in inside if x.get("owner") == seat)
                lab[f"enemy_lost_{w}"] = sum(1 for x in inside if x.get("owner") == other(seat))
                if w == 1:
                    lab["unit_survived_1"] = 0 if any(x.get("unit") == d.get("unit") for x in inside) else 1
            else:
                lab[f"mastery_swing_{w}"] = math.nan
                lab[f"own_lost_{w}"] = math.nan
                lab[f"enemy_lost_{w}"] = math.nan
                if w == 1:
                    lab["unit_survived_1"] = math.nan
        lab["won"] = (1.0 if winner == seat else 0.0) if decided else math.nan
        lab["result_score"] = (1.0 if winner == seat else 0.0) if decided else 0.5
        lab["result_reason"] = result.get("reason") if result else None
        lab.update(unit_labels(d, s, has_trail, uacts, dmgs, claims, defeats, result, worth_of))
        base = {k: d.get(k) for k in DECISION_FIELDS + POST_FIELDS}
        base["decision_id"] = f"{d.get('run')}/{d.get('game')}/{d.get('n')}"
        # the record's format (recorder.lua R.FORMAT, FORMATS above)
        base["format"] = int(game.get("format") or 1)
        base["chosen_index"] = d.get("chosen")
        base["post_refused"] = len(d.get("post_refused") or [])
        cands = d.get("candidates") or []
        base["n_candidates"] = len(cands)
        base["n_movers"] = sum(1 for c in cands if not c.get("no_move"))
        # the play console: a piloted seat's decision; where the pilot's choice sits in the bot's own order
        base["is_pilot_decision"] = d.get("pilot") is not None
        ranked = sorted((c for c in cands if c.get("bot_rank") is not None), key=lambda c: c["bot_rank"])
        order = {c.get("i"): k + 1 for k, c in enumerate(ranked)}
        base["pilot_rank_by_bot"] = order.get(d.get("chosen"), np.nan) if base["is_pilot_decision"] else np.nan
        for k, v in df.items():
            base[f"d_{k}"] = v
        # the explore draw was made over the RECORDED list: its group sizes, live groups and size are
        # kept before the dead fallback (is_dead_cand) is dropped, so the propensities stay those of the draw
        gsize: dict = {}
        for c in cands:
            gsize[c.get("group")] = gsize.get(c.get("group"), 0) + 1
        base["rec_live_groups"] = len(gsize)
        base["rec_n"] = len(cands)
        for c in cands:
            if is_dead_cand(c) and not keep_dead:
                DEAD_DROPPED[0] += 1
                continue
            row = dict(base)
            row["rec_group_size"] = gsize.get(c.get("group"))
            row["cand_i"] = c.get("i")
            for k in CAND_FIELDS:
                row[k] = c.get(k)
            row["chosen"] = c.get("i") == d.get("chosen")
            for k, v in (c.get("f") or {}).items():
                row[f"f_{k}"] = v
            row.update(lab)
            out.append(row)
    return out, list(game.get("zero_default") or [])


def unit_labels(d, s, has_trail, uacts, dmgs, claims, defeats, result, worth_of) -> dict:
    """The deciding unit's own outcome, from its menu (seq s) until its NEXT activation starts, or its
    defeat, or the game's end (u_window_complete = 0 then if the game was not decided):
      u_dealt / u_taken           damage (health points) it dealt (attributed by the recorder: the last
                                  attack at that target) / took (any source)
      u_dealt_value / _taken_value the same in mastery points: each point of health of a unit is worth
                                  cost / max health (a defeat gives the opponent the unit's cost)
      u_kills / u_kill_worth      enemies it defeated (the engine's killer_id) and their cost
      u_died / u_worth_lost       it was defeated, and its cost
      u_claim_pts                 relic claims it made x the claim bonus (10)
      u_value  (composite, fixed up front) = u_claim_pts + u_dealt_value - u_taken_value: the unit's
                                  mastery-point account, kills included through the damage that made them
                                  (the full cost is dealt by the time a unit dies), so not counted twice."""
    keys = (
        "u_dealt",
        "u_taken",
        "u_dealt_value",
        "u_taken_value",
        "u_kills",
        "u_kill_worth",
        "u_died",
        "u_worth_lost",
        "u_claim_pts",
        "u_value",
    )
    if not has_trail:
        return {"u_window_complete": np.nan, **{k: np.nan for k in keys}}
    uid = d.get("unit")
    end, complete = None, 1
    nxt = [r["seq"] for r in uacts if r["unit"] == uid and r["seq"] > s]
    died = [r for r in defeats if r.get("unit") == uid and r["seq"] > s]
    cands = ([min(nxt)] if nxt else []) + ([died[0]["seq"]] if died else [])
    if cands:
        end = min(cands)
    else:
        end = result["seq"] if result else math.inf
        complete = 1 if (result and result.get("outcome") == "win") else 0
    inw = lambda r: s < r["seq"] <= end  # noqa: E731
    dealt = [r for r in dmgs if r.get("by") == uid and inw(r)]
    taken = [r for r in dmgs if r.get("target") == uid and inw(r)]

    def val(r):
        w, mh = r.get("t_worth"), r.get("t_max_hp")
        if not w or not mh:
            return 0.0
        return min(float(r.get("amount") or 0), float(mh)) * float(w) / float(mh)

    kills = [r for r in defeats if r.get("killer") == uid and inw(r)]
    my_death = [r for r in died if inw(r)]
    out = {
        "u_window_complete": complete,
        "u_dealt": float(sum(r.get("amount") or 0 for r in dealt)),
        "u_taken": float(sum(r.get("amount") or 0 for r in taken)),
        "u_dealt_value": round(sum(val(r) for r in dealt), 4),
        "u_taken_value": round(sum(val(r) for r in taken), 4),
        "u_kills": float(len(kills)),
        "u_kill_worth": float(sum(r.get("worth") or 0 for r in kills)),
        "u_died": float(bool(my_death)),
        "u_worth_lost": float(my_death[0].get("worth") or 0) if my_death else 0.0,
        "u_claim_pts": float(sum(r.get("points") or 0 for r in claims if r.get("unit") == uid and inw(r))),
    }
    out["u_value"] = round(out["u_claim_pts"] + out["u_dealt_value"] - out["u_taken_value"], 4)
    return out


def _flag(v) -> bool:
    """True / None / NaN / a missing field as a plain bool."""
    return bool(v) if v is not None and v == v else False


def find_games(run: Path) -> list[Path]:
    d = run / "decisions"
    if not d.is_dir():
        d = run
    paths = list(d.glob("game_*.jsonl")) + list(d.glob("game_*.jsonl.gz"))
    return sorted(paths, key=lambda p: (len(p.name), p.name))


def build(run: Path) -> pd.DataFrame:
    rows: list[dict] = []
    zero: set[str] = set()
    dead0 = DEAD_DROPPED[0]
    for path in find_games(run):
        got, zd = label_game(read_game(path))
        rows.extend(got)
        zero.update(zd)
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df.attrs["zero_default"] = sorted(zero)
    df.attrs["dead_dropped"] = DEAD_DROPPED[0] - dead0
    # a zero-default feature the recorder left out reads 0 (recorder.lua R.ZERO_DEFAULT)
    for k in sorted(zero):
        col = f"f_{k}"
        df[col] = df[col].fillna(0) if col in df.columns else 0
    # role tags are present only when set: absent = 0
    for col in [c for c in df.columns if c.startswith("d_role_")]:
        df[col] = df[col].fillna(0).astype("int8")
    for col in FLAGS:
        if col in df.columns:
            df[col] = df[col].map(_flag)
    for col in ("game", "seed"):
        if col in df.columns:
            df[col] = df[col].astype(str)
    return df


# A feature whose missing (or, for a zero-default one, zero) pattern follows the candidate's SOURCE tells
# a model which candidates the bot offered -- and at explore 0 the bot always plays an offered one. For each
# feature and each candidate kind, the rate per source (sources with >= LEAK_MIN_N candidates of that
# kind); a feature FAILS when two sources' rates differ by more than LEAK_GAP.
LEAK_GAP = 0.9
LEAK_MIN_N = 50


def source_leak(df: pd.DataFrame, zero_default: set[str] | None = None, min_n: int | None = None) -> dict:
    zero = zero_default if zero_default is not None else set(df.attrs.get("zero_default", []))
    movers = df[~df["no_move"]] if "no_move" in df.columns else df
    rates, flagged = {}, {}
    for col in sorted(c for c in df.columns if c.startswith("f_")):
        zd = col[2:] in zero
        for kind, g in movers.groupby("kind"):
            per = {}
            for src, h in g.groupby("source"):
                if len(h) >= (LEAK_MIN_N if min_n is None else min_n):
                    v = h[col]
                    per[src] = round(float(((v == 0) | v.isna()).mean() if zd else v.isna().mean()), 4)
            if len(per) >= 2:
                rates[f"{col}|{kind}"] = per
                if max(per.values()) - min(per.values()) > LEAK_GAP:
                    flagged[f"{col}|{kind}"] = per
    return {"gap": LEAK_GAP, "min_n": LEAK_MIN_N if min_n is None else min_n, "flagged": flagged, "rates": rates}


def column_groups(df: pd.DataFrame) -> dict:
    cols = list(df.columns)
    feats = sorted(c for c in cols if c.startswith("f_")) + sorted(c for c in cols if c.startswith("d_"))
    return {
        "feature_columns": feats,
        "label_columns": [c for c in LABELS if c in cols],
        "target_columns": ["chosen", "chosen_index"],
        "post_columns": sorted(c for c in cols if c.startswith("post_")),
        "weight_columns": [c for c in ("explored", "explore_prob") if c in cols],
    }


def summarise(df: pd.DataFrame) -> dict:
    if df.empty:
        return {"rows": 0}
    dec = df.drop_duplicates("decision_id")
    labels = ["mastery_swing_1", "mastery_swing_2", "own_lost_1", "own_lost_2", "enemy_lost_1", "enemy_lost_2"]
    dist = {}
    for k in labels + ["unit_survived_1", "won"]:
        s = dec[k].astype(float)
        dist[k] = {
            "n": int(s.notna().sum()),
            "mean": None if s.notna().sum() == 0 else round(float(s.mean()), 3),
            "std": None if s.notna().sum() < 2 else round(float(s.std()), 3),
            "min": None if s.notna().sum() == 0 else float(s.min()),
            "max": None if s.notna().sum() == 0 else float(s.max()),
            "values": {str(k2): int(v) for k2, v in s.value_counts().sort_index().head(12).items()},
        }
    chosen = df[df["chosen"]]
    movers = df[(df["source"] == "offered") & (~df["no_move"])]
    one_offered = movers.groupby("decision_id").size().reindex(dec["decision_id"], fill_value=0) <= 1
    out = {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "decisions": int(len(dec)),
        "games": int(df["game"].nunique()),
        "candidates_per_decision": {
            "min": int(dec["n_candidates"].min()),
            "median": float(dec["n_candidates"].median()),
            "mean": round(float(dec["n_candidates"].mean()), 2),
            "max": int(dec["n_candidates"].max()),
        },
        "share_one_candidate": round(float((dec["n_candidates"] <= 1).mean()), 4),
        "share_one_mover": round(float((dec["n_movers"] <= 1).mean()), 4),
        "share_one_offered_mover": round(float(one_offered.mean()), 4),
        "decisions_without_chosen": int(len(dec) - chosen["decision_id"].nunique()),
        "decisions_with_refusal": int((dec["post_refused"] > 0).sum()),
        "chosen_kind": {k: int(v) for k, v in chosen["kind"].value_counts().items()},
        "chosen_source": {k: int(v) for k, v in chosen["source"].value_counts().items()},
        "candidate_source": {k: int(v) for k, v in df["source"].value_counts().items()},
        "candidate_kind": {k: int(v) for k, v in df["kind"].value_counts().items()},
        "explored_decisions": int(dec["explored"].sum()),
        "labels": dist,
    }
    out.update(column_groups(df))
    out["source_leak"] = source_leak(df)
    return out


def write(df: pd.DataFrame, out: Path, sample: int) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    df.to_parquet(out / "decisions.parquet", engine="pyarrow", index=False)
    df.head(sample).to_csv(out / "sample.csv", index=False)
    s = summarise(df)
    s["parquet_bytes"] = (out / "decisions.parquet").stat().st_size
    with open(out / "summary.json", "w", encoding="utf-8") as f:
        json.dump(s, f, indent=2, sort_keys=True)
    return s


# ---------------------------------------------------------------------------
# Self-check on a tiny synthetic run (no pytest here).
# ---------------------------------------------------------------------------


def _write(path: Path, rows: list[dict], gz: bool = False) -> None:
    opener = gzip.open if gz else open
    with opener(path, "wt", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")


def _synthetic(dirpath: Path) -> None:
    d = dirpath / "decisions"
    d.mkdir(parents=True)
    rows = [
        {
            "kind": "game",
            "seq": 1,
            "run": "t",
            "game": "0",
            "seed": 1,
            "zero_default": ["threat_now_dmg", "own_within3"],
        },
        # decision 1: menu at seq 2; its charge kills b0 INSIDE the activation (defeat seq 3) and the row is
        # flushed at seq 4 -- the kill must count
        {"kind": "defeat", "seq": 3, "round": 1, "unit": "b0", "owner": "player2", "killer_owner": "player1"},
        {
            "kind": "decision",
            "seq": 4,
            "menu_seq": 2,
            "run": "t",
            "game": "0",
            "n": 1,
            "seat": "player1",
            "round": 1,
            "unit": "a1",
            "chosen": 1,
            "explored": False,
            "post_landed_x": 1,
            "dfeat": {"mastery_own": 0, "mastery_opp": 0, "role_king": 1},
            "candidates": [
                {
                    "i": 1,
                    "kind": "charge",
                    "source": "offered",
                    "x": 1,
                    "z": 2,
                    "target": "b0",
                    "f": {"threat_now_dmg": 3.5},
                },
                {"i": 2, "kind": "end", "no_move": True, "source": "offered", "x": 0, "z": 0, "f": {}},
            ],
        },
        # an own unit (not the deciding one) dies, and an enemy unit dies with no killer (hazard)
        {"kind": "defeat", "seq": 5, "round": 1, "unit": "a2", "owner": "player1", "killer_owner": "player2"},
        {"kind": "defeat", "seq": 6, "round": 1, "unit": "b1", "owner": "player2"},
        {
            "kind": "round_end",
            "seq": 7,
            "round": 1,
            "seats": {"player1": {"mastery": 10}, "player2": {"mastery": 0}},
        },
        {
            "kind": "decision",
            "seq": 10,
            "menu_seq": 8,
            "run": "t",
            "game": "0",
            "n": 2,
            "seat": "player2",
            "round": 2,
            "unit": "b2",
            "chosen": 2,
            "explored": True,
            "explore_prob": 0.05,
            "post_refused": [1],
            "post_died_in_activation": True,
            "dfeat": {"mastery_own": 0, "mastery_opp": 10},
            "candidates": [
                {"i": 1, "kind": "charge", "source": "raw", "x": 1, "z": 2, "target": "a1", "f": {"charge_dmg": 2}},
                {"i": 2, "kind": "move", "source": "wide", "x": 3, "z": 4, "f": {}},
                {"i": 3, "kind": "attack", "no_move": True, "source": "offered", "x": 0, "z": 0, "f": {}},
            ],
        },
        # the deciding unit b2 dies inside its own activation (before the row's flush seq 10)
        {"kind": "defeat", "seq": 9, "round": 2, "unit": "b2", "owner": "player2", "killer_owner": "player1"},
        {
            "kind": "result",
            "seq": 11,
            "outcome": "win",
            "winner": "player1",
            "reason": "mastery",
            "round": 2,
            "seats": {"player1": {"mastery": 20}, "player2": {"mastery": 5}},
        },
    ]
    _write(d / "game_0.jsonl", rows)
    # a capped game, gzipped: its windows past the last round end stay empty
    capped = [
        {"kind": "game", "seq": 1, "run": "t", "game": "1"},
        {
            "kind": "decision",
            "seq": 3,
            "menu_seq": 2,
            "run": "t",
            "game": "1",
            "n": 1,
            "seat": "player1",
            "round": 3,
            "unit": "a9",
            "chosen": 1,
            "dfeat": {"mastery_own": 4, "mastery_opp": 1},
            "candidates": [{"i": 1, "kind": "end", "no_move": True, "source": "offered", "x": 0, "z": 0, "f": {}}],
        },
        {"kind": "result", "seq": 4, "outcome": "capped", "winner": None, "round": 3, "seats": {}},
    ]
    _write(d / "game_1.jsonl.gz", capped, gz=True)
    # the unit trail: u1 (cost 6, 12 hp) acts, takes 3, deals 4 to e1 (cost 4, 8 hp) and 8 to e2 (cost 5,
    # 8 hp, killed), claims a relic; then u1 acts again (closing the window) and dies later (outside it)
    trail = [
        {"kind": "game", "seq": 1, "run": "t", "game": "2"},
        {"kind": "uact", "seq": 2, "round": 1, "unit": "u1", "owner": "player1", "worth": 6, "max_hp": 12},
        {
            "kind": "decision",
            "seq": 9,
            "menu_seq": 3,
            "run": "t",
            "game": "2",
            "n": 1,
            "seat": "player1",
            "round": 1,
            "unit": "u1",
            "chosen": 1,
            "dfeat": {"mastery_own": 0, "mastery_opp": 0},
            "candidates": [{"i": 1, "kind": "move", "source": "offered", "x": 0, "z": 0, "f": {}}],
        },
        {"kind": "dmg", "seq": 4, "target": "u1", "amount": 3, "t_worth": 6, "t_max_hp": 12},
        {"kind": "dmg", "seq": 5, "target": "e1", "amount": 4, "by": "u1", "t_worth": 4, "t_max_hp": 8},
        {"kind": "dmg", "seq": 6, "target": "e2", "amount": 8, "by": "u1", "t_worth": 5, "t_max_hp": 8},
        {"kind": "dmg", "seq": 6.5, "target": "e1", "amount": 2, "t_worth": 4, "t_max_hp": 8},
        {"kind": "defeat", "seq": 7, "round": 1, "unit": "e2", "owner": "player2", "killer": "u1", "worth": 5},
        {"kind": "claim", "seq": 8, "unit": "u1", "owner": "player1", "points": 10},
        {"kind": "uact", "seq": 10, "round": 2, "unit": "u1", "owner": "player1", "worth": 6, "max_hp": 12},
        # a piloted decision: the pilot played the bot's SECOND offered candidate
        {
            "kind": "decision",
            "seq": 10.6,
            "menu_seq": 10.5,
            "run": "t",
            "game": "2",
            "n": 2,
            "seat": "player1",
            "round": 2,
            "unit": "u1",
            "chosen": 3,
            "pilot": "agent-x",
            "pilot_match": "exact",
            "dfeat": {"mastery_own": 0, "mastery_opp": 0},
            "candidates": [
                {"i": 1, "kind": "move", "source": "wide", "x": 0, "z": 0, "f": {}},
                {"i": 2, "kind": "move", "source": "offered", "bot_rank": 1, "x": 1, "z": 0, "f": {}},
                {"i": 3, "kind": "end", "no_move": True, "source": "offered", "bot_rank": 4, "x": 0, "z": 0, "f": {}},
            ],
        },
        {"kind": "defeat", "seq": 11, "round": 2, "unit": "u1", "owner": "player1", "killer": "e1", "worth": 6},
        {"kind": "result", "seq": 12, "outcome": "win", "winner": "player2", "round": 2, "seats": {}},
    ]
    _write(d / "game_2.jsonl", trail)


def _selftest_dead() -> None:
    """The dead fallback is dropped and counted; the propensity keeps the recorded list's group sizes."""
    import train as T

    cands = [
        {"i": 1, "kind": "move", "group": "offered", "source": "offered", "bot_rank": 1, "f": {}},
        {"i": 2, "kind": "end", "no_move": True, "group": "no_move", "source": "offered", "bot_rank": 2, "f": {}},
        {"i": 3, "kind": "other", "no_move": True, "group": "no_move", "label": "first target", "f": {}},
        {"i": 4, "kind": "other", "no_move": True, "group": "no_move", "label": "runefold X", "f": {}},
    ]
    rows = [
        {"kind": "game", "seq": 1, "run": "t", "game": "9"},
        {
            "kind": "decision",
            "seq": 2,
            "run": "t",
            "game": "9",
            "n": 1,
            "seat": "player1",
            "candidates": cands,
            "chosen": 1,
            "explored": True,
            "post_explore_pick": 3,
            "post_refused": [3],
        },
    ]
    before = DEAD_DROPPED[0]
    got, _ = label_game(rows)
    assert DEAD_DROPPED[0] - before == 1, "one dead candidate dropped and counted"
    assert [r["cand_i"] for r in got] == [1, 2, 4], [r["cand_i"] for r in got]
    kept, _ = label_game(rows, keep_dead=True)
    assert len(kept) == 4 and DEAD_DROPPED[0] - before == 1, "keep_dead keeps it and does not count"
    df = pd.DataFrame(got)
    df["batch"] = "t"
    q = T.add_propensity(df, {"t": {"p": 0.3, "mode": "grouped"}}).set_index("cand_i")["q"]
    # recorded: 2 live groups; no_move held 3 (the dead one included): q = 1 / 2 / 3, not 1 / 2 / 2
    assert abs(q[2] - 1 / 6) < 1e-12 and abs(q[4] - 1 / 6) < 1e-12 and abs(q[1] - 1 / 2) < 1e-12, q.to_dict()


def selftest() -> int:
    _selftest_dead()
    with tempfile.TemporaryDirectory(prefix="policy_selftest_") as td:
        run = Path(td)
        _synthetic(run)
        df = build(run)
        assert len(df) == 10, len(df)
        pd_ = df[df["decision_id"] == "t/2/2"].iloc[0]
        assert bool(pd_["is_pilot_decision"]) and pd_["pilot"] == "agent-x" and pd_["pilot_match"] == "exact"
        assert pd_["pilot_rank_by_bot"] == 2, pd_["pilot_rank_by_bot"]
        assert not df[df["decision_id"] == "t/2/1"].iloc[0]["is_pilot_decision"]
        assert np.isnan(df[df["decision_id"] == "t/2/1"].iloc[0]["pilot_rank_by_bot"])
        u = df[df["decision_id"] == "t/2/1"].iloc[0]
        assert u["u_window_complete"] == 1 and u["u_taken"] == 3 and u["u_dealt"] == 12, (u["u_taken"], u["u_dealt"])
        assert u["u_dealt_value"] == 2 + 5 and u["u_taken_value"] == 1.5, (u["u_dealt_value"], u["u_taken_value"])
        assert u["u_kills"] == 1 and u["u_kill_worth"] == 5 and u["u_claim_pts"] == 10
        assert u["u_died"] == 0 and u["u_worth_lost"] == 0, "the death after the next activation is outside"
        assert u["u_value"] == 10 + 7 - 1.5, u["u_value"]
        old = df[df["decision_id"] == "t/0/1"].iloc[0]
        assert np.isnan(old["u_value"]), "a batch without the unit trail has no u_ labels"
        d1 = df[df["decision_id"] == "t/0/1"]
        assert list(d1["chosen"]) == [True, False]
        r = d1.iloc[0]
        assert r["mastery_swing_1"] == 10 and r["mastery_swing_2"] == 15, (r["mastery_swing_1"], r["mastery_swing_2"])
        # M1: the charge's own kill (defeat seq 3, before the row's seq 4, after its menu seq 2) counts, and an
        # enemy dead with no killer counts by its OWNER
        assert r["enemy_lost_1"] == 2, r["enemy_lost_1"]
        assert r["enemy_lost_2"] == 3 and r["own_lost_1"] == 1
        # an own unit that is NOT the deciding one died: the deciding unit still survived
        assert r["unit_survived_1"] == 1, "unit_survived reads the deciding unit, not own losses"
        assert r["won"] == 1.0 and r["result_score"] == 1.0
        assert r["f_threat_now_dmg"] == 3.5 and r["d_role_king"] == 1
        assert d1.iloc[1]["f_threat_now_dmg"] == 0 and d1.iloc[1]["f_own_within3"] == 0, "zero defaults read 0"
        assert bool(d1.iloc[1]["no_move"]) and d1.iloc[1]["kind"] == "end"
        d2 = df[df["decision_id"] == "t/0/2"]
        assert list(d2["chosen"]) == [False, True, False]
        r2 = d2.iloc[0]
        # player2: margin -10 at the decision, 5 - 20 = -15 at the result (the game ended in round 2)
        assert r2["mastery_swing_1"] == -5 and r2["mastery_swing_2"] == -5, (
            r2["mastery_swing_1"],
            r2["mastery_swing_2"],
        )
        # M1: the deciding unit died inside its own activation: it did NOT survive
        assert r2["own_lost_1"] == 1 and r2["enemy_lost_1"] == 0 and r2["unit_survived_1"] == 0
        assert r2["won"] == 0.0 and bool(r2["explored"]) and r2["target"] == "a1" and r2["explore_prob"] == 0.05
        assert r2["post_refused"] == 1 and bool(r2["post_died_in_activation"])
        assert r2["d_role_king"] == 0, "an absent role tag reads 0"
        d3 = df[df["decision_id"] == "t/1/1"].iloc[0]
        assert d3["window_1_complete"] == 0 and np.isnan(d3["mastery_swing_1"]) and np.isnan(d3["won"])
        assert d3["result_score"] == 0.5
        s = write(df, run / "table", 10)
        back = pd.read_parquet(run / "table" / "decisions.parquet")
        assert back.shape == df.shape, (back.shape, df.shape)
        assert s["decisions"] == 5 and s["share_one_candidate"] == round(2 / 5, 4)
        feats = s["feature_columns"]
        assert feats and all(c.startswith(("f_", "d_")) for c in feats)
        assert "source" not in feats and not any("source" in c for c in feats)
        assert not any(c.startswith("post_") for c in feats) and "post_landed_x" in s["post_columns"]
        assert (run / "table" / "sample.csv").stat().st_size > 0
        assert not s["source_leak"]["flagged"], s["source_leak"]["flagged"]
        # the leak check: a feature present only on one source fails, one present on every source passes
        n = LEAK_MIN_N
        probe = pd.DataFrame(
            {
                "kind": ["move"] * (2 * n),
                "no_move": [False] * (2 * n),
                "source": ["offered"] * n + ["wide"] * n,
                "f_only_wide": [np.nan] * n + [1.0] * n,
                "f_everywhere": [1.0] * (2 * n),
                "f_zd_only_offered": [2.0] * n + [0.0] * n,
            }
        )
        leak = source_leak(probe, {"zd_only_offered"})
        assert set(leak["flagged"]) == {"f_only_wide|move", "f_zd_only_offered|move"}, leak["flagged"]
    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("run", nargs="?", type=Path, help="a bot_match.py --record output dir")
    ap.add_argument("--out", type=Path, default=None, help="output dir (default <run>/table)")
    ap.add_argument("--sample", type=int, default=500, help="rows in sample.csv")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    if args.run is None:
        ap.error("a run dir is required")
    if not find_games(args.run):
        raise SystemExit(f"no game_*.jsonl[.gz] under {args.run} (or its decisions/)")
    df = build(args.run)
    s = write(df, args.out or (args.run / "table"), args.sample)
    shown = {k: v for k, v in s.items() if not k.endswith("_columns") and k != "source_leak"}
    print(json.dumps(shown, indent=2, sort_keys=True))
    leak = s["source_leak"]["flagged"]
    if leak:
        print(f"SOURCE LEAK (gap > {LEAK_GAP}): {json.dumps(leak, sort_keys=True)}", file=sys.stderr)
        return 3
    print(f"source leak check: no feature's missing / zero pattern follows the candidate source (gap <= {LEAK_GAP})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
