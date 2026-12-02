"""Learned policy, iteration 3: consequence heads from bot data, a preference ranker from pilot games.

    python scripts/policy/study3.py --out DIR --step count   --pilots G01 ... G11
    python scripts/policy/study3.py --out DIR --step refusal --batches B010 B011 [B012] [--model M1 M2]
    python scripts/policy/study3.py --out DIR --step heads   --batches B010 B011 [B012]
    python scripts/policy/study3.py --out DIR --step ranker  --pilots G01 ... G11 --heads DIR
    python scripts/policy/study3.py --out DIR --step export  --pilots ... --heads DIR --set b --train all
        --export-to DIR

  count    per pilot game: the console's answers, its action-menu answers, the harness rows of the piloted seat
           (the recorder's scope: an action menu with at least one movement candidate), and why a row drops
  refusal  explored draws of the recorded batches: the refusal rate by source x kind, a features-only
           classifier (5 folds by game), the cheapest rules; and the share of a model's overriding picks the
           rules flag (holdout games)
  heads    one regression per consequence (HEADS), three variants (raw target on chosen rows: unweighted,
           ipw, explored rows only), judged on the holdout games (last 100 of the first batch, last 60 of the
           others) on all chosen rows and on explored ones; the best variant per head is refitted on the
           training games and saved (heads/<label>.txt + heads.json)
  ranker   lambdarank on the pilot decisions (imitate.py's graded label), leave one game out, feature sets
           a (raw), b (heads: 6 predictions + their difference to the bot's first answer and to the decision's
           best), c (both); training sets all / winners / winners without g05; the learning curve over the
           number of training games; the direction of the pilots' picks in each predicted consequence
  export   the chosen ranker on all its training games (model.lua) with the heads (head_<label>.lua)

The pilot games are never in the heads' training data (bot batches only), so the heads score them out of
sample; a holdout game of a batch is never trained on either.
"""

from __future__ import annotations

import argparse
import gc
import json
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
import composite  # noqa: E402
import imitate  # noqa: E402
import study2  # noqa: E402
import train as T  # noqa: E402

HEADS = ("u_dealt_value", "u_taken_value", "u_died", "u_claim_pts", "u_kill_worth", "unit_survived_1")
HEAD_VARIANTS = ("raw", "raw+ipw", "raw+explored")
RESULTS = {  # pilot game -> (pilot, won, flag)
    "g01": ("opus", False, ""),
    "g02": ("sonnet", True, ""),
    "g03": ("haiku", False, ""),
    "g04": ("opus", True, ""),
    "g05": ("sonnet", True, "technical: won on empty decks while behind 33-37"),
    "g06": ("opus", False, ""),
    "g07": ("sonnet", True, ""),
    "g08": ("sonnet", True, ""),
    "g09": ("opus", True, ""),
    "g10": ("sonnet", True, ""),
    "g11": ("opus", True, ""),
}
RANK_PARAMS = dict(
    imitate.PARAMS, num_leaves=7, min_data_in_leaf=40, lambda_l2=10.0, feature_fraction=0.7, learning_rate=0.05
)
RANK_ROUNDS = 150
CURVE_SIZES = (3, 5, 8, 10)
CURVE_REPEATS = 6
REPORT = ("kind", "top1", "top3", "w3", "dist")


# ---------------------------------------------------------------------------
# 0. Counts.
# ---------------------------------------------------------------------------


def _jsonl(p: Path) -> list[dict]:
    with open(p, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def step_count(dirs: list[Path]) -> dict:
    out = {}
    for d in dirs:
        con = _jsonl(d / "decisions.jsonl")
        har = _jsonl(d / "decisions" / "game_0.jsonl")
        ans = [r for r in con if r.get("kind") == "decision"]
        menu = [r for r in ans if (r.get("decision") or {}).get("type") == "action_choose_action"]

        def moved(r):
            v = r["answer"].get("value")
            return isinstance(v, dict) and v.get("action") in ("move", "charge")

        rows = [r for r in har if r.get("kind") == "decision" and r.get("pilot")]
        ok = [r for r in rows if [c.get("i") for c in r.get("candidates") or []].count(r.get("chosen")) == 1]
        mv = [
            r
            for r in ok
            if any(c.get("i") == r.get("chosen") and not c.get("no_move") for c in r.get("candidates") or [])
        ]
        keys = {(r["round"], r["unit"], r["ap"]) for r in rows}

        def key(r):
            p = r.get("position") or {}
            return (p.get("round"), p.get("active_unit"), p.get("ap"))

        out[d.name] = {
            "console_answers": len(ans),
            "action_menu_answers": len(menu),
            "menu_ap0": sum(1 for r in menu if (r.get("position") or {}).get("ap") == 0),
            "menu_move_or_charge": sum(1 for r in menu if moved(r)),
            "harness_pilot_rows": len(rows),
            "harness_rows_usable": len(ok),
            "harness_rows_unmatched": len(rows) - len(ok),
            "harness_moved_or_charged": len(mv),
            "menu_moves_not_recorded": sum(1 for r in menu if moved(r) and key(r) not in keys),
        }
    tot = {k: sum(v[k] for v in out.values()) for k in next(iter(out.values()))}
    return {"games": out, "total": tot}


# ---------------------------------------------------------------------------
# Bulk loading (chosen rows for training games, every row for holdout games), with explored draws.
# ---------------------------------------------------------------------------


def _hold_last(batch: Path, first: bool) -> int:
    return 100 if first else 60


def load_bulk(batches: list[Path]) -> tuple[pd.DataFrame, list[str], set[str]]:
    frames, zero = [], set()
    for i, b in enumerate(batches):
        f, z = study2.load_batch(b, _hold_last(b, i == 0))
        frames.append(f)
        zero |= z
    df, feats = study2.finish(frames, zero)
    print(f"bulk {len(df)} rows ({int(df['hold'].sum())} holdout), {len(feats)} features", flush=True)
    return df, feats, zero


def draws(batches: list[Path]) -> tuple[pd.DataFrame, list[str]]:
    """Every explored decision's DRAWN candidate (the one the explore step answered first), refused or not."""
    frames, zero = [], set()
    for b in batches:
        for path in build_table.find_games(b):
            got, zd = build_table.label_game(build_table.read_game(path))
            zero.update(zd)
            sel = [
                r
                for r in got
                if build_table._flag(r.get("explored"))
                and r.get("post_explore_pick") is not None
                and r.get("cand_i") == r.get("post_explore_pick")
            ]
            if sel:
                f = pd.DataFrame(sel)
                f["batch"] = b.name
                frames.append(f)
    df = pd.concat(frames, ignore_index=True)
    df = T.fill_after_concat(df, zero)
    df["game_key"] = df["batch"] + "/" + df["game"].astype(str)
    df["refused"] = df["post_refused"].fillna(0) > 0
    feats = sorted(c for c in df.columns if c.startswith("f_")) + sorted(c for c in df.columns if c.startswith("d_"))
    for c in feats:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float32)
    return df, feats


# ---------------------------------------------------------------------------
# 4. Refusals.
# ---------------------------------------------------------------------------


def _rate(d: pd.DataFrame) -> dict:
    return {"draws": int(len(d)), "refused": int(d["refused"].sum()), "rate": round(float(d["refused"].mean()), 4)}


def step_refusal(batches: list[Path], models: list[Path]) -> dict:
    dr, feats = draws(batches)
    out = {"overall": _rate(dr), "by_batch": {b: _rate(g) for b, g in dr.groupby("batch")}}
    out["by_source_kind"] = {f"{s}/{k}": _rate(g) for (s, k), g in dr.groupby(["source", "kind"]) if len(g) >= 30}
    out["by_group"] = {g: _rate(x) for g, x in dr.groupby("group")}
    # a features-only classifier, folds by game
    x = dr[feats].to_numpy(np.float64)
    y = dr["refused"].to_numpy(int)
    parts = T.folds_by_game(dr["game_key"].to_numpy(), 5, T.SEED)
    pred = np.full(len(dr), np.nan)
    p = dict(T.PARAMS, objective="binary", metric="auc", min_data_in_leaf=50)
    for vg in parts:
        te = dr["game_key"].isin(vg).to_numpy()
        m = lgb.train(p, lgb.Dataset(x[~te], label=y[~te], feature_name=feats), num_boost_round=200)
        pred[te] = m.predict(x[te])
    out["classifier_auc"] = round(imitate._auc(y, pred), 4)
    m = lgb.train(p, lgb.Dataset(x, label=y, feature_name=feats), num_boost_round=200)
    gain = m.feature_importance(importance_type="gain")
    top = [f for f, _ in sorted(zip(feats, gain, strict=True), key=lambda t: -t[1])][:10]
    out["classifier_top"] = top
    bins = {}
    for f in top[:6]:
        v = dr[f]
        try:
            q = pd.qcut(v, 5, duplicates="drop")
        except (ValueError, TypeError):
            q = v
        bins[f] = [{"bin": str(k), **_rate(g)} for k, g in dr.groupby(q, observed=True) if len(g) >= 20]
        if v.isna().any():
            bins[f].append({"bin": "missing", **_rate(dr[v.isna()])})
    out["bins"] = bins
    out["rules"] = refusal_rules(dr)
    # the models' overriding picks on the holdout games: what the rules flag
    if models:
        df, bf, _ = load_bulk(batches)
        hold = df[df["hold"]]
        out["model_picks"] = {}
        for mp in models:
            booster = lgb.Booster(model_file=str(mp / "model.txt"))
            names = booster.feature_name()
            h = hold.copy()
            h["score"] = booster.predict(h[names].to_numpy(np.float64))
            top_i = h.groupby("decision_id")["score"].idxmax()
            top = h.loc[top_i].set_index("decision_id")
            bot = h[h["is_bot"]].drop_duplicates("decision_id").set_index("decision_id")
            ids = top.index.intersection(bot.index)
            top, bot = top.loc[ids], bot.loc[ids]
            res = {}
            for marg in (0.0, 1.0):
                over = ((top["score"] - bot["score"]) >= marg) & (top["cand_i"] != bot["cand_i"])
                picks = top[over]
                res[f"margin_{marg:g}"] = {
                    "overrides": int(over.sum()),
                    "override_share": round(float(over.mean()), 4),
                    "by_source_kind": {
                        f"{s}/{k}": round(float(n / max(len(picks), 1)), 4)
                        for (s, k), n in picks.groupby(["source", "kind"]).size().sort_values(ascending=False).items()
                    },
                    "flagged_by_rule": {name: round(float(fn(picks).mean()), 4) for name, fn in RULES.items()},
                    "expected_refusal_from_draw_rates": round(float(expected_rate(dr, picks)), 4),
                }
            out["model_picks"][mp.name] = res
            del h
            gc.collect()
    return out


def _n(d, c):
    return pd.to_numeric(d[c], errors="coerce") if c in d.columns else pd.Series(np.nan, index=d.index)


RULES = {
    # the candidates the refusals concentrate on; each a boolean over candidate rows
    "no_move_other": lambda d: (d["kind"] == "other"),
    "no_move_skill": lambda d: (d["kind"] == "skill"),
    "charge": lambda d: (d["kind"] == "charge"),
    "wide_fan": lambda d: (d["source"] == "wide"),
    "wide_long": lambda d: (d["source"] == "wide") & (_n(d, "f_move_len") > _n(d, "d_spd") * 0.75),
    "path_detour": lambda d: (_n(d, "f_move_len") > 0) & (_n(d, "path_len") > _n(d, "f_move_len") * 1.25)
    if "path_len" in d.columns
    else pd.Series(False, index=d.index),
}


def refusal_rules(dr: pd.DataFrame) -> dict:
    out = {}
    tot = dr["refused"].sum()
    for name, fn in RULES.items():
        m = fn(dr).fillna(False).astype(bool)
        out[name] = {
            "draws_flagged": round(float(m.mean()), 4),
            "refusals_caught": round(float(dr.loc[m, "refused"].sum() / tot), 4) if tot else None,
            "rate_flagged": round(float(dr.loc[m, "refused"].mean()), 4) if m.any() else None,
            "rate_rest": round(float(dr.loc[~m, "refused"].mean()), 4),
        }
    return out


def expected_rate(dr: pd.DataFrame, picks: pd.DataFrame) -> float:
    rates = dr.groupby(["source", "kind"])["refused"].mean()
    k = list(zip(picks["source"], picks["kind"], strict=True))
    v = [rates.get(t, np.nan) for t in k]
    return float(np.nanmean(v)) if len(v) else float("nan")


# ---------------------------------------------------------------------------
# 1. Consequence heads.
# ---------------------------------------------------------------------------


def fit_head(tr: pd.DataFrame, feats: list[str], label: str, variant: str) -> tuple[lgb.Booster, dict]:
    tr = tr[tr["chosen"] & tr[label].notna() & ~tr["refused_any"]]
    w, info = None, None
    if variant == "raw+explored":
        tr = tr[tr["explored"]]
    elif variant == "raw+ipw":
        w, info = T.ipw_weights(tr)
    m = T.fit(tr[feats], tr[label].to_numpy(float), weight=w)
    return m, {"rows": int(len(tr)), "weights": info, "train_mean": float(tr[label].mean())}


def head_judge(m, info, va, feats, label) -> dict:
    va = va[va["chosen"] & va[label].notna()]
    out = {}
    for name, d in (("all", va), ("explored", va[va["explored"] & ~va["refused_any"]])):
        y = d[label].to_numpy(float)
        p = m.predict(d[feats].to_numpy(np.float64))
        base = np.full(len(d), info["train_mean"])
        out[name] = {
            "rows": int(len(d)),
            "gain": round(1 - T.rmse(p, y) / T.rmse(base, y), 4),
            "spearman": round(T.spearman(p, y), 4),
        }
    return out


def step_heads(batches: list[Path], dest: Path) -> dict:
    df, feats, zero = load_bulk(batches)
    tr = df[~df["hold"]]
    va = df[df["hold"]]
    out = {"batches": [b.name for b in batches], "features": len(feats), "heads": {}}
    dest.mkdir(parents=True, exist_ok=True)
    for lab in HEADS:
        res = {}
        for v in HEAD_VARIANTS:
            m, info = fit_head(tr, feats, lab, v)
            res[v] = {"train": info, "holdout": head_judge(m, info, va, feats, lab)}
            print(lab, v, res[v]["holdout"], flush=True)
            gc.collect()
        best = max(HEAD_VARIANTS, key=lambda v: res[v]["holdout"]["explored"]["gain"])
        m, info = fit_head(tr, feats, lab, best)
        m.save_model(str(dest / f"{lab}.txt"))
        T.export_lua(m, feats, zero, dest / f"head_{lab}.lua", {"target": lab, "variant": best})
        res["best"] = best
        out["heads"][lab] = res
    (dest / "heads.json").write_text(json.dumps(out, indent=2, default=str))
    (dest / "zero.json").write_text(json.dumps(sorted(zero)))
    return out


# ---------------------------------------------------------------------------
# 2-3. The preference ranker.
# ---------------------------------------------------------------------------


def head_features(df: pd.DataFrame, heads_dir: Path) -> list[str]:
    """Adds f_h_<label>, f_hb_<label> (minus the bot's first answer), f_hm_<label> (minus the decision's max)."""
    zero = set(json.loads((heads_dir / "zero.json").read_text()))
    cols = []
    rank = df["bot_rank"].fillna(1e9)
    first = df.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    for lab in HEADS:
        b = lgb.Booster(model_file=str(heads_dir / f"{lab}.txt"))
        h = b.predict(study2._with_feats(df, b.feature_name(), zero))
        df[f"f_h_{lab}"] = h
        bot_v = df.loc[first.index, ["decision_id", f"f_h_{lab}"]].set_index("decision_id")[f"f_h_{lab}"]
        df[f"f_hb_{lab}"] = h - df["decision_id"].map(bot_v).to_numpy()
        df[f"f_hm_{lab}"] = h - df.groupby("decision_id")[f"f_h_{lab}"].transform("max").to_numpy()
        cols += [f"f_h_{lab}", f"f_hb_{lab}", f"f_hm_{lab}"]
    return cols


def is_dead(df: pd.DataFrame) -> pd.Series:
    """The filter recommended for the policy seat: an `other` candidate labelled "first target"."""
    return (df["kind"] == "other") & df["label"].astype(str).isin(build_table.DEAD_LABELS)


def load_pilots(dirs: list[Path], heads_dir: Path):
    df, feats, zero, _ = imitate.load(dirs, None)
    # the generic fallback answer of the bot's list: refused every time it is drawn (989 of 989, refusal step)
    df = df[~is_dead(df)].copy()
    hcols = head_features(df, heads_dir)
    df["pgame"] = df["game_key"].str.split("/").str[0]
    return df, feats, hcols, zero


def fit_rank(tr: pd.DataFrame, cols: list[str]) -> lgb.Booster:
    tr = tr.sort_values(["decision_id", "cand_i"])
    groups = tr.groupby("decision_id", sort=False).size().to_numpy()
    ds = lgb.Dataset(tr[cols].to_numpy(np.float64), label=tr["grade"].to_numpy(), group=groups, feature_name=cols)
    return lgb.train(RANK_PARAMS, ds, num_boost_round=RANK_ROUNDS)


def logo(df: pd.DataFrame, cols: list[str], train_games: list[str], eval_games: list[str]) -> pd.DataFrame:
    rows = []
    for g in eval_games:
        tr = df[(df["pgame"] != g) & df["pgame"].isin(train_games) & df["covered"]]
        m = fit_rank(tr, cols)
        held = df[df["pgame"] == g]
        sc = m.predict(held[cols].to_numpy(np.float64))
        held = held.assign(_s=sc)
        for _, grp in held.groupby("decision_id", sort=False):
            rows.append(imitate.decision_metrics(grp.drop(columns="_s"), grp["_s"].to_numpy()))
    return pd.DataFrame(rows)


def brief(s: dict) -> dict:
    out = {"decisions": s["decisions"]}
    for who in ("model", "bot", "uniform"):
        for k in REPORT:
            if k == "dist":
                out[f"{who}_dist_median"] = s.get(f"{who}_dist_median")
            else:
                out[f"{who}_{k}"] = s.get(f"{who}_{k}")
                if s.get(f"{who}_{k}_ci95"):
                    out[f"{who}_{k}_ci95"] = s[f"{who}_{k}_ci95"]
    return out


def step_ranker(dirs: list[Path], heads_dir: Path) -> dict:
    df, feats, hcols, _ = load_pilots(dirs, heads_dir)
    games = sorted(df["pgame"].unique())
    winners = [g for g in games if RESULTS.get(g, ("", False, ""))[1]]
    winners_clean = [g for g in winners if not RESULTS[g][2]]
    sets = {"a": feats, "b": hcols, "c": feats + hcols}
    trains = {"all": games, "winners": winners, "winners_no_g05": winners_clean}
    out = {"games": games, "winners": winners, "decisions": int(df["decision_id"].nunique()), "results": {}}
    for sname, cols in sets.items():
        for tname, tg in trains.items():
            m = logo(df, cols, tg, games)
            per = {g: brief(imitate.summarise(x, boot=0)) for g, x in m.groupby("game")}
            out["results"][f"{sname}/{tname}"] = {
                "overall": brief(imitate.summarise(m)),
                "on_winners": brief(imitate.summarise(m[m["game"].str.split("/").str[0].isin(winners_clean)])),
                "per_game": per,
            }
            o = out["results"][f"{sname}/{tname}"]["overall"]
            print(
                sname, tname, {k: o.get(k) for k in ("model_top1", "model_top3", "model_kind", "model_w3")}, flush=True
            )
            gc.collect()
    return out


def step_curve(dirs: list[Path], heads_dir: Path, set_name: str) -> dict:
    df, feats, hcols, _ = load_pilots(dirs, heads_dir)
    cols = {"a": feats, "b": hcols, "c": feats + hcols}[set_name]
    games = sorted(df["pgame"].unique())
    rng = np.random.default_rng(T.SEED)
    out = {"set": set_name, "sizes": {}}
    for k in CURVE_SIZES:
        rows = []
        for g in games:
            others = [x for x in games if x != g]
            for _ in range(CURVE_REPEATS if k < len(others) else 1):
                pick = list(rng.choice(others, size=min(k, len(others)), replace=False))
                m = logo(df, cols, pick, [g])
                rows.append({kk: m[f"model_{kk}"].mean() for kk in ("kind", "top1", "top3", "w3")} | {"game": g})
        r = pd.DataFrame(rows).groupby("game").mean(numeric_only=True)
        out["sizes"][k] = {kk: round(float(r[kk].mean()), 4) for kk in ("kind", "top1", "top3", "w3")}
        print(k, out["sizes"][k], flush=True)
    return out


def step_direction(dirs: list[Path], heads_dir: Path) -> dict:
    """Pilot pick minus the bot's first answer in each predicted consequence: the pilot's own row (any
    source, recorded features at the pilot's spot) and the best-graded offered candidate."""
    raw, zero = study2._pilot_frame(dirs)
    raw = raw[raw["is_pilot_decision"] & ~is_dead(raw)]
    raw = raw[raw.groupby("decision_id")["chosen"].transform("sum") == 1].copy()
    hcols = head_features(raw, heads_dir)
    del hcols
    raw["pgame"] = raw["batch"]
    rank = raw["bot_rank"].fillna(1e9)
    first = raw.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    ch = raw[raw["chosen"]].set_index("decision_id")
    bt = first.set_index("decision_id").loc[ch.index]
    rows = pd.DataFrame({"pgame": ch["pgame"], "same": ch["cand_i"] == bt["cand_i"]})
    for lab in HEADS:
        rows[lab] = ch[f"f_h_{lab}"] - bt[f"f_h_{lab}"]
    rows["no_move_pilot"] = ch["no_move"].astype(float)
    rows["no_move_bot"] = bt["no_move"].astype(float)
    out = {}
    for name, sel in (
        ("winners", [g for g, r in RESULTS.items() if r[1] and not r[2]]),
        ("losers", [g for g, r in RESULTS.items() if not r[1]]),
        ("g05", ["g05"]),
    ):
        d = rows[rows["pgame"].isin(sel)]
        res = {"decisions": int(len(d)), "same_as_bot": round(float(d["same"].mean()), 4)}
        for lab in (*HEADS, "no_move_pilot", "no_move_bot"):
            res[lab] = _boot_mean(d, lab)
        out[name] = res
    return out


def _boot_mean(d: pd.DataFrame, col: str, boot: int = 1000) -> dict:
    games = d["pgame"].unique()
    by = {g: d.loc[d["pgame"] == g, col].to_numpy(float) for g in games}
    rng = np.random.default_rng(T.SEED)
    bs = []
    for _ in range(boot):
        pick = rng.choice(games, size=len(games), replace=True)
        v = np.concatenate([by[g] for g in pick])
        bs.append(np.nanmean(v))
    return {
        "mean": round(float(np.nanmean(d[col])), 4),
        "ci95": [round(float(np.percentile(bs, 2.5)), 4), round(float(np.percentile(bs, 97.5)), 4)],
    }


def step_export(dirs, heads_dir: Path, set_name: str, train_name: str, dest: Path) -> dict:
    df, feats, hcols, zero = load_pilots(dirs, heads_dir)
    cols = {"a": feats, "b": hcols, "c": feats + hcols}[set_name]
    games = sorted(df["pgame"].unique())
    tg = {
        "all": games,
        "winners": [g for g in games if RESULTS[g][1]],
        "winners_no_g05": [g for g in games if RESULTS[g][1] and not RESULTS[g][2]],
    }[train_name]
    tr = df[df["pgame"].isin(tg) & df["covered"]]
    m = fit_rank(tr, cols)
    dest.mkdir(parents=True, exist_ok=True)
    m.save_model(str(dest / "ranker.txt"))
    T.export_lua(m, cols, zero, dest / "ranker.lua", {"target": "pilot_preference", "set": set_name})
    sample = df.sample(n=min(2000, len(df)), random_state=T.SEED)
    T.write_parity_rows(sample, cols, zero, dest / "parity_rows.lua")
    par = T.parity(dest / "ranker.lua", dest / "parity_rows.lua", m.predict(sample[cols].to_numpy(np.float64)))
    heads = {}
    for lab in HEADS:
        for ext in ("txt", "lua"):
            src = heads_dir / (f"{lab}.txt" if ext == "txt" else f"head_{lab}.lua")
            (dest / src.name).write_bytes(src.read_bytes())
        heads[lab] = f"head_{lab}.lua"
    hj = json.loads((heads_dir / "heads.json").read_text())
    meta = {
        "composition": (
            "score(candidate) = ranker(inputs). With set b or c the inputs include, per head L: f_h_L = head_L"
            "(candidate features), f_hb_L = f_h_L - f_h_L(the bot's first answer: lowest bot_rank, then cand_i), "
            "f_hm_L = f_h_L - max over the decision's candidates of f_h_L. Every head reads the same 108 f_/d_ "
            "features as the iter1/iter2 models (missing = NaN, zero-default = 0). Pick the argmax; the "
            "ranker's scale is not in outcome units (lambdarank), so a margin is in ranker units."
        ),
        "set": set_name,
        "train": train_name,
        "train_games": tg,
        "train_decisions": int(tr["decision_id"].nunique()),
        "ranker_params": RANK_PARAMS,
        "ranker_rounds": RANK_ROUNDS,
        "ranker_inputs": cols,
        "heads": {lab: {"file": heads[lab], "variant": hj["heads"][lab]["best"]} for lab in HEADS},
        "heads_data": hj["batches"],
        "parity_ranker": par,
    }
    (dest / "metrics.json").write_text(json.dumps(meta, indent=2, default=str))
    # the seat's description (scripts/bot_match/policy.lua P.load reads composition.lua)
    composite.write_composition(dest, list(HEADS), set(json.loads((heads_dir / "zero.json").read_text())))
    if not par["ok"]:
        raise SystemExit(f"PARITY FAILED {par}")
    return meta


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument(
        "--step", required=True, choices=("count", "refusal", "heads", "ranker", "curve", "direction", "export")
    )
    ap.add_argument("--batches", nargs="*", type=Path, default=[])
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--model", nargs="*", type=Path, default=[])
    ap.add_argument("--heads", type=Path)
    ap.add_argument("--set", default="b")
    ap.add_argument("--train", default="all")
    ap.add_argument("--export-to", type=Path)
    args = ap.parse_args(argv)
    t0 = time.time()
    if args.step == "count":
        res = step_count(args.pilots)
    elif args.step == "refusal":
        res = step_refusal(args.batches, args.model)
    elif args.step == "heads":
        res = step_heads(args.batches, args.heads)
    elif args.step == "ranker":
        res = step_ranker(args.pilots, args.heads)
    elif args.step == "curve":
        res = step_curve(args.pilots, args.heads, args.set)
    elif args.step == "direction":
        res = step_direction(args.pilots, args.heads)
    else:
        res = step_export(args.pilots, args.heads, args.set, args.train, args.export_to)
    args.out.mkdir(parents=True, exist_ok=True)
    out = {"step": args.step, "wall_s": round(time.time() - t0), "result": res}
    (args.out / f"{args.step}.json").write_text(json.dumps(out, indent=2, sort_keys=True, default=str))
    print("wall", out["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
