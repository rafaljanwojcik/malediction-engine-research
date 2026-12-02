"""Learned policy, study 10: does imitation of the agent pilots still improve with more games?

    python scripts/policy/study10.py [--splits 20] [--hold 5] [--out scripts/cache/policy/study10]

Data: the archived agent games (scripts/cache/agent_games_full/games/gNN/decisions), imitate.py's graded rows
(the pilot's own added spot dropped, grade >= 2 = a hit). Main subset: the IN-SCOPE menus (at least one move,
charge or shift candidate), recorded the same way in every game; the `pilot_all` menus (no mover, 0 AP) exist
only from g23 on and are scored separately. Features: the f_* / d_* columns plus activation context (earlier
menus of the same activation, in-scope menus only); never bot_rank, source or post_*.

Pickers. Kind: a binary LightGBM over (decision, available kind) rows, normalised within the decision; the
majority prior (training kind shares over the available kinds); the Hard bot's first answer's kind (for log
loss: its kind gets the training share of agreement, the rest by the prior). Exact candidate: a lambdarank over
all candidates; two-stage (log p(kind) + within-kind lambdarank log-softmax); the bot's order; the prior's
order (kinds by prior, the bot's order inside); uniform (analytic).

Steps: the learning curve (random splits by game: --hold test games, nested training sets of 4..all of the
rest), leave-one-game-out per game (outcome / pilot model groups; pilot_all kind accuracy), and composition
draws (train on 6 winners vs 6 losers; 8 opus vs 8 sonnet games) on the same held-out games.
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
import imitate  # noqa: E402

GAMES = HERE.parent / "cache" / "agent_games_full" / "games"
OUT = HERE.parent / "cache" / "policy" / "study10"
KINDS = ("move", "charge", "shift", "end", "attack", "skill", "spell", "other")
MOVEISH = ("move", "charge", "shift")
CTX = ["d_menu_idx", "d_moved_before", "d_attacked_before"]
KIND_PARAMS = dict(imitate.PARAMS, objective="binary", metric="binary_logloss", num_leaves=7, min_data_in_leaf=30)
KIND_PARAMS["lambda_l2"] = 10.0
KIND_ROUNDS = 150
SIZES = (4, 8, 12, 16, 20)
EPS = 1e-4
METRICS = (
    "kind_acc_model",
    "kind_acc_major",
    "kind_acc_bot",
    "kind_acc_rank",
    "kind_ll_model",
    "kind_ll_major",
    "kind_ll_bot",
    "top1_two",
    "top1_rank",
    "top1_bot",
    "top1_prior",
    "top1_uni",
    "top3_two",
    "top3_rank",
    "top3_bot",
    "top3_prior",
    "top3_uni",
)


# ---------------------------------------------------------------------------
# Loading.
# ---------------------------------------------------------------------------


def add_context(df: pd.DataFrame) -> pd.DataFrame:
    """CTX per decision from the earlier recorded menus of its activation (game, seat, round, unit)."""
    dec = df.drop_duplicates("decision_id")[["decision_id", "g", "seat", "round", "unit", "menu_seq", "p_kind"]]
    dec = dec.assign(act=dec["g"] + "|" + dec["seat"].astype(str) + "|" + dec["round"].astype(str) + "|")
    dec["act"] = dec["act"] + dec["unit"].astype(str)
    dec = dec.sort_values(["act", "menu_seq"])
    mv = dec["p_kind"].isin(MOVEISH).astype(int)
    at = (dec["p_kind"] == "attack").astype(int)
    dec["d_menu_idx"] = dec.groupby("act").cumcount().astype(float)
    dec["d_moved_before"] = (mv.groupby(dec["act"]).cumsum() - mv).clip(upper=1).astype(float)
    dec["d_attacked_before"] = (at.groupby(dec["act"]).cumsum() - at).clip(upper=1).astype(float)
    m = dec.set_index("decision_id")
    for c in CTX:
        df[c] = df["decision_id"].map(m[c])
    return df


def load() -> tuple[pd.DataFrame, list[str], pd.DataFrame]:
    dirs = sorted(p for p in GAMES.iterdir() if p.is_dir())
    df, feats, _, _ = imitate.load(dirs, None)
    df["g"] = df["batch"].astype(str)
    df["in_scope"] = df["scope"].fillna("") != "pilot_all"
    rank = df["bot_rank"].fillna(1e9)
    first = df.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    first = first[first["_r"] < 1e9].set_index("decision_id")["kind"]
    df["bot_kind"] = df["decision_id"].map(first)
    # context: in-scope menus see only in-scope menus (as every old game recorded); pilot_all menus see all
    ins = add_context(df[df["in_scope"]].copy())
    alls = add_context(df.copy())
    for c in CTX:
        df[c] = np.where(df["in_scope"], df.index.map(ins[c]), alls[c])
    meta = []
    for d in dirs:
        rows = [json.loads(x) for x in (d / "decisions" / "game_0.jsonl").open(encoding="utf-8")]
        res = next((r for r in rows if r.get("kind") == "result"), {}) or {}
        pil = df.loc[df["g"] == d.name, ["seat", "pilot"]].drop_duplicates()
        seat, pilot = pil.iloc[0]["seat"], pil.iloc[0]["pilot"]
        won = None if res.get("winner") is None else int(res.get("winner") == seat)
        meta.append({"g": d.name, "pilot": pilot, "seat": seat, "won": won, "outcome": res.get("outcome")})
    meta = pd.DataFrame(meta).set_index("g")
    feats = list(feats) + CTX
    return df.sort_values(["decision_id", "cand_i"]).reset_index(drop=True), feats, meta


# ---------------------------------------------------------------------------
# Models and pickers.
# ---------------------------------------------------------------------------


def kind_table(df: pd.DataFrame, feats: list[str]) -> tuple[pd.DataFrame, list[str]]:
    """One row per (decision, available kind): decision features, kind one-hot, count, per-kind max of f_*."""
    fcols = [c for c in feats if c.startswith("f_")]
    dcols = [c for c in feats if c.startswith("d_")]
    g = df.groupby(["decision_id", "kind"], sort=False)
    agg = g[fcols].max()
    agg.columns = ["k_max_" + c for c in fcols]
    agg["k_n"] = g.size()
    agg = agg.reset_index()
    dec = df.drop_duplicates("decision_id").set_index("decision_id")
    rows = agg.join(dec[dcols + ["g", "p_kind", "bot_kind"]], on="decision_id")
    for k in KINDS:
        rows["k_is_" + k] = (rows["kind"] == k).astype(float)
    rows["y"] = (rows["kind"] == rows["p_kind"]).astype(int)
    cols = dcols + ["k_is_" + k for k in KINDS] + ["k_n"] + list(agg.columns[2:-1])
    return rows, cols


def fit_kind(rows: pd.DataFrame, cols: list[str]) -> lgb.Booster:
    ds = lgb.Dataset(rows[cols].to_numpy(np.float64), label=rows["y"].to_numpy())
    return lgb.train(KIND_PARAMS, ds, num_boost_round=KIND_ROUNDS)


def norm(s: pd.Series, by: pd.Series) -> pd.Series:
    return s / s.groupby(by).transform("sum")


def order_pos(df: pd.DataFrame, keys: list[str], ascending: list[bool]) -> pd.Series:
    d = df.sort_values(["decision_id", *keys, "cand_i"], ascending=[True, *ascending, True])
    return d.groupby("decision_id", sort=False).cumcount().reindex(df.index)


def fit_eval(tr: pd.DataFrame, te: pd.DataFrame, feats: list[str], cand: bool = True) -> pd.DataFrame:
    """Train every picker on tr (decisions of the training games), score te; one row per test decision."""
    tdec = tr.drop_duplicates("decision_id")
    cnt = tdec["p_kind"].value_counts()
    prior = {k: (cnt.get(k, 0) + 1.0) / (len(tdec) + len(KINDS)) for k in KINDS}
    hb = tdec[tdec["bot_kind"].notna()]
    a = float((hb["p_kind"] == hb["bot_kind"]).mean())
    krows_tr, kcols = kind_table(tr, feats)
    krows, _ = kind_table(te, feats)
    km = fit_kind(krows_tr, kcols)
    krows["pm"] = norm(
        pd.Series(km.predict(krows[kcols].to_numpy(np.float64)), index=krows.index), krows["decision_id"]
    )
    krows["pp"] = norm(krows["kind"].map(prior), krows["decision_id"])
    isb = krows["kind"] == krows["bot_kind"]
    has_b = isb.groupby(krows["decision_id"]).transform("any")
    rest = krows["pp"].where(~isb, 0.0)
    rest_sum = rest.groupby(krows["decision_id"]).transform("sum")
    nk = krows.groupby("decision_id")["kind"].transform("size")
    pb = np.where(isb, a, (1 - a) * rest / rest_sum.replace(0, np.nan))
    krows["pb"] = np.where(nk == 1, 1.0, np.where(has_b, pb, krows["pp"]))
    out = pd.DataFrame(index=pd.Index(te["decision_id"].unique(), name="decision_id"))
    tdx = te.drop_duplicates("decision_id").set_index("decision_id")
    out["g"] = tdx["g"]
    out["p_kind"] = tdx["p_kind"]
    out["kind_covered"] = krows.groupby("decision_id")["y"].max().astype(bool)
    for col, name in (("pm", "model"), ("pp", "major")):
        top = krows.loc[krows.groupby("decision_id")[col].idxmax()].set_index("decision_id")
        out[f"kind_acc_{name}"] = top["y"].astype(float)
    out["kind_acc_bot"] = (tdx["bot_kind"] == tdx["p_kind"]).astype(float)
    true = krows[krows["y"] == 1].set_index("decision_id")
    for col, name in (("pm", "model"), ("pp", "major"), ("pb", "bot")):
        out[f"kind_ll_{name}"] = -np.log(true[col].clip(lower=EPS, upper=1.0)).reindex(out.index)
    if not cand:
        return out.reset_index()
    # exact candidate
    cov = tr[tr["covered"]]
    rk = imitate.fit_rank(cov, feats)
    wk = imitate.fit_rank(cov[cov["kind"] == cov["p_kind"]], feats)
    t = te.copy()
    t["s_rank"] = rk.predict(t[feats].to_numpy(np.float64))
    sw = pd.Series(wk.predict(t[feats].to_numpy(np.float64)), index=t.index)
    grp = [t["decision_id"], t["kind"]]
    lse = sw.groupby(grp).transform("max")
    lse = lse + np.log(np.exp(sw - lse).groupby(grp).transform("sum"))
    pk = krows.set_index(["decision_id", "kind"])["pm"]
    t["s_two"] = np.log(pk.reindex(pd.MultiIndex.from_arrays(grp)).to_numpy().clip(EPS)) + (sw - lse).to_numpy()
    t["br"] = t["bot_rank"].fillna(1e9)
    t["pri"] = t["kind"].map(prior)
    t["hit"] = t["grade"] >= 2
    pos = {
        "two": order_pos(t, ["s_two"], [False]),
        "rank": order_pos(t, ["s_rank"], [False]),
        "bot": order_pos(t, ["br"], [True]),
        "prior": order_pos(t, ["pri", "br"], [False, True]),
    }
    for name, p in pos.items():
        out[f"top1_{name}"] = (t["hit"] & (p == 0)).groupby(t["decision_id"]).any().astype(float)
        out[f"top3_{name}"] = (t["hit"] & (p < 3)).groupby(t["decision_id"]).any().astype(float)
    top_rank = t[pos["rank"] == 0].set_index("decision_id")
    out["kind_acc_rank"] = (top_rank["kind"] == top_rank["p_kind"]).astype(float)
    k = t.groupby("decision_id")["hit"].sum()
    n = t.groupby("decision_id").size()
    out["top1_uni"] = k / n
    out["top3_uni"] = [
        1.0 - math.comb(nn - kk, min(3, nn)) / math.comb(nn, min(3, nn)) for kk, nn in zip(k, n, strict=True)
    ]
    return out.reset_index()


def means(m: pd.DataFrame) -> dict:
    return {c: float(m[c].mean()) for c in METRICS if c in m.columns}


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def curve(df, feats, meta, splits: int, hold: int) -> pd.DataFrame:
    ins = df[df["in_scope"]]
    games = sorted(meta.index)
    rng = np.random.default_rng(10)
    rows = []
    for s in range(splits):
        perm = list(rng.permutation(games))
        test, pool = perm[:hold], perm[hold:]
        te = ins[ins["g"].isin(test)]
        for n in [*SIZES, len(pool)]:
            tr = ins[ins["g"].isin(pool[:n])]
            m = fit_eval(tr, te, feats)
            r = {"split": s, "n_games": n, "train_dec": int(tr["decision_id"].nunique()), **means(m)}
            r["test_dec"] = int(len(m))
            rows.append(r)
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    return pd.DataFrame(rows)


def logo(df, feats, meta) -> tuple[pd.DataFrame, pd.DataFrame]:
    ins = df[df["in_scope"]]
    per, extra = [], []
    for g in sorted(meta.index):
        m = fit_eval(ins[ins["g"] != g], ins[ins["g"] == g], feats)
        per.append(m)
        pa = df[(df["g"] == g) & ~df["in_scope"]]
        if len(pa):
            extra.append(fit_eval(df[df["g"] != g], pa, feats, cand=False))
        print("logo", g, json.dumps({k: round(v, 3) for k, v in means(m).items()}), flush=True)
    return pd.concat(per, ignore_index=True), pd.concat(extra, ignore_index=True)


def composition(df, feats, meta, draws: int) -> pd.DataFrame:
    ins = df[df["in_scope"]]
    rng = np.random.default_rng(11)
    wins = sorted(meta.index[meta["won"] == 1])
    loss = sorted(meta.index[meta["won"] == 0])
    opus = sorted(meta.index[meta["pilot"] == "opus"])
    son = sorted(meta.index[meta["pilot"] == "sonnet"])
    rows = []
    for d in range(draws):
        lt = loss[d % len(loss)]
        wperm = list(rng.permutation(wins))
        test = [lt, *wperm[:4]]
        te = ins[ins["g"].isin(test)]
        arms = {"losers6": [x for x in loss if x != lt], "winners6": wperm[4:10]}
        for arm, tg in arms.items():
            m = fit_eval(ins[ins["g"].isin(tg)], te, feats)
            for who, sub in (("all", m), ("test_won", m[m["g"] != lt]), ("test_lost", m[m["g"] == lt])):
                rows.append({"exp": "outcome", "draw": d, "arm": arm, "test": who, "dec": len(sub), **means(sub)})
        op, sp = list(rng.permutation(opus)), list(rng.permutation(son))
        test = op[:3] + sp[:3]
        te = ins[ins["g"].isin(test)]
        for arm, tg in (("opus8", op[3:11]), ("sonnet8", sp[3:11])):
            m = fit_eval(ins[ins["g"].isin(tg)], te, feats)
            for who, sub in (("test_opus", m[m["g"].isin(op[:3])]), ("test_sonnet", m[m["g"].isin(sp[:3])])):
                r = {"exp": "pilot", "draw": d, "arm": arm, "test": who, "dec": len(sub), **means(sub)}
                r["train_dec"] = int(ins.loc[ins["g"].isin(tg), "decision_id"].nunique())
                rows.append(r)
        print("composition draw", d, flush=True)
    return pd.DataFrame(rows)


def summarise_curve(c: pd.DataFrame) -> dict:
    out = {}
    g = c.groupby("n_games")
    for col in METRICS:
        out[col] = {
            int(n): {
                "mean": round(float(x[col].mean()), 4),
                "sd": round(float(x[col].std()), 4),
                "p10": round(float(x[col].quantile(0.1)), 4),
                "p90": round(float(x[col].quantile(0.9)), 4),
            }
            for n, x in g
        }
    # slope per doubling of training games (least squares on log2 N, per split), and the paired last step
    sl = {}
    for col in ("kind_acc_model", "kind_ll_model", "top1_two", "top3_two", "top1_rank", "top3_rank"):
        per = []
        for _, x in c.groupby("split"):
            per.append(np.polyfit(np.log2(x["n_games"].to_numpy(float)), x[col].to_numpy(float), 1)[0])
        per = np.array(per)
        nmax = int(c["n_games"].max())
        last = c.pivot(index="split", columns="n_games", values=col)
        step = (last[nmax] - last[16]).to_numpy()
        sl[col] = {
            "slope_per_doubling_mean": round(float(per.mean()), 4),
            "slope_per_doubling_se": round(float(per.std(ddof=1) / math.sqrt(len(per))), 4),
            "slope_p10_p90": [round(float(np.quantile(per, 0.1)), 4), round(float(np.quantile(per, 0.9)), 4)],
            f"delta_16_to_{nmax}_mean": round(float(step.mean()), 4),
            f"delta_16_to_{nmax}_se": round(float(step.std(ddof=1) / math.sqrt(len(step))), 4),
            "extrapolated_27_to_37": round(float(per.mean() * math.log2(37 / 27)), 4),
        }
    out["slopes"] = sl
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--splits", type=int, default=20)
    ap.add_argument("--hold", type=int, default=5)
    ap.add_argument("--draws", type=int, default=14)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--steps", default="data,curve,logo,composition")
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    steps = args.steps.split(",")
    df, feats, meta = load()
    banned = [c for c in feats if "source" in c or c.startswith(("post_", "pilot")) or "bot_rank" in c]
    assert not banned, banned
    res: dict = {"features": len(feats)}
    dec = df.drop_duplicates("decision_id")
    per_game = dec.groupby("g").agg(
        in_scope=("in_scope", "sum"),
        pilot_all=("in_scope", lambda s: int((~s).sum())),
        covered=("covered", "mean"),
        end_share=("p_kind", lambda s: float((s == "end").mean())),
    )
    per_game = per_game.join(meta)
    per_game.to_csv(args.out / "games.csv")
    res["data"] = {
        "decisions": int(len(dec)),
        "in_scope": int(dec["in_scope"].sum()),
        "pilot_all": int((~dec["in_scope"]).sum()),
        "kinds_in_scope": dec.loc[dec["in_scope"], "p_kind"].value_counts().to_dict(),
        "kinds_pilot_all": dec.loc[~dec["in_scope"], "p_kind"].value_counts().to_dict(),
        "bot_kind_pilot_all": dec.loc[~dec["in_scope"], "bot_kind"].value_counts(dropna=False).astype(int).to_dict(),
    }
    print(per_game.to_string(), flush=True)
    if "curve" in steps:
        c = curve(df, feats, meta, args.splits, args.hold)
        c.to_csv(args.out / "curve.csv", index=False)
        res["curve"] = summarise_curve(c)
    if "logo" in steps:
        m, extra = logo(df, feats, meta)
        m.to_csv(args.out / "logo_decisions.csv", index=False)
        m = m.join(meta, on="g")
        res["logo"] = {"all": means(m), "decisions": int(len(m))}
        for key in ("won", "pilot"):
            res["logo"]["by_" + key] = {
                str(v): {"games": int(x["g"].nunique()), "decisions": int(len(x)), **means(x)}
                for v, x in m.groupby(m[key].astype(str))
            }
        res["logo"]["pilot_all_kind"] = {"decisions": int(len(extra)), **means(extra)}
    if "composition" in steps:
        comp = composition(df, feats, meta, args.draws)
        comp.to_csv(args.out / "composition.csv", index=False)
        keys = ["kind_acc_model", "kind_ll_model", "top1_two", "top3_two", "dec"]
        res["composition"] = {
            f"{e}|{t}|{a}": {k: round(float(x[k].mean()), 4) for k in keys}
            for (e, t, a), x in comp.groupby(["exp", "test", "arm"])
        }
    (args.out / "results.json").write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "curve"}, indent=1, default=str))
    if "curve" in res:
        print(json.dumps(res["curve"]["slopes"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
