"""Learned policy, stage 1: which label carries a learnable per-spot signal? (no new capture)

    python scripts/policy/label_scan.py BATCH [BATCH ...] --out scan.json [--labels ...] [--bins]

For each label and each variant (A+explored, A+ipw: the advantage target, so only the within-decision
part is learned), the 5-fold-by-game validation of train.py: gain over the training-mean baseline and
Spearman, per fold and mean. --bins adds plain binned tables of the top candidate features against
unit_survived_1 on explored rows (does a feature relate to the outcome at all?).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import train as T  # noqa: E402

LABELS = (
    "unit_survived_1",
    "own_lost_1",
    "enemy_lost_1",
    "net_lost_1",
    "mastery_swing_1",
    "own_lost_2",
    "enemy_lost_2",
    "net_lost_2",
    "mastery_swing_2",
)
VARIANTS = {
    "A+explored": {"target_mode": "advantage", "rows": "explored", "weight": "none"},
    "A+ipw": {"target_mode": "advantage", "rows": "chosen", "weight": "ipw"},
}


def add_derived(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for w in (1, 2):
        df[f"net_lost_{w}"] = df[f"enemy_lost_{w}"] - df[f"own_lost_{w}"]
    for c in [c for c in df.columns if c.startswith("u_")]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def scan(df: pd.DataFrame, feats: list[str], labels, variants, parts) -> dict:
    out = {}
    for lab in labels:
        if lab not in df.columns or df.loc[df["chosen"], lab].notna().sum() < 200:
            out[lab] = {"skipped": "not in the table"}
            continue
        out[lab] = {}
        for name, v in variants.items():
            cv = T.cross_validate(df, feats, lab, v, parts)
            out[lab][name] = {
                "gain": cv["mean"]["rmse_gain_vs_baseline"],
                "spearman": cv["mean"]["spearman"],
                "spearman_explored": cv["mean"]["spearman_explored"],
                "gain_by_fold": [round(1 - f["rmse"] / f["rmse_baseline"], 4) for f in cv["folds"]],
                "spearman_by_fold": [round(f["spearman"], 4) for f in cv["folds"]],
            }
            print(lab, name, out[lab][name], flush=True)
    return out


def bins(df: pd.DataFrame, feats: list[str], label: str = "unit_survived_1", top: int = 10) -> dict:
    ex = df[df["chosen"] & df["explored"] & df[label].notna()]
    v = {"target_mode": "advantage", "rows": "explored", "weight": "none"}
    fitted = T.fit_variant(df[df["chosen"] & df[label].notna()], feats, label, v)
    gain = fitted["model"].feature_importance(importance_type="gain")
    cand = [f for f, _ in sorted(zip(feats, gain, strict=True), key=lambda t: -t[1]) if f.startswith("f_")][:top]
    out = {}
    for f in cand:
        x = ex[f]
        tab = []
        if x.notna().sum() == 0:
            continue
        try:
            q = pd.qcut(x, 5, duplicates="drop")
        except ValueError:
            q = x
        for k, g in ex.groupby(q, observed=True):
            tab.append({"bin": str(k), "n": int(len(g)), "survived": round(float(g[label].mean()), 4)})
        na = ex[x.isna()]
        if len(na):
            tab.append({"bin": "missing", "n": int(len(na)), "survived": round(float(na[label].mean()), 4)})
        out[f] = tab
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("batches", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--labels", default=",".join(LABELS))
    ap.add_argument("--bins", action="store_true")
    args = ap.parse_args(argv)
    df, feats, _, _ = T.prepare(args.batches)
    df = add_derived(df)
    res = {"games": int(df["game_key"].nunique()), "decisions": int(df["chosen"].sum())}
    res["scan"] = scan(df, feats, args.labels.split(","), VARIANTS, T.game_folds(df))
    if args.bins:
        res["bins_unit_survived_1"] = bins(df, feats)
    args.out.write_text(json.dumps(res, indent=2, sort_keys=True), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
