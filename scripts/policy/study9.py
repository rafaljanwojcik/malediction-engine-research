"""Learned policy: the position value V for the look-ahead seat (trees, exported for Lua) and its parity fixture.

    python scripts/policy/study9.py --out DIR --batches B.. --export-to MODEL_DIR --fixture FIXTURE_DIR
    python scripts/policy/study9.py --tiny-fixture spec/fixtures/policy_value --batches B..

--tiny-fixture writes the committed spec fixture (reproducible, small): a TINY V trained only for it (TINY_TREES
shallow trees per head on the first TINY_GAMES games of the first batch) and TINY_POSITIONS real positions from
holdout games (trimmed to what V reads), with LightGBM's scores for them. It is not the real model.

V reads only what the seat to move may see, and only what the Lua side can compute from a live position
(scripts/bot_match/value.lua, from Recorder.position): study5.position_features of the stored position (public
aggregates; a unit's worth = its card's echo cost when a positive number, else 0 -- Combat.defeat_mastery), the
claims so far by side (the public trail), the round, the Seeker pair (one-hot) and the deck profile of each
side's standard deck. No unit-specific decision feature (the after-position of a look-ahead has no menu).
Targets, from the seat-to-move's view: remain (final mastery difference minus the current one) and won.

Profiles compared on the holdouts: none / keyword counts (study6.profile) / effect tags (data/card_effect_tags
.json via deck_tags.py). The tag version is exported: model_remain.lua / model_won.lua (feature names f_v_*,
f_s_*, f_p_*, d_round, as policy.lua reads them), profiles.lua (seeker -> tag counts) and metrics.json.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import deck_tags  # noqa: E402
import study5  # noqa: E402
import study6  # noqa: E402
import train as T  # noqa: E402

PARAMS = dict(T.PARAMS, num_leaves=31, min_data_in_leaf=100)
ROUNDS = 400
TAGS = deck_tags.profile_counts()
TAG_KEYS = list(next(iter(TAGS.values()))["tags"])
TYPE_KEYS = ["unit", "channel", "swift", "attachment"]


def card_worth(name: str) -> float:
    c = study6.CARDS.get(name) or {}
    try:
        v = float(c.get("echo_cost"))
    except (TypeError, ValueError):
        return 0.0
    return v if v > 0 else 0.0


def tag_profile(seeker: str) -> dict:
    p = TAGS.get(seeker)
    if not p:
        return {}
    out = {f"tag_{k}": float(p["tags"].get(k, 0)) for k in TAG_KEYS}
    out.update({f"type_{k}": float(p["types"].get(k, 0)) for k in TYPE_KEYS})
    return out


def position_row(pos: dict, seat: str, claims: dict, rnd) -> dict:
    view = study5.PublicView(pos, seat)
    worth = {u.get("id"): card_worth(u.get("card")) for u in pos.get("units") or []}
    f = study5.position_features(view, worth, claims)
    f["d_round"] = float(rnd or 0)
    return f


def extras(seekers: dict, seat: str, which: str) -> dict:
    own, opp = seekers.get(seat), seekers.get(build_table.other(seat))
    f = {}
    if which in ("ids", "tags", "keywords"):
        for s in study6.SEEKERS:
            f[f"s_own_{s}"] = 1.0 if own == s else 0.0
            f[f"s_opp_{s}"] = 1.0 if opp == s else 0.0
    if which == "tags":
        for k, v in tag_profile(own).items():
            f[f"p_own_{k}"] = v
        for k, v in tag_profile(opp).items():
            f[f"p_opp_{k}"] = v
    if which == "keywords":
        for k, v in study6.PROFILES.get(own, {}).items():
            f[f"p_own_{k}"] = v
        for k, v in study6.PROFILES.get(opp, {}).items():
            f[f"p_opp_{k}"] = v
    return f


def game_rows(rows: list[dict]):
    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    seekers = study6.seat_seekers(game)
    result = next((r for r in rows if r.get("kind") == "result"), None)
    final = {pk: float((v or {}).get("mastery") or 0) for pk, v in (result or {}).get("seats", {}).items()}
    winner = result.get("winner") if result and result.get("outcome") == "win" else None
    claims = [r for r in rows if r.get("kind") == "claim"]
    out = []
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat, s = d["seat"], d.get("menu_seq", d["seq"])
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
        }
        f = position_row(d.get("position") or {}, seat, cl, d.get("round"))
        diff = f["v_mastery_diff"]
        meta = {
            "decision_id": f"{d.get('run')}/{d.get('game')}/{d.get('n')}",
            "game": str(d.get("game")),
            "seat": seat,
            "own_seeker": seekers.get(seat),
            "opp_seeker": seekers.get(build_table.other(seat)),
            "remain": (final[seat] - final[build_table.other(seat)] - diff) if final else np.nan,
            "won": (1.0 if winner == seat else 0.0) if winner else np.nan,
            "claims_own": cl["own"],
            "claims_opp": cl["opp"],
        }
        out.append((f, meta, d))
    return out


def load(batches: list[Path]):
    feats, metas = [], []
    for i, b in enumerate(batches):
        hold = study6.holdout_nums(b, i == 0)
        for p in build_table.find_games(b):
            no = int(p.name.split("_")[1].split(".")[0])
            for f, m, _ in game_rows(build_table.read_game(p)):
                m.update(batch=b.name, game_no=no, hold=no in hold)
                feats.append(f)
                metas.append(m)
        print("loaded", b.name, flush=True)
    X = pd.DataFrame(feats).astype(np.float32)
    M = pd.DataFrame(metas)
    M["game_key"] = M["batch"] + "/" + M["game"]
    return X, M


def mem(stage: str) -> None:
    m = study6.rss()
    if m > 1.5e9:
        print(f"STOP: {m / 1e9:.2f} GB above 1.5 GB at {stage}", flush=True)
        sys.exit(3)


def with_extras(X: pd.DataFrame, M: pd.DataFrame, which: str) -> pd.DataFrame:
    """The inputs, named as the Lua side reads them (f_<name>, d_round)."""
    if which == "none":
        return X.rename(columns=dict(zip(X.columns, lua_names(list(X.columns)), strict=True)))
    cache = {}
    rows = []
    for own, opp, seat in zip(M["own_seeker"], M["opp_seeker"], M["seat"], strict=True):
        key = (own, opp)
        if key not in cache:
            cache[key] = extras({"player1": own, "player2": opp}, "player1", which)
        rows.append(cache[key])
        _ = seat
    E = pd.DataFrame(rows, index=X.index).astype(np.float32)
    out = pd.concat([X, E], axis=1)
    return out.rename(columns=dict(zip(out.columns, lua_names(list(out.columns)), strict=True)))


def fit(X: pd.DataFrame, y: np.ndarray, won: bool) -> lgb.Booster:
    ok = ~np.isnan(y)
    p = dict(PARAMS, objective="binary") if won else PARAMS
    ds = lgb.Dataset(X.to_numpy(np.float64)[ok], label=y[ok], feature_name=list(X.columns))
    return lgb.train(p, ds, ROUNDS)


def lua_names(cols: list[str]) -> list[str]:
    return [c if c == "d_round" else f"f_{c}" for c in cols]


TINY_TREES, TINY_LEAVES, TINY_GAMES, TINY_POSITIONS = 8, 8, 40, 12
UNIT_KEEP = ("id", "owner", "card", "hp", "max_hp", "exhausted", "engaged", "seeker", "attachments", "x", "z")
SIDE_KEEP = ("mastery", "echo", "hand_size", "deck_size", "discard_size", "seeker", "legacy")


def trimmed(pos: dict) -> dict:
    """A position cut to what V reads (the own hand and every unit's stats left out)."""
    return {
        "round": pos.get("round"),
        "units": [{k: u.get(k) for k in UNIT_KEEP} for u in pos.get("units") or []],
        "husks": [{k: h.get(k) for k in ("id", "active", "x", "z")} for h in pos.get("husks") or []],
        "players": {pk: {k: v.get(k) for k in SIDE_KEEP} for pk, v in (pos.get("players") or {}).items()},
    }


def tiny_fixture(batches: list[Path], dest: Path) -> dict:
    b0 = batches[0]
    hold = study6.holdout_nums(b0, True)
    paths = build_table.find_games(b0)
    train_paths = [p for p in paths if int(p.name.split("_")[1].split(".")[0]) not in hold][:TINY_GAMES]
    feats, metas = [], []
    for p in train_paths:
        for f, m, _ in game_rows(build_table.read_game(p)):
            feats.append(f)
            metas.append(m)
    X = pd.DataFrame(feats).astype(np.float32)
    M = pd.DataFrame(metas)
    Xe = with_extras(X, M, "tags")
    cols = list(Xe.columns)
    params = dict(T.PARAMS, num_leaves=TINY_LEAVES, max_depth=3, min_data_in_leaf=50)
    out = {}
    dest.mkdir(parents=True, exist_ok=True)
    models = {}
    for tag, y, won in (("remain", M["remain"].to_numpy(float), False), ("won", M["won"].to_numpy(float), True)):
        ok = ~np.isnan(y)
        p = dict(params, objective="binary") if won else params
        m = lgb.train(p, lgb.Dataset(Xe.to_numpy(np.float64)[ok], label=y[ok], feature_name=cols), TINY_TREES)
        T.export_lua(m, cols, set(), dest / f"model_{tag}.lua", {"target": tag, "fixture": "tiny"})
        models[tag] = m
    prof = [
        "-- Deck profiles per standard Seeker deck (data/card_effect_tags.json, scripts/policy/deck_tags.py).",
        "return {",
    ]
    for sk in study6.SEEKERS:
        tp = tag_profile(sk)
        prof.append(f"    {sk} = {{ " + ", ".join(f"{k} = {T.lua_num(v)}" for k, v in sorted(tp.items())) + " },")
    prof.append("}")
    (dest / "profiles.lua").write_text("\n".join(prof) + "\n", encoding="utf-8")
    rng = np.random.default_rng(T.SEED)
    hold_paths = [p for p in paths if int(p.name.split("_")[1].split(".")[0]) in hold]
    lines = ["return {"]
    n = 0
    for p in rng.choice(hold_paths, size=3, replace=False):
        rows = build_table.read_game(Path(p))
        g = game_rows(rows)
        game = next((r for r in rows if r.get("kind") == "game"), {})
        seekers = study6.seat_seekers(game)
        for f, meta, d in [g[i] for i in rng.choice(len(g), size=TINY_POSITIONS // 3, replace=False)]:
            row = {**f, **extras(seekers, meta["seat"], "tags")}
            row = {(k if k == "d_round" else f"f_{k}"): v for k, v in row.items()}
            x = pd.DataFrame([row])[cols].astype(np.float64).to_numpy(np.float64)
            vr = float(models["remain"].predict(x)[0])
            vw = float(models["won"].predict(x, raw_score=True)[0])
            lines.append("    {")
            lines.append(f"        seat = {json.dumps(meta['seat'])},")
            lines.append(f"        own_seeker = {json.dumps(meta['own_seeker'])},")
            lines.append(f"        opp_seeker = {json.dumps(meta['opp_seeker'])},")
            lines.append(f"        claims = {{ own = {meta['claims_own']}, opp = {meta['claims_opp']} }},")
            lines.append(f"        round = {int(d.get('round') or 0)},")
            lines.append(f"        position = {lua_table(trimmed(d.get('position') or {}))},")
            lines.append(f"        want_remain = {T.lua_num(vr)},")
            lines.append(f"        want_won_logit = {T.lua_num(vw)},")
            # every v_* aggregate as Python computes it: the spec compares each one (the tiny model splits on
            # only some of them)
            vf = ", ".join(f"{k} = {T.lua_num(float(v))}" for k, v in sorted(f.items()) if k.startswith("v_"))
            lines.append(f"        want_features = {{ {vf} }},")
            lines.append("    },")
            n += 1
    lines.append("}")
    (dest / "positions.lua").write_text("\n".join(lines) + "\n", encoding="utf-8")
    out.update(positions=n, trees=TINY_TREES, train_games=len(train_paths), inputs=len(cols))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--batches", nargs="+", type=Path, required=True)
    ap.add_argument("--export-to", type=Path, default=None)
    ap.add_argument("--fixture", type=Path, default=None)
    ap.add_argument("--tiny-fixture", type=Path, default=None, help="write the small committed spec fixture only")
    args = ap.parse_args(argv)
    if args.tiny_fixture:
        print(json.dumps(tiny_fixture(args.batches, args.tiny_fixture)))
        return 0
    if not (args.out and args.export_to):
        raise SystemExit("--out and --export-to are required (or --tiny-fixture)")
    t0 = time.time()
    X, M = load(args.batches)
    mem("loaded")
    tr = ~M["hold"].to_numpy()
    yr = M["remain"].to_numpy(float)
    yw = M["won"].to_numpy(float)
    res = {
        "rows": int(len(X)),
        "holdout_rows": int((~tr).sum()),
        "batches": [b.name for b in args.batches],
        "train_games": int(M.loc[tr, "game_key"].nunique()),
        "ablation": {},
    }
    models = {}
    for which in ("none", "ids", "keywords", "tags"):
        Xe = with_extras(X, M, which)
        m = fit(Xe[tr], yr[tr], False)
        mw = fit(Xe[tr], yw[tr], True)
        ho = ~tr & ~np.isnan(yr)
        p = m.predict(Xe[ho].to_numpy(np.float64))
        hw = ~tr & ~np.isnan(yw)
        pw = mw.predict(Xe[hw].to_numpy(np.float64))
        diff = Xe.loc[ho, "f_v_mastery_diff"].to_numpy(float)
        fin = yr[ho] + diff
        res["ablation"][which] = {
            "features": int(Xe.shape[1]),
            "rmse_final": round(T.rmse(p + diff, fin), 3),
            "rmse_baseline": round(T.rmse(diff, fin), 3),
            "spearman_final": round(T.spearman(p + diff, fin), 4),
            "won_auc": round(study5._auc(yw[hw].astype(int), pw), 4),
            "won_brier": round(float(np.mean((pw - yw[hw]) ** 2)), 4),
        }
        print(which, res["ablation"][which], flush=True)
        models[which] = (m, mw, list(Xe.columns))
        del Xe
        mem(f"ablation {which}")
    # export the tag version, trained on the training games (the holdouts stay out of the exported model too)
    m, mw, cols = models["tags"]
    dest = args.export_to
    dest.mkdir(parents=True, exist_ok=True)
    for tag, booster in (("remain", m), ("won", mw)):
        booster.save_model(str(dest / f"model_{tag}.txt"))
        T.export_lua(booster, cols, set(), dest / f"model_{tag}.lua", {"target": tag})
    prof_lines = [
        "-- Deck profiles per standard Seeker deck (data/card_effect_tags.json, scripts/policy/deck_tags.py).",
        "return {",
    ]
    for s in study6.SEEKERS:
        tp = tag_profile(s)
        prof_lines.append(f"    {s} = {{ " + ", ".join(f"{k} = {T.lua_num(v)}" for k, v in sorted(tp.items())) + " },")
    prof_lines.append("}")
    (dest / "profiles.lua").write_text("\n".join(prof_lines) + "\n", encoding="utf-8")
    (dest / "metrics.json").write_text(
        json.dumps(
            {
                "inputs": cols,
                "seekers": study6.SEEKERS,
                "params": PARAMS,
                "rounds": ROUNDS,
                "holdout": res["ablation"]["tags"],
                "data": res["batches"],
                "train_games": res["train_games"],
                "view": "the seat to move (the deciding seat at a menu); remain = final mastery difference minus the "
                "current one; won = that seat wins",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    # the parity fixture: real recorded positions and LightGBM's scores
    if args.fixture:
        fx = args.fixture
        fx.mkdir(parents=True, exist_ok=True)
        rng = np.random.default_rng(T.SEED)
        hold_games = [
            p
            for i, b in enumerate(args.batches)
            for p in build_table.find_games(b)
            if int(p.name.split("_")[1].split(".")[0]) in study6.holdout_nums(b, i == 0)
        ]
        lines = ["return {"]
        n = 0
        for p in rng.choice(hold_games, size=6, replace=False):
            g = game_rows(build_table.read_game(Path(p)))
            game = next((r for r in build_table.read_game(Path(p)) if r.get("kind") == "game"), {})
            seekers = study6.seat_seekers(game)
            for f, meta, d in [g[i] for i in rng.choice(len(g), size=min(10, len(g)), replace=False)]:
                row = {**f, **extras(seekers, meta["seat"], "tags")}
                row = {(k if k == "d_round" else f"f_{k}"): v for k, v in row.items()}
                x = pd.DataFrame([row])[cols].astype(np.float64).to_numpy(np.float64)
                vr, vw = float(m.predict(x)[0]), float(mw.predict(x, raw_score=True)[0])
                lines.append("    {")
                lines.append(f"        seat = {json.dumps(meta['seat'])},")
                lines.append(f"        own_seeker = {json.dumps(meta['own_seeker'])},")
                lines.append(f"        opp_seeker = {json.dumps(meta['opp_seeker'])},")
                lines.append(f"        claims = {{ own = {meta['claims_own']}, opp = {meta['claims_opp']} }},")
                lines.append(f"        round = {int(d.get('round') or 0)},")
                lines.append(f"        position = {lua_table(d.get('position') or {})},")
                lines.append(f"        want_remain = {T.lua_num(vr)},")
                lines.append(f"        want_won_logit = {T.lua_num(vw)},")
                lines.append("    },")
                n += 1
        lines.append("}")
        (fx / "positions.lua").write_text("\n".join(lines) + "\n", encoding="utf-8")
        for f in ("model_remain.lua", "model_won.lua", "profiles.lua"):
            (fx / f).write_bytes((dest / f).read_bytes())
        res["fixture_positions"] = n
    res["wall_s"] = round(time.time() - t0)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "value_pos.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return 0


def lua_table(v, depth=0) -> str:
    if isinstance(v, dict):
        parts = []
        for k, x in v.items():
            parts.append(f"[{json.dumps(str(k))}] = {lua_table(x, depth + 1)}")
        return "{ " + ", ".join(parts) + " }"
    if isinstance(v, list):
        return "{ " + ", ".join(lua_table(x, depth + 1) for x in v) + " }"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int | float):
        return T.lua_num(float(v)) if not (isinstance(v, float) and math.isnan(v)) else "(0 / 0)"
    if v is None:
        return "nil"
    return json.dumps(str(v))


if __name__ == "__main__":
    sys.exit(main())
