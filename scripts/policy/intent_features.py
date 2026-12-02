"""Learned policy: the intent seat's model inputs -- the reference definition (Python) of the feature-name
grammar the harness's intent seat reads (scripts/bot_match/intent.lua computes the same, live).

    python scripts/policy/intent_features.py --tiny-fixture spec/fixtures/policy_intent --batch <format-3 batch>

THE GRAMMAR (one input row per activation, read at its FIRST action menu; in mode `replan` at every menu):
  d_<name>                the menu's decision feature (recorder.lua dfeatures; DFEAT below). An absent d_role_<tag>
                          reads 0 (at evaluation: intent.lua I.probs; menu_inputs leaves it out), any other absent
                          d_ feature is missing (NaN).
  v_<name>                value.lua's position aggregates of the menu's position from the deciding seat's view
                          (study9.position_row / value.lua V.features; claims = the claim rows before the menu).
  kmax_<kind>__<f>        max of candidate feature f over the menu's candidates of that kind (a zero-default f
  kmin_<kind>__<f>        absent from a candidate reads 0, as build_table.py reads it; an f absent for every
                          candidate of the kind, or a kind with no candidate: missing, NaN).
  kn_<kind>               the number of candidates of that kind (0 when none).
  has_<kind>              1 when the kind has a candidate, else 0.
  hand_<tag>              the deciding seat's OWN hand cards (each copy) carrying the effect tag (data/
                          card_effect_tags.json); a card not in that file carries none.
  hand_affordable_<tag>   likewise for the ones whose printed cost (the same file's `cost`) <= the seat's echo.
  rnd_own_done            own activations started earlier this round (uact rows of this round, own, act < this).
  rnd_opp_done            the opponent's, likewise.
  rnd_own_left            own units on the board, living (hp > 0) and not exhausted, other than the active unit.
  rnd_round               the round.
  kinds: KINDS below; candidate features f: CAND_FEATURES below (recorder.lua features()).
Any other name is an error at load (check_names), never a silent 0. Only public information: the opponent's
hand is read as a size (d_hand_opp, v_opp_hand_size) and its deck order never.

The tiny fixture (--tiny-fixture): a small multiclass LightGBM over the study12 intent labels of a format-3
batch's activations, exported to model.lua (scripts/policy/train.py export_lua; meta.num_class = the classes'
count, LightGBM's tree order: tree t belongs to class t mod K), meta.json (features, classes), and menus.lua:
real recorded first menus with the inputs both sides read, Python's features and its class probabilities.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parents[1]

KINDS = ("move", "charge", "shift", "end", "attack", "skill", "spell", "other")
CAND_FEATURES = (
    "ap_after",
    "bot_alone",
    "bot_danger_next",
    "bot_danger_now",
    "bot_gain",
    "bot_ok",
    "bot_risk",
    "bot_survive",
    "charge_dmg",
    "charge_pkill",
    "charge_target_cost",
    "charge_target_hp",
    "enemy_contact",
    "enemy_nearest_rim",
    "enemy_within6",
    "engaged_at",
    "enters_engagement",
    "goal_dist",
    "goal_progress",
    "group_centre_dist",
    "hazard_path",
    "hazard_stay",
    "husk_enemy_near",
    "husk_in_claim",
    "husk_own_near",
    "husk_rim",
    "king_rim",
    "leaves_engagement",
    "loe_enemies",
    "lone",
    "move_len",
    "own_nearest_rim",
    "own_within3",
    "own_within6",
    "reach_all_n",
    "reach_now_n",
    "support_next_n",
    "support_now_dmg",
    "support_now_n",
    "survive_now",
    "target_best_dmg",
    "target_best_pkill",
    "targets_melee",
    "targets_shot",
    "terrain_boosting",
    "terrain_hazardous",
    "terrain_nearest",
    "terrain_obscuring",
    "terrain_other",
    "threat_next_dmg",
    "threat_next_n",
    "threat_now_dmg",
    "threat_now_max",
    "threat_now_n",
)
DFEAT = (
    "ap",
    "carriers_opp",
    "carriers_own",
    "charge_reach",
    "cost",
    "def",
    "echo_opp",
    "echo_own",
    "engaged_now",
    "hand_opp",
    "hand_own",
    "hp",
    "hp_frac",
    "is_seeker",
    "king_threat_now",
    "mastery_opp",
    "mastery_own",
    "melee_reach",
    "rng",
    "round",
    "spd",
    "units_opp",
    "units_opp_unactivated",
    "units_own",
)
RND = ("rnd_own_done", "rnd_opp_done", "rnd_own_left", "rnd_round")
TAGS_JSON = json.loads((ROOT / "data" / "card_effect_tags.json").read_text(encoding="utf-8"))
CARDS = TAGS_JSON["cards"]
TAGS = tuple(sorted({t for c in CARDS.values() for t in c.get("tags") or []}))
NAN = math.nan


def v_names() -> set[str]:
    """Every v_ aggregate (study9.position_row on an empty position)."""
    import study9

    f = study9.position_row({"units": [], "husks": [], "players": {}}, "player1", {"own": 0, "opp": 0}, 1)
    return {k for k in f if k.startswith("v_")}


def check_names(names: list[str]) -> None:
    """Raise on any name outside the grammar (intent.lua I.check_names does the same at load)."""
    vn = v_names()
    for n in names:
        ok = False
        if n.startswith("d_"):
            k = n[2:]
            ok = k in DFEAT or re.fullmatch(r"role_[a-z0-9_]+", k) is not None
        elif n.startswith("v_"):
            ok = n in vn
        elif n.startswith(("kmax_", "kmin_")):
            m = re.fullmatch(r"k(?:max|min)_([a-z]+)__([a-z0-9_]+)", n)
            ok = m is not None and m.group(1) in KINDS and m.group(2) in CAND_FEATURES
        elif n.startswith("kn_") or n.startswith("has_"):
            ok = n.split("_", 1)[1] in KINDS
        elif n.startswith("hand_affordable_"):
            ok = n[len("hand_affordable_") :] in TAGS
        elif n.startswith("hand_"):
            ok = n[len("hand_") :] in TAGS
        elif n.startswith("rnd_"):
            ok = n in RND
        if not ok:
            raise ValueError(f"intent model feature {n!r} is not in the grammar (scripts/policy/intent_features.py)")


def all_names() -> list[str]:
    out = [f"d_{k}" for k in DFEAT] + sorted(v_names())
    for kd in KINDS:
        out += [f"kn_{kd}", f"has_{kd}"]
        for f in CAND_FEATURES:
            out += [f"kmax_{kd}__{f}", f"kmin_{kd}__{f}"]
    out += [f"hand_{t}" for t in TAGS] + [f"hand_affordable_{t}" for t in TAGS] + list(RND)
    return out


def menu_inputs(d: dict, ctx: dict, zero_default: set[str]) -> dict:
    """The grammar's features for decision row `d` (a recorded action menu), `ctx` = {claims: {own, opp},
    own_done, opp_done} (menu_context). Every name of all_names() plus any d_role_* the menu has."""
    import study9

    seat = d["seat"]
    pos = d.get("position") or {}
    f: dict = {}
    df = d.get("dfeat") or {}
    for k in DFEAT:
        v = df.get(k)
        f[f"d_{k}"] = float(v) if isinstance(v, int | float) else NAN
    for k, v in df.items():
        if k.startswith("role_"):
            f[f"d_{k}"] = float(v)
    vf = study9.position_row(pos, seat, ctx["claims"], d.get("round"))
    for k, v in vf.items():
        if k.startswith("v_"):
            f[k] = float(v) if v is not None else NAN
    by: dict = defaultdict(list)
    for c in d.get("candidates") or []:
        if c.get("feature_fault"):
            continue
        by[c.get("kind")].append(c.get("f") or {})
    for kd in KINDS:
        cs = by.get(kd, [])
        f[f"kn_{kd}"] = float(len(cs))
        f[f"has_{kd}"] = 1.0 if cs else 0.0
        for name in CAND_FEATURES:
            vals = []
            for cf in cs:
                v = cf.get(name)
                if v is None and name in zero_default:
                    v = 0
                if isinstance(v, bool):
                    v = 1 if v else 0
                if isinstance(v, int | float):
                    vals.append(float(v))
            f[f"kmax_{kd}__{name}"] = max(vals) if vals else NAN
            f[f"kmin_{kd}__{name}"] = min(vals) if vals else NAN
    pl = (pos.get("players") or {}).get(seat) or {}
    echo = float(pl.get("echo") or 0)
    hand = pl.get("hand") or []
    for t in TAGS:
        n = na = 0
        for card in hand:
            c = CARDS.get(card)
            if c and t in (c.get("tags") or []):
                n += 1
                cost = c.get("cost")
                if isinstance(cost, int | float) and cost <= echo:
                    na += 1
        f[f"hand_{t}"] = float(n)
        f[f"hand_affordable_{t}"] = float(na)
    left = 0
    for u in pos.get("units") or []:
        if u.get("owner") != seat or u.get("id") == d.get("unit") or not u.get("placed"):
            continue
        hp = u.get("hp")
        if (hp is None or hp > 0) and not u.get("exhausted"):
            left += 1
    f["rnd_own_done"] = float(ctx["own_done"])
    f["rnd_opp_done"] = float(ctx["opp_done"])
    f["rnd_own_left"] = float(left)
    f["rnd_round"] = float(d.get("round") or 0)
    return f


def first_menus(rows: list[dict]) -> list[tuple[dict, dict]]:
    """(decision row, ctx) for the first recorded menu of every activation of a format-3 record."""
    rows = sorted(rows, key=lambda r: r.get("seq", 0))
    uacts = [r for r in rows if r.get("kind") == "uact"]
    claims = [r for r in rows if r.get("kind") == "claim"]
    seen: set = set()
    out = []
    for d in rows:
        if d.get("kind") != "decision" or d.get("act") is None or d["act"] in seen:
            continue
        seen.add(d["act"])
        s, seat, rd = d.get("menu_seq", d["seq"]), d["seat"], d.get("round")
        mine = [u for u in uacts if u.get("round") == rd and u["act"] < d["act"]]
        ctx = {
            "claims": {
                "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
                "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
            },
            "own_done": sum(1 for u in mine if u.get("owner") == seat),
            "opp_done": sum(1 for u in mine if u.get("owner") != seat),
        }
        out.append((d, ctx))
    return out


# ---------------------------------------------------------------------------
# The tiny fixture.
# ---------------------------------------------------------------------------


def lua_value(v) -> str:
    import train as T

    if v is None:
        return "nil"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int | float):
        return T.lua_num(float(v))
    if isinstance(v, str):
        return json.dumps(v)
    if isinstance(v, list):
        return "{ " + ", ".join(lua_value(x) for x in v) + " }"
    if isinstance(v, dict):
        return "{ " + ", ".join(f"[{json.dumps(str(k))}] = {lua_value(x)}" for k, x in sorted(v.items())) + " }"
    raise TypeError(type(v))


UNIT_KEEP = ("id", "owner", "card", "x", "z", "hp", "max_hp", "exhausted", "engaged", "seeker", "placed", "attachments")
PLAYER_KEEP = ("mastery", "echo", "hand_size", "deck_size", "discard_size", "seeker", "legacy", "hand")


def trim_position(pos: dict) -> dict:
    """The position fields the inputs read (value aggregates, hand, the activations left)."""
    return {
        "round": pos.get("round"),
        "units": [{k: u.get(k) for k in UNIT_KEEP if u.get(k) is not None} for u in pos.get("units") or []],
        "husks": pos.get("husks") or [],
        "players": {
            pk: {k: v.get(k) for k in PLAYER_KEEP if v.get(k) is not None}
            for pk, v in (pos.get("players") or {}).items()
        },
    }


def tiny_fixture(batch: Path, dest: Path, n_menus: int = 6) -> dict:
    import lightgbm as lgb
    import numpy as np
    import pandas as pd
    import study12
    import train as T

    feats, labels, menus = [], [], []
    names = None
    for p in sorted((batch / "decisions").glob("game_*.jsonl"))[:12]:
        rows = study12.read_rows(p)
        game = next(r for r in rows if r.get("kind") == "game")
        zero = set(game.get("zero_default") or [])
        lab = {}
        for a in study12.build_activations(rows, p.name, "bot", {}, None):
            if a.get("act_id") is not None:
                lab[a["act_id"]] = study12.label_activation(a, a.get("actions3"))["label"]
        for d, ctx in first_menus(rows):
            if d["act"] not in lab:
                continue
            f = menu_inputs(d, ctx, zero)
            names = names or [n for n in all_names()]
            feats.append([f.get(n, NAN) for n in names])
            labels.append(study12.INTENTS.index(lab[d["act"]]))
            menus.append((d, ctx, f, zero))
    X = np.array(feats, dtype=np.float64)
    present = sorted(set(labels))
    classes = [study12.INTENTS[i] for i in present]
    y = np.array([present.index(v) for v in labels])
    # a small, readable feature set: every grammar family represented
    pick = [
        n
        for n in names
        if n in ("d_ap", "d_hp_frac", "d_rng", "v_mastery_diff", "v_husks_open", "v_own_units", "rnd_own_done")
        or n in ("rnd_opp_done", "rnd_own_left", "rnd_round", "kn_attack", "has_charge", "kn_move")
        or n in ("kmax_move__husk_in_claim", "kmin_move__enemy_nearest_rim", "kmax_move__targets_shot")
        or n in ("kmax_attack__target_best_dmg", "hand_attack_buff", "hand_affordable_damage_direct", "hand_heal")
        or n in ("kmax_move__loe_enemies", "kmin_end__threat_now_n", "has_spell", "kn_skill")
    ]
    check_names(pick)
    idx = [names.index(n) for n in pick]
    Xp = X[:, idx]
    params = dict(objective="multiclass", num_class=len(classes), num_leaves=4, max_depth=2, learning_rate=0.2)
    params.update(min_data_in_leaf=20, verbose=-1, seed=7, num_threads=1, deterministic=True)
    m = lgb.train(params, lgb.Dataset(Xp, label=y, feature_name=pick), 6)
    dest.mkdir(parents=True, exist_ok=True)
    T.export_lua(m, pick, set(), dest / "model.lua", {"num_class": len(classes), "fixture": "tiny"})
    (dest / "meta.json").write_text(
        json.dumps({"features": pick, "classes": classes}, indent=1) + "\n", encoding="utf-8"
    )
    rng = np.random.default_rng(7)
    sel = rng.choice(len(menus), size=min(n_menus, len(menus)), replace=False)
    lines = [
        "-- Real recorded first menus (format 3), the inputs both sides read, Python's features and probs.",
        "return {",
    ]
    for k in sel:
        d, ctx, f, zero = menus[int(k)]
        probs = m.predict(Xp[int(k) : int(k) + 1])[0]
        trim = {
            "seat": d["seat"],
            "unit": d["unit"],
            "round": d.get("round"),
            "act": d["act"],
            "dfeat": d.get("dfeat") or {},
            "candidates": [
                {"kind": c.get("kind"), "f": c.get("f") or {}}
                for c in d.get("candidates") or []
                if not c.get("feature_fault")
            ],
            "position": trim_position(d.get("position") or {}),
        }
        lines.append("    {")
        lines.append(f"        menu = {lua_value(trim)},")
        lines.append(f"        ctx = {lua_value(ctx)},")
        lines.append(f"        zero_default = {lua_value(sorted(zero))},")
        lines.append(
            f"        want = {lua_value({n: v for n, v in f.items() if not (isinstance(v, float) and math.isnan(v))})},"
        )
        lines.append(
            f"        want_nan = {lua_value(sorted(n for n, v in f.items() if isinstance(v, float) and math.isnan(v)))},"
        )
        lines.append(f"        want_probs = {lua_value([float(x) for x in probs])},")
        lines.append("    },")
    lines.append("}")
    (dest / "menus.lua").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    _ = pd
    return {"rows": len(y), "classes": classes, "features": len(pick), "menus": len(sel)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tiny-fixture", type=Path, required=True)
    ap.add_argument("--batch", type=Path, required=True)
    args = ap.parse_args(argv)
    print(json.dumps(tiny_fixture(args.batch, args.tiny_fixture)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
