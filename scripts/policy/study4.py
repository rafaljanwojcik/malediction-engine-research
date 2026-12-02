"""Learned policy, iteration 4: why the pilot ranker ends the activation, and kind-aware fixes.

    python scripts/policy/study4.py --out DIR --pilots G01 .. G15 --heads HEADS_DIR --bot-games GAME.jsonl.gz ..
        --step diagnose|fixes|export [--export-to DIR] [--choice NAME]

Pilot decisions: imitate.py's graded rows (the dead fallbacks dropped). Bot decisions: the HARD seat of the
given batch games, every candidate; the bot's kind is its own first answer's (the live candidate of the lowest
bot_rank), whatever was played. Heads: study3's (f_h_ / f_hb_ / f_hm_).

Activation context (decision features, from the recorded rows of the same activation = game, seat, round, unit,
in menu order): d_menu_idx (0 = the activation's first recorded menu), d_moved_before (an earlier recorded menu
of it played a move / charge / shift), d_attacked_before (... an attack). The recorder does NOT write these
today (the Lua side would have to); d_ap (AP left at the menu) it does.

  diagnose  the ranker's top kind (iter3's configuration, leave one game out on pilot rows; iter3 itself on bot
            rows) by AP and by moved-before, against the pilots' and the bot's own; menus per activation and
            the kind sequences; first-menu kind agreement; a console-vs-harness classifier on decision features
            and on candidate features (folds by game) with the top separating features
  fixes     (a) + context features, (b) first-menu decisions only, (c) a kind model (one row per decision and
            available kind: decision features, context, the kind, per-kind head summaries) calibrated to the
            pilots' kind rates, the spot left to the bot -- each leave one game out on pilot rows, and its kind
            rates on bot rows
  export    the chosen fix, trained on every pilot game, in the composition format
"""

from __future__ import annotations

import argparse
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
import composite  # noqa: E402
import imitate  # noqa: E402
import study3  # noqa: E402
import train as T  # noqa: E402

CTX = ["d_menu_idx", "d_moved_before", "d_attacked_before"]
KINDS = ("move", "charge", "shift", "end", "attack", "skill", "spell", "other")
MOVEISH = ("move", "charge", "shift")
KIND_PARAMS = dict(T.PARAMS, objective="binary", num_leaves=7, min_data_in_leaf=30, lambda_l2=10.0)
KIND_ROUNDS = 150


# ---------------------------------------------------------------------------
# Loading.
# ---------------------------------------------------------------------------


def add_context(df: pd.DataFrame, played_kind: pd.Series) -> pd.DataFrame:
    """CTX columns per decision, from the recorded rows of its activation."""
    dec = df.drop_duplicates("decision_id")[["decision_id", "game_key", "seat", "round", "unit", "menu_seq"]].copy()
    dec["played"] = dec["decision_id"].map(played_kind)
    dec["act"] = (
        dec["game_key"].astype(str)
        + "|"
        + dec["seat"].astype(str)
        + "|"
        + dec["round"].astype(str)
        + "|"
        + dec["unit"].astype(str)
    )
    dec = dec.sort_values(["act", "menu_seq"])
    dec["d_menu_idx"] = dec.groupby("act").cumcount().astype(float)
    mv = dec["played"].isin(MOVEISH).astype(int)
    at = (dec["played"] == "attack").astype(int)
    dec["d_moved_before"] = (mv.groupby(dec["act"]).cumsum() - mv).clip(upper=1).astype(float)
    dec["d_attacked_before"] = (at.groupby(dec["act"]).cumsum() - at).clip(upper=1).astype(float)
    m = dec.set_index("decision_id")
    out = df.drop(columns=[c for c in CTX + ["act"] if c in df.columns])
    for c in CTX + ["act"]:
        out[c] = out["decision_id"].map(m[c])
    return out


def bot_first_kind(df: pd.DataFrame) -> pd.Series:
    rank = df["bot_rank"].fillna(1e9)
    first = df.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    return first.set_index("decision_id")["kind"]


def load(pilots: list[Path], heads: Path, bot_games: list[Path]):
    pr, feats, hcols, zero = study3.load_pilots(pilots, heads)
    pr = add_context(pr, pr.drop_duplicates("decision_id").set_index("decision_id")["p_kind"])
    pr["src"] = "console"
    br = composite.bot_rows(bot_games)
    br = br[~composite.is_dead(br) & (br["level"] == "hard")].copy()
    hc2 = study3.head_features(br, heads)
    assert hc2 == hcols
    played = br[br["chosen"].astype(bool)].drop_duplicates("decision_id").set_index("decision_id")["kind"]
    br = add_context(br, played)
    br["bot_kind"] = br["decision_id"].map(bot_first_kind(br))
    br["src"] = "harness"
    pr["bot_kind"] = pr["decision_id"].map(bot_first_kind(pr))
    for c in feats:
        if c not in br.columns:
            br[c] = np.nan
    print(f"pilot {pr['decision_id'].nunique()} decisions, bot {br['decision_id'].nunique()} decisions", flush=True)
    return pr, br, feats, hcols, zero


# ---------------------------------------------------------------------------
# Ranker fits and top kinds.
# ---------------------------------------------------------------------------


def logo_scores(df: pd.DataFrame, cols: list[str], train_filter=None) -> pd.Series:
    """Out-of-game ranker scores for every pilot row."""
    out = pd.Series(np.nan, index=df.index)
    for g in sorted(df["pgame"].unique()):
        tr = df[(df["pgame"] != g) & df["covered"]]
        if train_filter is not None:
            tr = tr[train_filter(tr)]
        m = study3.fit_rank(tr, cols)
        te = df["pgame"] == g
        out[te] = m.predict(df.loc[te, cols].to_numpy(np.float64))
    return out


def top_rows(df: pd.DataFrame, score: pd.Series) -> pd.DataFrame:
    d = df.assign(_s=score)
    return d.loc[d.groupby("decision_id")["_s"].idxmax()]


def kind_rates(top: pd.DataFrame, by: str, kind_col: str = "kind") -> dict:
    t = pd.crosstab(top[by], top[kind_col], normalize="index").round(3)
    return {str(k): {kk: float(v) for kk, v in row.items() if v > 0} for k, row in t.iterrows()}


def agreement(df: pd.DataFrame, score: pd.Series) -> dict:
    """imitate's numbers over pilot decisions, plus the kind agreement on first menus."""
    rows = []
    d = df.assign(_s=score)
    for _, g in d.groupby("decision_id", sort=False):
        r = imitate.decision_metrics(g.drop(columns="_s"), g["_s"].to_numpy())
        r["first"] = bool(g["d_menu_idx"].iloc[0] == 0)
        rows.append(r)
    m = pd.DataFrame(rows)
    out = {}
    for name, x in (("all", m), ("first_menu", m[m["first"]])):
        s = imitate.summarise(x, boot=300)
        out[name] = {
            k: s.get(k)
            for k in (
                "decisions",
                "model_kind",
                "model_kind_ci95",
                "bot_kind",
                "model_top1",
                "bot_top1",
                "model_w3",
                "bot_w3",
            )
        }
    return out


# ---------------------------------------------------------------------------
# Covariate shift.
# ---------------------------------------------------------------------------


def shift(pr: pd.DataFrame, br: pd.DataFrame, cols: list[str], level: str) -> dict:
    a = pr if level == "candidate" else pr.drop_duplicates("decision_id")
    b = br if level == "candidate" else br.drop_duplicates("decision_id")
    if level == "candidate":
        b = b.sample(n=min(len(b), 4 * len(a)), random_state=T.SEED)
    d = pd.concat([a[cols + ["game_key"]].assign(y=1), b[cols + ["game_key"]].assign(y=0)], ignore_index=True)
    x = d[cols].to_numpy(np.float64)
    y = d["y"].to_numpy()
    parts = T.folds_by_game(d["game_key"].to_numpy(), 5, T.SEED)
    pred = np.full(len(d), np.nan)
    p = dict(T.PARAMS, objective="binary", min_data_in_leaf=50)
    for vg in parts:
        te = d["game_key"].isin(vg).to_numpy()
        m = lgb.train(p, lgb.Dataset(x[~te], label=y[~te], feature_name=cols), num_boost_round=150)
        pred[te] = m.predict(x[te])
    m = lgb.train(p, lgb.Dataset(x, label=y, feature_name=cols), num_boost_round=150)
    gain = m.feature_importance(importance_type="gain")
    top = [f for f, _ in sorted(zip(cols, gain, strict=True), key=lambda t: -t[1])][:8]
    desc = {}
    for f in top:
        desc[f] = {
            src: {
                "mean": round(float(pd.to_numeric(z[f], errors="coerce").mean()), 3),
                "missing": round(float(z[f].isna().mean()), 3),
                "zero": round(float((z[f] == 0).mean()), 3),
            }
            for src, z in (("console", a), ("harness", b))
        }
    return {"rows": int(len(d)), "auc": round(imitate._auc(y, pred), 4), "top": desc}


# ---------------------------------------------------------------------------
# (c) the kind model.
# ---------------------------------------------------------------------------


def kind_rows(
    df: pd.DataFrame, hcols: list[str], target: str | None, ctx: bool = True
) -> tuple[pd.DataFrame, list[str]]:
    """One row per (decision, available kind): the decision's features and context, the kind (one-hot), the
    number of its candidates and the best (max) of each head prediction over them."""
    d_cols = sorted(c for c in df.columns if c.startswith("d_") and (ctx or c not in CTX))
    hb = [c for c in hcols if c.startswith("f_h_")]
    g = df.groupby(["decision_id", "kind"])
    agg = g[hb].max()
    agg.columns = [f"f_k_max_{c[4:]}" for c in hb]
    agg["f_k_n"] = g.size()
    agg = agg.reset_index()
    dec = df.drop_duplicates("decision_id").set_index("decision_id")
    keep = [*d_cols, "pgame", "bot_kind", "game_key"] + ([target] if target else [])
    keep = [c for c in keep if c in dec.columns]
    rows = agg.join(dec[keep], on="decision_id")
    for k in KINDS:
        rows[f"f_k_is_{k}"] = (rows["kind"] == k).astype(float)
    rows["f_k_is_bot_kind"] = (rows["kind"] == rows["bot_kind"]).astype(float)
    cols = d_cols + [f"f_k_is_{k}" for k in KINDS] + ["f_k_is_bot_kind", "f_k_n"] + list(agg.columns[2:-1])
    if target:
        rows["y"] = (rows["kind"] == rows[target]).astype(int)
    return rows, cols


def fit_kind(rows: pd.DataFrame, cols: list[str]) -> lgb.Booster:
    return lgb.train(
        KIND_PARAMS,
        lgb.Dataset(rows[cols].to_numpy(np.float64), label=rows["y"].to_numpy(), feature_name=cols),
        num_boost_round=KIND_ROUNDS,
    )


def ap_bucket(ap: pd.Series) -> pd.Series:
    return np.where(pd.to_numeric(ap, errors="coerce").fillna(2) >= 2, "2", "<=1")


def calibrate(rows: pd.DataFrame, score: np.ndarray, target_rates: dict, iters: int = 400) -> dict:
    """Per (AP bucket, kind) offsets so that the argmax's kind rates match target_rates[bucket][kind]."""
    rows = rows.assign(_s=score, _b=ap_bucket(rows["d_ap"]))
    off = {(b, k): 0.0 for b in ("2", "<=1") for k in KINDS}
    for _ in range(iters):
        adj = rows["_s"] + [off[(b, k)] for b, k in zip(rows["_b"], rows["kind"], strict=True)]
        top = rows.assign(_a=adj).sort_values("_a", ascending=False).drop_duplicates("decision_id")
        for b in ("2", "<=1"):
            tb = top[top["_b"] == b]
            if not len(tb):
                continue
            rate = tb["kind"].value_counts(normalize=True)
            for k in KINDS:
                want = target_rates.get(b, {}).get(k, 0.0)
                off[(b, k)] += 0.5 * (want - float(rate.get(k, 0.0)))
    return {f"{b}|{k}": round(v, 4) for (b, k), v in off.items()}


def kind_pick(rows: pd.DataFrame, score: np.ndarray, off: dict) -> pd.Series:
    """decision_id -> the chosen kind."""
    b = ap_bucket(rows["d_ap"])
    adj = score + np.array([off.get(f"{x}|{k}", 0.0) for x, k in zip(b, rows["kind"], strict=True)])
    top = rows.assign(_a=adj).sort_values("_a", ascending=False).drop_duplicates("decision_id")
    return top.set_index("decision_id")["kind"]


def spot_scores(df: pd.DataFrame, kind: pd.Series) -> pd.Series:
    """A score vector playing the bot's best answer (lowest bot_rank) of the chosen kind; the rest by the bot's
    order (so top-3 reads the bot's next answers)."""
    k = df["decision_id"].map(kind)
    rank = df["bot_rank"].fillna(1e6)
    return pd.Series(np.where(df["kind"] == k, 1e7, 0.0) - rank - df["cand_i"] * 1e-6, index=df.index)


def pilot_rates(pr: pd.DataFrame) -> dict:
    dec = pr.drop_duplicates("decision_id")
    t = pd.crosstab(ap_bucket(dec["d_ap"]), dec["p_kind"], normalize="index")
    return {str(b): {k: float(v) for k, v in row.items()} for b, row in t.iterrows()}


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def step_diagnose(pr, br, feats, hcols) -> dict:
    out = {}
    pdec = pr.drop_duplicates("decision_id")
    bdec = br.drop_duplicates("decision_id")
    out["pilot_kind_by_ap"] = kind_rates(pdec, "d_ap", "p_kind")
    out["pilot_kind_by_moved"] = kind_rates(pdec, "d_moved_before", "p_kind")
    out["bot_kind_by_ap"] = kind_rates(bdec, "d_ap", "bot_kind")
    out["bot_kind_by_moved"] = kind_rates(bdec, "d_moved_before", "bot_kind")
    s = logo_scores(pr, feats + hcols)
    top = top_rows(pr, s)
    out["ranker_logo_top_kind_by_ap"] = kind_rates(top, "d_ap")
    out["ranker_logo_top_kind_by_moved"] = kind_rates(top, "d_moved_before")
    out["ranker_logo_agreement"] = agreement(pr, s)
    bs = composite.reference_scores(br.sort_values("decision_id", kind="stable"), Path(ARGS.iter3))
    bsort = br.sort_values("decision_id", kind="stable").assign(_s=bs)
    btop = bsort.loc[bsort.groupby("decision_id")["_s"].idxmax()]
    out["iter3_top_kind_on_bot_rows_by_ap"] = kind_rates(btop, "d_ap")
    out["iter3_top_kind_on_bot_rows_by_moved"] = kind_rates(btop, "d_moved_before")
    # structure
    for name, d, kc in (("pilot", pdec, "p_kind"), ("bot", bdec, "bot_kind")):
        d = d.sort_values(["act", "menu_seq"])
        per = d.groupby("act").size()
        seq = d.groupby("act")[kc].apply(lambda s: ">".join(s))
        out[f"{name}_menus_per_activation"] = {
            "activations": int(len(per)),
            "mean": round(float(per.mean()), 3),
            "share_1": round(float((per == 1).mean()), 3),
            "share_2": round(float((per == 2).mean()), 3),
            "share_3plus": round(float((per >= 3).mean()), 3),
        }
        out[f"{name}_sequences"] = {k: int(v) for k, v in seq.value_counts().head(12).items()}
    # the candidate counts per kind (a singleton kind against many move candidates)
    out["candidates_per_kind_pilot"] = pr.groupby("kind").size().div(pr["decision_id"].nunique()).round(2).to_dict()
    # covariate shift
    dcols = [c for c in feats if c.startswith("d_")]
    fcols = [c for c in feats if c.startswith("f_")]
    out["shift_decision"] = shift(pr, br, dcols, "decision")
    out["shift_candidate"] = shift(pr, br, fcols, "candidate")
    return out


def step_fixes(pr, br, feats, hcols) -> dict:
    out = {"pilot_rates": pilot_rates(pr)}
    base = feats + hcols
    variants = {
        "iter3_config": (base, None),
        "a_context": (base + CTX, None),
        "b_first_menu": (base, lambda t: t["d_menu_idx"] == 0),
        "ab_context_first": (base + CTX, lambda t: t["d_menu_idx"] == 0),
    }
    for name, (cols, filt) in variants.items():
        s = logo_scores(pr, cols, filt)
        top = top_rows(pr, s)
        m = study3.fit_rank(pr[pr["covered"] & (filt(pr) if filt else True)], cols)
        bsc = pd.Series(m.predict(br[cols].to_numpy(np.float64)), index=br.index)
        btop = top_rows(br, bsc)
        out[name] = {
            "logo": agreement(pr, s),
            "pilot_top_kind_by_ap": kind_rates(top.assign(b=ap_bucket(top["d_ap"])), "b"),
            "bot_rows_top_kind_by_ap": kind_rates(btop.assign(b=ap_bucket(btop["d_ap"])), "b"),
        }
        print(name, json.dumps(out[name]["logo"]), flush=True)
    # (c) the kind model, with and without the context features
    target = pilot_rates(pr)
    for ctx in (False, True):
        out.update(kind_model(pr, br, hcols, target, ctx))
    return out


def kind_model(pr, br, hcols, target, ctx) -> dict:
    out = {}
    tag = "ctx" if ctx else "noctx"
    rows, kcols = kind_rows(pr, hcols, "p_kind", ctx)
    oof = np.full(len(rows), np.nan)
    for g in sorted(rows["pgame"].unique()):
        te = (rows["pgame"] == g).to_numpy()
        oof[te] = fit_kind(rows[~te], kcols).predict(rows.loc[te, kcols].to_numpy(np.float64))
    for cal_name, off in (("uncalibrated", {}), ("calibrated", calibrate(rows, oof, target))):
        kind = kind_pick(rows, oof, off)
        s = spot_scores(pr, kind)
        top = top_rows(pr, s)
        full = fit_kind(rows, kcols)
        brows, _ = kind_rows(br.assign(pgame="harness"), hcols, None, ctx)
        bk = kind_pick(brows, full.predict(brows[kcols].to_numpy(np.float64)), off)
        bdec = br.drop_duplicates("decision_id").set_index("decision_id")
        bt = pd.DataFrame({"kind": bk, "b": ap_bucket(bdec.loc[bk.index, "d_ap"])})
        out[f"c_kind_model_{tag}_{cal_name}"] = {
            "offsets": off,
            "logo": agreement(pr, s),
            "pilot_top_kind_by_ap": kind_rates(top.assign(b=ap_bucket(top["d_ap"])), "b"),
            "bot_rows_kind_by_ap": kind_rates(bt, "b"),
        }
        print("c", tag, cal_name, json.dumps(out[f"c_kind_model_{tag}_{cal_name}"]["logo"]), flush=True)
    return out


ARGS = None


def main(argv: list[str] | None = None) -> int:
    global ARGS
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--step", required=True, choices=("diagnose", "fixes", "export", "fixture"))
    ap.add_argument("--pilots", nargs="+", type=Path, required=True)
    ap.add_argument("--heads", type=Path, required=True)
    ap.add_argument("--bot-games", nargs="+", type=Path, required=True)
    ap.add_argument("--iter3", default="scripts/cache/policy/models/iter3")
    ap.add_argument("--choice", default=None)
    ap.add_argument("--export-to", type=Path, default=None)
    ARGS = ap.parse_args(argv)
    t0 = time.time()
    if ARGS.step == "fixture":
        res = make_kind_fixture(ARGS.export_to, ARGS.pilots, ARGS.bot_games[-2:], ARGS.bot_games[:15])
        print(json.dumps(res, indent=2))
        return 0
    pr, br, feats, hcols, zero = load(ARGS.pilots, ARGS.heads, ARGS.bot_games)
    if ARGS.step == "diagnose":
        res = step_diagnose(pr, br, feats, hcols)
    elif ARGS.step == "fixes":
        res = step_fixes(pr, br, feats, hcols)
    else:
        res = step_export(pr, br, feats, hcols, zero, ARGS.choice, ARGS.export_to)
    ARGS.out.mkdir(parents=True, exist_ok=True)
    out = {"step": ARGS.step, "wall_s": round(time.time() - t0), "result": res}
    (ARGS.out / f"{ARGS.step}.json").write_text(json.dumps(out, indent=2, sort_keys=True, default=str))
    print("wall", out["wall_s"], flush=True)
    return 0


def kind_reference(df: pd.DataFrame, comp_dir: Path) -> np.ndarray:
    """A kind-model composite's score per candidate row (NaN for a dead one), from its composition.json: the
    heads on the live candidates, the per-kind rows, the kind model's raw score (log-odds, what kind.lua
    returns), the same for every candidate of a kind."""
    comp = json.loads((comp_dir / "composition.json").read_text())
    zero = set(comp["zero_default"])
    live = df[~composite.is_dead(df)].copy()
    hcols = []
    for hd in comp["heads"]:
        b = lgb.Booster(model_file=str(comp_dir / hd["txt"]))
        live[f"f_h_{hd['label']}"] = b.predict(composite._matrix(live, b.feature_name(), zero))
        hcols.append(f"f_h_{hd['label']}")
    live["bot_kind"] = live["decision_id"].map(bot_first_kind(live))
    rows, _ = kind_rows(live, hcols, None, ctx=False)
    m = lgb.Booster(model_file=str(comp_dir / comp["kind_model"]["txt"]))
    rows["_k"] = m.predict(composite._matrix(rows, m.feature_name(), zero), raw_score=True)
    key = dict(zip(zip(rows["decision_id"], rows["kind"], strict=True), rows["_k"], strict=True))
    out = pd.Series(np.nan, index=df.index)
    out.loc[live.index] = [key[(d, k)] for d, k in zip(live["decision_id"], live["kind"], strict=True)]
    return out.to_numpy()


def write_expected(df: pd.DataFrame, want: np.ndarray, path: Path) -> None:
    lines = ["return {"]
    for did, g in df.assign(_w=want).groupby("decision_id", sort=True):
        vals = ", ".join("nil" if np.isnan(v) else T.lua_num(float(v)) for v in g["_w"])
        lines.append(f"    {{ id = {json.dumps(did)}, n = {len(g)}, want = {{ {vals} }} }},")
    lines.append("}")
    path.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")


def write_kind_composition(dest: Path, heads: list[str], zero: set[str]) -> None:
    lua = ["-- A kind-model composite (scripts/policy/study4.py): heads -> per-kind summaries -> kind.lua.", "return {"]
    lua += ['    kind = "composite_kind",', '    kind_model = "kind.lua",', "    heads = {"]
    lua += [f'        {{ label = "{lab}", file = "head_{lab}.lua" }},' for lab in heads]
    lua += ["    },", "    kinds = { " + ", ".join(f'"{k}"' for k in KINDS) + " },", "}"]
    (dest / "composition.lua").write_text(chr(10).join(lua) + chr(10), encoding="utf-8")
    comp = {
        "kind": "composite_kind",
        "kind_model": {"lua": "kind.lua", "txt": "kind.txt"},
        "heads": [{"label": lab, "lua": f"head_{lab}.lua", "txt": f"{lab}.txt"} for lab in heads],
        "kinds": list(KINDS),
        "zero_default": sorted(zero),
    }
    (dest / "composition.json").write_text(json.dumps(comp, indent=2), encoding="utf-8")


def make_kind_fixture(out: Path, pilots: list[Path], games: list[Path], head_games: list[Path]) -> dict:
    """A SMALL kind-model composite trained on real rows (spec/fixtures/policy_kind/), with real pilot and bot
    decisions (some holding a dead fallback) and the reference scores."""
    out.mkdir(parents=True, exist_ok=True)
    tr = composite.bot_rows(head_games)
    zero = set(tr.attrs["zero"])
    feats = sorted(c for c in tr.columns if c.startswith("f_")) + sorted(c for c in tr.columns if c.startswith("d_"))
    ch = tr[tr["chosen"].astype(bool) & ~composite.is_dead(tr)]
    heads = ["u_died", "u_dealt_value"]
    small = dict(T.PARAMS, num_leaves=7, min_data_in_leaf=20)
    for lab in heads:
        r = ch[pd.to_numeric(ch[lab], errors="coerce").notna()]
        m = T.fit(r[feats], pd.to_numeric(r[lab]).to_numpy(float), rounds=12, params=small)
        m.save_model(str(out / f"{lab}.txt"))
        T.export_lua(m, feats, zero, out / f"head_{lab}.lua", {"target": lab})
    write_kind_composition(out, heads, zero)
    pr = composite.pilot_rows(pilots)
    pr = pr[~composite.is_dead(pr)].copy()
    pr["pgame"] = pr["game_key"].str.split("/").str[0]
    hcols = []
    for lab in heads:
        b = lgb.Booster(model_file=str(out / f"{lab}.txt"))
        pr[f"f_h_{lab}"] = b.predict(composite._matrix(pr, b.feature_name(), zero))
        hcols.append(f"f_h_{lab}")
    pr["bot_kind"] = pr["decision_id"].map(bot_first_kind(pr))
    rows, kcols = kind_rows(pr, hcols, "p_kind", ctx=False)
    p = dict(KIND_PARAMS, min_data_in_leaf=20)
    km = lgb.train(p, lgb.Dataset(rows[kcols].to_numpy(np.float64), label=rows["y"].to_numpy(), feature_name=kcols), 15)
    km.save_model(str(out / "kind.txt"))
    T.export_lua(km, kcols, zero, out / "kind.lua", {"target": "fixture kind model"})
    res = {}
    for name, df in (
        ("pilot", composite.sample_decisions(composite.pilot_rows(pilots), 12)),
        ("bot", composite.sample_decisions(composite.bot_rows(games), 12)),
    ):
        df = df.sort_values("decision_id", kind="stable")
        composite.write_decisions(df, zero, out / f"decisions_{name}.lua")
        write_expected(df, kind_reference(df, out), out / f"expected_{name}.lua")
        res[name] = {
            "decisions": int(df["decision_id"].nunique()),
            "rows": int(len(df)),
            "dead": int(composite.is_dead(df).sum()),
        }
    imp = dict(zip(kcols, km.feature_importance(importance_type="split").tolist(), strict=True))
    res["kind_model_splits_on_k"] = {k: v for k, v in imp.items() if k.startswith("f_k_") and v}
    for f in [*(out / f"{lab}.txt" for lab in heads), out / "kind.txt", out / "composition.json"]:
        f.unlink()
    return res


def step_export(pr, br, feats, hcols, zero, choice, dest):
    """(c) without context, uncalibrated: the kind model on every pilot game, with iter3's heads."""
    assert choice in (None, "c_noctx"), choice
    dest.mkdir(parents=True, exist_ok=True)
    rows, kcols = kind_rows(pr, hcols, "p_kind", ctx=False)
    m = fit_kind(rows, kcols)
    m.save_model(str(dest / "kind.txt"))
    T.export_lua(m, kcols, zero, dest / "kind.lua", {"target": "pilot_kind", "set": "c_noctx"})
    src = Path(ARGS.iter3)
    heads = list(study3.HEADS)
    for lab in heads:
        (dest / f"head_{lab}.lua").write_bytes((src / f"head_{lab}.lua").read_bytes())
        (dest / f"{lab}.txt").write_bytes((src / f"{lab}.txt").read_bytes())
    hz = json.loads((ARGS.heads / "zero.json").read_text())
    write_kind_composition(dest, heads, set(hz))
    # parity material for the Lua side: real decisions (pilot and bot, some with a dead fallback) and the
    # reference scores, one per candidate
    par = {}
    for name, df in (("pilot", pr), ("bot", br)):
        smp = composite.sample_decisions(df, 60).sort_values("decision_id", kind="stable")
        composite.write_decisions(smp, set(hz), dest / f"parity_{name}.lua")
        write_expected(smp, kind_reference(smp, dest), dest / f"parity_{name}_expected.lua")
        par[name] = {"decisions": int(smp["decision_id"].nunique()), "rows": int(len(smp))}
    gain = m.feature_importance(importance_type="gain")
    meta = {
        "composition": (
            "Per decision: drop the dead fallbacks (policy.lua P.is_dead); score every live candidate with the 6 "
            "heads (f_h_L, as iter3). Per KIND k present among the live candidates, one input row: the decision's "
            "d_* features, f_k_is_<kind> one-hots (1 for k), f_k_is_bot_kind (k is the kind of the bot's first "
            "answer: the live candidate of the lowest bot_rank, then i), f_k_n (the number of live candidates of "
            "kind k) and f_k_max_<L> (the max of f_h_L over the live candidates of kind k). kind.lua scores that "
            "row; every candidate of kind k gets that score. Play it in --policy-mode kind: the argmax's kind, "
            "the bot's own answer of that kind (its first one when it is the bot's kind)."
        ),
        "choice": "c_noctx_uncalibrated",
        "inputs": kcols,
        "kind_params": KIND_PARAMS,
        "kind_rounds": KIND_ROUNDS,
        "train_games": sorted(pr["pgame"].unique()),
        "train_decisions": int(pr["decision_id"].nunique()),
        "heads_from": str(src),
        "parity_material": par,
        "importance_top20": sorted(zip(kcols, gain.tolist(), strict=True), key=lambda t: -t[1])[:20],
        "lua_needs": (
            "policy.lua: a composite_kind branch in P.load / P.score_all building the per-kind rows above "
            "(new: the per-kind one-hots, count and head maxima); everything else exists. Play with "
            "--policy-mode kind."
        ),
    }
    (dest / "metrics.json").write_text(json.dumps(meta, indent=2, default=str))
    return meta


if __name__ == "__main__":
    sys.exit(main())
