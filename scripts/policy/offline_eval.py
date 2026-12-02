"""Learned policy, stage 1: the offline value of a scorer, from the recorded exploration (no games).

    python scripts/policy/offline_eval.py BATCH [BATCH ...] [--target-mode advantage] [--rows ...] [--weight ...]
(train.py and loop.py call `evaluate` too.)

On held-out games (the same 5 game folds as train.py), over the EXPLORED decisions (outcome known; a
refused draw counts as the attempt it was: the seat then fell back to the bot, as a policy seat does): the policy plays the model's argmax -- or, with a margin M, the bot's own pick unless the argmax's
score beats the bot pick's by >= M. An explored decision played candidate c with probability q(c) (the
recorder's grouped draw: 1 / live groups / group size; train.add_propensity, checked against the batch's
own picks by check_propensity). Exploration happens at random (P per decision, independent of the board),
so the explored decisions are a random sample of all decisions, and

    IPS   = mean over explored decisions of [played == policy action] * Y / q(action)
    SNIPS = sum([match] * Y / q) / sum([match] / q)

estimate the outcome of playing the policy's action ONCE at a decision (the rest of the game is the bot's,
with its own exploration). Against: the bot (mean Y of the unexplored decisions of the same games, and the
same IPS for "action = bot pick" as a check) and uniform exploration (mean Y of the explored decisions).
Bootstrap 95 % intervals resample held-out games. Y = mastery_swing_2 and won.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import train as T  # noqa: E402

MARGINS = (0.0, 1.0)  # chosen before any offline number was seen: 0, and one mastery point
OUTCOMES = ("mastery_swing_2", "won")
BOOT = 1000
SMALL = 100  # fewer matches than this: the estimate means nothing


def held_out_actions(df: pd.DataFrame, feats: list[str], v: dict, parts: list[set]) -> pd.DataFrame:
    """One row per held-out decision: game, explored, the played / argmax / bot candidates with q and
    scores, and the outcomes."""
    rows = []
    for val_games in parts:
        tr_mask = ~df["game_key"].isin(val_games)
        chosen_tr = df[tr_mask & df["chosen"] & df[T.TARGET].notna()]
        fitted = T.fit_variant(chosen_tr, feats, T.TARGET, v)
        va = df[~tr_mask].copy()
        va["score"] = T.score_variant(fitted, va, feats)
        for _did, g in va.groupby("decision_id", sort=False):
            top = g.loc[g["score"].idxmax()]
            bot = g[g["is_bot"]].iloc[0]
            played = g[g["chosen"]]
            if played.empty:
                continue
            p = played.iloc[0]
            # explored: the DRAWN candidate (a refused draw fell back to the bot: the outcome is that of
            # trying it, which is also what a policy seat does); unexplored: the bot's own pick
            drawn = (
                int(p["post_explore_pick"]) if p["explored"] and pd.notna(p["post_explore_pick"]) else int(p["cand_i"])
            )
            q_drawn = float(g.loc[g["cand_i"] == drawn, "q"].iloc[0])
            rows.append(
                {
                    "game": p["game_key"],
                    "explored": bool(p["explored"]),
                    "refused": bool(p["refused_any"]),
                    "played": drawn,
                    "q_played": q_drawn,
                    "argmax": int(top["cand_i"]),
                    "q_argmax": float(top["q"]),
                    "s_argmax": float(top["score"]),
                    "bot": int(bot["cand_i"]),
                    "q_bot": float(bot["q"]),
                    "s_bot": float(bot["score"]),
                    **{y: float(p[y]) if pd.notna(p[y]) else np.nan for y in OUTCOMES},
                }
            )
    return pd.DataFrame(rows)


def _per_game(h: pd.DataFrame, y: str, margin: float) -> pd.DataFrame:
    d = h[h[y].notna()].copy()
    over = (d["s_argmax"] - d["s_bot"]) >= margin
    d["action"] = np.where(over, d["argmax"], d["bot"])
    d["q_action"] = np.where(over, d["q_argmax"], d["q_bot"])
    ex = d["explored"]
    d["m"] = ex & (d["played"] == d["action"])
    d["w"] = np.where(d["m"], 1.0 / d["q_action"], 0.0)
    d["wy"] = d["w"] * d[y]
    d["mb"] = ex & (d["played"] == d["bot"])
    d["wb"] = np.where(d["mb"], 1.0 / d["q_bot"], 0.0)
    d["wby"] = d["wb"] * d[y]
    d["ex_y"] = np.where(ex, d[y], 0.0)
    d["un_y"] = np.where(~ex, d[y], 0.0)
    d["override"] = over & (d["argmax"] != d["bot"])
    agg = d.groupby("game").agg(
        n_ex=("explored", "sum"),
        n_un=("explored", lambda s: int((~s).sum())),
        n=("explored", "size"),
        matches=("m", "sum"),
        w=("w", "sum"),
        wy=("wy", "sum"),
        wb=("wb", "sum"),
        wby=("wby", "sum"),
        ex_y=("ex_y", "sum"),
        un_y=("un_y", "sum"),
        overrides=("override", "sum"),
    )
    return agg


def _values(a: pd.DataFrame) -> dict:
    s = a.sum()
    n_ex = s["n_ex"] or np.nan
    return {
        "ips": s["wy"] / n_ex,
        "snips": s["wy"] / s["w"] if s["w"] > 0 else np.nan,
        "bot_ips": s["wby"] / n_ex,
        "bot_mean": s["un_y"] / s["n_un"] if s["n_un"] else np.nan,
        "uniform": s["ex_y"] / n_ex,
    }


def value(h: pd.DataFrame, y: str, margin: float, boot: int = BOOT, seed: int = T.SEED) -> dict:
    a = _per_game(h, y, margin)
    point = _values(a)
    rng = np.random.default_rng(seed)
    games = a.index.to_numpy()
    samples = {k: [] for k in point}
    for _ in range(boot):
        pick = rng.choice(games, size=len(games), replace=True)
        v = _values(a.loc[pick])
        for k in samples:
            samples[k].append(v[k])
    out = {}
    for k, pt in point.items():
        arr = np.array(samples[k], float)
        arr = arr[~np.isnan(arr)]
        lo, hi = np.percentile(arr, [2.5, 97.5]) if len(arr) else (np.nan, np.nan)
        out[k] = {"value": round(float(pt), 4), "ci95": [round(float(lo), 4), round(float(hi), 4)]}
    s = a.sum()
    out["matches"] = int(s["matches"])
    out["explored_decisions"] = int(s["n_ex"])
    out["decisions"] = int(s["n"])
    out["override_share"] = round(float(s["overrides"] / s["n"]), 4) if s["n"] else None
    out["too_small"] = bool(s["matches"] < SMALL)
    return out


def evaluate(df: pd.DataFrame, feats: list[str], v: dict, parts: list[set], margins=MARGINS) -> dict:
    h = held_out_actions(df, feats, v, parts)
    res = {"margins": list(margins), "small_below": SMALL}
    for y in OUTCOMES:
        res[y] = {str(m): value(h, y, m) for m in margins}
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("batches", nargs="+", type=Path)
    T.variant_args(ap)
    ap.add_argument("--check-propensity", action="store_true", help="only check the draw model against the data")
    args = ap.parse_args(argv)
    df, feats, _, _ = T.prepare(args.batches)
    if args.check_propensity:
        print(json.dumps(T.check_propensity(df), indent=2, sort_keys=True))
        return 0
    v = {"target_mode": args.target_mode, "rows": args.rows, "weight": args.weight}
    print(json.dumps(evaluate(df, feats, v, T.game_folds(df)), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
