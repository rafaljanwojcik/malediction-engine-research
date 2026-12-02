"""Learned policy, iteration 2: the pilot cross-check, the side-level label, mixed opponents, model settings.

    python scripts/policy/study2.py --out DIR --step crosscheck --model MODEL_DIR --pilots G1 G2 ...
    python scripts/policy/study2.py --out DIR --step svalue --batch B010
    python scripts/policy/study2.py --out DIR --step mixed --batch B010 --extra B011
    python scripts/policy/study2.py --out DIR --step tune --batch B010 [--extra B011 --extra-seats hard|all]
    python scripts/policy/study2.py --out DIR --step export --batch B010 [--extra ...] --label L --settings JSON
        --export-to DIR [--pilots ...]

Holdouts are fixed by game number: the last 100 games of --batch, the last 60 of --extra; never trained on.
Loading is lean: a training game keeps only its played (chosen) rows -- training reads nothing else -- after
the propensities are computed on its full candidate lists; a holdout game keeps every candidate (offline D).

  crosscheck  the model's pick (margin 0 / 1) on the pilot decisions of agent games vs the pilot's
              destination, against the bot's first answer and uniform (imitate.py's graded numbers); per game
              the mean model score of the pilot's own pick minus the bot's first answer's; the imitation model
              leave-one-game-out (all games, and without haiku's); the husk-near share of each picker
  svalue      s_value (below) scanned like the unit labels (A+ipw, A+explored; holdout and 5-fold), and D on
              the holdout for the s_value and u_value models judged on u_value / s_value / mastery_swing_2 / won
  mixed       u_value A+ipw trained on B010-train alone, + B011-train hard-seat decisions, + all B011-train
              decisions; judged on the B010 holdout and the B011 holdout (hard seat, and all seats)
  tune        5-fold by game inside the training games only: num_leaves x min_data_in_leaf x rounds (lr 0.03)
              x ipw clip; then the selected setting on the holdout(s)
  export      the chosen model trained on the training games, exported (model.lua, metrics.json, parity)

s_value (side-level, fixed up front): in u_value's window (the deciding unit's menu until its next activation,
its defeat or the game's end), summed over the whole table: the deciding side's claim points minus the
enemy's, plus the damage value (mastery points, cost / max health per health point) dealt to enemy units minus
the damage value taken by the deciding side's units. Each damage event counts once (what one side deals is
what the other takes); the enemy mirror only adds its claims.
"""

from __future__ import annotations

import argparse
import gc
import itertools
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
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import imitate  # noqa: E402
import offline_eval  # noqa: E402
import study  # noqa: E402
import train as T  # noqa: E402

KEEP = (*study.KEEP, "level", "seat", "s_value")
OUTCOMES = ("u_value", "s_value", "mastery_swing_2", "won")
MARGINS = (0.0, 1.0)
HUSK_NEAR = 6.0
VARIANTS = ("A+ipw", "A+explored")
GRID = {
    "num_leaves": (15, 31, 63),
    "min_data_in_leaf": (100, 200, 400),
    "rounds": (300, 600),
    "clip": (20.0, 50.0),
}


# ---------------------------------------------------------------------------
# The side-level label.
# ---------------------------------------------------------------------------


def side_labels(rows: list[dict]) -> dict[str, float]:
    """decision_id -> s_value (module docstring); empty for a batch without the unit trail."""
    uacts = [r for r in rows if r.get("kind") == "uact"]
    if not uacts:
        return {}
    owner: dict[str, str] = {}
    for r in rows:
        k = r.get("kind")
        if k in ("uact", "defeat") and r.get("unit") and r.get("owner"):
            owner.setdefault(r["unit"], r["owner"])
        if k in ("round_end", "result"):
            for u in r.get("units") or []:
                if u.get("id") and u.get("owner"):
                    owner.setdefault(u["id"], u["owner"])
    dmgs = [r for r in rows if r.get("kind") == "dmg"]
    claims = [r for r in rows if r.get("kind") == "claim"]
    defeats = [r for r in rows if r.get("kind") == "defeat"]
    result = next((r for r in rows if r.get("kind") == "result"), None)

    def val(r):
        w, mh = r.get("t_worth"), r.get("t_max_hp")
        if not w or not mh:
            return 0.0
        return min(float(r.get("amount") or 0), float(mh)) * float(w) / float(mh)

    out = {}
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat, s, uid = d["seat"], d.get("menu_seq", d["seq"]), d.get("unit")
        nxt = [r["seq"] for r in uacts if r["unit"] == uid and r["seq"] > s]
        died = [r["seq"] for r in defeats if r.get("unit") == uid and r["seq"] > s]
        ends = ([min(nxt)] if nxt else []) + ([died[0]] if died else [])
        end = min(ends) if ends else (result["seq"] if result else float("inf"))
        v = 0.0
        for r in claims:
            if s < r["seq"] <= end:
                pts = float(r.get("points") or 0)
                v += pts if r.get("owner") == seat else -pts
        for r in dmgs:
            if s < r["seq"] <= end:
                o = r.get("owner") or owner.get(r.get("target"))
                if o is None:
                    continue
                v += val(r) if o != seat else -val(r)
        out[f"{d.get('run')}/{d.get('game')}/{d.get('n')}"] = round(v, 4)
    return out


# ---------------------------------------------------------------------------
# Loading.
# ---------------------------------------------------------------------------


def _game_no(p: Path) -> int:
    return int(re.search(r"game_(\d+)", p.name).group(1))


def load_batch(batch: Path, hold_last: int) -> tuple[pd.DataFrame, set[str]]:
    paths = build_table.find_games(batch)
    nums = sorted(_game_no(p) for p in paths)
    hold_nums = set(nums[-hold_last:]) if hold_last else set()
    explore = T.batch_explore([batch])
    frames, zero = [], set()
    for path in paths:
        rows = build_table.read_game(path)
        got, zd = build_table.label_game(rows)
        if not got:
            continue
        sv = side_labels(rows)
        zero.update(zd)
        f = pd.DataFrame(got)
        f["s_value"] = f["decision_id"].map(sv).astype(float)
        f = f[[c for c in f.columns if c in KEEP or c.startswith(("f_", "d_"))]]
        for c in f.columns:
            if c.startswith(("f_", "d_")) or c in ("x", "z", "bot_rank"):
                f[c] = pd.to_numeric(f[c], errors="coerce").astype(np.float32)
        f = f.assign(batch=batch.name)
        f = T.add_propensity(f, explore)
        if _game_no(path) not in hold_nums:
            f = f[f["chosen"].astype(bool)]
        frames.append(f)
    df = pd.concat(frames, ignore_index=True)
    del frames
    gc.collect()
    df.attrs["zero"] = zero
    df["game_no"] = pd.to_numeric(df["game"], errors="coerce").astype(int)
    df["hold"] = df["game_no"].isin(hold_nums)
    return df, zero


def finish(frames: list[pd.DataFrame], zero: set[str]) -> tuple[pd.DataFrame, list[str]]:
    df = pd.concat(frames, ignore_index=True)
    df = T.fill_after_concat(df, zero)
    for k in zero:
        if f"f_{k}" not in df.columns:
            df[f"f_{k}"] = np.float32(0)
    for c in ("no_move", "chosen", "explored"):
        df[c] = df[c].map(build_table._flag)
    df = df.copy()
    df["game"] = df["game"].astype(str)
    df["game_key"] = df["batch"] + "/" + df["game"]
    feats = sorted(c for c in df.columns if c.startswith("f_")) + sorted(c for c in df.columns if c.startswith("d_"))
    for c in feats:
        df[c] = df[c].astype(np.float32)
    return df, feats


def load(batch: Path, extra: Path | None) -> tuple[pd.DataFrame, list[str], set[str]]:
    a, zero = load_batch(batch, 100)
    frames = [a]
    if extra is not None:
        b, z2 = load_batch(extra, 60)
        frames.append(b)
        zero |= z2
    df, feats = finish(frames, zero)
    leak = build_table.source_leak(df[df["hold"]], zero)
    if leak["flagged"]:
        raise SystemExit(f"REFUSED: source leak {leak['flagged']}")
    print(
        f"loaded {len(df)} rows ({int(df['hold'].sum())} holdout), {len(feats)} features, "
        f"{df.memory_usage(deep=True).sum() / 1e6:.0f} MB",
        flush=True,
    )
    return df, feats, zero


# ---------------------------------------------------------------------------
# One advantage fit with explicit settings, and its judges.
# ---------------------------------------------------------------------------

DEFAULT = {"num_leaves": 15, "min_data_in_leaf": 200, "rounds": T.ROUNDS, "clip": T.WEIGHT_CLIP}


def params_of(s: dict) -> dict:
    return dict(T.PARAMS, num_leaves=s["num_leaves"], min_data_in_leaf=s["min_data_in_leaf"])


def decision_part(tr: pd.DataFrame, feats: list[str], label: str) -> dict:
    """The state value (decision-only, default settings): out-of-fold residuals of the training rows and the
    model fitted on all of them (applied to held-out rows)."""
    d_feats = [c for c in feats if c.startswith("d_")]
    y = tr[label].to_numpy(float)
    res = y - T.oof_decision(tr, d_feats, label, T.FOLDS - 1)
    return {"res": res, "dm": T.fit(tr[d_feats], y), "d_feats": d_feats}


def fit_spot(tr, feats, dp, vname: str, s: dict) -> dict:
    keep = ~tr["refused_any"].to_numpy(bool)
    w, info = None, None
    if vname == "A+explored":
        keep &= tr["explored"].to_numpy(bool)
    else:
        w, info = T.ipw_weights(tr[keep], s["clip"])
    m = T.fit(tr.loc[keep, feats], dp["res"][keep], s["rounds"], params_of(s), weight=w)
    return {
        "model": m,
        "dm": dp["dm"],
        "d_feats": dp["d_feats"],
        "base": float(dp["res"].mean()),
        "weights": info,
        "train_rows": int(keep.sum()),
    }


def fit_adv(tr, feats, label, vname="A+ipw", s=None) -> dict:
    tr = tr[tr["chosen"] & tr[label].notna()]
    return fit_spot(tr, feats, decision_part(tr, feats, label), vname, s or DEFAULT)


def judge(fit: dict, va: pd.DataFrame, feats: list[str], label: str) -> dict:
    va = va[va["chosen"] & va[label].notna()]
    y = va[label].to_numpy(float) - fit["dm"].predict(va[fit["d_feats"]].to_numpy(np.float64))
    pred = fit["model"].predict(va[feats].to_numpy(np.float64))
    base = np.full(len(va), fit["base"])
    return {
        "rows": int(len(va)),
        "gain": round(1 - T.rmse(pred, y) / T.rmse(base, y), 4),
        "spearman": round(T.spearman(pred, y), 4),
    }


def actions(fit: dict, hold: pd.DataFrame, feats: list[str]) -> pd.DataFrame:
    """study.actions with a given fit: per holdout decision the model's argmax, the bot's pick, the drawn one."""
    va = hold.copy()
    va["score"] = fit["model"].predict(va[feats].to_numpy(np.float64))
    top = va.loc[va.groupby("decision_id")["score"].idxmax(), ["decision_id", "cand_i", "q", "score"]]
    top.columns = ["decision_id", "argmax", "q_argmax", "s_argmax"]
    bot = va[va["is_bot"]].drop_duplicates("decision_id")[["decision_id", "cand_i", "q", "score"]]
    bot.columns = ["decision_id", "bot", "q_bot", "s_bot"]
    ch = va[va["chosen"]].drop_duplicates("decision_id")
    drawn = np.where(ch["explored"] & ch["post_explore_pick"].notna(), ch["post_explore_pick"], ch["cand_i"])
    ch = ch.assign(played=drawn.astype(int))
    qd = va[["decision_id", "cand_i", "q"]].rename(columns={"cand_i": "played", "q": "q_played"})
    ch = ch.merge(qd, on=["decision_id", "played"], how="left")
    keep = ["decision_id", "game_key", "level", "explored", "refused_any", "played", "q_played", *OUTCOMES]
    h = ch[keep].rename(columns={"game_key": "game", "refused_any": "refused"})
    return h.merge(top, on="decision_id").merge(bot, on="decision_id")


def dvalue(h: pd.DataFrame, outcomes=OUTCOMES, margins=MARGINS) -> dict:
    out = {}
    for y in outcomes:
        out[y] = {}
        for m in margins:
            r = offline_eval.value(h, y, m)
            out[y][str(m)] = {
                "snips": r["snips"],
                "bot_mean": r["bot_mean"]["value"],
                "uniform": r["uniform"]["value"],
                "matches": r["matches"],
                "override": r["override_share"],
            }
    return out


def husk_share(fit: dict, hold: pd.DataFrame, feats: list[str], margin: float = 1.0) -> dict:
    """Share of decisions whose pick ends within HUSK_NEAR of a husk (f_husk_rim), per picker."""
    va = hold[hold["f_husk_rim"].notna() | hold["no_move"]].copy()
    va["score"] = fit["model"].predict(va[feats].to_numpy(np.float64))
    g = va.groupby("decision_id")
    top = va.loc[g["score"].idxmax()].set_index("decision_id")
    bot = va[va["is_bot"]].drop_duplicates("decision_id").set_index("decision_id")
    ids = top.index.intersection(bot.index)
    top, bot = top.loc[ids], bot.loc[ids]
    over = (top["score"] - bot["score"]) >= margin
    near = lambda r: (r["f_husk_rim"] <= HUSK_NEAR).fillna(False)  # noqa: E731
    va["near"] = (va["f_husk_rim"] <= HUSK_NEAR).fillna(False)
    return {
        "decisions": int(len(ids)),
        "model_m0": round(float(near(top).mean()), 4),
        f"model_m{margin:g}": round(float(np.where(over, near(top), near(bot)).mean()), 4),
        "bot": round(float(near(bot).mean()), 4),
        "uniform": round(float(va.groupby("decision_id")["near"].mean().loc[ids].mean()), 4),
    }


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def split(df: pd.DataFrame, batch: str):
    b = df[df["batch"] == batch]
    train = b.loc[~b["hold"]].drop_duplicates("game_key").sort_values("game_no")["game_key"].tolist()
    hold = set(b.loc[b["hold"], "game_key"])
    return train, hold


def five_fold(tr: pd.DataFrame, feats, label, vname, settings_list, k=5) -> list[dict]:
    """5 folds by game; the decision part is fitted once per fold and shared by every setting."""
    tr = tr[tr["chosen"] & tr[label].notna()]
    parts = T.folds_by_game(tr["game_key"].to_numpy(), k, T.SEED)
    acc = [[] for _ in settings_list]
    for vg in parts:
        va_m = tr["game_key"].isin(vg).to_numpy()
        a, b = tr[~va_m], tr[va_m]
        dp = decision_part(a, feats, label)
        for i, s in enumerate(settings_list):
            f = fit_spot(a, feats, dp, vname, s)
            acc[i].append(judge(f, b, feats, label))
        gc.collect()
    out = []
    for s, rs in zip(settings_list, acc, strict=True):
        out.append(
            {
                **s,
                "gain": round(float(np.mean([r["gain"] for r in rs])), 4),
                "spearman": round(float(np.mean([r["spearman"] for r in rs])), 4),
                "gain_sd": round(float(np.std([r["gain"] for r in rs])), 4),
            }
        )
    return out


def step_svalue(df, feats, batch) -> dict:
    train, hold = split(df, batch)
    tr = df[df["game_key"].isin(set(train))]
    ho = df[df["game_key"].isin(hold)]
    ch = df[df["chosen"]]
    out = {
        "label_stats": {
            y: {
                "mean": round(float(ch[y].mean()), 4),
                "sd": round(float(ch[y].std()), 4),
                "zero_share": round(float((ch[y] == 0).mean()), 4),
            }
            for y in ("u_value", "s_value", "mastery_swing_1", "mastery_swing_2")
        },
        "corr": {
            "s_u": round(float(ch["s_value"].corr(ch["u_value"])), 4),
            "s_ms1": round(float(ch["s_value"].corr(ch["mastery_swing_1"])), 4),
            "u_ms1": round(float(ch["u_value"].corr(ch["mastery_swing_1"])), 4),
        },
    }
    fits = {}
    for lab in ("s_value", "u_value"):
        out[lab] = {}
        for vname in VARIANTS:
            f = fit_adv(tr, feats, lab, vname)
            out[lab][vname] = {
                "holdout": judge(f, ho, feats, lab),
                "five_fold": five_fold(tr, feats, lab, vname, [DEFAULT])[0],
                "residual_sd_train": round(
                    float(np.std(f["model"].predict(tr[tr["chosen"]][feats].to_numpy(np.float64)))), 4
                ),
            }
            fits[(lab, vname)] = f
            print(lab, vname, out[lab][vname], flush=True)
            gc.collect()
    h_hold = ho
    out["offline"] = {}
    for lab in ("s_value", "u_value"):
        h = actions(fits[(lab, "A+ipw")], h_hold, feats)
        out["offline"][f"{lab}:A+ipw"] = dvalue(h)
        print("D", lab, json.dumps(out["offline"][f"{lab}:A+ipw"])[:2000], flush=True)
    out["husk"] = {lab: husk_share(fits[(lab, "A+ipw")], h_hold, feats) for lab in ("s_value", "u_value")}
    return out


def step_mixed(df, feats, batch, extra) -> dict:
    tr10, ho10 = split(df, batch)
    tr11, ho11 = split(df, extra)
    base = df[df["game_key"].isin(set(tr10))]
    x11 = df[df["game_key"].isin(set(tr11))]
    sets = {
        "010": base,
        "010+011hard": pd.concat([base, x11[x11["level"] == "hard"]]),
        "010+011all": pd.concat([base, x11]),
    }
    h10 = df[df["game_key"].isin(ho10)]
    h11 = df[df["game_key"].isin(ho11)]
    h11h = h11[h11["level"] == "hard"]
    out = {
        "seats": {b: df[(df["batch"] == b) & df["chosen"]]["level"].value_counts().to_dict() for b in (batch, extra)}
    }
    for name, tr in sets.items():
        f = fit_adv(tr, feats, "u_value")
        r = {
            "train_rows": f["train_rows"],
            "weights": f["weights"],
            "hold010": judge(f, h10, feats, "u_value"),
            "hold011_hard": judge(f, h11h, feats, "u_value"),
            "hold011_all": judge(f, h11, feats, "u_value"),
        }
        r["D010"] = dvalue(actions(f, h10, feats), ("u_value", "won"), (1.0,))
        r["D011_hard"] = dvalue(actions(f, h11h, feats), ("u_value", "won"), (1.0,))
        out[name] = r
        print(name, json.dumps(r)[:1500], flush=True)
        gc.collect()
    return out


def step_tune(df, feats, batch, extra, seats, label) -> dict:
    tr10, ho10 = split(df, batch)
    tr = df[df["game_key"].isin(set(tr10))]
    if extra is not None:
        tr11, _ = split(df, extra)
        x11 = df[df["game_key"].isin(set(tr11))]
        if seats == "hard":
            x11 = x11[x11["level"] == "hard"]
        tr = pd.concat([tr, x11])
    keys = list(GRID)
    settings = [dict(zip(keys, v, strict=True)) for v in itertools.product(*GRID.values())]
    t0 = time.time()
    grid = five_fold(tr, feats, label, "A+ipw", settings)
    best = max(grid, key=lambda r: r["gain"])
    sel = {k: best[k] for k in keys}
    f = fit_adv(tr, feats, label, "A+ipw", sel)
    d = fit_adv(tr, feats, label, "A+ipw", DEFAULT)
    out = {
        "label": label,
        "grid": sorted(grid, key=lambda r: -r["gain"]),
        "selected": sel,
        "grid_s": round(time.time() - t0),
        "hold010_selected": judge(f, df[df["game_key"].isin(ho10)], feats, label),
        "hold010_default": judge(d, df[df["game_key"].isin(ho10)], feats, label),
    }
    if extra is not None:
        _, ho11 = split(df, extra)
        h11h = df[df["game_key"].isin(ho11) & (df["level"] == "hard")]
        out["hold011_hard_selected"] = judge(f, h11h, feats, label)
        out["hold011_hard_default"] = judge(d, h11h, feats, label)
    h10 = df[df["game_key"].isin(ho10)]
    out["D010_selected"] = dvalue(actions(f, h10, feats), ("u_value", "s_value", "mastery_swing_2", "won"))
    out["D010_default"] = dvalue(actions(d, h10, feats), ("u_value", "s_value", "mastery_swing_2", "won"))
    return out


def step_export(df, feats, zero, batch, extra, seats, label, settings, dest: Path) -> dict:
    tr10, ho10 = split(df, batch)
    tr = df[df["game_key"].isin(set(tr10))]
    data = [f"{batch} train ({len(tr10)} games)"]
    if extra is not None:
        tr11, _ = split(df, extra)
        x11 = df[df["game_key"].isin(set(tr11))]
        if seats == "hard":
            x11 = x11[x11["level"] == "hard"]
        tr = pd.concat([tr, x11])
        data.append(f"{extra} train ({len(tr11)} games, {seats} seats)")
    f = fit_adv(tr, feats, label, "A+ipw", settings)
    dest.mkdir(parents=True, exist_ok=True)
    f["model"].save_model(str(dest / "model.txt"))
    meta = {"target": label, "variant": "A+ipw", "decisions": f["train_rows"]}
    T.export_lua(f["model"], feats, zero, dest / "model.lua", meta)
    sample = df[df["hold"]].sample(n=2000, random_state=T.SEED)
    T.write_parity_rows(sample, feats, zero, dest / "parity_rows.lua")
    par = T.parity(dest / "model.lua", dest / "parity_rows.lua", f["model"].predict(sample[feats].to_numpy(np.float64)))
    h10 = df[df["game_key"].isin(ho10)]
    gain = f["model"].feature_importance(importance_type="gain")
    m = {
        "label": label,
        "variant": "A+ipw",
        "settings": {**settings, "learning_rate": T.PARAMS["learning_rate"]},
        "data": data,
        "train_rows": f["train_rows"],
        "weights": f["weights"],
        "holdout": {"hold010": judge(f, h10, feats, label)},
        "D010": dvalue(actions(f, h10, feats)),
        "parity": par,
        "importance_top30": sorted(zip(feats, gain.tolist(), strict=True), key=lambda t: -t[1])[:30],
        "features": len(feats),
    }
    if extra is not None:
        _, ho11 = split(df, extra)
        m["holdout"]["hold011_hard"] = judge(f, df[df["game_key"].isin(ho11) & (df["level"] == "hard")], feats, label)
    (dest / "metrics.json").write_text(json.dumps(m, indent=2, default=str))
    if not par["ok"]:
        raise SystemExit(f"PARITY FAILED {par}")
    return m


# ---------------------------------------------------------------------------
# The pilot cross-check.
# ---------------------------------------------------------------------------


def _pilot_frame(dirs: list[Path]) -> tuple[pd.DataFrame, set[str]]:
    frames, zero = [], set()
    for d in dirs:
        df = build_table.build(d)
        zero.update(df.attrs.get("zero_default", []))
        df["batch"] = d.name
        df["game_key"] = d.name + "/" + df["game"].astype(str)
        frames.append(df)
    return T.fill_after_concat(pd.concat(frames, ignore_index=True), zero), zero


def _with_feats(df: pd.DataFrame, names: list[str], zero: set[str]) -> np.ndarray:
    cols = []
    for c in names:
        if c in df.columns:
            cols.append(pd.to_numeric(df[c], errors="coerce").to_numpy(np.float64))
        else:
            cols.append(np.zeros(len(df)) if c.startswith("d_role_") or c[2:] in zero else np.full(len(df), np.nan))
    return np.column_stack(cols)


def step_crosscheck(dirs: list[Path], model_dir: Path) -> dict:
    booster = lgb.Booster(model_file=str(model_dir / "model.txt"))
    names = booster.feature_name()
    raw, zero = _pilot_frame(dirs)
    raw["score"] = booster.predict(_with_feats(raw, names, zero))
    raw["near"] = (pd.to_numeric(raw["f_husk_rim"], errors="coerce") <= HUSK_NEAR).fillna(False)
    piloted = raw[raw["is_pilot_decision"]]
    piloted = piloted[piloted.groupby("decision_id")["chosen"].transform("sum") == 1]
    graded = imitate.add_grades(piloted).sort_values(["decision_id", "cand_i"]).reset_index(drop=True)
    out = {"games": {}, "pickers": {}}
    for m in MARGINS:
        rows = []
        for _, g in graded.groupby("decision_id", sort=False):
            s = g["score"].to_numpy(float).copy()
            rank = g["bot_rank"].fillna(1e9).to_numpy()
            b = int(np.lexsort((g["cand_i"].to_numpy(), rank))[0])
            if s.max() - s[b] < m:
                s[b] = np.inf
            rows.append(imitate.decision_metrics(g.drop(columns=["score"]), s))
        mm = pd.DataFrame(rows)
        out["pickers"][f"margin_{m:g}"] = imitate.summarise(mm)
        out["pickers"][f"margin_{m:g}"]["per_game"] = {k: imitate.summarise(x, boot=0) for k, x in mm.groupby("game")}
    # the reverse: the pilot's own pick (any source) against the bot's first answer, in the model's score
    for k, g in piloted.groupby("game_key"):
        rows = []
        for _, d in g.groupby("decision_id"):
            rank = d["bot_rank"].fillna(1e9).to_numpy()
            b = d.iloc[int(np.lexsort((d["cand_i"].to_numpy(), rank))[0])]
            p = d[d["chosen"]].iloc[0]
            rows.append(
                {
                    "diff": float(p["score"] - b["score"]),
                    "same": int(p["cand_i"]) == int(b["cand_i"]),
                    "pilot_near": bool(p["near"]),
                    "bot_near": bool(b["near"]),
                    "model_near": bool(d.loc[d["score"].idxmax(), "near"]),
                }
            )
        r = pd.DataFrame(rows)
        dif = r.loc[~r["same"], "diff"]
        out["games"][k] = {
            "pilot": g["pilot"].dropna().iloc[0] if g["pilot"].notna().any() else None,
            "decisions": int(len(r)),
            "same_as_bot": round(float(r["same"].mean()), 4),
            "mean_diff_all": round(float(r["diff"].mean()), 4),
            "mean_diff_when_differs": round(float(dif.mean()), 4) if len(dif) else None,
            "share_pilot_better": round(float((dif > 0).mean()), 4) if len(dif) else None,
            "husk_near": {
                "pilot": round(float(r["pilot_near"].mean()), 4),
                "bot": round(float(r["bot_near"].mean()), 4),
                "model_m0": round(float(r["model_near"].mean()), 4),
            },
        }
    # the plain imitation model, leave one game out
    out["imitation"] = {}
    for name, ds in (("all", dirs), ("no_haiku", [d for d in dirs if d.name != "g03"])):
        df, feats, _, _ = imitate.load(ds, None)
        mm, per_game = imitate.evaluate(df, feats, None, imitate.ROUNDS)
        out["imitation"][name] = {"overall": imitate.summarise(mm), "per_game": per_game}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--step", required=True, choices=("crosscheck", "svalue", "mixed", "tune", "export"))
    ap.add_argument("--batch", type=Path)
    ap.add_argument("--extra", type=Path, default=None)
    ap.add_argument("--extra-seats", default="hard", choices=("hard", "all"))
    ap.add_argument("--label", default="u_value")
    ap.add_argument("--settings", default=json.dumps(DEFAULT))
    ap.add_argument("--model", type=Path)
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--export-to", type=Path)
    args = ap.parse_args(argv)
    t0 = time.time()
    if args.step == "crosscheck":
        res = step_crosscheck(args.pilots, args.model)
    else:
        df, feats, zero = load(args.batch, args.extra)
        b, e = args.batch.name, args.extra.name if args.extra else None
        if args.step == "svalue":
            res = step_svalue(df, feats, b)
        elif args.step == "mixed":
            res = step_mixed(df, feats, b, e)
        elif args.step == "tune":
            res = step_tune(df, feats, b, e, args.extra_seats, args.label)
        else:
            res = step_export(
                df, feats, zero, b, e, args.extra_seats, args.label, json.loads(args.settings), args.export_to
            )
    args.out.mkdir(parents=True, exist_ok=True)
    out = {"step": args.step, "wall_s": round(time.time() - t0), "result": res}
    (args.out / f"{args.step}.json").write_text(json.dumps(out, indent=2, sort_keys=True, default=str))
    print("wall", out["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
