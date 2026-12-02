"""Learned policy, study 13: models of a unit's activation INTENT (plan), its steps, and deployment labels.

    python scripts/policy/study13.py                         # every complete game of batch_040..043, all steps
    python scripts/policy/study13.py --bot DIR [DIR ...] --sizes 100,500,all --steps parse,deploy,lgb,nn,rnn,export

Data. Bot games: format-3 records of Hard seats (no exploration; a Normal seat's activations are left out), one
directory per batch (DIR/decisions/game_*.jsonl[.gz]); a game is used only when its file ends with its `result`
row (a batch still recording is read up to its finished games). Agent games: the 27 archived pilot games; a
game's format-3 replay (scripts/cache/agent_games_full/format3/<g>/**/game_*.jsonl*) is used when it exists and
is complete, else the old record plus the console log (games/<g>/decisions.jsonl) -- results.json says which.
Every game is parsed once into scripts/cache/policy/study13/cache/ (keyed by path, size and mtime), so a rerun
on more games only parses the new ones.

Unit of an example: one ACTIVATION with at least one in-scope recorded menu (study 12's unit); the inputs are
the public state at its FIRST menu. Leak guard: the activation's first action must be the answer to that first
recorded menu (format 3: the first action answer's `menu` is the first decision row; old records: the first
console action has the first recorded menu's AP and kind), else the example is dropped (`ok` false) -- an
activation whose first recorded menu comes after a 0-AP action would show the board after a step. Inputs never
read post_* fields, the chosen candidate, a pilot-added candidate (source `pilot`: it IS the pilot's answer),
bot_rank / offer_rank / source, the opponent's hand contents or deck order (positions go through
study5.PublicView, which raises on a forbidden opponent field).

Label: study 12's intent (17 classes: 16 intents + other), from the activation's full answer list (format 3:
the answer rows; old agent records: the console log's choose-action answers, the "console" variant of study 12,
which is the old record's closest match to format 3; the bot seat of an old agent game: its recorded menus).

Features (the plan models), by group -- the EXPORT grammar first (the Lua side computes exactly these):
  d_<name>        the first menu's decision features (dfeat; an absent role_* tag = 0)
  v_<name>        study5.position_features of the first menu's position (the value model's aggregates)
  kn_<kind>, has_<kind>   candidates of that kind at the first menu (pilot-added ones excluded)
  kmax_<kind>__<f>, kmin_<kind>__<f>   max / min of candidate feature f over them (a zero-default f absent = 0);
                  kmax for end (the stay spot), move, charge, shift; kmin for move and charge, distances only
  hand_<tag>, hand_affordable_<tag>   own-hand cards (any type) carrying the effect tag
                  (data/card_effect_tags.json); affordable = the card's cost <= own echo
  rnd_round, rnd_own_done, rnd_opp_done (activations started this round before this one, by side),
  rnd_own_left (own units not exhausted at the first menu, the active one excluded)
and outside the grammar (the full model only):
  hist_*          the round so far: per side the count of each intent of its earlier activations this round,
                  the opponent's last intent (one-hot), its damage dealt / kills, units lost per side this round,
                  enemy units not yet exhausted
  s_* / p_*       the Seeker pair (one-hots) and both decks' effect-tag profiles (study 9's `tags` extras)
A population-missing guard drops a column missing in > 95 % of agent examples but < 50 % of bot examples (a
format-3-only field such as loe_enemies, while the agent games are old records).

Models (task 3), every one pre-trained on bot activations, fine-tuned on agent-pilot activations, compared on
the same held-out agent games (9 grouped folds of 3 games, the same for every model; LightGBM also
leave-one-game-out):
  (1a) plan, LightGBM on the features above; (1b) plan, a small set-encoder net (units + husks as a set,
       card embedding, the feature vector as a global input);
  (2)  steps: a GRU over the round (per seat: every activation of both seats this round as public tokens --
       start, steps, end with its intent and outcome; the seat's own activations also get the state encoding at
       their first menu), predicting each next step of the own activation (15 classes: kind x target class,
       STOP);
  (3)  plan then steps: the same GRU with a plan head at every step position; the step head reads the plan
       (the true intent in training, the plan head's re-prediction at that step at test).
Baselines: majority (the training prior; for steps by step index), bot-only (pre-trained, no fine-tune),
agent-only (no pre-train). Pre-training sizes (--sizes) re-run every pre-train.

Deployment (task 1): labels of each deployed unit (zone / reinforce_front / reinforce_rear / ambush / other),
of each staging decision (stage by cost class, pass_hold_back = done with an affordable unit, pass_none), and
of each seat's deploy phase (no_unit_affordable / held_back_all / partial / spent_out), bot vs agents.

Outputs (--out, default scripts/cache/policy/study13): labels.md, results.json, report.md, deploy.json,
folds.json; the export (--export-dir, default scripts/cache/policy/models/intent1): model.lua, model.txt,
meta.json, parity.json.
"""

from __future__ import annotations

import argparse
import gzip
import json
import math
import os
import pickle
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import lightgbm as lgb
import numpy as np

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import study5  # noqa: E402
import study6  # noqa: E402
import study9  # noqa: E402
import study12 as S12  # noqa: E402
import train as T  # noqa: E402

POLICY = S12.POLICY
OUT = POLICY / "study13"
EXPORT = POLICY / "models" / "intent1"
AGENT = S12.AGENT
BOT_DEFAULT = [POLICY / f"batch_{b}" for b in ("040", "041", "042", "043")]
INTENTS = S12.INTENTS
K = len(INTENTS)
UNREC = K  # the intent slot of an activation with no recorded menu (history tokens only)
TAGDATA = json.loads((S12.ROOT / "data" / "card_effect_tags.json").read_text(encoding="utf-8"))
TAGS = list(TAGDATA["tags"])
CARDS = TAGDATA["cards"]
UNIT_CARDS = sorted(n for n, c in CARDS.items() if c.get("type") == "unit")
CARD_IDX = {n: i + 1 for i, n in enumerate(UNIT_CARDS)}  # 0 = padding / husk, len+1 = unknown
N_CARDS = len(UNIT_CARDS) + 2
EXPORT_PREFIX = ("d_", "v_", "kmax_", "kmin_", "kn_", "has_", "hand_", "rnd_")
KINDS = S12.KINDS
MAX_KINDS = ("end", "move", "charge", "shift")
MIN_KINDS = ("move", "charge")
MIN_F = (
    "enemy_nearest_rim",
    "own_nearest_rim",
    "husk_rim",
    "king_rim",
    "goal_dist",
    "threat_now_n",
    "threat_now_dmg",
    "threat_next_dmg",
    "terrain_nearest",
    "group_centre_dist",
)
STEPS = (
    "move",
    "shift",
    "charge",
    "attack",
    "skill_enemy",
    "skill_ally",
    "skill_none",
    "spell_offense",
    "spell_boost",
    "spell_speed",
    "spell_support",
    "spell_resource",
    "verb",
    "other",
    "STOP",
)
STOP = STEPS.index("STOP")
NSTEP = len(STEPS)
STEP_KIND = [s.split("_")[0] for s in STEPS]
KIND_NAMES = sorted(set(STEP_KIND))
STEP_KIND_IDX = np.array([KIND_NAMES.index(k) for k in STEP_KIND])
MAX_STEPS = 8
MAX_UNITS = 24
MAX_EL = MAX_UNITS + 4
UDIM = 24
CORNERS = ((15, 15), (-15, 15), (15, -15), (-15, -15))
CACHE_VERSION = 4


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def rss() -> float:
    try:
        return study6.rss()
    except Exception:  # noqa: BLE001 -- a memory read is advisory
        return 0.0


# ---------------------------------------------------------------------------
# Reading a game.
# ---------------------------------------------------------------------------


def read_complete(path: Path) -> list[dict] | None:
    """The rows of a finished game (its last row is `result`), else None (still recording / cut)."""
    opener = gzip.open if path.suffix == ".gz" else open
    rows = []
    try:
        with opener(path, "rt", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError:
                    return None  # a half-written last line
    except (OSError, EOFError):
        return None
    if not rows or rows[-1].get("kind") != "result":
        return None
    rows.sort(key=lambda r: r.get("seq", 0))
    return rows


def pow_pair(s) -> tuple[float, float]:
    try:
        a, b = str(s).split("/")
        return float(a), float(b)
    except (ValueError, AttributeError):
        return 0.0, 0.0


def own_corners(rows: list[dict]) -> dict:
    """seat -> its deployment corner: format 3's zone deploy rows, else the seat's units in the first position."""
    pts: dict = defaultdict(list)
    for r in rows:
        if r.get("kind") == "deploy" and r.get("where") == "zone" and r.get("x") is not None:
            pts[r["owner"]].append((r["x"], r["z"]))
    for r in rows:
        if len(pts) >= 2:
            break
        if r.get("kind") == "decision" and (r.get("position") or {}).get("units"):
            for u in r["position"]["units"]:
                if u.get("owner") not in pts or len(pts[u["owner"]]) < 1:
                    pts[u["owner"] + "_first"].append((u["x"], u["z"]))
            break
    out = {}
    for seat in ("player1", "player2"):
        p = pts.get(seat) or pts.get(seat + "_first") or []
        if not p:
            continue
        mx, mz = float(np.mean([q[0] for q in p])), float(np.mean([q[1] for q in p]))
        out[seat] = min(CORNERS, key=lambda c, mx=mx, mz=mz: math.hypot(c[0] - mx, c[1] - mz))
    return out


def card_cost(name: str | None) -> float:
    c = CARDS.get(name or "")
    if c and c.get("cost") is not None:
        try:
            return float(c["cost"])
        except (TypeError, ValueError):
            return math.nan
    return float(study5.COSTS.get(name or "", math.nan))


def cost_class(cost: float, seeker: bool) -> str:
    if seeker:
        return "seeker"
    if cost != cost:
        return "unknown"
    return "cheap" if cost <= 4 else ("mid" if cost <= 7 else "big")


def unit_role(name: str | None) -> str:
    tags = (CARDS.get(name or "") or {}).get("tags") or []
    if "summon" in tags:
        return "summoner"
    if "heal" in tags or "defence_buff" in tags:
        return "support"
    if "ranged_trait" in tags:
        return "ranged"
    return "melee"


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def step_class(x: dict, seat: str, owner_of: dict) -> int:
    act, cls = x.get("act"), x.get("cls")
    if act == "move":
        return 0
    if act == "shift":
        return 1
    if act == "charge":
        return 2
    if act == "attack":
        return 3
    if act == "skill":
        to = x.get("tgt_owner") or owner_of.get(x.get("target"))
        if cls == "attack" or (to is not None and to != seat):
            return 4
        if to == seat:
            return 5
        return 6
    if act == "spell":
        return {"offense": 7, "control": 7, "boost": 8, "speed": 9, "support": 10}.get(cls, 11)
    if act == "card_other":
        return 12
    if act == "end":
        return STOP
    return 13


def step_list(a: dict, actions: list[dict] | None, owner_of: dict) -> list[int]:
    """The activation's ordered steps as STEPS classes, ending with STOP (an `end` answer or the last action)."""
    if actions is None:
        actions = [{k: s[k] for k in ("act", "target", "card", "skill", "disp", "land")} for s in a["steps"]]
    acts = S12.classify_actions(a, actions)
    out = []
    for x in acts:
        c = step_class(x, a["seat"], owner_of)
        if c == STOP:
            break
        out.append(c)
        if len(out) >= MAX_STEPS - 1:
            break
    return out + [STOP]


# ---------------------------------------------------------------------------
# Features of one activation's first menu.
# ---------------------------------------------------------------------------


def hand_feats(hand: list, echo) -> dict:
    f = {}
    e = float(echo or 0)
    for t in TAGS:
        f[f"hand_{t}"] = 0.0
        f[f"hand_affordable_{t}"] = 0.0
    for n in hand or []:
        c = CARDS.get(n)
        if not c:
            continue
        aff = c.get("cost") is not None and float(c["cost"]) <= e
        for t in c["tags"]:
            f[f"hand_{t}"] += 1
            if aff:
                f[f"hand_affordable_{t}"] += 1
    return f


def cand_feats(d: dict, zero: set[str]) -> dict:
    f: dict = {}
    by: dict = defaultdict(list)
    for c in d.get("candidates") or []:
        if c.get("source") == "pilot":
            continue  # the pilot's own answer, added to the record after the fact
        by[c.get("kind")].append(S12.zfill(c.get("f"), zero))
    for k in KINDS:
        cs = by.get(k, [])
        f[f"kn_{k}"] = float(len(cs))
        f[f"has_{k}"] = float(bool(cs))
        if k not in MAX_KINDS or not cs:
            continue
        names = sorted({n for c in cs for n in c})
        for n in names:
            vals = [float(c[n]) for c in cs if isinstance(c.get(n), int | float)]
            if not vals:
                continue
            f[f"kmax_{k}__{n}"] = max(vals)
            if k in MIN_KINDS and n in MIN_F:
                f[f"kmin_{k}__{n}"] = min(vals)
    return f


def unit_set(view: study5.PublicView, active: str, corner) -> tuple[np.ndarray, np.ndarray]:
    U = np.zeros((MAX_EL, UDIM), np.float32)
    C = np.zeros(MAX_EL, np.int16)
    units = view.units()
    me = next((u for u in units if u["id"] == active), None)
    ox, oz = (np.sign(corner[0]) or 1, np.sign(corner[1]) or 1) if corner else (1, 1)
    ax, az = (me["x"] or 0, me["z"] or 0) if me else (0, 0)
    units.sort(key=lambda u: math.hypot((u["x"] or 0) - ax, (u["z"] or 0) - az))
    k = 0
    for u in units[:MAX_UNITS]:
        st = u.get("stats") or {}
        hi, lo = pow_pair(st.get("pow"))
        x, z = float(u["x"] or 0), float(u["z"] or 0)
        mh = float(u["max_hp"] or 0) or 1.0
        carr = any(t in study5.RELICS for t in (u["attachments"] or []))
        w = card_cost(u["card"])
        U[k] = (
            float(u["owner"] == view.seat),
            float(u["id"] == active),
            float(bool(u["seeker"])),
            float(carr),
            float(u["hp"] or 0) / 20,
            mh / 20,
            float(u["hp"] or 0) / mh,
            float(bool(u["exhausted"])),
            float(bool(u["engaged"])),
            (x - ax) * ox / 30,
            (z - az) * oz / 30,
            math.hypot(x - ax, z - az) / 30,
            x * ox / 15,
            z * oz / 15,
            float(st.get("acc") or 0) / 5,
            float(st.get("def") or 0) / 15,
            float(st.get("rng") or 0) / 10,
            float(st.get("spd") or 0) / 10,
            hi / 8,
            lo / 8,
            (0.0 if w != w else w) / 10,
            0.0,
            0.0,
            1.0,
        )
        C[k] = CARD_IDX.get(u["card"], N_CARDS - 1)
        k += 1
    for h in view.husks()[: MAX_EL - k]:
        x, z = float(h["x"] or 0), float(h["z"] or 0)
        row = np.zeros(UDIM, np.float32)
        row[9], row[10] = (x - ax) * ox / 30, (z - az) * oz / 30
        row[11] = math.hypot(x - ax, z - az) / 30
        row[12], row[13] = x * ox / 15, z * oz / 15
        row[21], row[22], row[23] = 1.0, float(bool(h["active"])), 1.0
        U[k] = row
        k += 1
    return U, C


# ---------------------------------------------------------------------------
# One game -> examples, round events, deployment labels.
# ---------------------------------------------------------------------------


def parse_game(rows: list[dict], key: str, pop: str, console=None, gmeta: dict | None = None, console_raw=None) -> dict:
    gamerow = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    zero = set(gamerow.get("zero_default") or [])
    fmt = int(gamerow.get("format") or 1)
    seekers = study6.seat_seekers(gamerow)
    corners = own_corners(rows)
    cons_acts = S12.group_console(console) if console else {}
    acts = S12.build_activations(rows, key, pop, dict(gmeta or {}), console)
    owner_of: dict = {}
    for r in rows:
        if r.get("kind") == "uact":
            owner_of[r["unit"]] = r.get("owner")
        elif r.get("kind") == "decision":
            for u in (r.get("position") or {}).get("units") or []:
                owner_of.setdefault(u["id"], u.get("owner"))
    starts = sorted((r for r in rows if r.get("kind") in ("uact", "round_end")), key=lambda r: r["seq"])
    uacts = [r for r in starts if r["kind"] == "uact"]
    dmgs = [r for r in rows if r.get("kind") == "dmg"]
    defeats = [r for r in rows if r.get("kind") == "defeat"]
    claims = [r for r in rows if r.get("kind") == "claim"]
    t3 = S12.trail_index(rows) if fmt >= 3 and gamerow.get("trail") else None
    # the uact of each activation: the last uact of that unit at or before its first menu
    by_uact = {}
    for a in acts:
        s0 = a["steps"][0]["seq"]
        u = max((x for x in uacts if x["unit"] == a["unit"] and x["seq"] <= s0), key=lambda x: x["seq"], default=None)
        if u is not None:
            by_uact[u["seq"]] = a
    events: dict = defaultdict(list)
    examples = []
    Xrows, Us, Cs = [], [], []
    for k, u in enumerate(starts):
        if u["kind"] != "uact":
            continue
        end = starts[k + 1]["seq"] if k + 1 < len(starts) else math.inf
        uid, owner, rnd = u["unit"], u.get("owner"), u.get("round")
        a = by_uact.get(u["seq"])
        ev = {
            "owner": owner,
            "seq": u["seq"],
            "ex": -1,
            "intent": UNREC,
            "cost": card_cost((a or {}).get("card")) if a else math.nan,
            "dmg": float(sum(r.get("amount") or 0 for r in dmgs if r.get("by") == uid and u["seq"] < r["seq"] < end)),
            "kills": float(sum(1 for r in defeats if r.get("killer") == uid and u["seq"] < r["seq"] < end)),
            "lost": float(sum(1 for r in defeats if r.get("owner") == owner and u["seq"] < r["seq"] < end)),
            "seeker": 0.0,
            "rng": 0.0,
            "spd": 0.0,
            "steps": [STOP],
        }
        if a is None:
            if t3 is not None and u.get("act") is not None:
                stub = {"seat": owner, "steps": []}
                ev["steps"] = step_list(stub, S12.trail_actions(t3, u["act"], (None, None)), owner_of)
            events[rnd].append(ev)
            continue
        first = a["steps"][0]
        d = first["menu"]
        seat = a["seat"]
        df = d.get("dfeat") or {}
        ev.update(seeker=float(df.get("is_seeker") or 0), rng=float(df.get("rng") or 0), spd=float(df.get("spd") or 0))
        # the actions, the label, the leak guard
        actions, ok, src = a.get("actions3"), True, "trail"
        if actions is not None:
            ok = bool(actions) and actions[0].get("step") == 0
        elif a.get("pilot") and cons_acts:
            actions = S12.console_activation_actions(a, cons_acts)
            src = "console"
            lst = [c for c in cons_acts.get((a["round"], a["unit"])) or [] if not c.get("cancelled")]
            if not lst or not actions:
                ok, actions, src = False, None, "menus"
            else:
                f0 = lst[0]
                same = f0["act"] == first["act"] or (f0["act"] in S12.MOVEISH and first["act"] in S12.MOVEISH)
                ok = f0.get("ap") == first.get("ap") and same
        else:
            src = "menus"
            ok = (first.get("ap") or 0) >= 2
        lab = S12.label_activation(a, actions)
        steps = step_list(a, actions, owner_of)
        li = INTENTS.index(lab["label"])
        ev.update(intent=li, steps=steps)
        # features at the first menu
        view = study5.PublicView(d.get("position") or {}, seat)
        s0 = first["seq"]
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s0 and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s0 and c.get("owner") != seat),
        }
        worth = {x.get("id"): study9.card_worth(x.get("card")) for x in (d.get("position") or {}).get("units") or []}
        f = {}
        for kk, v in df.items():
            if isinstance(v, int | float):  # bool is an int
                f["d_" + kk] = float(v)
        f.update(cand_feats(d, zero))
        f.update({kk: float(v) for kk, v in study5.position_features(view, worth, cl).items()})
        f.update(hand_feats(view.side("own", "hand") or [], view.side("own", "echo")))
        before = [e for e in events[rnd]]
        units = view.units()
        f["rnd_round"] = float(rnd or 0)
        f["rnd_own_done"] = float(sum(1 for e in before if e["owner"] == seat))
        f["rnd_opp_done"] = float(sum(1 for e in before if e["owner"] != seat))
        f["rnd_own_left"] = float(sum(1 for x in units if x["owner"] == seat and not x["exhausted"] and x["id"] != uid))
        f["hist_opp_left"] = float(sum(1 for x in units if x["owner"] != seat and not x["exhausted"]))
        for side in ("own", "opp"):
            es = [e for e in before if (e["owner"] == seat) == (side == "own")]
            cnt = Counter(e["intent"] for e in es)
            for i in range(K + 1):
                nm = INTENTS[i] if i < K else "unrecorded"
                f[f"hist_{side}_{nm}"] = float(cnt.get(i, 0))
            f[f"hist_{side}_dmg"] = float(sum(e["dmg"] for e in es))
            f[f"hist_{side}_kills"] = float(sum(e["kills"] for e in es))
        opp_last = next((e for e in reversed(before) if e["owner"] != seat), None)
        for i in range(K + 1):
            nm = INTENTS[i] if i < K else "unrecorded"
            f[f"hist_opplast_{nm}"] = float(opp_last is not None and opp_last["intent"] == i)
        f["hist_opplast_dmg"] = opp_last["dmg"] if opp_last else 0.0
        rs = [x for x in uacts if x.get("round") == rnd]
        r0 = min((x["seq"] for x in rs), default=s0)
        f["hist_own_lost_round"] = float(sum(1 for r in defeats if r0 <= r["seq"] < s0 and r.get("owner") == seat))
        f["hist_opp_lost_round"] = float(sum(1 for r in defeats if r0 <= r["seq"] < s0 and r.get("owner") != seat))
        f.update({kk: float(v) for kk, v in study9.extras(seekers, seat, "tags").items()})
        U, C = unit_set(view, uid, corners.get(seat))
        ex = {
            "seat": seat,
            "round": rnd,
            "unit": uid,
            "card": a["card"],
            "label": li,
            "flags": lab["flags"],
            "ok": bool(ok),
            "src": src,
            "pilot": bool(a.get("pilot")),
            "level": a.get("level"),
            "explored": bool(a.get("explored")),
            "steps": steps,
            "summon": any("summon" in ((CARDS.get(c) or {}).get("tags") or []) for c in lab["info"]["cards"]),
        }
        ev["ex"] = len(examples)
        examples.append(ex)
        Xrows.append(f)
        Us.append(U)
        Cs.append(C)
        events[rnd].append(ev)
    cols = sorted({c for f in Xrows for c in f})
    ci = {c: i for i, c in enumerate(cols)}
    X = np.full((len(Xrows), len(cols)), np.nan, np.float32)
    for i, f in enumerate(Xrows):
        for c, v in f.items():
            X[i, ci[c]] = v
    return {
        "key": key,
        "pop": pop,
        "format": fmt,
        "seekers": seekers,
        "cols": cols,
        "X": X,
        "U": np.stack(Us).astype(np.float16) if Us else np.zeros((0, MAX_EL, UDIM), np.float16),
        "C": np.stack(Cs) if Cs else np.zeros((0, MAX_EL), np.int16),
        "examples": examples,
        "events": dict(events),
        "deploy": deploy_labels(rows, console_raw, corners),
    }


# ---------------------------------------------------------------------------
# Deployment labels.
# ---------------------------------------------------------------------------

FRONT = 8.0  # an enemy centre within this many inches of the placed spot = a forward placement
REINF_CENTRE = 3.0  # centre inches to an own earlier unit that reads as "beside it" (1" rim + two bases)


def place_label(x, z, rnd, seat, corner, own_before: list, foes: list, where: str | None = None) -> dict:
    """One placed unit -> zone / reinforce_front / reinforce_rear / ambush / other (geometry; `where` = the
    recorder's own class when the record has it, else the geometry's)."""
    in_zone = corner is not None and math.hypot(x - corner[0], z - corner[1]) <= 6.05
    near = min((math.hypot(x - u[0], z - u[1]) for u in own_before), default=math.inf)
    if where is None:
        if in_zone:
            where = "zone"
        elif (rnd or 1) >= 2 and near <= REINF_CENTRE:
            where = "reinforcement"
        else:
            where = "ambush_or_other"
    front = any(math.hypot(x - e[0], z - e[1]) <= FRONT for e in foes)
    lab = {"zone": "zone", "ambush": "ambush"}.get(where)
    if where == "reinforcement":
        lab = "reinforce_front" if front else "reinforce_rear"
    if lab is None:
        lab = "ambush" if where == "ambush_or_other" else "other"
    return {"label": lab, "where": where, "geo_zone": in_zone, "geo_near": round(near, 2), "front": front}


def deploy_labels(rows: list[dict], console, corners: dict) -> dict:
    """{'units': [...], 'select': [...], 'phase': [...]} for every seat the record shows deploying."""
    out: dict = {"units": [], "select": [], "phase": [], "summons": []}
    gamerow = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    fmt = int(gamerow.get("format") or 1)
    if fmt >= 3:
        last_pos = None
        placed_round: dict = defaultdict(list)
        sel: dict = defaultdict(list)
        for r in rows:
            k = r.get("kind")
            if k == "decision":
                last_pos = r.get("position")
            elif k == "answer" and r.get("type") == "deploy_select" and r.get("deploy"):
                sel[(r["seat"], r.get("round"))].append(r)
            elif k == "deploy":
                if r.get("source") != "deploy_phase":
                    out["summons"].append({"source": r.get("source"), "owner": r.get("owner"), "card": r.get("card")})
                    continue
                seat, rnd = r.get("owner"), r.get("round")
                units = (last_pos or {}).get("units") or []
                own = [(u["x"], u["z"]) for u in units if u.get("owner") == seat]
                foes = [(u["x"], u["z"]) for u in units if u.get("owner") != seat]
                foes += [p for s2, p in placed_round[rnd] if s2 != seat]
                lab = place_label(r["x"], r["z"], rnd, seat, corners.get(seat), own, foes, r.get("where"))
                geo = place_label(r["x"], r["z"], rnd, seat, corners.get(seat), own, foes, None)
                placed_round[rnd].append((seat, (r["x"], r["z"])))
                cost = card_cost(r.get("card"))
                out["units"].append(
                    {
                        "seat": seat,
                        "round": rnd,
                        "card": r.get("card"),
                        "cost_class": cost_class(cost, False),
                        "role": unit_role(r.get("card")),
                        **lab,
                        "geo_label": geo["label"],
                    }
                )
        for (seat, rnd), rs in sel.items():
            out["select"] += [
                dict(select_label(r["deploy"].get("options") or [], r.get("card"), r["value"]), seat=seat) for r in rs
            ]
            out["phase"].append(phase_label(seat, rnd, [r["deploy"].get("options") or [] for r in rs], rs))
        return out
    if not console:
        return out
    # old agent record: the console log (pilot seat only); placements from the position diff
    me = next((r.get("me") for r in console if r.get("me")), None)
    by_round: dict = defaultdict(list)
    for r in console:
        if (r.get("decision") or {}).get("type") == "deploy_select":
            by_round[(r.get("position") or {}).get("round")].append(r)
    for rnd, rs in sorted(by_round.items(), key=lambda t: t[0] or 0):
        opts_list, picks = [], []
        for r in rs:
            ctx = r["decision"].get("context") or {}
            pl = ((r.get("position") or {}).get("players") or {}).get(me) or {}
            echo = float(pl.get("echo") or 0)
            dep = ctx.get("deployable") or []
            opts = [
                {
                    "card": o.get("card_name"),
                    "cost": o.get("echo_cost"),
                    "affordable": (o.get("echo_cost") or 99) <= echo,
                }
                for o in (dep if isinstance(dep, list) else [])
            ]
            v = (r.get("answer") or {}).get("value")
            card = v.get("card_name") if isinstance(v, dict) else None
            out["select"].append(dict(select_label(opts, card, v), seat=me))
            opts_list.append(opts)
            picks.append({"card": card, "value": v})
        out["phase"].append(phase_label(me, rnd, opts_list, picks))
        # the position before this deploy phase vs the first action-phase position after it
        i0 = console.index(rs[0])
        before = rs[0].get("position") or {}
        after = next(
            (r.get("position") for r in console[i0:] if (r.get("position") or {}).get("phase") == "action"), None
        )
        if not after:
            continue
        ids0 = {u["id"] for u in before.get("units") or []}
        own0 = [(u["x"], u["z"]) for u in before.get("units") or [] if u.get("owner") == me]
        foes = [(u["x"], u["z"]) for u in after.get("units") or [] if u.get("owner") != me]
        for u in after.get("units") or []:
            if u["id"] in ids0 or u.get("owner") != me:
                continue
            lab = place_label(u["x"], u["z"], rnd, me, corners.get(me), own0, foes, None)
            out["units"].append(
                {
                    "seat": me,
                    "round": rnd,
                    "card": u.get("card"),
                    "cost_class": cost_class(card_cost(u.get("card")), bool(u.get("seeker"))),
                    "role": unit_role(u.get("card")),
                    **lab,
                    "geo_label": lab["label"],
                }
            )
    return out


def select_label(opts: list, card: str | None, value) -> dict:
    aff = [o for o in opts if o.get("affordable") and not o.get("pass") and o.get("card") not in (None, "done")]
    if card:
        o = next((o for o in opts if o.get("card") == card), {})
        c = o.get("cost")
        lab = "stage_" + cost_class(float(c) if c is not None else card_cost(card), False)
        return {"label": lab, "role": unit_role(card), "n_affordable": len(aff)}
    return {"label": "pass_hold_back" if aff else "pass_none", "role": None, "n_affordable": len(aff)}


def phase_label(seat, rnd, opts_list: list, picks: list) -> dict:
    first_aff = any(o.get("affordable") and o.get("card") not in (None, "done") for o in (opts_list or [[]])[0])
    staged = sum(1 for p in picks if (p.get("card") if isinstance(p, dict) else None))
    last = opts_list[-1] if opts_list else []
    last_aff = any(o.get("affordable") and o.get("card") not in (None, "done") for o in last)
    if not first_aff:
        lab = "no_unit_affordable"
    elif staged == 0:
        lab = "held_back_all"
    elif last_aff:
        lab = "partial"
    else:
        lab = "spent_out"
    return {"seat": seat, "round": rnd, "label": lab, "staged": staged}


# ---------------------------------------------------------------------------
# Sources, the parse cache, assembly.
# ---------------------------------------------------------------------------


def cache_path(cache: Path, path: Path) -> Path:
    st = path.stat()
    tag = f"{path.resolve()}|{st.st_size}|{int(st.st_mtime)}|{CACHE_VERSION}"
    h = abs(hash_str(tag))
    return cache / f"{path.parent.parent.name}_{path.name.split('.')[0]}_{h:x}.pkl"


def hash_str(s: str) -> int:
    h = 1469598103934665603
    for ch in s.encode("utf-8"):
        h = ((h ^ ch) * 1099511628211) & 0xFFFFFFFFFFFFFFFF
    return h


def bot_files(dirs: list[Path]) -> list[Path]:
    out = []
    for d in dirs:
        dd = d / "decisions" if (d / "decisions").exists() else d
        out += sorted(dd.glob("game_*.jsonl*"), key=lambda p: int(p.name.split("_")[1].split(".")[0]))
    return out


def load_bot(dirs: list[Path], cache: Path, limit: int | None) -> tuple[list[dict], dict]:
    cache.mkdir(parents=True, exist_ok=True)
    games, info = [], Counter()
    for p in bot_files(dirs):
        if limit is not None and len(games) >= limit:
            break
        cp = cache_path(cache, p)
        if cp.exists():
            # the cache holds only this script's own parse output (written below), never outside data
            g = pickle.loads(cp.read_bytes())
        else:
            rows = read_complete(p)
            if rows is None:
                info["incomplete"] += 1
                continue
            gr = next((r for r in rows if r.get("kind") == "game"), {}) or {}
            if int(gr.get("format") or 1) < 3:
                info["not_format3"] += 1
                continue
            g = parse_game(rows, f"{p.parent.parent.name}/{p.name.split('.')[0]}", "bot")
            g["levels"] = (gr.get("p1"), gr.get("p2"))
            cp.write_bytes(pickle.dumps(g, protocol=pickle.HIGHEST_PROTOCOL))
            del rows
        games.append(g)
        info["games"] += 1
        info[g["key"].split("/")[0]] += 1
        if len(games) % 50 == 0:
            log(f"bot games {len(games)}  rss {rss() / 1e9:.2f} GB")
    return games, dict(info)


def load_agents(cache: Path) -> tuple[list[dict], dict]:
    meta = S12.agent_meta()
    games, used = [], {}
    for g, m in meta.items():
        gdir = S12.GAMES / g
        f3 = sorted((AGENT / "format3" / g).glob("**/game_*.jsonl*")) if (AGENT / "format3" / g).exists() else []
        rows = read_complete(f3[0]) if f3 else None
        if rows is not None and int((rows[0] if rows[0].get("kind") == "game" else {}).get("format") or 0) < 3:
            gr = next((r for r in rows if r.get("kind") == "game"), {}) or {}
            if int(gr.get("format") or 1) < 3:
                rows = None
        if rows is not None:
            parsed = parse_game(rows, g, "agent", None, {"won": m["won"], "pilot_model": m["pilot_model"]})
            used[g] = "format3:" + str(f3[0].relative_to(AGENT))
        else:
            cp = cache_path(cache, gdir / "decisions" / "game_0.jsonl")
            if cp.exists():
                parsed = pickle.loads(cp.read_bytes())  # this script's own parse cache
            else:
                rows = S12.read_rows(gdir / "decisions" / "game_0.jsonl")
                console, raw = S12.console_actions(gdir)
                parsed = parse_game(rows, g, "agent", console, {"won": m["won"], "pilot_model": m["pilot_model"]}, raw)
                cp.write_bytes(pickle.dumps(parsed, protocol=pickle.HIGHEST_PROTOCOL))
            used[g] = "old record + console log"
        parsed["won"], parsed["pilot_model"] = m["won"], m["pilot_model"]
        games.append(parsed)
    return games, used


class Data:
    """Every target example of every game, one matrix; the per-game round events for the sequence models."""

    def __init__(self, bot: list[dict], agents: list[dict]):
        self.games = bot + agents
        rows, cols = [], set()
        for gi, g in enumerate(self.games):
            for i, ex in enumerate(g["examples"]):
                if g["pop"] == "bot":
                    tgt = ex["ok"] and ex["level"] == "hard" and not ex["explored"]
                else:
                    tgt = ex["ok"] and ex["pilot"]
                if tgt:
                    rows.append((gi, i))
            cols |= set(g["cols"])
        self.cols = sorted(cols)
        ci = {c: j for j, c in enumerate(self.cols)}
        n = len(rows)
        self.X = np.full((n, len(self.cols)), np.nan, np.float32)
        self.U = np.zeros((n, MAX_EL, UDIM), np.float16)
        self.C = np.zeros((n, MAX_EL), np.int16)
        self.y = np.zeros(n, np.int64)
        self.game = np.zeros(n, np.int32)
        self.agent = np.zeros(n, bool)
        self.steps: list[list[int]] = []
        self.index: dict = {}
        for k, (gi, i) in enumerate(rows):
            g = self.games[gi]
            idx = [ci[c] for c in g["cols"]]
            self.X[k, idx] = g["X"][i]
            self.U[k] = g["U"][i]
            self.C[k] = g["C"][i]
            self.y[k] = g["examples"][i]["label"]
            self.game[k] = gi
            self.agent[k] = g["pop"] == "agent"
            self.steps.append(g["examples"][i]["steps"])
            self.index[(gi, i)] = k
        for j, c in enumerate(self.cols):
            if c.startswith("d_role_"):
                col = self.X[:, j]
                col[np.isnan(col)] = 0.0
        for g in self.games:  # the per-game matrices are in self.X now
            g["X"] = g["U"] = g["C"] = None
        self.keys = np.array([g["key"] for g in self.games])

    def guard(self) -> dict:
        """Drop columns missing in > 95 % of agent rows but < 50 % of bot rows, and constant columns."""
        miss = np.isnan(self.X)
        ma = miss[self.agent].mean(0) if self.agent.any() else np.zeros(len(self.cols))
        mb = miss[~self.agent].mean(0) if (~self.agent).any() else np.zeros(len(self.cols))
        drop_pop = [c for j, c in enumerate(self.cols) if ma[j] > 0.95 and mb[j] < 0.5]
        x = np.where(miss, -9e9, self.X)
        const = [c for j, c in enumerate(self.cols) if np.all(x[:, j] == x[0, j])] if len(x) else []
        keep = [j for j, c in enumerate(self.cols) if c not in set(drop_pop) | set(const)]
        self.X = self.X[:, keep]
        self.cols = [self.cols[j] for j in keep]
        return {"dropped_population_missing": drop_pop, "dropped_constant": len(const), "kept": len(self.cols)}

    def export_cols(self) -> list[int]:
        return [j for j, c in enumerate(self.cols) if c.startswith(EXPORT_PREFIX)]


def agent_folds(agent_keys: list[str], n_folds: int, seed: int = 13) -> list[list[str]]:
    ks = sorted(agent_keys)
    random.Random(seed).shuffle(ks)
    return [sorted(ks[i::n_folds]) for i in range(n_folds)]


# ---------------------------------------------------------------------------
# Metrics.
# ---------------------------------------------------------------------------


def plan_metrics(P: np.ndarray, y: np.ndarray) -> dict:
    if len(y) == 0:
        return {"n": 0}
    top3 = np.argsort(-P, 1)[:, :3]
    return {
        "n": int(len(y)),
        "acc": float((P.argmax(1) == y).mean()),
        "ll": float(-np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-4, 1)))),
        "top3": float(np.mean([y[i] in top3[i] for i in range(len(y))])),
    }


def recall(P: np.ndarray, y: np.ndarray) -> dict:
    pr = P.argmax(1)
    return {
        INTENTS[c]: {"n": int((y == c).sum()), "recall": round(float((pr[y == c] == c).mean()), 3)}
        for c in range(K)
        if (y == c).any()
    }


def summarise_folds(per_fold: list[dict], key: str) -> dict:
    v = np.array([f[key] for f in per_fold if key in f], float)
    if not len(v):
        return {}
    return {
        "mean": round(float(v.mean()), 4),
        "sd": round(float(v.std(ddof=1)) if len(v) > 1 else 0.0, 4),
        "min": round(float(v.min()), 4),
        "max": round(float(v.max()), 4),
        "folds": len(v),
    }


def paired(a: list[dict], b: list[dict], key: str) -> dict:
    d = np.array([x[key] - y[key] for x, y in zip(a, b, strict=True) if key in x and key in y], float)
    if not len(d):
        return {}
    sd = float(d.std(ddof=1)) if len(d) > 1 else 0.0
    return {
        "mean": round(float(d.mean()), 4),
        "sd": round(sd, 4),
        "t": round(float(d.mean() / (sd / math.sqrt(len(d)))) if sd > 0 else 0.0, 2),
        "wins": int((d > 0).sum()),
        "losses": int((d < 0).sum()),
        "folds": len(d),
    }


def boot_diff(correct_a: np.ndarray, correct_b: np.ndarray, games: np.ndarray, n: int = 2000, seed: int = 3) -> list:
    """95 % interval of the pooled accuracy difference, resampling held-out games."""
    rng = np.random.default_rng(seed)
    ug = np.unique(games)
    by = {g: np.flatnonzero(games == g) for g in ug}
    out = []
    for _ in range(n):
        pick = np.concatenate([by[g] for g in rng.choice(ug, size=len(ug), replace=True)])
        out.append(correct_a[pick].mean() - correct_b[pick].mean())
    return [round(float(np.percentile(out, 2.5)), 4), round(float(np.percentile(out, 97.5)), 4)]


# ---------------------------------------------------------------------------
# (1a) LightGBM plan models.
# ---------------------------------------------------------------------------

LGB_PRE = {
    "objective": "multiclass",
    "num_class": K,
    "metric": "multi_logloss",
    "learning_rate": 0.06,
    "num_leaves": 15,
    "min_data_in_leaf": 40,
    "feature_fraction": 0.5,
    "bagging_fraction": 0.7,
    "bagging_freq": 1,
    "lambda_l2": 10.0,
    "seed": 13,
    "deterministic": True,
    "force_col_wise": True,
    "num_threads": 1,
    "verbose": -1,
}
LGB_PRE_ROUNDS = 250
LGB_AGENT = dict(S12.PARAMS, num_class=K, num_threads=1)
LGB_AGENT_ROUNDS = 150
LGB_FT_ROUNDS = 60


def lgb_train(X, y, params, rounds, cols, init=None) -> lgb.Booster:
    ds = lgb.Dataset(X, label=y, feature_name=cols, free_raw_data=True, params={"verbose": -1})
    return lgb.train(params, ds, num_boost_round=rounds, init_model=init, keep_training_booster=True)


def prior(y: np.ndarray, n: int) -> np.ndarray:
    p = (np.bincount(y, minlength=K) + 0.5) / (len(y) + 0.5 * K)
    return np.tile(p, (n, 1))


def run_lgb(D: Data, folds: list[list[str]], logo: list[list[str]], sizes: dict, quick: bool) -> dict:
    """Plan models on trees: majority, bot-only, agent-only, bot pre-train + agent fine-tune (per size); the
    exportable-feature version of each at the largest size. Returns predictions per scheme and fold."""
    res: dict = {"schemes": {}, "pred": {}}
    pre_rounds = 40 if quick else LGB_PRE_ROUNDS
    ag_rounds, ft_rounds = (30, 20) if quick else (LGB_AGENT_ROUNDS, LGB_FT_ROUNDS)
    if quick:
        logo = logo[:3]
    ag = np.flatnonzero(D.agent)
    keys = D.keys[D.game[ag]]
    yA = D.y[ag]
    sets = {"full": list(range(len(D.cols))), "export": D.export_cols()}
    pre: dict = {}
    for setname, cj in sets.items():
        cols = [D.cols[j] for j in cj]
        for sname, gidx in sizes.items():
            if setname == "export" and sname != max(sizes, key=lambda s: len(sizes[s])):
                continue
            rows = np.flatnonzero(np.isin(D.game, gidx) & ~D.agent)
            t0 = time.time()
            pre[(setname, sname)] = lgb_train(D.X[np.ix_(rows, cj)], D.y[rows], LGB_PRE, pre_rounds, cols)
            log(f"lgb pre-train {setname} {sname}: {len(rows)} rows, {time.time() - t0:.0f}s")
    largest = max(sizes, key=lambda s: len(sizes[s]))
    for scheme, fl in (("folds9", folds), ("logo", logo)):
        P: dict = defaultdict(lambda: np.zeros((len(ag), K)))
        for fi, test in enumerate(fl):
            te = np.isin(keys, test)
            tr = ~te
            XA_tr = {s: D.X[np.ix_(ag[tr], cj)] for s, cj in sets.items()}
            XA_te = {s: D.X[np.ix_(ag[te], cj)] for s, cj in sets.items()}
            P["majority"][te] = prior(yA[tr], int(te.sum()))
            for setname, cj in sets.items():
                cols = [D.cols[j] for j in cj]
                sfx = "" if setname == "full" else "_export"
                m = lgb_train(XA_tr[setname], yA[tr], LGB_AGENT, ag_rounds, cols)
                P["agent_only" + sfx][te] = m.predict(XA_te[setname])
                for sname in sizes:
                    if (setname, sname) not in pre:
                        continue
                    if scheme == "logo" and sname != largest:
                        continue
                    b = pre[(setname, sname)]
                    P[f"bot_only{sfx}_{sname}"][te] = b.predict(XA_te[setname])
                    ft = lgb_train(XA_tr[setname], yA[tr], LGB_AGENT, ft_rounds, cols, init=b)
                    P[f"finetuned{sfx}_{sname}"][te] = ft.predict(XA_te[setname])
            log(f"lgb {scheme} fold {fi + 1}/{len(fl)}")
        res["pred"][scheme] = dict(P)
    res["pre"] = pre
    res["sets"] = sets
    res["logo"] = logo
    res["agent_rows"] = ag
    return res


# ---------------------------------------------------------------------------
# (1b), (2), (3): small torch nets (CPU, 2 threads).
# ---------------------------------------------------------------------------

TOK_DIM = 45
HID_S = 48  # the state vector
HID_G = 64  # the GRU


def torch_mod():
    import torch

    torch.set_num_threads(1)
    return torch


class Scaler:
    def __init__(self, X: np.ndarray):
        self.m = np.nanmean(X, 0)
        self.s = np.nanstd(X, 0)
        self.m[np.isnan(self.m)] = 0
        self.s[~(self.s > 1e-6)] = 1

    def __call__(self, X: np.ndarray) -> np.ndarray:
        Z = (X - self.m) / self.s
        Z[np.isnan(Z)] = 0
        return np.clip(Z, -5, 5).astype(np.float32)


def build_nets(n_glob: int):
    torch = torch_mod()
    nn = torch.nn

    class StateEnc(nn.Module):
        def __init__(self):
            super().__init__()
            self.emb = nn.Embedding(N_CARDS, 4)
            self.phi = nn.Sequential(nn.Linear(UDIM + 4, 24), nn.ReLU(), nn.Linear(24, 24), nn.ReLU())
            self.glob = nn.Sequential(nn.Dropout(0.1), nn.Linear(n_glob, 24), nn.ReLU())
            self.merge = nn.Sequential(nn.Linear(24 + 48, HID_S), nn.ReLU())

        def forward(self, G, U, C):
            m = U[:, :, -1:]
            e = self.phi(torch.cat([U, self.emb(C)], -1)) * m
            mean = e.sum(1) / m.sum(1).clamp(min=1)
            mx = e.max(1).values
            return self.merge(torch.cat([self.glob(G), mean, mx], -1))

    class PlanNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.enc = StateEnc()
            self.head = nn.Linear(HID_S, K)

        def forward(self, G, U, C):
            return self.head(self.enc(G, U, C))

    class SeqNet(nn.Module):
        def __init__(self, plan_cond: bool):
            super().__init__()
            self.plan_cond = plan_cond
            self.enc = StateEnc()
            self.proj = nn.Sequential(nn.Linear(TOK_DIM + HID_S, 48), nn.ReLU())
            self.gru = nn.GRU(48, HID_G, batch_first=True)
            self.step = nn.Linear(HID_G + (K if plan_cond else 0), NSTEP)
            self.plan = nn.Linear(HID_G, K) if plan_cond else None

        def forward(self, tok, sidx, G, U, C, plan_in=None):
            B, L = sidx.shape
            flat = sidx.reshape(-1)
            m = flat >= 0
            st = torch.zeros(B * L, HID_S)
            if m.any():
                ix = flat[m]
                st[m] = self.enc(G[ix].float(), U[ix].float(), C[ix])
            h, _ = self.gru(self.proj(torch.cat([tok, st.view(B, L, HID_S)], -1)))
            if not self.plan_cond:
                return self.step(h), None
            pl = self.plan(h)
            pv = plan_in if plan_in is not None else torch.softmax(pl, -1).detach()
            return self.step(torch.cat([h, pv], -1)), pl

    return PlanNet, SeqNet


def n_params(m) -> int:
    return int(sum(p.numel() for p in m.parameters()))


# ---- sequences


def build_sequences(D: Data, gis: list[int], pilot_only: bool) -> list[dict]:
    """Per game, round and seat: every activation of the round as tokens; the seat's own target activations
    are predicted (their start token carries the state index)."""
    seqs = []
    for gi in gis:
        g = D.games[gi]
        seats = ("player1", "player2")
        if pilot_only:
            ps = {
                g["examples"][e["ex"]]["seat"]
                for evs in g["events"].values()
                for e in evs
                if e["ex"] >= 0 and g["examples"][e["ex"]]["pilot"]
            }
            seats = tuple(sorted(ps))
        for _rnd, evs in sorted(g["events"].items(), key=lambda t: t[0] or 0):
            for seat in seats:
                tok, sidx, st, pt, exo, pos = [], [], [], [], [], []
                any_pred = False
                for e in evs:
                    own = e["owner"] == seat
                    k = D.index.get((gi, e["ex"])) if (own and e["ex"] >= 0) else None
                    if k is not None and pilot_only != bool(D.agent[k]):
                        k = None
                    t = np.zeros(TOK_DIM, np.float32)
                    t[0], t[3] = 1, float(own)
                    t[4:8] = (
                        0 if e["cost"] != e["cost"] else e["cost"] / 10,
                        e["seeker"],
                        e["rng"] / 10,
                        e["spd"] / 10,
                    )
                    t[8] = float(k is not None)
                    steps = e["steps"]
                    tok.append(t)
                    sidx.append(k if k is not None else -1)
                    if k is not None:
                        any_pred = True
                        st.append(steps[0])
                        pt.append(int(D.y[k]))
                        exo.append(k)
                        pos.append(0)
                    else:
                        st.append(-1)
                        pt.append(-1)
                        exo.append(-1)
                        pos.append(-1)
                    for j, s in enumerate(steps[:-1]):
                        t = np.zeros(TOK_DIM, np.float32)
                        t[1], t[3] = 1, float(own)
                        t[9 + s] = 1
                        tok.append(t)
                        sidx.append(-1)
                        if k is not None:
                            st.append(steps[j + 1])
                            pt.append(int(D.y[k]))
                            exo.append(k)
                            pos.append(j + 1)
                        else:
                            st.append(-1)
                            pt.append(-1)
                            exo.append(-1)
                            pos.append(-1)
                    t = np.zeros(TOK_DIM, np.float32)
                    t[2], t[3] = 1, float(own)
                    t[24 + e["intent"]] = 1
                    t[42:45] = (e["dmg"] / 10, e["kills"], e["lost"])
                    tok.append(t)
                    sidx.append(-1)
                    st.append(-1)
                    pt.append(-1)
                    exo.append(-1)
                    pos.append(-1)
                if any_pred:
                    seqs.append(
                        {
                            "tok": np.stack(tok).astype(np.float16),
                            "sidx": np.array(sidx),
                            "step": np.array(st),
                            "plan": np.array(pt),
                            "ex": np.array(exo),
                            "pos": np.array(pos),
                            "game": gi,
                        }
                    )
    return seqs


def pad(seqs: list[dict]):
    torch = torch_mod()
    L = max(len(s["sidx"]) for s in seqs)
    B = len(seqs)
    tok = np.zeros((B, L, TOK_DIM), np.float32)
    out = {k: np.full((B, L), -1, np.int64) for k in ("sidx", "step", "plan", "ex", "pos")}
    for i, s in enumerate(seqs):
        n = len(s["sidx"])
        tok[i, :n] = s["tok"].astype(np.float32)
        for k in out:
            out[k][i, :n] = s[k]
    return torch.from_numpy(tok), {k: torch.from_numpy(v) for k, v in out.items()}


class Tensors:
    """The net inputs of every example: G (the scaled feature vector), U (the unit set), C (card ids). With
    `rows`, only those rows of G are filled (an agent-only model never reads a bot row); U / C from `base`."""

    def __init__(self, D: Data, scaler: Scaler, rows: np.ndarray | None = None, base: Tensors | None = None):
        torch = torch_mod()
        if rows is None:
            G = np.zeros(D.X.shape, np.float16)
            for i in range(0, len(G), 20000):
                G[i : i + 20000] = scaler(D.X[i : i + 20000])
        else:
            G = np.zeros(D.X.shape, np.float16)
            G[rows] = scaler(D.X[rows])
        self.G = torch.from_numpy(G)
        self.U = base.U if base is not None else torch.from_numpy(D.U)
        self.C = base.C if base is not None else torch.from_numpy(D.C.astype(np.int64))


def train_plan_net(
    T_: Tensors,
    y: np.ndarray,
    tr: np.ndarray,
    va: np.ndarray | None,
    init=None,
    lr=3e-3,
    epochs=40,
    patience=4,
    batch=256,
    seed=13,
    n_glob=0,
    quick=False,
):
    torch = torch_mod()
    PlanNet, _ = build_nets(n_glob)
    torch.manual_seed(seed)
    m = PlanNet()
    if init is not None:
        m.load_state_dict(init.state_dict())
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=1e-4)
    yt = torch.from_numpy(y)
    best, best_state, bad = math.inf, None, 0
    rng = np.random.default_rng(seed)
    if quick:
        epochs = min(epochs, 3)
    for _ep in range(epochs):
        m.train()
        order = rng.permutation(tr)
        for i in range(0, len(order), batch):
            ix = torch.from_numpy(order[i : i + batch])
            loss = torch.nn.functional.cross_entropy(m(T_.G[ix].float(), T_.U[ix].float(), T_.C[ix]), yt[ix])
            opt.zero_grad()
            loss.backward()
            opt.step()
        if va is None or not len(va):
            continue
        vl = float(torch.nn.functional.cross_entropy(predict_plan_logits(m, T_, va), yt[va]))
        if vl < best - 1e-4:
            best, best_state, bad = vl, {k: v.clone() for k, v in m.state_dict().items()}, 0
        else:
            bad += 1
            if bad >= patience:
                break
    if best_state is not None:
        m.load_state_dict(best_state)
    return m


def predict_plan_logits(m, T_: Tensors, idx: np.ndarray):
    torch = torch_mod()
    m.eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(idx), 2048):
            ix = torch.from_numpy(idx[i : i + 2048])
            out.append(m(T_.G[ix].float(), T_.U[ix].float(), T_.C[ix]))
    return torch.cat(out) if out else torch.zeros((0, K))


def seq_loss(m, T_: Tensors, batch: list[dict], teacher: bool):
    torch = torch_mod()
    F = torch.nn.functional
    tok, t = pad(batch)
    plan_in = None
    if m.plan_cond and teacher:
        plan_in = torch.zeros(tok.shape[0], tok.shape[1], K)
        mk = t["plan"] >= 0
        plan_in[mk] = F.one_hot(t["plan"][mk], K).float()
    logits, pl = m(tok, t["sidx"], T_.G, T_.U, T_.C, plan_in)
    mk = t["step"] >= 0
    loss = F.cross_entropy(logits[mk], t["step"][mk])
    if pl is not None:
        loss = loss + F.cross_entropy(pl[mk], t["plan"][mk])
    return loss, logits, pl, t


def train_seq_net(
    T_: Tensors,
    train: list[dict],
    val: list[dict],
    plan_cond: bool,
    init=None,
    lr=3e-3,
    epochs=30,
    patience=3,
    batch=32,
    seed=13,
    n_glob=0,
    quick=False,
):
    torch = torch_mod()
    _, SeqNet = build_nets(n_glob)
    torch.manual_seed(seed)
    m = SeqNet(plan_cond)
    if init is not None:
        m.load_state_dict(init.state_dict())
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=1e-4)
    rng = np.random.default_rng(seed)
    best, best_state, bad = math.inf, None, 0
    if quick:
        epochs = min(epochs, 2)
    for _ep in range(epochs):
        m.train()
        order = rng.permutation(len(train))
        for i in range(0, len(order), batch):
            loss, *_ = seq_loss(m, T_, [train[j] for j in order[i : i + batch]], teacher=True)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(m.parameters(), 5.0)
            opt.step()
        if not val:
            continue
        m.eval()
        with torch.no_grad():
            vl = float(
                np.mean([float(seq_loss(m, T_, val[i : i + 64], teacher=False)[0]) for i in range(0, len(val), 64)])
            )
        if vl < best - 1e-4:
            best, best_state, bad = vl, {k: v.clone() for k, v in m.state_dict().items()}, 0
        else:
            bad += 1
            if bad >= patience:
                break
    if best_state is not None:
        m.load_state_dict(best_state)
    return m


def predict_seq(m, T_: Tensors, seqs: list[dict]) -> dict:
    """Per predicted position: step probabilities, target, example, step index; plan probs (mode 3)."""
    torch = torch_mod()
    m.eval()
    P, Y, E, POS, PL, PT = [], [], [], [], [], []
    with torch.no_grad():
        for i in range(0, len(seqs), 64):
            _, logits, pl, t = seq_loss(m, T_, seqs[i : i + 64], teacher=False)
            mk = t["step"] >= 0
            P.append(torch.softmax(logits[mk], -1).numpy())
            Y.append(t["step"][mk].numpy())
            E.append(t["ex"][mk].numpy())
            POS.append(t["pos"][mk].numpy())
            if pl is not None:
                PL.append(torch.softmax(pl[mk], -1).numpy())
                PT.append(t["plan"][mk].numpy())
    out = {"P": np.concatenate(P), "y": np.concatenate(Y), "ex": np.concatenate(E), "pos": np.concatenate(POS)}
    if PL:
        out["plan"] = np.concatenate(PL)
        out["plan_y"] = np.concatenate(PT)
    return out


def step_metrics(o: dict) -> dict:
    P, y, ex = o["P"], o["y"], o["ex"]
    if not len(y):
        return {"n": 0}
    pr = P.argmax(1)
    ok = pr == y
    acts = {}
    for e, c in zip(ex, ok, strict=True):
        acts[e] = acts.get(e, True) and bool(c)
    return {
        "n": int(len(y)),
        "step_acc": float(ok.mean()),
        "step_ll": float(-np.mean(np.log(np.clip(P[np.arange(len(y)), y], 1e-4, 1)))),
        "kind_acc": float((STEP_KIND_IDX[pr] == STEP_KIND_IDX[y]).mean()),
        "exact": float(np.mean(list(acts.values()))),
        "acts": len(acts),
    }


def step_prior(D: Data, rows: np.ndarray) -> np.ndarray:
    """P(step | step index 0, 1, 2, 3+) over the training activations."""
    cnt = np.full((4, NSTEP), 0.5)
    for k in rows:
        for j, s in enumerate(D.steps[k]):
            cnt[min(j, 3), s] += 1
    return cnt / cnt.sum(1, keepdims=True)


def run_nets(D: Data, folds: list[list[str]], sizes: dict, quick: bool, which=("nn", "rnn2", "rnn3")) -> dict:
    torch_mod()
    res: dict = {"pred": {}, "params": {}}
    n_glob = len(D.cols)
    bot_rows = np.flatnonzero(~D.agent)
    sc_bot = Scaler(D.X[bot_rows]) if len(bot_rows) else Scaler(D.X)
    Tb = Tensors(D, sc_bot)
    log(f"tensors ready, rss {rss() / 1e9:.2f} GB")
    ag = np.flatnonzero(D.agent)
    keys = D.keys[D.game[ag]]
    pre: dict = {}
    for sname, gidx in sizes.items():
        gidx = list(gidx)
        random.Random(7).shuffle(gidx)
        nv = max(1, len(gidx) // 10)
        g_va, g_tr = set(gidx[:nv]), set(gidx[nv:])
        tr = np.flatnonzero(np.isin(D.game, list(g_tr)) & ~D.agent)
        va = np.flatnonzero(np.isin(D.game, list(g_va)) & ~D.agent)
        if "nn" in which:
            t0 = time.time()
            pre[("nn", sname)] = train_plan_net(Tb, D.y, tr, va, n_glob=n_glob, quick=quick)
            log(f"nn pre-train {sname}: {len(tr)} rows {time.time() - t0:.0f}s")
        for mode in ("rnn2", "rnn3"):
            if mode not in which:
                continue
            t0 = time.time()
            s_tr = build_sequences(D, sorted(g_tr), pilot_only=False)
            s_va = build_sequences(D, sorted(g_va), pilot_only=False)
            pre[(mode, sname)] = train_seq_net(Tb, s_tr, s_va, mode == "rnn3", n_glob=n_glob, quick=quick)
            log(f"{mode} pre-train {sname}: {len(s_tr)} sequences {time.time() - t0:.0f}s")
            del s_tr, s_va
    for kind in which:
        mm = next((v for (k, _), v in pre.items() if k == kind), None)
        if mm is not None:
            res["params"][kind] = n_params(mm)
    agent_games = sorted({int(g) for g in D.game[ag]})
    seq_all = build_sequences(D, agent_games, pilot_only=True)
    P: dict = defaultdict(lambda: np.zeros((len(ag), K)))
    S: dict = defaultdict(list)
    pos_of = {k: i for i, k in enumerate(ag)}
    for fi, test in enumerate(folds):
        te = np.isin(keys, test)
        train_keys = sorted(set(keys[~te]))
        inner = set(random.Random(fi).sample(train_keys, min(3, max(1, len(train_keys) // 8))))
        tr_in = ag[~te & ~np.isin(keys, list(inner))]
        va_in = ag[~te & np.isin(keys, list(inner))]
        te_rows = ag[te]
        sc_ag = Scaler(D.X[ag[~te]])
        Ta = Tensors(D, sc_ag, rows=ag, base=Tb)
        P["majority"][te] = prior(D.y[ag[~te]], int(te.sum()))
        if "nn" in which:
            m = train_plan_net(Ta, D.y, tr_in, va_in, n_glob=n_glob, epochs=80, patience=6, batch=64, quick=quick)
            P["nn_agent_only"][te] = torch_softmax(predict_plan_logits(m, Ta, te_rows))
            for sname in sizes:
                b = pre[("nn", sname)]
                P[f"nn_bot_only_{sname}"][te] = torch_softmax(predict_plan_logits(b, Tb, te_rows))
                ft = train_plan_net(
                    Tb, D.y, tr_in, va_in, init=b, lr=1e-3, n_glob=n_glob, epochs=40, patience=5, batch=64, quick=quick
                )
                P[f"nn_finetuned_{sname}"][te] = torch_softmax(predict_plan_logits(ft, Tb, te_rows))
        tkeyset = set(test)
        s_te = [s for s in seq_all if D.keys[s["game"]] in tkeyset]
        s_tr = [s for s in seq_all if D.keys[s["game"]] not in tkeyset and D.keys[s["game"]] not in inner]
        s_va = [s for s in seq_all if D.keys[s["game"]] in inner]
        prior_steps = step_prior(D, ag[~te])
        o = None
        for mode in ("rnn2", "rnn3"):
            if mode not in which:
                continue
            variants = {"agent_only": (Ta, None, 3e-3)}
            for sname in sizes:
                variants[f"bot_only_{sname}"] = (Tb, pre[(mode, sname)], None)
                variants[f"finetuned_{sname}"] = (Tb, pre[(mode, sname)], 1e-3)
            for vname, (TT, init, lr) in variants.items():
                if lr is None:
                    m = init
                else:
                    m = train_seq_net(
                        TT,
                        s_tr,
                        s_va,
                        mode == "rnn3",
                        init=init,
                        lr=lr,
                        epochs=60 if init is None else 30,
                        patience=5,
                        batch=8,
                        n_glob=n_glob,
                        quick=quick,
                    )
                o = predict_seq(m, TT, s_te)
                o["fold"] = fi
                S[f"{mode}_{vname}"].append(o)
                if "plan" in o:
                    first = o["pos"] == 0
                    for e, pr in zip(o["ex"][first], o["plan"][first], strict=True):
                        P[f"{mode}_{vname}"][pos_of[e]] = pr
        if o is not None:
            mj = {"P": prior_steps[np.minimum(o["pos"], 3)], "y": o["y"], "ex": o["ex"], "pos": o["pos"], "fold": fi}
            S["majority"].append(mj)
        log(f"nets fold {fi + 1}/{len(folds)}")
    covered = {k: int((v.sum(1) > 0).sum()) for k, v in P.items()}
    for v in P.values():
        miss = v.sum(1) == 0
        v[miss] = 1.0 / K  # an activation no sequence predicted (should not happen): uniform
    res["coverage"] = covered
    res["pred"] = dict(P)
    res["steps"] = dict(S)
    return res


def torch_softmax(z) -> np.ndarray:
    torch = torch_mod()
    return torch.softmax(z, -1).numpy()


# ---------------------------------------------------------------------------
# Evaluation of the plan predictions.
# ---------------------------------------------------------------------------


def eval_plans(D: Data, P: dict, folds: list[list[str]]) -> dict:
    ag = np.flatnonzero(D.agent)
    keys = D.keys[D.game[ag]]
    y = D.y[ag]
    fold_of = np.full(len(ag), -1)
    for fi, test in enumerate(folds):
        fold_of[np.isin(keys, test)] = fi
    out: dict = {}
    for name, Pm in P.items():
        per = [plan_metrics(Pm[fold_of == fi], y[fold_of == fi]) for fi in range(len(folds))]
        per = [p for p in per if p.get("n")]
        out[name] = {
            "pooled": plan_metrics(Pm, y),
            "acc": summarise_folds(per, "acc"),
            "ll": summarise_folds(per, "ll"),
            "top3": summarise_folds(per, "top3"),
            "per_fold": per,
            "recall": recall(Pm, y),
        }
    return out


def eval_steps(S: dict, n_folds: int) -> dict:
    out = {}
    for name, lst in S.items():
        per = [step_metrics(o) for o in sorted(lst, key=lambda o: o["fold"])]
        pooled = step_metrics({k: np.concatenate([o[k] for o in lst]) for k in ("P", "y", "ex", "pos")})
        if all("plan" in o for o in lst):
            pp = np.concatenate([o["plan"] for o in lst])
            py = np.concatenate([o["plan_y"] for o in lst])
            ps = np.concatenate([o["pos"] for o in lst])
            pooled["plan_acc_after_k_steps"] = {
                str(k): round(float((pp[ps == k].argmax(1) == py[ps == k]).mean()), 4)
                for k in range(4)
                if (ps == k).any()
            }
        out[name] = {
            "pooled": pooled,
            **{k: summarise_folds(per, k) for k in ("step_acc", "kind_acc", "step_ll", "exact")},
            "per_fold": per,
        }
    return out


# ---------------------------------------------------------------------------
# Export (task 4).
# ---------------------------------------------------------------------------

LUA_PARITY = r"""-- study 13: per-class raw scores of an exported multiclass model (tree i adds to class (i-1) % K + 1),
-- LightGBM's NumericalDecision as in scripts/bot_match/policy.lua.
local model = dofile(arg[1])
local rows = dofile(arg[2])
local K = tonumber(arg[3])
local function tv(t, x)
    if t.const ~= nil then return t.const end
    local node = 1
    while true do
        local fval = x[t.split[node]]
        local miss = t.missing[node]
        if fval ~= fval and miss ~= 2 then fval = 0 end
        local go_left
        if (miss == 1 and math.abs(fval) <= 1e-35) or (miss == 2 and fval ~= fval) then
            go_left = t.default_left[node]
        else
            go_left = fval <= t.threshold[node]
        end
        local child = go_left and t.left[node] or t.right[node]
        if child <= 0 then return t.leaf[-child + 1] end
        node = child
    end
end
for _, x in ipairs(rows) do
    local s = {}
    for c = 1, K do s[c] = 0 end
    for i, t in ipairs(model.trees) do
        local c = (i - 1) % K + 1
        s[c] = s[c] + tv(t, x)
    end
    local o = {}
    for c = 1, K do o[c] = string.format("%.17g", s[c]) end
    print(table.concat(o, " "))
end
"""

FEATURE_DOC = {
    "d_": "the activation's first action menu's decision features (the recorder's dfeat; an absent d_role_* = 0, "
    "any other absent d_ = missing)",
    "v_": "study5.position_features of the first menu's position for the deciding seat (scripts/bot_match/value.lua "
    "computes the same aggregates as f_v_*; here without the f_ prefix); claims = claim rows before the menu",
    "kn_": "number of the menu's candidates of that kind (pilot-added candidates never exist live)",
    "has_": "1 when kn_<kind> > 0",
    "kmax_": "max of candidate feature f over the menu's candidates of that kind (end, move, charge, shift); an "
    "absent zero-default f reads 0; no candidate of the kind = missing",
    "kmin_": "min of candidate feature f over the move / charge candidates (distances and threats only)",
    "hand_": "own hand: number of cards (any type) whose data/card_effect_tags.json tags include <tag>",
    "hand_affordable_": "the same, only cards whose card_effect_tags cost <= own echo",
    "rnd_round": "the round",
    "rnd_own_done": "own activations (uact) started earlier this round",
    "rnd_opp_done": "enemy activations started earlier this round",
    "rnd_own_left": "own units with exhausted = false at the first menu, the active unit excluded",
}


def lua_rows(X: np.ndarray) -> str:
    lines = ["return {"]
    for r in X:
        lines.append("    { " + ", ".join(T.lua_num(float(v)) for v in r) + " },")
    lines.append("}")
    return "\n".join(lines) + "\n"


def export_model(D: Data, pre: lgb.Booster, dest: Path, out: Path, estimate: dict) -> dict:
    cj = D.export_cols()
    cols = [D.cols[j] for j in cj]
    ag = np.flatnonzero(D.agent)
    X = D.X[np.ix_(ag, cj)]
    ft = lgb_train(X, D.y[ag], LGB_AGENT, LGB_FT_ROUNDS, cols, init=pre)
    dest.mkdir(parents=True, exist_ok=True)
    ft.save_model(str(dest / "model.txt"))
    T.export_lua(ft, cols, set(), dest / "model.lua", {"model": "intent1", "num_class": K, "objective": "multiclass"})
    rng = np.random.default_rng(13)
    pick = rng.choice(len(ag), size=min(300, len(ag)), replace=False)
    (out / "parity_rows.lua").write_text(lua_rows(X[pick]), encoding="utf-8")
    (out / "parity_intent.lua").write_text(LUA_PARITY, encoding="utf-8")
    want = ft.predict(X[pick], raw_score=True)
    par = {"rows": int(len(pick))}
    try:
        p = subprocess.run(
            [
                T.find_lua(),
                str(out / "parity_intent.lua"),
                str(dest / "model.lua"),
                str(out / "parity_rows.lua"),
                str(K),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        got = np.array([[float(v) for v in ln.split()] for ln in p.stdout.splitlines() if ln.strip()])
        if p.returncode != 0 or got.shape != want.shape:
            par.update(ok=False, error=(p.stderr or "")[-400:], shape=list(got.shape))
        else:
            diff = float(np.abs(got - want).max())
            par.update(ok=diff <= 1e-6, max_abs_diff=diff)
    except SystemExit as e:
        par.update(ok=False, error=str(e))
    meta = {
        "model": "intent1: the activation's plan (study 13), LightGBM multiclass, pre-trained on bot activations and "
        "fine-tuned on every agent-pilot activation",
        "classes": list(INTENTS),
        "num_class": K,
        "trees": ft.num_trees(),
        "tree_class": "model.lua's trees in order; tree i (1-based) adds its leaf to class (i - 1) % num_class + 1; "
        "the class probabilities are the softmax of the num_class sums (no extra bias)",
        "features": cols,
        "feature_doc": FEATURE_DOC,
        "kinds": list(KINDS),
        "kmax_kinds": list(MAX_KINDS),
        "kmin_kinds": list(MIN_KINDS),
        "kmin_features": list(MIN_F),
        "tags": TAGS,
        "missing": "pass NaN for a missing value (LightGBM NumericalDecision); the zero-default list is empty: the "
        "Lua side fills zero-default candidate features with 0 BEFORE taking kmax / kmin",
        "train": {
            "pre": LGB_PRE,
            "pre_rounds": LGB_PRE_ROUNDS,
            "finetune": LGB_AGENT,
            "finetune_rounds": LGB_FT_ROUNDS,
            "bot_games": estimate.get("bot_games"),
            "agent_activations": int(len(ag)),
        },
        "estimate": estimate,
        "parity": par,
    }
    (dest / "meta.json").write_text(json.dumps(meta, indent=1, default=str), encoding="utf-8")
    (dest / "parity.json").write_text(json.dumps(par, indent=1), encoding="utf-8")
    return {"features": len(cols), "trees": ft.num_trees(), "parity": par}


# ---------------------------------------------------------------------------
# Deployment report (task 1).
# ---------------------------------------------------------------------------


def seat_level(g: dict, seat: str) -> str | None:
    lv = g.get("levels") or (None, None)
    s = lv[0] if seat == "player1" else lv[1]
    return str(s).split(":")[1] if s and ":" in str(s) else None


def deploy_report(bot: list[dict], agents: list[dict]) -> dict:
    pops: dict = {
        "bot_hard": defaultdict(list),
        "agent_pilot": defaultdict(list),
        "agent_game_hard_bot": defaultdict(list),
    }
    confusion: Counter = Counter()
    for g in bot:
        for part in ("units", "select", "phase"):
            for r in g["deploy"][part]:
                seat = r.get("seat")
                if seat_level(g, seat) == "hard":
                    pops["bot_hard"][part].append(r)
        for r in g["deploy"]["units"]:
            confusion[(r["where"], r["geo_label"])] += 1
        pops["bot_hard"]["summons"] += [r for r in g["deploy"]["summons"] if seat_level(g, r.get("owner")) == "hard"]
    for g in agents:
        pseat = next((e["seat"] for e in g["examples"] if e["pilot"]), None)
        for part in ("units", "phase", "select"):
            for r in g["deploy"][part]:
                who = "agent_pilot" if r.get("seat") == pseat else "agent_game_hard_bot"
                pops[who][part].append(r)
        for r in g["deploy"]["summons"]:
            pops["agent_pilot" if r.get("owner") == pseat else "agent_game_hard_bot"]["summons"].append(r)
    out = {}
    for pop, parts in pops.items():
        o: dict = {}
        u = parts["units"]
        for name, sub in (
            ("all_rounds", u),
            ("round1", [r for r in u if (r["round"] or 1) == 1]),
            ("round2plus", [r for r in u if (r["round"] or 1) >= 2]),
        ):
            c = Counter(r["label"] for r in sub)
            o[f"units_{name}"] = {"n": len(sub), **{k: v for k, v in sorted(c.items())}}
        o["units_role_round2plus"] = dict(
            Counter(f"{r['label']}/{r['role']}" for r in u if (r["round"] or 1) >= 2).most_common(20)
        )
        o["units_cost_round2plus"] = dict(
            Counter(f"{r['label']}/{r['cost_class']}" for r in u if (r["round"] or 1) >= 2).most_common(20)
        )
        o["select"] = dict(Counter(r["label"] for r in parts["select"]))
        o["select_role"] = dict(Counter(r["role"] for r in parts["select"] if r["role"]))
        o["phase"] = dict(Counter(r["label"] for r in parts["phase"]))
        o["phase_round2plus"] = dict(Counter(r["label"] for r in parts["phase"] if (r["round"] or 1) >= 2))
        o["summons_outside_deploy"] = dict(Counter(r["source"] for r in parts["summons"]))
        out[pop] = o
    out["geometry_vs_recorder_where_bot"] = {f"{a} -> {b}": v for (a, b), v in sorted(confusion.items())}
    return out


# ---------------------------------------------------------------------------
# Reports.
# ---------------------------------------------------------------------------

ORIGIN_NOTE = {
    "boosted_attack": "owner",
    "boosted_move": "owner",
    "offensive_spell": "owner (control cards folded in)",
    "kite": "owner",
    "attack_weakest": "owner",
    "attack_valuable": "owner",
    "attack_plain": "added (study 12)",
    "support_ally": "added (study 12)",
    "resource_play": "added (study 12; summon cards here = 'deploy with a spell')",
    "claim_husk": "owner",
    "guard_ally": "owner (defend a weak ally + save the carrier) + added (protect the Seeker), one intent",
    "take_cover": "owner",
    "retreat": "added (study 12)",
    "regroup": "owner",
    "advance": "added (study 12)",
    "hold": "added (study 12)",
    "other": "residual",
}
DEPLOY_LABELS = (
    ("zone", "owner ('deploy in the deployment zone')", "placed within 6\" of the seat's corner"),
    (
        "reinforce_front",
        "owner ('deploy only as reinforcements'), split added",
        'round 2+, beside an own unit from an earlier round, an enemy centre within 8"',
    ),
    ("reinforce_rear", "owner, split added", 'the same, no enemy within 8"'),
    ("ambush", "owner ('terrain piece, for ambush')", "a Concealing piece outside the zone (recorder `where`)"),
    ("other", "residual", "outside the zone in round 1 and not ambush (should not happen)"),
    (
        "stage_cheap / stage_mid / stage_big",
        "added (which unit by cost)",
        "a staging answer: cost <= 4 / 5-7 / >= 8 (Seekers are big)",
    ),
    ("pass_hold_back", "added (owner's 'hold back')", "done staging while an affordable unit card is in hand"),
    ("pass_none", "added", "done staging with nothing affordable"),
    (
        "phase: no_unit_affordable / held_back_all / partial / spent_out",
        "added",
        "a seat's deploy phase: nothing affordable at its first staging menu / affordable but staged none / staged some "
        "and passed with an affordable unit left / staged until nothing was affordable",
    ),
)


def write_labels(D: Data, dep: dict, out: Path, extra: dict) -> None:
    ag = D.agent
    cb = Counter(D.y[~ag].tolist())
    ca = Counter(D.y[ag].tolist())
    nb, na = max(1, (~ag).sum()), max(1, ag.sum())
    L = [
        "# Study 13 labels as used",
        "",
        f"Examples: {int((~ag).sum())} bot activations (Hard seats, format 3) and {int(ag.sum())} agent-pilot "
        "activations, after the first-menu leak guard.",
        "",
        "## Activation intents (study 12's labeler, single label by priority)",
        "",
        "| # | intent | origin | bot n | bot % | agent n | agent % |",
        "|---|---|---|---|---|---|---|",
    ]
    for i, it in enumerate(INTENTS):
        L.append(
            f"| {i + 1} | {it} | {ORIGIN_NOTE[it]} | {cb.get(i, 0)} | {100 * cb.get(i, 0) / nb:.1f} | "
            f"{ca.get(i, 0)} | {100 * ca.get(i, 0) / na:.1f} |"
        )
    L += [
        "",
        "Folded (study 12, kept): control cards (hex / control / push-pull enemy) into offensive_spell; the owner's",
        "'defend a weak ally', 'save the relic carrier' and 'protect the Seeker' into guard_ally; the owner's 'set up a",
        "combo with a spell card / legacy effect' is covered by boosted_attack / boosted_move / offensive_spell (and",
        "support_ally / resource_play for the rest). 'Deploy with a spell' is not a deploy-phase action (no spells in",
        "the deploy phase): a summon by spell is an activation, labelled resource_play (summon tag) -- counts below.",
        "Nothing new was folded in study 13; the labeler grew two fixes (a refused / re-asked format-3 answer and a",
        "cancelled console cast are no longer actions).",
        "",
        f"Summon cards cast in an activation: bot {extra.get('summon_bot', 0)}, agents {extra.get('summon_agent', 0)}.",
        "",
        "## Step classes (models 2 and 3)",
        "",
        "| step | meaning |",
        "|---|---|",
    ]
    meaning = {
        "skill_enemy": "skill at an enemy (or an attack skill)",
        "skill_ally": "skill at an own unit (self too)",
        "skill_none": "skill with no unit target",
        "spell_offense": "offense or control card",
        "verb": "relic / legacy / runefold verb",
        "STOP": "end activation (or the last action)",
    }
    for s in STEPS:
        L.append(f"| {s} | {meaning.get(s, s)} |")
    L += ["", "## Deployment labels", "", "| label | origin | rule |", "|---|---|---|"]
    for a, b, c in DEPLOY_LABELS:
        L.append(f"| {a} | {b} | {c} |")
    L += ["", "### Counts", ""]
    for pop in ("bot_hard", "agent_pilot", "agent_game_hard_bot"):
        o = dep.get(pop) or {}
        L.append(
            f"**{pop}**: units placed (all rounds) {o.get('units_all_rounds')}; round 2+ "
            f"{o.get('units_round2plus')}; staging answers {o.get('select')}; deploy phases {o.get('phase')}; "
            f"round 2+ phases {o.get('phase_round2plus')}; summons outside the deploy phase "
            f"{o.get('summons_outside_deploy')}"
        )
        L.append("")
    L.append(
        f"Geometry check (bot: recorder `where` -> the geometry rule used for old agent records): "
        f"{dep.get('geometry_vs_recorder_where_bot')}"
    )
    (out / "labels.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def fmt_ms(d: dict, pct=True) -> str:
    if not d:
        return "-"
    f = 100 if pct else 1
    return f"{f * d['mean']:.1f} ± {f * d['sd']:.1f}" if pct else f"{d['mean']:.3f} ± {d['sd']:.3f}"


def write_report(res: dict, out: Path) -> None:
    L = ["# Study 13: activation intent models", "", res["data_note"], ""]
    pl = res.get("plan_folds9", {})
    if pl:
        L += [
            "## Plan (17 intents), 9 grouped folds of 3 agent games, mean ± sd over folds",
            "",
            "| model | acc % | log loss | top-3 % | pooled acc % |",
            "|---|---|---|---|---|",
        ]
        for name in sorted(pl, key=lambda n: -pl[n]["acc"].get("mean", 0)):
            m = pl[name]
            L.append(
                f"| {name} | {fmt_ms(m['acc'])} | {fmt_ms(m['ll'], False)} | {fmt_ms(m['top3'])} | "
                f"{100 * m['pooled']['acc']:.1f} |"
            )
    lo = res.get("plan_logo", {})
    if lo:
        L += [
            "",
            "## Plan, LightGBM, leave one agent game out (27 folds)",
            "",
            "| model | acc % | log loss | top-3 % |",
            "|---|---|---|---|",
        ]
        for name in sorted(lo, key=lambda n: -lo[n]["acc"].get("mean", 0)):
            m = lo[name]
            L.append(f"| {name} | {fmt_ms(m['acc'])} | {fmt_ms(m['ll'], False)} | {fmt_ms(m['top3'])} |")
    st = res.get("steps_folds9", {})
    if st:
        L += [
            "",
            "## Steps (next step of 15 classes; teacher-forced prefix), 9 folds",
            "",
            "| model | next-step acc % | kind acc % | log loss | whole-activation exact % |",
            "|---|---|---|---|---|",
        ]
        for name in sorted(st, key=lambda n: -st[n]["step_acc"].get("mean", 0)):
            m = st[name]
            L.append(
                f"| {name} | {fmt_ms(m['step_acc'])} | {fmt_ms(m['kind_acc'])} | {fmt_ms(m['step_ll'], False)} | "
                f"{fmt_ms(m['exact'])} |"
            )
    if res.get("paired"):
        L += [
            "",
            "## Paired differences (accuracy, per fold: mean, sd, t, folds won / lost; game bootstrap 95 % CI)",
            "",
        ]
        for k, v in res["paired"].items():
            L.append(f"- {k}: {v}")
    if res.get("recall_table"):
        L += [
            "",
            "## Per-intent recall, best model vs bot-only",
            "",
            "| intent | n | best % | bot-only % |",
            "|---|---|---|---|",
        ]
        for it, r in res["recall_table"].items():
            L.append(f"| {it} | {r['n']} | {r['best']} | {r['bot_only']} |")
    for k in ("best", "export", "export_loss", "deploy_summary", "wrong_in_brief"):
        if k in res:
            L += ["", f"## {k}", "", "```", json.dumps(res[k], indent=1, default=str), "```"]
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Main.
# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--bot", nargs="+", type=Path, default=None, help="bot batch dirs (default batch_040..043)")
    ap.add_argument("--max-bot", type=int, default=None)
    ap.add_argument("--sizes", default="100,500,all")
    ap.add_argument("--folds", type=int, default=9)
    ap.add_argument("--steps", default="parse,deploy,lgb,nn,rnn,export")
    ap.add_argument("--quick", action="store_true", help="development: few rounds / epochs")
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--export-dir", type=Path, default=EXPORT)
    args = ap.parse_args(argv)
    steps = set(args.steps.split(","))
    t0 = time.time()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    dirs = [d for d in (args.bot or BOT_DEFAULT) if d.exists()]
    bot, binfo = load_bot(dirs, out / "cache", args.max_bot)
    agents, used = load_agents(out / "cache")
    log(f"parsed: {binfo}, agent games {len(agents)}, rss {rss() / 1e9:.2f} GB")
    res: dict = {"bot": binfo, "bot_dirs": [str(d) for d in dirs], "agent_sources": used}
    dep = deploy_report(bot, agents)
    (out / "deploy.json").write_text(json.dumps(dep, indent=1, default=str), encoding="utf-8")
    extra = {
        "summon_bot": sum(1 for g in bot for e in g["examples"] if e["summon"] and e["level"] == "hard"),
        "summon_agent": sum(1 for g in agents for e in g["examples"] if e["summon"] and e["pilot"]),
    }
    ok_counts = {
        "bot": dict(Counter((e["ok"], e["src"]) for g in bot for e in g["examples"] if e["level"] == "hard")),
        "agent_pilot": dict(Counter((e["ok"], e["src"]) for g in agents for e in g["examples"] if e["pilot"])),
    }
    res["leak_guard"] = {k: {str(kk): v for kk, v in d.items()} for k, d in ok_counts.items()}
    D = Data(bot, agents)
    res["columns"] = D.guard()
    log(f"data: {len(D.y)} examples ({int(D.agent.sum())} agent), {len(D.cols)} columns, rss {rss() / 1e9:.2f} GB")
    write_labels(D, dep, out, extra)
    nb = len(bot)
    res["data_note"] = (
        f"Bot: {nb} complete format-3 games ({binfo}); {int((~D.agent).sum())} Hard activations. Agents: "
        f"{len(agents)} games, {int(D.agent.sum())} pilot activations; sources "
        f"{dict(Counter(v.split(':')[0] for v in used.values()))}."
    )
    bot_gi = [i for i, g in enumerate(D.games) if g["pop"] == "bot"]
    random.Random(21).shuffle(bot_gi)
    sizes: dict = {}
    for s in args.sizes.split(","):
        n = len(bot_gi) if s == "all" else min(int(s), len(bot_gi))
        if n and all(len(v) != n for v in sizes.values()):
            sizes[s if s == "all" or n == int(s) else f"{s}(={n})"] = bot_gi[:n]
    if "all" not in sizes and sizes:
        last = max(sizes, key=lambda k: len(sizes[k]))
        sizes["all"] = sizes.pop(last)
    res["sizes"] = {k: len(v) for k, v in sizes.items()}
    agent_keys = sorted({g["key"] for g in agents})
    folds = agent_folds(agent_keys, args.folds)
    logo = [[k] for k in agent_keys]
    (out / "folds.json").write_text(json.dumps({"folds9": folds, "logo": logo}, indent=1), encoding="utf-8")
    plans9: dict = {}
    lres = None
    if "lgb" in steps:
        lres = run_lgb(D, folds, logo, sizes, args.quick)
        plans9.update({"lgb_" + k: v for k, v in lres["pred"]["folds9"].items()})
        res["plan_logo"] = {
            k: {kk: vv for kk, vv in v.items() if kk != "per_fold"}
            for k, v in eval_plans(D, lres["pred"]["logo"], lres["logo"]).items()
        }
    nres = None
    if steps & {"nn", "rnn"}:
        which = tuple(
            w for w in ("nn", "rnn2", "rnn3") if (w == "nn" and "nn" in steps) or (w != "nn" and "rnn" in steps)
        )
        nres = run_nets(D, folds, sizes, args.quick, which)
        plans9.update({k: v for k, v in nres["pred"].items() if k != "majority"})
        if "lgb_majority" not in plans9:
            plans9["lgb_majority"] = nres["pred"]["majority"]
        res["steps_folds9"] = eval_steps(nres["steps"], len(folds))
        res["net_params"] = nres["params"]
        res["net_coverage"] = nres["coverage"]
    ev = eval_plans(D, plans9, folds)
    res["plan_folds9"] = ev
    # best overall plan model (fold-mean accuracy) and the exportable one
    cand = {k: v for k, v in ev.items() if "finetuned" in k or "agent_only" in k or "bot_only" in k}
    if cand:
        best = max(cand, key=lambda k: cand[k]["acc"]["mean"])
        big = next((s for s in sizes if s == "all"), None)
        bo = next((k for k in (f"lgb_bot_only_{big}", f"nn_bot_only_{big}") if k in ev), None)
        res["best"] = {"model": best, "acc": ev[best]["acc"], "ll": ev[best]["ll"], "top3": ev[best]["top3"]}
        if bo:
            res["recall_table"] = {
                it: {
                    "n": r["n"],
                    "best": round(100 * r["recall"], 1),
                    "bot_only": round(100 * ev[bo]["recall"].get(it, {}).get("recall", 0), 1),
                }
                for it, r in ev[best]["recall"].items()
            }
        ag = np.flatnonzero(D.agent)
        games = D.game[ag]
        yA = D.y[ag]
        pairs = [
            (best, "lgb_majority"),
            (best, bo),
            ("lgb_finetuned_all", "lgb_agent_only"),
            ("lgb_finetuned_all", "lgb_bot_only_all"),
            ("lgb_finetuned_all", "lgb_finetuned_export_all"),
            ("nn_finetuned_all", "nn_agent_only"),
            ("nn_finetuned_all", "lgb_finetuned_all"),
            ("rnn3_finetuned_all", "lgb_finetuned_all"),
            ("rnn3_finetuned_all", "nn_finetuned_all"),
            (best, "lgb_finetuned_export_all"),
        ]
        for s in sizes:
            if s != "all":
                pairs.append(("lgb_finetuned_all", f"lgb_finetuned_{s}"))
                pairs.append(("nn_finetuned_all", f"nn_finetuned_{s}"))
        res["paired"] = {}
        for a, b in pairs:
            if a in ev and b in ev and a != b:
                ca = (plans9[a].argmax(1) == yA).astype(float)
                cb = (plans9[b].argmax(1) == yA).astype(float)
                res["paired"][f"{a} - {b}"] = {
                    **paired(ev[a]["per_fold"], ev[b]["per_fold"], "acc"),
                    "boot95": boot_diff(ca, cb, games),
                }
        st = res.get("steps_folds9") or {}
        for a, b in (
            ("rnn3_finetuned_all", "rnn2_finetuned_all"),
            ("rnn2_finetuned_all", "rnn2_agent_only"),
            ("rnn2_finetuned_all", "rnn2_bot_only_all"),
            ("rnn3_finetuned_all", "majority"),
        ):
            if a in st and b in st:
                res["paired"][f"steps {a} - {b}"] = paired(st[a]["per_fold"], st[b]["per_fold"], "step_acc")
                res["paired"][f"exact {a} - {b}"] = paired(st[a]["per_fold"], st[b]["per_fold"], "exact")
        if "lgb_finetuned_export_all" in ev:
            e = ev["lgb_finetuned_export_all"]
            res["export_loss"] = {
                "export_acc": e["acc"],
                "best_acc": ev[best]["acc"],
                "loss_points": round(100 * (ev[best]["acc"]["mean"] - e["acc"]["mean"]), 2),
                "vs_lgb_full": round(100 * (ev["lgb_finetuned_all"]["acc"]["mean"] - e["acc"]["mean"]), 2)
                if "lgb_finetuned_all" in ev
                else None,
            }
    if "export" in steps and lres is not None:
        pre = lres["pre"].get(("export", "all"))
        if pre is not None:
            est = {
                "logo_acc": (res.get("plan_logo") or {}).get("lgb_finetuned_export_all", {}).get("acc"),
                "folds9_acc": ev.get("lgb_finetuned_export_all", {}).get("acc"),
                "bot_games": res["sizes"].get("all"),
            }
            res["export"] = export_model(D, pre, args.export_dir, out, est)
    res["deploy_summary"] = {
        p: {k: dep[p][k] for k in ("units_round2plus", "select", "phase_round2plus")}
        for p in ("bot_hard", "agent_pilot", "agent_game_hard_bot")
    }
    res["wall_s"] = round(time.time() - t0)
    res["rss_gb"] = round(rss() / 1e9, 2)
    slim = json.loads(json.dumps(res, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o)))
    for blk in ("plan_folds9", "steps_folds9"):
        for v in (slim.get(blk) or {}).values():
            v.pop("per_fold", None)
    (out / "results.json").write_text(json.dumps(slim, indent=1), encoding="utf-8")
    write_report(slim, out)
    log(f"done in {res['wall_s']} s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
