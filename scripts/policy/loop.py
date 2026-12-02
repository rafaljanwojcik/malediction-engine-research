"""Learned policy, stage 1: one step of the research loop (no capture inside: batches are recorded apart).

    python scripts/policy/loop.py BATCH_DIR [BATCH_DIR ...] --name step_100 [--games 40] [--seed 1]

train (scripts/policy/train.py, refuses on a source leak) -> export model.lua -> parity check (the Lua
evaluator against LightGBM; a failure stops the step) -> compare N games (scripts/policy/compare.py: policy
vs hard and hard vs hard in the same run) -> append one row to scripts/cache/policy/results.jsonl:
games and rows trained on, the validation numbers, the win rate with its interval, the noise floor, the
differ share, fallbacks, wall time. Everything of the step lands in scripts/cache/policy/models/<name>/.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import compare as compare_mod  # noqa: E402
import train as train_mod  # noqa: E402

CACHE = HERE.parent / "cache" / "policy"


def step(
    batches: list[Path],
    name: str,
    games: int,
    seed: int,
    workers: int,
    results: Path,
    models: Path,
    variant: dict | None = None,
    margin: float | None = None,
) -> dict:
    t0 = time.time()
    out = models / name
    m = train_mod.train(batches, out, variant=variant)
    cmp = {"policy": None, "control": None}
    if games > 0:
        cmp = compare_mod.compare((out / "model.lua").resolve(), out / "compare", games, seed, workers, margin=margin)
    cv = m["cv"]["mean"]
    row = {
        "name": name,
        "at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "batches": [str(b) for b in batches],
        "games_trained": m["games"],
        "rows_trained": m["decisions"],
        "explored_rows": m["explored_decisions"],
        "target": m["target"],
        "variant": m["variant_name"],
        "variant_options": m["variant"],
        "policy_margin": margin,
        "train_rows": m["train_rows"],
        "weights": m.get("weights"),
        "within_decision": m["within_decision"],
        "offline": m.get("offline"),
        "val_rmse": cv["rmse"],
        "val_rmse_baseline": cv["rmse_baseline"],
        "val_rmse_gain": cv["rmse_gain_vs_baseline"],
        "val_spearman": cv["spearman"],
        "val_spearman_explored": cv["spearman_explored"],
        "val_target_is": m["cv"]["target_is"],
        "secondary": {
            t: {"rmse_gain": v["rmse_gain_vs_baseline"], "spearman": v["spearman"]} for t, v in m["secondary"].items()
        },
        "parity_max_abs_diff": m["parity"]["max_abs_diff"],
        "compare_games": games,
        "compare_seed": seed,
        "policy": cmp["policy"],
        "noise_floor": cmp["control"],
        "wall_s": round(time.time() - t0, 1),
    }
    results.parent.mkdir(parents=True, exist_ok=True)
    with open(results, "a", encoding="utf-8") as f:
        f.write(json.dumps(row, sort_keys=True) + "\n")
    return row


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("batches", nargs="+", type=Path)
    ap.add_argument("--name", required=True)
    ap.add_argument("--games", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--results", type=Path, default=CACHE / "results.jsonl")
    ap.add_argument("--models", type=Path, default=CACHE / "models")
    ap.add_argument("--policy-margin", type=float, default=None)
    train_mod.variant_args(ap)
    args = ap.parse_args(argv)
    v = {"target_mode": args.target_mode, "rows": args.rows, "weight": args.weight}
    row = step(
        args.batches, args.name, args.games, args.seed, args.workers, args.results, args.models, v, args.policy_margin
    )
    print(json.dumps(row, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
