"""Learned policy, stage 1: train the "where does this unit end up" scorer on recorded batches.

    python scripts/policy/train.py BATCH_DIR [BATCH_DIR ...] --out MODEL_DIR

Input: batch dirs written by `bot_match.py --record` (read through build_table.py). Rows: the CHOSEN
candidate of every decision -- the only candidate with an observed outcome. Model: LightGBM regression;
its score is the expected outcome of playing that candidate. Target fixed up front: `mastery_swing_2`
(own minus enemy mastery change to the end of the next round). `mastery_swing_1` and `won` are trained
the same way and reported as secondary models; their numbers never choose the target.

Validation: 5 folds grouped BY GAME (no decision of a validation game is trained on). Per fold and mean:
RMSE against the predict-the-training-mean baseline, Spearman rank correlation, the same on the explored
rows only, and a decision-features-only model (d_* columns) to show how much of the target the
candidate's own features add.

Refuses to train when build_table's source-leak check flags a feature.

Output in MODEL_DIR: model.txt (LightGBM), model.lua (scripts/bot_match/policy.lua reads it),
metrics.json, importance.json (gain, top 30), parity_rows.lua + parity.json (the Lua evaluator against
LightGBM on real candidate rows; see --parity).
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402

TARGET = "mastery_swing_2"
SECONDARY = ("mastery_swing_1", "won")
SEED = 1
FOLDS = 5
# Small and regularised: a few hundred rows per leaf (the dice make every outcome loud), shallow trees,
# a slow learning rate and a fixed number of rounds (no early stopping: it would peek at the fold).
PARAMS = {
    "objective": "regression",
    "learning_rate": 0.03,
    "num_leaves": 15,
    "min_data_in_leaf": 200,
    "feature_fraction": 0.8,
    "bagging_fraction": 0.8,
    "bagging_freq": 1,
    "lambda_l2": 10.0,
    "seed": SEED,
    "deterministic": True,
    "force_col_wise": True,
    "num_threads": 1,
    "verbose": -1,
}
ROUNDS = 300
PARITY_ROWS = 2000
PARITY_TOL = 1e-6


def load(dirs: list[Path]) -> tuple[pd.DataFrame, set[str], dict]:
    """All candidate rows of the batches, the zero-default features, and the leak report per batch."""
    frames, zero, leaks = [], set(), {}
    for d in dirs:
        df = build_table.build(d)
        if df.empty:
            continue
        zero.update(df.attrs.get("zero_default", []))
        leak = build_table.source_leak(df)
        leaks[str(d)] = leak["flagged"]
        df["batch"] = d.name
        df["game_key"] = d.name + "/" + df["game"].astype(str)
        frames.append(df)
    if not frames:
        raise SystemExit("no decisions in " + ", ".join(map(str, dirs)))
    return fill_after_concat(pd.concat(frames, ignore_index=True), zero), zero, leaks


def fill_after_concat(df: pd.DataFrame, zero: set[str]) -> pd.DataFrame:
    """Batches carry different role tags (a column only where some unit has the tag) and, across recorder
    versions, different zero-default features: after a concat those are NaN where a batch lacked them,
    but they read 0 (exactly as policy.lua reads an absent one)."""
    for c in df.columns:
        if c.startswith("d_role_") or (c.startswith("f_") and c[2:] in zero):
            df[c] = df[c].fillna(0)
    return df


def spearman(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3:
        return float("nan")
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def rmse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sqrt(np.mean((a - b) ** 2))) if len(a) else float("nan")


def folds_by_game(games: np.ndarray, k: int, seed: int) -> list[np.ndarray]:
    uniq = np.array(sorted(set(games)))
    rng = np.random.default_rng(seed)
    rng.shuffle(uniq)
    return [set(part) for part in np.array_split(uniq, k)]


def fit(x: pd.DataFrame, y: np.ndarray, rounds: int = ROUNDS, params: dict | None = None, weight=None) -> lgb.Booster:
    ds = lgb.Dataset(
        x.to_numpy(dtype=np.float64), label=y, weight=weight, feature_name=list(x.columns), free_raw_data=False
    )
    return lgb.train(params or PARAMS, ds, num_boost_round=rounds)


# ---------------------------------------------------------------------------
# The logging policy (how a recorded candidate came to be played) and the variants.
# ---------------------------------------------------------------------------

WEIGHT_CLIP = 50.0


def batch_explore(dirs: list[Path]) -> dict[str, float]:
    """Each batch's explore P and mode, from its first game row (recorder.lua writes them)."""
    import gzip

    out = {}
    for d in dirs:
        paths = build_table.find_games(d)
        if not paths:
            continue
        opener = gzip.open if paths[0].suffix == ".gz" else open
        with opener(paths[0], "rt", encoding="utf-8") as f:
            g = json.loads(f.readline())
        out[d.name] = {"p": float(g.get("explore") or 0), "mode": g.get("explore_mode") or "grouped"}
    return out


def add_propensity(df: pd.DataFrame, explore: dict) -> pd.DataFrame:
    """Per candidate, from the recorder's own draw (recorder.lua explore_pick, mode "grouped"):
    q = the probability an EXPLORED decision plays it = 1 / (live groups) / (its group's size), where the
    live groups are the non-empty ones of no_move / offered / other; "uniform" mode: 1 / candidates.
    bot = the bot's own pick (the candidate of its first untried answer: the lowest bot_rank).
    pi = the probability the logging policy played it = P * q + (1 - P) * [bot].
    Per decision: refused (a refusal makes the played candidate's propensity unknown)."""
    df = df.copy()
    g = df.groupby("decision_id")
    size = df.groupby(["decision_id", "group"])["cand_i"].transform("size")
    live = g["group"].transform("nunique")
    n = g["cand_i"].transform("size")
    # the recorded list's own counts where build_table kept them (a dropped dead candidate was drawable)
    if "rec_group_size" in df.columns:
        size = df["rec_group_size"].fillna(size)
        live = df["rec_live_groups"].fillna(live)
        n = df["rec_n"].fillna(n)
    mode = df["batch"].map(lambda b: explore.get(b, {}).get("mode", "grouped"))
    df["q"] = np.where(mode == "uniform", 1.0 / n, 1.0 / (live * size))
    rank = df["bot_rank"].fillna(1e9)
    df["is_bot"] = rank == rank.groupby(df["decision_id"]).transform("min")
    p = df["batch"].map(lambda b: explore.get(b, {}).get("p", 0.0)).astype(float)
    df["explore_p"] = p
    df["pi"] = p * df["q"] + (1 - p) * df["is_bot"].astype(float)
    df["refused_any"] = df["post_refused"].fillna(0) > 0
    return df


def check_propensity(df: pd.DataFrame) -> dict:
    """The draw model against the batch's own DRAWS (post_explore_pick: the candidate the explore step put
    first, refused or not -- the engine refuses some drawn moves, and leaving those out would bias the
    check): the explore rate, the drawn group's share per combination of live groups (expected 1 / live),
    the drawn candidate's position inside its group (uniform: mean 0.5), and the bot-pick draw rate vs the
    mean q of the bot pick."""
    dec = df[df["chosen"]]
    ex = dec[dec["explored"]][["decision_id", "post_explore_pick"]].rename(columns={"post_explore_pick": "drawn_i"})
    drawn = df.merge(ex, on="decision_id")
    drawn = drawn[drawn["cand_i"] == drawn["drawn_i"]]
    combo = df.groupby("decision_id")["group"].agg(lambda s: "+".join(sorted(set(s))))
    out = {
        "decisions": int(len(dec)),
        "explore_rate": round(float(dec["explored"].mean()), 4),
        "explore_p": sorted(set(dec["explore_p"].round(4))),
        "explored": int(len(ex)),
        "explored_refused": int((dec["explored"] & dec["refused_any"]).sum()),
    }
    shares = {}
    for cb, g in drawn.assign(combo=drawn["decision_id"].map(combo)).groupby("combo"):
        live = cb.count("+") + 1
        counts = g["group"].value_counts()
        n = len(g)
        z = {
            k: round(float((counts.get(k, 0) - n / live) / np.sqrt(n * (1 / live) * (1 - 1 / live))), 2)
            for k in cb.split("+")
        }
        shares[cb] = {
            "decisions": n,
            "expected_share": round(1 / live, 4),
            "observed": {k: round(float(v / n), 4) for k, v in counts.items()},
            "z": z,
        }
    out["group_shares"] = shares
    pos, first, first_exp = [], 0, 0.0
    sizes = df.groupby(["decision_id", "group"])["cand_i"].apply(sorted)
    for _, r in drawn.iterrows():
        mates = sizes[(r["decision_id"], r["group"])]
        if len(mates) > 1:
            k = mates.index(r["cand_i"])
            pos.append((k + 0.5) / len(mates))
            first += k == 0
            first_exp += 1 / len(mates)
    out["within_group_position_mean"] = round(float(np.mean(pos)), 4) if pos else None
    out["within_group_position_se"] = round(float(np.std(pos) / np.sqrt(len(pos))), 4) if pos else None
    out["within_group_first"] = {"observed": int(first), "expected": round(first_exp, 1), "n": len(pos)}
    bot_q = df[df["is_bot"] & df["decision_id"].isin(set(ex["decision_id"]))]["q"]
    out["bot_pick_drawn"] = {
        "observed": round(float(drawn["is_bot"].mean()), 4),
        "predicted": round(float(bot_q.mean()), 4),
    }
    out["q_sums_to_one"] = round(float(df.groupby("decision_id")["q"].sum().round(9).eq(1).mean()), 4)
    return out


def ipw_weights(rows: pd.DataFrame, clip: float = WEIGHT_CLIP) -> tuple[np.ndarray, dict]:
    w = 1.0 / rows["pi"].to_numpy(float)
    raw_max = float(w.max())
    w = np.minimum(w, clip)
    ess = float(w.sum() ** 2 / (w**2).sum())
    return w, {
        "clip": clip,
        "max_raw": round(raw_max, 2),
        "clipped": int((1.0 / rows["pi"] > clip).sum()),
        "ess": round(ess, 1),
        "rows": int(len(w)),
    }


def variant_name(v: dict) -> str:
    parts = ["V0"] if v["target_mode"] == "raw" else ["A"]
    if v["rows"] == "explored":
        parts.append("B(explored)")
    if v["weight"] == "ipw":
        parts.append("B(ipw)")
    return "+".join(parts)


def oof_decision(data: pd.DataFrame, d_feats: list[str], target: str, k: int) -> np.ndarray:
    """Out-of-fold (by game) predictions of the decision-only model for `data`'s rows."""
    pred = np.full(len(data), np.nan)
    parts = folds_by_game(data["game_key"].to_numpy(), min(k, data["game_key"].nunique()), SEED + 1)
    for val_games in parts:
        val = data["game_key"].isin(val_games).to_numpy()
        m = fit(data.loc[~val, d_feats], data.loc[~val, target].to_numpy(float))
        pred[val] = m.predict(data.loc[val, d_feats].to_numpy(dtype=np.float64))
    return pred


def fit_variant(chosen: pd.DataFrame, feats: list[str], target: str, v: dict, rounds: int = ROUNDS) -> dict:
    """Train one variant on `chosen` (chosen candidate rows, target present). Returns
    { model, decision_model (advantage), weights info }."""
    d_feats = [c for c in feats if c.startswith("d_")]
    y = chosen[target].to_numpy(float)
    out = {"decision_model": None, "weights": None}
    if v["target_mode"] == "advantage":
        # the state value: out-of-fold by game, so no row's residual saw its own outcome
        y = y - oof_decision(chosen, d_feats, target, FOLDS - 1)
        out["decision_model"] = fit(chosen[d_feats], chosen[target].to_numpy(float))
    keep = np.ones(len(chosen), bool)
    if v["rows"] == "explored":
        keep = (chosen["explored"] & ~chosen["refused_any"]).to_numpy(bool)
    rows = chosen[keep]
    w = None
    if v["weight"] == "ipw":
        rows_ok = rows[~rows["refused_any"]]
        keep2 = (~rows["refused_any"]).to_numpy(bool)
        w, out["weights"] = ipw_weights(rows_ok)
        rows, y_k = rows_ok, y[keep][keep2]
    else:
        y_k = y[keep]
    out["model"] = fit(rows[feats], y_k, rounds, weight=w)
    out["train_rows"] = int(len(rows))
    return out


def score_variant(fitted: dict, rows: pd.DataFrame, feats: list[str]) -> np.ndarray:
    """The spot model's score (the one exported; a decision constant cannot move an argmax)."""
    return fitted["model"].predict(rows[feats].to_numpy(dtype=np.float64))


def cross_validate(df: pd.DataFrame, feats: list[str], target: str, v: dict, parts: list[set]) -> dict:
    """Validation of variant `v` by game. For an advantage variant the validation target is the outcome
    minus the decision model trained on the training games (its own residual)."""
    chosen = df[df["chosen"] & df[target].notna()]
    d_feats = [c for c in feats if c.startswith("d_")]
    per = []
    for i, val_games in enumerate(parts):
        val = chosen["game_key"].isin(val_games).to_numpy()
        tr, va = chosen[~val], chosen[val]
        f = fit_variant(tr, feats, target, v)
        y_va = va[target].to_numpy(float)
        y_tr = tr[target].to_numpy(float)
        if f["decision_model"] is not None:
            y_va = y_va - f["decision_model"].predict(va[d_feats].to_numpy(dtype=np.float64))
            y_tr = y_tr - oof_decision(tr, d_feats, target, FOLDS - 1)
        pred = score_variant(f, va, feats)
        base = np.full(len(va), y_tr.mean())
        ex = (va["explored"] & ~va["refused_any"]).to_numpy(bool)
        per.append(
            {
                "fold": i,
                "train_rows": f["train_rows"],
                "val_rows": int(len(va)),
                "rmse": rmse(pred, y_va),
                "rmse_baseline": rmse(base, y_va),
                "spearman": spearman(pred, y_va),
                "explored_rows": int(ex.sum()),
                "rmse_explored": rmse(pred[ex], y_va[ex]),
                "rmse_baseline_explored": rmse(base[ex], y_va[ex]),
                "spearman_explored": spearman(pred[ex], y_va[ex]),
            }
        )
    mean = {}
    for key in per[0]:
        if key == "fold":
            continue
        vals = [p[key] for p in per if isinstance(p[key], int | float) and not math.isnan(p[key])]
        mean[key] = round(float(np.mean(vals)), 4) if vals else None
    mean["rmse_gain_vs_baseline"] = (
        round(1 - mean["rmse"] / mean["rmse_baseline"], 4) if mean.get("rmse") and mean.get("rmse_baseline") else None
    )
    return {
        "target": target,
        "target_is": "residual" if v["target_mode"] == "advantage" else "outcome",
        "rows": int(len(chosen)),
        "folds": per,
        "mean": mean,
    }


def within_decision(df: pd.DataFrame, scores: np.ndarray) -> dict:
    """E: how much of the score varies inside a decision, and what the argmax picks (in-sample)."""
    s = pd.Series(scores, index=df.index)
    dec = df["decision_id"]
    total = float(s.var())
    within = float((s - s.groupby(dec).transform("mean")).var())
    spread = s.groupby(dec).agg(lambda x: x.max() - x.min())
    top = df.loc[s.groupby(dec).idxmax()]
    src = np.where(top["no_move"], "no_move", top["source"])
    return {
        "within_share": round(within / total, 4) if total > 0 else None,
        "spread_median": round(float(spread.median()), 4),
        "spread_p90": round(float(spread.quantile(0.9)), 4),
        "argmax_source": {k: round(float(v), 4) for k, v in pd.Series(src).value_counts(normalize=True).items()},
        "argmax_is_bot": round(float(top["is_bot"].mean()), 4),
    }


# ---------------------------------------------------------------------------
# Export to Lua (scripts/bot_match/policy.lua evaluates it).
# ---------------------------------------------------------------------------

MISSING = {"None": 0, "Zero": 1, "NaN": 2}


def lua_num(v: float) -> str:
    if v != v:
        return "(0 / 0)"
    if math.isinf(v):
        return "math.huge" if v > 0 else "-math.huge"
    return repr(float(v))


def export_lua(booster: lgb.Booster, feats: list[str], zero_default: set[str], path: Path, meta: dict) -> None:
    dump = booster.dump_model()
    names = dump["feature_names"]
    assert names == feats, "the booster's columns are the features, in order"
    trees = []
    for info in dump["tree_info"]:
        root = info["tree_structure"]
        if "leaf_value" in root and "split_index" not in root:
            trees.append({"const": root["leaf_value"]})
            continue
        nodes, leaves = [], []

        def walk(n, nodes=nodes, leaves=leaves):
            if "leaf_index" in n or ("leaf_value" in n and "split_index" not in n):
                leaves.append(n["leaf_value"])
                return -(len(leaves) - 1)  # leaf k (0-based) -> child value -k
            if n.get("decision_type") != "<=":
                raise SystemExit(f"unsupported split {n.get('decision_type')!r} (no categorical features)")
            idx = len(nodes)
            nodes.append(None)
            left = walk(n["left_child"])
            right = walk(n["right_child"])
            nodes[idx] = (
                n["split_feature"] + 1,
                n["threshold"],
                bool(n["default_left"]),
                MISSING[n["missing_type"]],
                left,
                right,
            )
            return idx + 1

        walk(root)
        trees.append(
            {
                "split": [x[0] for x in nodes],
                "threshold": [x[1] for x in nodes],
                "default_left": [x[2] for x in nodes],
                "missing": [x[3] for x in nodes],
                "left": [x[4] for x in nodes],
                "right": [x[5] for x in nodes],
                "leaf": leaves,
            }
        )
    out = ["-- Learned policy, stage 1: an exported LightGBM model (scripts/policy/train.py).", "return {"]
    out.append("    meta = { " + ", ".join(f"{k} = {json.dumps(v)}" for k, v in sorted(meta.items())) + " },")
    out.append("    features = { " + ", ".join(json.dumps(f) for f in feats) + " },")
    out.append("    zero_default = { " + ", ".join(json.dumps(z) for z in sorted(zero_default)) + " },")
    out.append("    trees = {")
    for t in trees:
        if "const" in t:
            out.append(f"        {{ const = {lua_num(t['const'])} }},")
            continue
        parts = []
        for key in ("split", "left", "right", "missing"):
            parts.append(f"{key} = {{ {', '.join(str(v) for v in t[key])} }}")
        parts.append("threshold = { " + ", ".join(lua_num(v) for v in t["threshold"]) + " }")
        parts.append("default_left = { " + ", ".join("true" if v else "false" for v in t["default_left"]) + " }")
        parts.append("leaf = { " + ", ".join(lua_num(v) for v in t["leaf"]) + " }")
        out.append("        { " + ", ".join(parts) + " },")
    out.append("    },")
    out.append("}")
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


def _meta_json_to_lua(meta: dict) -> dict:
    """Only scalars in the Lua meta (json lists would become Lua tables anyway)."""
    return {k: v for k, v in meta.items() if isinstance(v, str | int | float | bool)}


# ---------------------------------------------------------------------------
# Parity: the Lua evaluator against LightGBM on real candidate rows.
# ---------------------------------------------------------------------------


def write_parity_rows(rows: pd.DataFrame, feats: list[str], zero_default: set[str], path: Path) -> None:
    """Candidate rows as the recorder hands them to policy.lua: `f` (zero-default zeros left out) and
    `d` (role tags absent when 0), missing values absent."""
    lines = ["return {"]
    for _, r in rows.iterrows():
        f, d = [], []
        for c in feats:
            v = r[c]
            if v is None or (isinstance(v, float) and math.isnan(v)):
                continue
            k = c[2:]
            if c.startswith("f_"):
                if k in zero_default and v == 0:
                    continue
                f.append(f"[{json.dumps(k)}] = {lua_num(float(v))}")
            else:
                if k.startswith("role_") and v == 0:
                    continue
                d.append(f"[{json.dumps(k)}] = {lua_num(float(v))}")
        lines.append("    { f = { " + ", ".join(f) + " }, d = { " + ", ".join(d) + " } },")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def find_lua() -> str:
    import shutil

    for name in ("lua", "lua5.4", "lua5.3", "lua5.2"):
        hit = shutil.which(name)
        if hit:
            return hit
    raise SystemExit("no lua on PATH")


def parity(model_lua: Path, rows_lua: Path, expected: np.ndarray) -> dict:
    driver = HERE / "parity.lua"
    p = subprocess.run(
        [find_lua(), str(driver), str(ROOT), str(model_lua), str(rows_lua)],
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode != 0:
        raise SystemExit("parity driver failed: " + p.stderr[-500:])
    got = np.array([float(x) for x in p.stdout.split()])
    if len(got) != len(expected):
        raise SystemExit(f"parity: {len(got)} Lua scores for {len(expected)} rows")
    diff = np.abs(got - expected)
    return {"rows": int(len(got)), "max_abs_diff": float(diff.max()), "ok": bool(diff.max() <= PARITY_TOL)}


# ---------------------------------------------------------------------------


def prepare(dirs: list[Path]) -> tuple[pd.DataFrame, list[str], set[str], dict]:
    """Load the batches (refusing a source leak), the feature columns as floats, the logging propensities."""
    df, zero, leaks = load(dirs)
    flagged = {k: v for k, v in leaks.items() if v}
    if flagged:
        raise SystemExit(f"REFUSED: build_table's source-leak check flags {json.dumps(flagged, sort_keys=True)}")
    feats = build_table.column_groups(df)["feature_columns"]
    for c in feats:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float64)
    explore = batch_explore(dirs)
    df = add_propensity(df, explore)
    return df, feats, zero, explore


def game_folds(df: pd.DataFrame) -> list[set]:
    """The 5 folds by game every variant, and the offline evaluation, share."""
    games = df["game_key"].to_numpy()
    return folds_by_game(games, min(FOLDS, len(set(games))), SEED)


def train(
    dirs: list[Path],
    out: Path,
    rounds: int = ROUNDS,
    cv: bool = True,
    parity_rows: int = PARITY_ROWS,
    variant: dict | None = None,
    offline: bool = True,
) -> dict:
    t0 = time.time()
    v = dict(VARIANT_DEFAULT, **(variant or {}))
    df, feats, zero, explore = prepare(dirs)
    parts = game_folds(df)
    chosen = df[df["chosen"]].copy()
    metrics = {
        "batches": [str(d) for d in dirs],
        "games": int(chosen["game_key"].nunique()),
        "decisions": int(len(chosen)),
        "explored_decisions": int(chosen["explored"].sum()),
        "features": len(feats),
        "target": TARGET,
        "variant": v,
        "variant_name": variant_name(v),
        "explore": explore,
        "params": PARAMS,
        "rounds": rounds,
    }
    if cv:
        metrics["cv"] = cross_validate(df, feats, TARGET, v, parts)
        metrics["secondary"] = {t: cross_validate(df, feats, t, v, parts)["mean"] for t in SECONDARY}
    data = chosen[chosen[TARGET].notna()]
    fitted = fit_variant(data, feats, TARGET, v, rounds)
    model = fitted["model"]
    metrics["train_rows"] = fitted["train_rows"]
    if fitted["weights"]:
        metrics["weights"] = fitted["weights"]
    metrics["within_decision"] = within_decision(df, score_variant(fitted, df, feats))
    if offline:
        import offline_eval

        metrics["offline"] = offline_eval.evaluate(df, feats, v, parts)
    out.mkdir(parents=True, exist_ok=True)
    model.save_model(str(out / "model.txt"))
    gain = model.feature_importance(importance_type="gain")
    imp = sorted(zip(feats, gain.tolist(), strict=True), key=lambda t: -t[1])[:30]
    (out / "importance.json").write_text(json.dumps([{"feature": f, "gain": g} for f, g in imp], indent=2))
    meta = {
        "target": TARGET,
        "variant": metrics["variant_name"],
        "games": metrics["games"],
        "decisions": metrics["decisions"],
        "rounds": rounds,
    }
    export_lua(model, feats, zero, out / "model.lua", _meta_json_to_lua(meta))
    # parity on real candidate rows (every candidate kind, not just the chosen ones)
    sample = df.sample(n=min(parity_rows, len(df)), random_state=SEED)
    write_parity_rows(sample, feats, zero, out / "parity_rows.lua")
    expected = model.predict(sample[feats].to_numpy(dtype=np.float64))
    metrics["parity"] = parity(out / "model.lua", out / "parity_rows.lua", expected)
    metrics["wall_s"] = round(time.time() - t0, 1)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True, default=str))
    if not metrics["parity"]["ok"]:
        raise SystemExit(f"PARITY FAILED: {metrics['parity']}")
    return metrics


VARIANT_DEFAULT = {"target_mode": "raw", "rows": "chosen", "weight": "none"}


def variant_args(ap: argparse.ArgumentParser) -> None:
    ap.add_argument(
        "--target-mode",
        choices=("raw", "advantage"),
        default="raw",
        help="raw (V0): the outcome; advantage: the outcome minus an out-of-fold decision-only model",
    )
    ap.add_argument(
        "--rows",
        choices=("chosen", "explored"),
        default="chosen",
        help="chosen: every decision's played candidate; explored: only explored decisions",
    )
    ap.add_argument(
        "--weight",
        choices=("none", "ipw"),
        default="none",
        help=f"ipw: weight each played candidate by 1 / its logging propensity (clipped at {WEIGHT_CLIP})",
    )


def selftest() -> int:
    """Two batches, one with a role tag and a zero-default feature the other lacks: after the concat both
    read 0 where absent (as policy.lua reads them), an ordinary feature stays missing."""
    a = pd.DataFrame({"d_role_king": [1, 0], "f_lone": [1.0, 0.0], "f_goal_dist": [3.0, np.nan]})
    b = pd.DataFrame({"f_goal_dist": [np.nan, 2.0]})
    df = fill_after_concat(pd.concat([a, b], ignore_index=True), {"lone"})
    assert df["d_role_king"].tolist() == [1, 0, 0, 0], df["d_role_king"].tolist()
    assert df["f_lone"].tolist() == [1.0, 0.0, 0.0, 0.0]
    assert np.isnan(df["f_goal_dist"].iloc[2]) and df["f_goal_dist"].iloc[3] == 2.0
    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    if argv is None and sys.argv[1:] == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("batches", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--rounds", type=int, default=ROUNDS)
    ap.add_argument("--no-cv", action="store_true", help="skip the cross-validation (export only)")
    ap.add_argument("--no-offline", action="store_true", help="skip the offline policy value")
    variant_args(ap)
    args = ap.parse_args(argv)
    v = {"target_mode": args.target_mode, "rows": args.rows, "weight": args.weight}
    m = train(args.batches, args.out, args.rounds, cv=not args.no_cv, variant=v, offline=not args.no_offline)
    show = {k: v for k, v in m.items() if k not in ("params",)}
    if "cv" in show:
        show["cv"] = show["cv"]["mean"]
    print(json.dumps(show, indent=2, sort_keys=True, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
