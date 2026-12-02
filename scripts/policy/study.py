"""Learned policy, iteration 1: one study of a recorded bot batch against a fixed holdout (lean on memory).

    python scripts/policy/study.py BATCH --holdout-last 100 --out DIR --step scan|curve|offline|ablation|export
        [--labels a,b] [--best label:variant,label:variant] [--export-to DIR]

The last --holdout-last games of the batch (by game number) are never trained on. Every number is reported on
that holdout (train on the other games, test there), and the scan also reports 5 folds by game inside the
training games. Loading is lean: only the columns the steps use, features as float32 (build_table's own
labels, one game at a time).

  scan      within-decision (advantage) predictability of each label, A+explored and A+ipw: gain over the
            training-mean baseline and Spearman, holdout and 5-fold; the top-8 features' binned table for
            u_value (explored training rows)
  curve     the holdout numbers for --best at 75 / 150 / 300 training games (the first N by game number)
  offline   the offline value D on the holdout of each --best model, outcome measured as u_value,
            mastery_swing_2 and won, margins 0 and 1 (the model's label units), with the bot's and uniform's
  ablation  the first --best on the holdout: all features / without the 12 S-iteration features /
            candidate features only (no d_*) / the top-20 by gain
  export    the first --best trained on the training games, exported (model.lua, metrics.json, parity)
"""

from __future__ import annotations

import argparse
import gc
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import curve  # noqa: E402
import label_scan  # noqa: E402
import offline_eval  # noqa: E402
import train as T  # noqa: E402

LABELS = (
    "u_value",
    "u_dealt_value",
    "u_taken_value",
    "u_died",
    "u_claim_pts",
    "u_kill_worth",
    "unit_survived_1",
    "mastery_swing_1",
    "mastery_swing_2",
)
OUTCOMES = ("u_value", "mastery_swing_2", "won")
MARGINS = (0.0, 1.0)
NEW12 = (
    "f_threat_now_max",
    "f_reach_now_n",
    "f_reach_all_n",
    "f_lone",
    "f_king_rim",
    "f_group_centre_dist",
    "f_husk_enemy_near",
    "f_husk_own_near",
    "f_hazard_path",
    "d_king_threat_now",
    "d_carriers_own",
    "d_carriers_opp",
)
KEEP = (
    "decision_id",
    "game",
    "cand_i",
    "kind",
    "no_move",
    "source",
    "group",
    "x",
    "z",
    "bot_rank",
    "chosen",
    "explored",
    "post_explore_pick",
    "post_refused",
    "u_window_complete",
    "rec_group_size",
    "rec_live_groups",
    "rec_n",
) + tuple(build_table.LABELS)


def lean_load(batch: Path) -> tuple[pd.DataFrame, list[str], set[str]]:
    frames, zero = [], set()
    for path in build_table.find_games(batch):
        got, zd = build_table.label_game(build_table.read_game(path))
        if not got:
            continue
        zero.update(zd)
        f = pd.DataFrame(got)
        cols = [c for c in f.columns if c in KEEP or c.startswith(("f_", "d_"))]
        f = f[cols]
        for c in f.columns:
            if c.startswith(("f_", "d_")) or c in ("x", "z", "bot_rank"):
                f[c] = pd.to_numeric(f[c], errors="coerce").astype(np.float32)
        frames.append(f)
    df = pd.concat(frames, ignore_index=True)
    del frames
    gc.collect()
    df = T.fill_after_concat(df, zero)
    for k in zero:
        c = f"f_{k}"
        if c not in df.columns:
            df[c] = np.float32(0)
    for c in ("no_move", "chosen", "explored"):
        df[c] = df[c].map(build_table._flag)
    df = df.copy()  # (one block per dtype: no fragmentation warnings below)
    df["game"] = df["game"].astype(str)
    df["batch"] = batch.name
    df["game_key"] = batch.name + "/" + df["game"]
    df["game_no"] = pd.to_numeric(df["game"], errors="coerce").astype(int)
    feats = sorted(c for c in df.columns if c.startswith("f_")) + sorted(c for c in df.columns if c.startswith("d_"))
    explore = T.batch_explore([batch])
    df = T.add_propensity(df, explore)
    df["net_lost_1"] = df["enemy_lost_1"] - df["own_lost_1"]
    return df, feats, zero


def split(df: pd.DataFrame, last: int) -> tuple[list[str], set[str]]:
    games = df.drop_duplicates("game_key").sort_values("game_no")["game_key"].tolist()
    return games[:-last], set(games[-last:])


def holdout(df, feats, label, vname, train_games, hold) -> dict:
    return curve.held_out(df, feats, label, label_scan.VARIANTS[vname], set(train_games), hold)


def five_fold(df, feats, label, vname, train_games) -> dict:
    tr = df[df["game_key"].isin(set(train_games))]
    parts = T.folds_by_game(tr["game_key"].to_numpy(), 5, T.SEED)
    cv = T.cross_validate(tr, feats, label, label_scan.VARIANTS[vname], parts)
    return {"gain": cv["mean"]["rmse_gain_vs_baseline"], "spearman": cv["mean"]["spearman"]}


def step_scan(df, feats, train_games, hold, labels) -> dict:
    out = {}
    for lab in labels:
        if lab not in df.columns or df.loc[df["chosen"], lab].notna().sum() < 500:
            out[lab] = {"skipped": "too few rows"}
            continue
        out[lab] = {}
        for vname in ("A+explored", "A+ipw"):
            t0 = time.time()
            h = holdout(df, feats, lab, vname, train_games, hold)
            f5 = five_fold(df, feats, lab, vname, train_games)
            out[lab][vname] = {"holdout": h, "five_fold": f5, "s": round(time.time() - t0)}
            print(lab, vname, h["gain"], h["spearman"], f5, flush=True)
            gc.collect()
    tr = df[df["game_key"].isin(set(train_games))]
    out["bins_u_value"] = binned(tr, feats, "u_value")
    return out


def binned(df, feats, label, top=8) -> dict:
    v = label_scan.VARIANTS["A+explored"]
    rows = df[df["chosen"] & df[label].notna()]
    fitted = T.fit_variant(rows, feats, label, v)
    gain = fitted["model"].feature_importance(importance_type="gain")
    cand = [f for f, _ in sorted(zip(feats, gain, strict=True), key=lambda t: -t[1])][:top]
    ex = rows[rows["explored"]]
    out = {}
    for f in cand:
        x = ex[f]
        tab = []
        try:
            q = pd.qcut(x, 5, duplicates="drop")
        except (ValueError, TypeError):
            q = x
        for k, g in ex.groupby(q, observed=True):
            tab.append({"bin": str(k), "n": int(len(g)), "mean": round(float(g[label].mean()), 3)})
        if x.isna().any():
            g = ex[x.isna()]
            tab.append({"bin": "missing", "n": int(len(g)), "mean": round(float(g[label].mean()), 3)})
        out[f] = tab
    return out


def step_curve(df, feats, train_games, hold, best) -> dict:
    out = {}
    for spec in best:
        lab, vname = spec.split(":")
        out[spec] = []
        for n in (75, 150, 300):
            r = holdout(df, feats, lab, vname, train_games[:n], hold)
            out[spec].append(r)
            print(spec, n, r, flush=True)
            gc.collect()
    return out


def actions(df, feats, label, v, train_games, hold) -> pd.DataFrame:
    """The holdout's decisions with the model's argmax, the bot's pick, the drawn candidate (vectorised)."""
    tr = df[df["game_key"].isin(set(train_games)) & df["chosen"] & df[label].notna()]
    fitted = T.fit_variant(tr, feats, label, v)
    va = df[df["game_key"].isin(hold)].copy()
    va["score"] = fitted["model"].predict(va[feats].to_numpy(np.float32))
    top = va.loc[va.groupby("decision_id")["score"].idxmax(), ["decision_id", "cand_i", "q", "score"]]
    top.columns = ["decision_id", "argmax", "q_argmax", "s_argmax"]
    bot = va[va["is_bot"]].drop_duplicates("decision_id")[["decision_id", "cand_i", "q", "score"]]
    bot.columns = ["decision_id", "bot", "q_bot", "s_bot"]
    ch = va[va["chosen"]].drop_duplicates("decision_id")
    drawn = np.where(ch["explored"] & ch["post_explore_pick"].notna(), ch["post_explore_pick"], ch["cand_i"])
    ch = ch.assign(played=drawn.astype(int))
    qd = va[["decision_id", "cand_i", "q"]].rename(columns={"cand_i": "played", "q": "q_played"})
    ch = ch.merge(qd, on=["decision_id", "played"], how="left")
    keep = ["decision_id", "game_key", "explored", "refused_any", "played", "q_played", *OUTCOMES]
    h = ch[keep].rename(columns={"game_key": "game", "refused_any": "refused"})
    h = h.merge(top, on="decision_id").merge(bot, on="decision_id")
    return h


def step_offline(df, feats, train_games, hold, best) -> dict:
    out = {}
    for spec in best:
        lab, vname = spec.split(":")
        h = actions(df, feats, lab, label_scan.VARIANTS[vname], train_games, hold)
        out[spec] = {y: {str(m): offline_eval.value(h, y, m) for m in MARGINS} for y in OUTCOMES}
        print(
            spec,
            json.dumps(
                {
                    y: {m: (r["snips"]["value"], r["bot_mean"]["value"], r["uniform"]["value"]) for m, r in d.items()}
                    for y, d in out[spec].items()
                }
            ),
            flush=True,
        )
        gc.collect()
    return out


def step_ablation(df, feats, train_games, hold, best) -> dict:
    lab, vname = best[0].split(":")
    v = label_scan.VARIANTS[vname]
    tr = df[df["game_key"].isin(set(train_games)) & df["chosen"] & df[lab].notna()]
    full = T.fit_variant(tr, feats, lab, v)
    gain = full["model"].feature_importance(importance_type="gain")
    top20 = [f for f, _ in sorted(zip(feats, gain, strict=True), key=lambda t: -t[1])][:20]
    d_feats = [c for c in feats if c.startswith("d_")]
    sets = {
        "all": feats,
        "without_new12": [c for c in feats if c not in NEW12],
        # (the decision model of the advantage target always uses d_*; only the spot model's inputs change)
        "candidate_only": [c for c in feats if c.startswith("f_")],
        "top20": top20,
    }
    out = {"label": best[0], "top20_features": top20}
    for name, fs in sets.items():
        # held_out fits the decision model on d_* of the given set: keep d_* for it, spot model on `fs`
        r = held_out_subset(df, fs, d_feats, lab, v, set(train_games), hold)
        out[name] = r
        print(name, len(fs), r, flush=True)
        gc.collect()
    return out


def held_out_subset(df, spot_feats, d_feats, label, v, train_games, hold) -> dict:
    rows = df[df["chosen"] & df[label].notna()]
    tr = rows[rows["game_key"].isin(train_games)]
    va = rows[rows["game_key"].isin(hold)]
    y_tr, y_va = tr[label].to_numpy(float), va[label].to_numpy(float)
    dm = T.fit(tr[d_feats], y_tr)
    y_va = y_va - dm.predict(va[d_feats].to_numpy(np.float64))
    y_res = y_tr - T.oof_decision(tr, d_feats, label, T.FOLDS - 1)
    keep = np.ones(len(tr), bool)
    w = None
    if v["rows"] == "explored":
        keep = (tr["explored"] & ~tr["refused_any"]).to_numpy(bool)
    if v["weight"] == "ipw":
        keep = (~tr["refused_any"]).to_numpy(bool)
        w, _ = T.ipw_weights(tr[keep])
    m = T.fit(tr.loc[keep, spot_feats], y_res[keep], weight=w)
    pred = m.predict(va[spot_feats].to_numpy(np.float64))
    base = np.full(len(va), y_res[keep].mean())
    return {
        "features": len(spot_feats),
        "gain": round(1 - T.rmse(pred, y_va) / T.rmse(base, y_va), 4),
        "spearman": round(T.spearman(pred, y_va), 4),
    }


def step_export(df, feats, zero, train_games, best, dest: Path) -> dict:
    lab, vname = best[0].split(":")
    v = label_scan.VARIANTS[vname]
    tr = df[df["game_key"].isin(set(train_games)) & df["chosen"] & df[lab].notna()]
    fitted = T.fit_variant(tr, feats, lab, v)
    dest.mkdir(parents=True, exist_ok=True)
    fitted["model"].save_model(str(dest / "model.txt"))
    meta = {"target": lab, "variant": vname, "games": len(train_games), "decisions": int(len(tr))}
    T.export_lua(fitted["model"], feats, zero, dest / "model.lua", meta)
    sample = df[df["game_key"].isin(set(train_games))].sample(n=2000, random_state=T.SEED)
    T.write_parity_rows(sample, feats, zero, dest / "parity_rows.lua")
    par = T.parity(
        dest / "model.lua", dest / "parity_rows.lua", fitted["model"].predict(sample[feats].to_numpy(np.float64))
    )
    gain = fitted["model"].feature_importance(importance_type="gain")
    imp = sorted(zip(feats, gain.tolist(), strict=True), key=lambda t: -t[1])[:30]
    m = {
        "label": lab,
        "variant": vname,
        "train_games": len(train_games),
        "train_rows": fitted["train_rows"],
        "weights": fitted["weights"],
        "parity": par,
        "importance_top30": imp,
        "features": len(feats),
    }
    (dest / "metrics.json").write_text(json.dumps(m, indent=2, default=str))
    if not par["ok"]:
        raise SystemExit(f"PARITY FAILED {par}")
    return m


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("batch", type=Path)
    ap.add_argument("--holdout-last", type=int, default=100)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--step", required=True, choices=("scan", "curve", "offline", "ablation", "export"))
    ap.add_argument("--labels", default=",".join(LABELS))
    ap.add_argument("--best", default="u_value:A+ipw,unit_survived_1:A+ipw")
    ap.add_argument("--export-to", type=Path, default=None)
    args = ap.parse_args(argv)
    t0 = time.time()
    df, feats, zero = lean_load(args.batch)
    leak = build_table.source_leak(df, zero)
    if leak["flagged"]:
        raise SystemExit(f"REFUSED: source leak {leak['flagged']}")
    train_games, hold = split(df, args.holdout_last)
    print(
        f"loaded {len(df)} rows, {len(feats)} features, {len(train_games)} training games, {len(hold)} holdout, "
        f"{df.memory_usage(deep=True).sum() / 1e6:.0f} MB",
        flush=True,
    )
    best = args.best.split(",")
    if args.step == "scan":
        res = step_scan(df, feats, train_games, hold, args.labels.split(","))
    elif args.step == "curve":
        res = step_curve(df, feats, train_games, hold, best)
    elif args.step == "offline":
        res = step_offline(df, feats, train_games, hold, best)
    elif args.step == "ablation":
        res = step_ablation(df, feats, train_games, hold, best)
    else:
        res = step_export(df, feats, zero, train_games, best, args.export_to or (args.out / "export"))
    res = {
        "step": args.step,
        "batch": str(args.batch),
        "holdout_games": sorted(hold),
        "wall_s": round(time.time() - t0),
        "result": res,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / f"{args.step}.json").write_text(json.dumps(res, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
