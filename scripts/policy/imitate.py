"""Learned policy, stage 1: imitate a pilot -- rank the candidates of piloted decisions.

    python scripts/policy/imitate.py PLAY_DIR [PLAY_DIR ...] --out DIR [--pilot NAME] [--add-bot-negatives N]
    python scripts/policy/imitate.py --selftest

Input: play-console game dirs (each has decisions/game_0.jsonl: the harness record, `pilot` on the piloted
seat's rows). The candidates of source `pilot` (the pilot's own spot, added by the recorder when no candidate
matched) are DROPPED: they are always the chosen one and their features give them away (detectable, AUC 0.77
in the first round). The label is graded instead, fixed up front, from the pilot's destination:

    the pilot's destination  = where its move / charge resolved (post_landed), else its chosen candidate's spot
    a candidate's distance   = to that destination, same kind only (move vs charge vs shift apart; a charge
                               also by target); other kinds are never relevant
    grade                    = 3 within 0.5", 2 within 1.5", 1 within 3", else 0
    a no-move pilot answer   = grade 3 for the no-move candidate of its kind (end / attack / skill / spell /
                               other), 0 for everything else

A decision whose candidates all grade 0 is UNCOVERED: the candidate set holds nothing near what the pilot
did. It is kept for evaluation (a miss for every picker) and dropped from training; its share is reported.

Model: LightGBM lambdarank, group = decision, relevance = grade. Validation: leave one game out; model vs the
bot's first answer vs uniform random, per game and overall with a 95 % bootstrap interval by game:
  kind agreement (the pick's kind is the pilot's); for decisions where the pilot moved or charged: the pick's
  distance to the pilot's destination (mean, median, share within 1.5" and 3"); top-1 / top-3 with grade >= 2;
  NDCG (gain 2^grade - 1, the whole list).
Leak and artefact checks: source / post_* / pilot* are never features; a features-only classifier (no
decision context: f_* columns only), cross-validated by game, telling the grade-3 candidate from the other
candidates of the pilot's kind in the same decision (overall, and among offered candidates only); and per game
the share of pilot answers that are an exact match of an offered candidate (the pilot used the bot's list:
that much of the data copies the bot).

--add-bot-negatives N (off by default): N bot-seat decisions of the same games join TRAINING only, the bot's
played candidate graded 1 and the rest 0 -- extra groups of what the bot would do, never evaluated.

Output: model.txt, model.lua (train.py's export; `--a-policy` plays it), metrics.json.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import train as T  # noqa: E402

PARAMS = {
    "objective": "lambdarank",
    "metric": "ndcg",
    "learning_rate": 0.05,
    "num_leaves": 15,
    "min_data_in_leaf": 20,
    "feature_fraction": 0.8,
    "lambda_l2": 1.0,
    "seed": T.SEED,
    "deterministic": True,
    "force_col_wise": True,
    "num_threads": 1,
    "verbose": -1,
}
ROUNDS = 200
GRADES = ((0.5, 3), (1.5, 2), (3.0, 1))
BOOT = 1000
NO_MOVE_KINDS = ("end", "attack", "skill", "spell", "other")


def grade_of(dist: float) -> int:
    for lim, g in GRADES:
        if dist <= lim:
            return g
    return 0


def pilot_targets(df: pd.DataFrame) -> pd.DataFrame:
    """Per piloted decision: the pilot's kind, charge target, destination and whether it copied an offered
    candidate exactly (pilot_match "exact" on an offered candidate)."""
    ch = df[df["chosen"]].copy()
    lx = ch["post_landed_x"] if "post_landed_x" in ch else pd.Series(np.nan, index=ch.index)
    lz = ch["post_landed_z"] if "post_landed_z" in ch else pd.Series(np.nan, index=ch.index)
    ch["p_x"] = np.where(lx.notna() & ~ch["no_move"], lx, ch["x"])
    ch["p_z"] = np.where(lz.notna() & ~ch["no_move"], lz, ch["z"])
    ch["p_kind"] = ch["kind"]
    ch["p_target"] = ch["target"]
    ch["p_no_move"] = ch["no_move"]
    ch["p_copied_bot"] = (ch["pilot_match"] == "exact") & (ch["source"] == "offered")
    return ch[["decision_id", "p_x", "p_z", "p_kind", "p_target", "p_no_move", "p_copied_bot"]]


def add_grades(df: pd.DataFrame) -> pd.DataFrame:
    """Drop pilot-source candidates and grade the rest against the pilot's answer."""
    tg = pilot_targets(df)
    out = df[df["source"] != "pilot"].merge(tg, on="decision_id", how="inner")
    dist = np.hypot(out["x"] - out["p_x"], out["z"] - out["p_z"])  # TTS units = inches (Config.SCALE_FACTOR 1)
    same = (out["kind"] == out["p_kind"]) & (
        (out["kind"] != "charge") | (out["target"].astype(str) == out["p_target"].astype(str))
    )
    out["dist_to_pilot"] = dist
    g_move = np.where(same & ~out["p_no_move"], [grade_of(d) for d in dist], 0)
    g_nm = np.where(out["p_no_move"] & (out["kind"] == out["p_kind"]), 3, 0)
    out["grade"] = np.where(out["p_no_move"], g_nm, g_move).astype(int)
    out["covered"] = out.groupby("decision_id")["grade"].transform("max") >= 1
    return out


def load(dirs: list[Path], pilot: str | None, bot_negatives: int = 0):
    frames, zero = [], set()
    for d in dirs:
        df = build_table.build(d)
        if df.empty:
            continue
        zero.update(df.attrs.get("zero_default", []))
        df["batch"] = d.name if d.name != "decisions" else d.parent.name
        df["game_key"] = df["batch"] + "/" + df["game"].astype(str)
        frames.append(df)
    if not frames:
        raise SystemExit("no decisions")
    df = T.fill_after_concat(pd.concat(frames, ignore_index=True), zero)
    feats = build_table.column_groups(df)["feature_columns"]
    for c in feats:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float64)
    piloted = df[df["is_pilot_decision"]]
    if pilot:
        piloted = piloted[piloted["pilot"] == pilot]
    piloted = piloted[piloted.groupby("decision_id")["chosen"].transform("sum") == 1]
    graded = add_grades(piloted)
    extra = None
    if bot_negatives > 0:
        bots = df[~df["is_pilot_decision"]]
        bots = bots[bots["game_key"].isin(set(graded["game_key"]))]
        ids = sorted(bots["decision_id"].unique())
        rng = np.random.default_rng(T.SEED)
        pick = set(rng.choice(ids, size=min(bot_negatives, len(ids)), replace=False)) if ids else set()
        extra = bots[bots["decision_id"].isin(pick)].copy()
        extra["grade"] = extra["chosen"].astype(int)
        extra["covered"] = True
    return graded.sort_values(["decision_id", "cand_i"]).reset_index(drop=True), feats, zero, extra


def fit_rank(df: pd.DataFrame, feats: list[str], rounds: int = ROUNDS) -> lgb.Booster:
    df = df.sort_values(["decision_id", "cand_i"])
    groups = df.groupby("decision_id", sort=False).size().to_numpy()
    ds = lgb.Dataset(df[feats].to_numpy(np.float64), label=df["grade"].to_numpy(), group=groups, feature_name=feats)
    return lgb.train(PARAMS, ds, num_boost_round=rounds)


def _dcg(gains: np.ndarray) -> float:
    return float(sum(g / math.log2(i + 2) for i, g in enumerate(gains)))


def decision_metrics(g: pd.DataFrame, score: np.ndarray) -> dict:
    """One decision: the three pickers' numbers."""
    g = g.assign(score=score)
    gains = (2 ** g["grade"].to_numpy()) - 1
    ideal = _dcg(np.sort(gains)[::-1])
    n = len(g)
    p_kind, moved = g["p_kind"].iloc[0], not bool(g["p_no_move"].iloc[0])
    from_x, from_z = g["from_x"].iloc[0], g["from_z"].iloc[0]
    px, pz = g["p_x"].iloc[0], g["p_z"].iloc[0]

    def pos_dist(r):
        if r["no_move"]:
            return math.hypot(from_x - px, from_z - pz)
        return math.hypot(r["x"] - px, r["z"] - pz)

    dists = np.array([pos_dist(r) for _, r in g.iterrows()])
    hit2 = g["grade"].to_numpy() >= 2
    model_order = np.argsort(-g["score"].to_numpy(), kind="stable")
    bot_rank = g["bot_rank"].fillna(1e9).to_numpy()
    bot_order = np.lexsort((g["cand_i"].to_numpy(), bot_rank))
    k2 = int(hit2.sum())

    def picker(order):
        top = order[0]
        return {
            "kind": float(g["kind"].iloc[top] == p_kind),
            "dist": float(dists[top]) if moved else np.nan,
            "top1": float(hit2[top]),
            "top3": float(hit2[order[:3]].any()),
            "ndcg": _dcg(gains[order]) / ideal if ideal > 0 else 0.0,
        }

    uni_top3 = 1.0 - (math.comb(n - k2, min(3, n)) / math.comb(n, min(3, n))) if n else 0.0
    disc = sum(1 / math.log2(i + 2) for i in range(n)) / n
    uni = {
        "kind": float((g["kind"] == p_kind).mean()),
        "dist": float(dists.mean()) if moved else np.nan,
        "top1": float(hit2.mean()),
        "top3": uni_top3,
        "ndcg": (gains.sum() * disc) / ideal if ideal > 0 else 0.0,
        # uniform's within-1.5" / 3" shares are the expected shares over its candidates
        "w15": float((dists <= 1.5).mean()) if moved else np.nan,
        "w3": float((dists <= 3).mean()) if moved else np.nan,
    }
    out = {
        "game": g["game_key"].iloc[0],
        "covered": bool(g["covered"].iloc[0]),
        "moved": moved,
        "n": n,
        "copied_bot": bool(g["p_copied_bot"].iloc[0]),
    }
    for name, d in (("model", picker(model_order)), ("bot", picker(bot_order)), ("uniform", uni)):
        for k, v in d.items():
            out[f"{name}_{k}"] = v
        if name != "uniform":
            out[f"{name}_w15"] = float(d["dist"] <= 1.5) if moved else np.nan
            out[f"{name}_w3"] = float(d["dist"] <= 3) if moved else np.nan
    return out


METRICS = ("kind", "top1", "top3", "ndcg", "dist", "w15", "w3")


def summarise(m: pd.DataFrame, boot: int = BOOT) -> dict:
    out = {
        "decisions": int(len(m)),
        "uncovered_share": round(float((~m["covered"]).mean()), 4),
        "moved_decisions": int(m["moved"].sum()),
    }
    rng = np.random.default_rng(T.SEED)
    games = m["game"].unique()
    by_game = {g: m[m["game"] == g] for g in games}
    for who in ("model", "bot", "uniform"):
        for k in METRICS:
            col = f"{who}_{k}"
            val = m[col].dropna()
            out[col] = round(float(val.mean()), 4) if len(val) else None
            if boot and len(games) > 1:
                bs = []
                for _ in range(boot):
                    pick = rng.choice(games, size=len(games), replace=True)
                    v = pd.concat([by_game[x][col] for x in pick]).dropna()
                    if len(v):
                        bs.append(v.mean())
                if bs:
                    out[col + "_ci95"] = [
                        round(float(np.percentile(bs, 2.5)), 4),
                        round(float(np.percentile(bs, 97.5)), 4),
                    ]
        d = m[f"{who}_dist"].dropna()
        out[f"{who}_dist_median"] = round(float(d.median()), 4) if len(d) else None
    return out


def _auc(y: np.ndarray, p: np.ndarray) -> float | None:
    pos, neg = p[y == 1], p[y == 0]
    if len(pos) == 0 or len(neg) == 0:
        return None
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


def separability(df: pd.DataFrame, feats: list[str], offered_only: bool = False) -> dict:
    """Features-only (f_*, no decision context) classifier, by game: the grade-3 candidate vs the other
    candidates of the pilot's kind in the same decision."""
    f_only = [c for c in feats if c.startswith("f_")]
    d = df[(df["kind"] == df["p_kind"]) & df["covered"]]
    if offered_only:
        d = d[d["source"] == "offered"]
    d = d[d.groupby("decision_id")["grade"].transform(lambda s: (s == 3).any() and (s < 3).any())]
    y = (d["grade"] == 3).astype(int).to_numpy()
    if y.sum() < 5 or d["game_key"].nunique() < 2:
        return {"positives": int(y.sum()), "auc": None, "note": "too few"}
    pred = np.full(len(d), np.nan)
    p = dict(PARAMS, objective="binary", metric="auc")
    for g in d["game_key"].unique():
        te = (d["game_key"] == g).to_numpy()
        if y[~te].sum() in (0, (~te).sum()):
            continue
        m = lgb.train(p, lgb.Dataset(d.loc[~te, f_only].to_numpy(np.float64), label=y[~te]), num_boost_round=100)
        pred[te] = m.predict(d.loc[te, f_only].to_numpy(np.float64))
    ok = ~np.isnan(pred)
    auc = _auc(y[ok], pred[ok])
    return {"positives": int(y.sum()), "rows": int(len(d)), "auc": round(auc, 4) if auc is not None else None}


def evaluate(df: pd.DataFrame, feats: list[str], extra: pd.DataFrame | None, rounds: int, boot: int = BOOT):
    games = sorted(df["game_key"].unique())
    rows = []
    for g in games:
        te = df["game_key"] == g
        tr = df[~te & df["covered"]]
        if extra is not None:
            tr = pd.concat([tr, extra[extra["game_key"] != g]], ignore_index=True)
        if tr.empty:
            continue
        model = fit_rank(tr, feats, rounds)
        held = df[te]
        sc = model.predict(held[feats].to_numpy(np.float64))
        held = held.assign(_s=sc)
        for _, grp in held.groupby("decision_id", sort=False):
            rows.append(decision_metrics(grp.drop(columns="_s"), grp["_s"].to_numpy()))
    m = pd.DataFrame(rows)
    per_game = {g: summarise(m[m["game"] == g], boot=0) for g in m["game"].unique()} if len(m) else {}
    return m, per_game


def run(dirs: list[Path], out: Path, pilot: str | None, rounds: int, bot_negatives: int, boot: int = BOOT) -> dict:
    df, feats, zero, extra = load(dirs, pilot, bot_negatives)
    banned = [c for c in feats if "source" in c or c.startswith(("post_", "pilot"))]
    assert not banned, banned
    m, per_game = evaluate(df, feats, extra, rounds, boot)
    dec = df.drop_duplicates("decision_id")
    metrics = {
        "dirs": [str(d) for d in dirs],
        "pilot": pilot,
        "games": int(df["game_key"].nunique()),
        "decisions": int(len(dec)),
        "candidates": int(len(df)),
        "features": len(feats),
        "grades": GRADES,
        "uncovered_share": round(float((~dec["covered"]).mean()), 4),
        "copied_bot_share": {g: round(float(x["p_copied_bot"].mean()), 4) for g, x in dec.groupby("game_key")},
        "separability": {"all": separability(df, feats), "offered_only": separability(df, feats, True)},
        "bot_negatives": bot_negatives,
        "overall": summarise(m, boot) if len(m) else None,
        "per_game": per_game,
        "params": PARAMS,
        "rounds": rounds,
    }
    train_rows = df[df["covered"]]
    if extra is not None:
        train_rows = pd.concat([train_rows, extra], ignore_index=True)
    model = fit_rank(train_rows, feats, rounds)
    out.mkdir(parents=True, exist_ok=True)
    model.save_model(str(out / "model.txt"))
    meta = {"target": "imitate", "pilot": pilot or "all", "decisions": metrics["decisions"]}
    T.export_lua(model, feats, zero, out / "model.lua", meta)
    sample = df.sample(n=min(2000, len(df)), random_state=T.SEED)
    T.write_parity_rows(sample, feats, zero, out / "parity_rows.lua")
    metrics["parity"] = T.parity(
        out / "model.lua", out / "parity_rows.lua", model.predict(sample[feats].to_numpy(np.float64))
    )
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2, sort_keys=True, default=str))
    if not metrics["parity"]["ok"]:
        raise SystemExit(f"PARITY FAILED: {metrics['parity']}")
    return metrics


# ---------------------------------------------------------------------------
# Self-check (synthetic, no Lua): grades, coverage, the pilot source dropped, the pickers' numbers.
# ---------------------------------------------------------------------------


def selftest() -> int:
    base = {
        "decision_id": "d1",
        "game_key": "g/0",
        "from_x": 0.0,
        "from_z": 0.0,
        "bot_rank": np.nan,
        "target": None,
        "no_move": False,
        "pilot_match": None,
        "post_landed_x": np.nan,
        "post_landed_z": np.nan,
        "chosen": False,
    }
    rows = [
        # the pilot moved to (5, 0) (its own spot, added by the recorder)
        dict(base, cand_i=1, kind="move", source="offered", x=5.3, z=0.0, bot_rank=2),  # 0.3"  -> 3
        dict(base, cand_i=2, kind="move", source="wide", x=6.0, z=0.0),  # 1.0"  -> 2
        dict(base, cand_i=3, kind="move", source="raw", x=7.5, z=0.0),  # 2.5"  -> 1
        dict(base, cand_i=4, kind="move", source="wide", x=9.0, z=0.0),  # 4.0"  -> 0
        dict(base, cand_i=5, kind="charge", source="offered", x=5.0, z=0.0, target="e1", bot_rank=1),  # kind
        dict(base, cand_i=6, kind="end", source="offered", x=0.0, z=0.0, no_move=True, bot_rank=3),
        dict(
            base,
            cand_i=7,
            kind="move",
            source="pilot",
            x=5.0,
            z=0.0,
            chosen=True,
            post_landed_x=5.0,
            post_landed_z=0.0,
            pilot_match="added",
        ),
        # d2: the pilot ended its activation
        dict(base, decision_id="d2", cand_i=1, kind="move", source="offered", x=1.0, z=1.0, bot_rank=1),
        dict(
            base,
            decision_id="d2",
            cand_i=2,
            kind="end",
            source="offered",
            x=0.0,
            z=0.0,
            no_move=True,
            bot_rank=2,
            chosen=True,
            pilot_match="exact",
        ),
        # d3: the pilot charged e2, the only charge candidate is at e1: uncovered
        dict(base, decision_id="d3", cand_i=1, kind="charge", source="offered", x=3.0, z=0.0, target="e1", bot_rank=1),
        dict(
            base,
            decision_id="d3",
            cand_i=2,
            kind="charge",
            source="pilot",
            x=3.0,
            z=0.1,
            target="e2",
            chosen=True,
            pilot_match="added",
        ),
    ]
    df = add_grades(pd.DataFrame(rows))
    d1 = df[df["decision_id"] == "d1"].set_index("cand_i")["grade"].to_dict()
    assert d1 == {1: 3, 2: 2, 3: 1, 4: 0, 5: 0, 6: 0}, d1
    assert "pilot" not in set(df["source"]), "pilot-source candidates are dropped"
    d2 = df[df["decision_id"] == "d2"].set_index("cand_i")["grade"].to_dict()
    assert d2 == {1: 0, 2: 3}, d2
    cov = df.drop_duplicates("decision_id").set_index("decision_id")["covered"].to_dict()
    assert cov == {"d1": True, "d2": True, "d3": False}, cov
    g1 = df[df["decision_id"] == "d1"].sort_values("cand_i")
    # a model that prefers candidate 2, then 1: top-1 grade 2, distance 1"
    m = decision_metrics(g1, np.array([0.5, 0.9, 0.1, 0.0, 0.0, 0.0]))
    assert m["model_top1"] == 1.0 and m["model_kind"] == 1.0 and abs(m["model_dist"] - 1.0) < 1e-9
    # the bot's first answer is the charge (bot_rank 1): wrong kind, 0" away, grade 0
    assert m["bot_kind"] == 0.0 and m["bot_top1"] == 0.0 and m["bot_top3"] == 1.0
    assert abs(m["uniform_top1"] - 2 / 6) < 1e-9 and abs(m["uniform_kind"] - 4 / 6) < 1e-9
    ideal = (7 / math.log2(2)) + (3 / math.log2(3)) + (1 / math.log2(4))
    assert abs(m["model_ndcg"] - ((3 / math.log2(2) + 7 / math.log2(3) + 1 / math.log2(4)) / ideal)) < 1e-9
    m2 = decision_metrics(df[df["decision_id"] == "d2"].sort_values("cand_i"), np.array([0.0, 1.0]))
    assert m2["model_top1"] == 1.0 and np.isnan(m2["model_dist"]) and m2["bot_top1"] == 0.0
    assert grade_of(0.5) == 3 and grade_of(1.5) == 2 and grade_of(3.0) == 1 and grade_of(3.01) == 0
    print("selftest OK")
    return 0


def main(argv: list[str] | None = None) -> int:
    if argv is None and sys.argv[1:] == ["--selftest"]:
        return selftest()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("dirs", nargs="+", type=Path, help="play-console game dirs (each with decisions/game_0.jsonl)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--pilot", default=None, help="only this pilot's decisions")
    ap.add_argument("--rounds", type=int, default=ROUNDS)
    ap.add_argument("--add-bot-negatives", dest="bot_negatives", type=int, default=0)
    ap.add_argument("--boot", type=int, default=BOOT)
    args = ap.parse_args(argv)
    metrics = run(args.dirs, args.out, args.pilot, args.rounds, args.bot_negatives, args.boot)
    print(json.dumps({k: v for k, v in metrics.items() if k not in ("params", "per_game")}, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
