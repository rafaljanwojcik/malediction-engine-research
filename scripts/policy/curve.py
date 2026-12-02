"""Learned policy, stage 1: the learning curve -- does more data help, and how fast?

    python scripts/policy/curve.py --train BATCH [BATCH ...] --hold BATCH --hold-games 100
        --sizes 100,300,500 --labels unit_survived_1:A+ipw,mastery_swing_2:A+explored --out curve.json

A fixed set of --hold-games games of the --hold batch never trains (picked by seed, by game); the
training sets are the first N games of (the train batches, then the rest of the hold batch), in a fixed
order, so each size contains the smaller ones. Per label and variant: the held-out gain over the
training-mean baseline and Spearman of the within-decision part (the advantage residual), all rows and
explored rows.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import label_scan  # noqa: E402
import train as T  # noqa: E402


def held_out(df, feats, label, v, train_games, hold_games) -> dict:
    d_feats = [c for c in feats if c.startswith("d_")]
    rows = df[df["chosen"] & df[label].notna()]
    tr = rows[rows["game_key"].isin(train_games)]
    va = rows[rows["game_key"].isin(hold_games)]
    f = T.fit_variant(tr, feats, label, v)
    y_va = va[label].to_numpy(float)
    y_tr = tr[label].to_numpy(float)
    if f["decision_model"] is not None:
        y_va = y_va - f["decision_model"].predict(va[d_feats].to_numpy(dtype=np.float64))
        y_tr = y_tr - T.oof_decision(tr, d_feats, label, T.FOLDS - 1)
    pred = T.score_variant(f, va, feats)
    base = np.full(len(va), y_tr.mean())
    ex = (va["explored"] & ~va["refused_any"]).to_numpy(bool)
    return {
        "train_games": len(train_games),
        "train_rows": f["train_rows"],
        "hold_rows": int(len(va)),
        "gain": round(1 - T.rmse(pred, y_va) / T.rmse(base, y_va), 4),
        "spearman": round(T.spearman(pred, y_va), 4),
        "gain_explored": round(1 - T.rmse(pred[ex], y_va[ex]) / T.rmse(base[ex], y_va[ex]), 4),
        "spearman_explored": round(T.spearman(pred[ex], y_va[ex]), 4),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--train", nargs="+", type=Path, required=True)
    ap.add_argument("--hold", type=Path, required=True)
    ap.add_argument("--hold-games", type=int, default=100)
    ap.add_argument("--sizes", default="100,300,500")
    ap.add_argument("--labels", default="unit_survived_1:A+ipw,mastery_swing_2:A+explored")
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    df, feats, _, _ = T.prepare(list(args.train) + [args.hold])
    df = label_scan.add_derived(df)
    hold_all = sorted(df.loc[df["batch"] == args.hold.name, "game_key"].unique())
    rng = np.random.default_rng(T.SEED)
    hold = set(rng.choice(hold_all, size=min(args.hold_games, len(hold_all)), replace=False))
    order = []
    for b in args.train:
        order += sorted(df.loc[df["batch"] == b.name, "game_key"].unique())
    order += [g for g in hold_all if g not in hold]
    res = {"hold_games": len(hold), "pool_games": len(order), "curve": {}}
    for spec in args.labels.split(","):
        label, vname = spec.split(":")
        v = label_scan.VARIANTS[vname]
        res["curve"][spec] = []
        for n in [int(x) for x in args.sizes.split(",")]:
            if n > len(order):
                continue
            r = held_out(df, feats, label, v, set(order[:n]), hold)
            res["curve"][spec].append(r)
            print(spec, r, flush=True)
    args.out.write_text(json.dumps(res, indent=2, sort_keys=True), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
