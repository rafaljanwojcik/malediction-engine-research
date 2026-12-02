"""Learned policy: a composite model (consequence heads, then a ranker that reads them) -- its description
files, the Python reference scorer, and the parity check against the Lua seat's own scoring path.

    python scripts/policy/composite.py describe MODEL_DIR          (composition.lua / .json from metrics.json)
    python scripts/policy/composite.py parity MODEL_DIR --pilots G.. --games GAME_JSONL.. [--limit N]
    python scripts/policy/composite.py fixture OUT_DIR --pilots G.. --games GAME_JSONL.. --heads-from BATCH..

A composite directory holds head_<L>.lua / <L>.txt per head, ranker.lua / ranker.txt and composition.lua
(scripts/bot_match/policy.lua P.load reads it) with composition.json (this file reads it). The scoring, both
sides: drop the dead candidates (kind "other", label "first target"); per head L and live candidate
f_h_L = head_L(features), f_hb_L = f_h_L - f_h_L(the bot's first answer: lowest bot_rank, then cand_i),
f_hm_L = f_h_L - max over the decision's live candidates; the ranker scores the raw features plus those.

`parity` scores real decisions in Lua through policy.lua P.score_all -- the function the policy seat calls
(recorder.lua apply_policy) -- and compares with this file's reference, to 1e-6, the dead ones unscored.
`fixture` writes a SMALL composite trained here on real rows (spec/fixtures/policy_composite/) with real
decisions and the reference scores, for spec/policy_stage3_composite_spec.lua.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import lightgbm as lgb
import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import imitate  # noqa: E402
import train as T  # noqa: E402

PARITY_TOL = 1e-6
HEAD_PREFIXES = ("f_h_", "f_hb_", "f_hm_")


def is_dead(df: pd.DataFrame) -> pd.Series:
    return (df["kind"] == "other") & df["label"].astype(str).isin(build_table.DEAD_LABELS)


def write_composition(dest: Path, heads: list[str], zero: set[str]) -> None:
    lua = ["-- A composite model (scripts/policy/composite.py): heads, then the ranker.", "return {"]
    lua.append('    kind = "composite",')
    lua.append('    ranker = "ranker.lua",')
    lua.append("    heads = {")
    for lab in heads:
        lua.append(f'        {{ label = "{lab}", file = "head_{lab}.lua" }},')
    lua.append("    },")
    lua.append("}")
    (dest / "composition.lua").write_text("\n".join(lua) + "\n", encoding="utf-8")
    comp = {
        "kind": "composite",
        "ranker": {"lua": "ranker.lua", "txt": "ranker.txt"},
        "heads": [{"label": lab, "lua": f"head_{lab}.lua", "txt": f"{lab}.txt"} for lab in heads],
        "zero_default": sorted(zero),
        "dead_labels": sorted(build_table.DEAD_LABELS),
    }
    (dest / "composition.json").write_text(json.dumps(comp, indent=2), encoding="utf-8")


def _matrix(df: pd.DataFrame, names: list[str], zero: set[str]) -> np.ndarray:
    cols = []
    for c in names:
        if c in df.columns:
            cols.append(pd.to_numeric(df[c], errors="coerce").to_numpy(np.float64))
        else:
            fill = 0.0 if (c.startswith("d_role_") or (c.startswith("f_") and c[2:] in zero)) else np.nan
            cols.append(np.full(len(df), fill))
    return np.column_stack(cols) if cols else np.zeros((len(df), 0))


def reference_scores(df: pd.DataFrame, comp_dir: Path) -> np.ndarray:
    """The composite's score per row of df (NaN for a dead candidate), decisions by decision_id."""
    comp = json.loads((comp_dir / "composition.json").read_text())
    zero = set(comp["zero_default"])
    live = df[~is_dead(df)].copy()
    rank = live["bot_rank"].fillna(1e9)
    first = live.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    for hd in comp["heads"]:
        lab = hd["label"]
        b = lgb.Booster(model_file=str(comp_dir / hd["txt"]))
        h = b.predict(_matrix(live, b.feature_name(), zero))
        live[f"f_h_{lab}"] = h
        bot_v = live.loc[first.index].set_index("decision_id")[f"f_h_{lab}"]
        live[f"f_hb_{lab}"] = h - live["decision_id"].map(bot_v).to_numpy()
        live[f"f_hm_{lab}"] = h - live.groupby("decision_id")[f"f_h_{lab}"].transform("max").to_numpy()
    r = lgb.Booster(model_file=str(comp_dir / comp["ranker"]["txt"]))
    s = r.predict(_matrix(live, r.feature_name(), zero))
    out = pd.Series(np.nan, index=df.index)
    out.loc[live.index] = s
    return out.to_numpy()


def write_decisions(df: pd.DataFrame, zero: set[str], path: Path) -> list[str]:
    """Decisions as the recorder hands them to the seat: per candidate i / kind / label / bot_rank and
    `f` (zero-default zeros and missing values left out), per decision `d` (role tags absent when 0)."""
    raw_f = [c for c in df.columns if c.startswith("f_") and not c.startswith(HEAD_PREFIXES)]
    d_cols = [c for c in df.columns if c.startswith("d_")]
    order = []
    lines = ["return {"]
    for did, g in df.groupby("decision_id", sort=True):
        order.append(did)
        first = g.iloc[0]
        d = []
        for c in d_cols:
            v = pd.to_numeric(first[c], errors="coerce")
            if v is None or (isinstance(v, float) and math.isnan(v)):
                continue
            if c[2:].startswith("role_") and v == 0:
                continue
            d.append(f"[{json.dumps(c[2:])}] = {T.lua_num(float(v))}")
        lines.append("    {")
        lines.append(f"        id = {json.dumps(did)},")
        lines.append("        d = { " + ", ".join(d) + " },")
        lines.append("        cands = {")
        for _, r in g.iterrows():
            f = []
            for c in raw_f:
                v = pd.to_numeric(r[c], errors="coerce")
                if v is None or (isinstance(v, float) and math.isnan(v)):
                    continue
                if c[2:] in zero and v == 0:
                    continue
                f.append(f"[{json.dumps(c[2:])}] = {T.lua_num(float(v))}")
            br = r["bot_rank"]
            br_s = "nil" if br is None or (isinstance(br, float) and math.isnan(br)) else str(int(br))
            lines.append(
                f"            {{ i = {int(r['cand_i'])}, kind = {json.dumps(str(r['kind']))}, "
                f"label = {json.dumps(str(r['label']))}, bot_rank = {br_s}, f = {{ " + ", ".join(f) + " } },"
            )
        lines.append("        },")
        lines.append("    },")
    lines.append("}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return order


def lua_scores(comp_dir: Path, rows_lua: Path) -> list[list[float]]:
    driver = HERE / "parity_decisions.lua"
    p = subprocess.run(
        [T.find_lua(), str(driver), str(ROOT), str(comp_dir), str(rows_lua)],
        capture_output=True,
        text=True,
        check=False,
    )
    if p.returncode != 0:
        raise SystemExit("parity driver failed: " + p.stderr[-800:])
    out = []
    for line in p.stdout.splitlines():
        out.append([float("nan") if x == "nil" else float(x) for x in line.split()])
    return out


def parity(df: pd.DataFrame, comp_dir: Path, rows_lua: Path) -> dict:
    df = df.sort_values(["decision_id"], kind="stable")
    comp = json.loads((comp_dir / "composition.json").read_text())
    write_decisions(df, set(comp["zero_default"]), rows_lua)
    want = reference_scores(df, comp_dir)
    got_rows = lua_scores(comp_dir, rows_lua)
    got = np.array([x for row in got_rows for x in row])
    if len(got) != len(want):
        raise SystemExit(f"parity: {len(got)} Lua scores for {len(want)} rows")
    dead = is_dead(df).to_numpy()
    both_nan = np.isnan(got) & np.isnan(want)
    diff = np.where(both_nan, 0.0, np.abs(got - want))
    diff = np.nan_to_num(diff, nan=np.inf)
    return {
        "decisions": len(got_rows),
        "rows": int(len(got)),
        "dead_rows": int(dead.sum()),
        "dead_unscored": bool(np.isnan(got[dead]).all()),
        "max_abs_diff": float(diff.max()) if len(diff) else 0.0,
        "ok": bool(diff.max() <= PARITY_TOL and np.isnan(got[dead]).all()),
    }


# ---------------------------------------------------------------------------
# Real rows.
# ---------------------------------------------------------------------------


def pilot_rows(dirs: list[Path]) -> pd.DataFrame:
    df, _, _, _ = imitate.load(dirs, None)
    return df


def bot_rows(paths: list[Path]) -> pd.DataFrame:
    """Every candidate of the given recorded games (bot seats), as build_table reads them."""
    frames, zero = [], set()
    for p in paths:
        got, zd = build_table.label_game(build_table.read_game(p), keep_dead=True)
        zero.update(zd)
        f = pd.DataFrame(got)
        f["game_key"] = p.parent.parent.name + "/" + f["game"].astype(str)
        frames.append(f)
    df = T.fill_after_concat(pd.concat(frames, ignore_index=True), zero)
    for k in zero:
        c = f"f_{k}"
        df[c] = df[c].fillna(0) if c in df.columns else 0.0
    for c in [c for c in df.columns if c.startswith(("f_", "d_"))]:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float64)
    df.attrs["zero"] = zero
    return df


def sample_decisions(df: pd.DataFrame, n: int, seed: int = T.SEED) -> pd.DataFrame:
    ids = sorted(df["decision_id"].unique())
    rng = np.random.default_rng(seed)
    dead_ids = sorted(df.loc[is_dead(df), "decision_id"].unique())
    pick = set(rng.choice(ids, size=min(n, len(ids)), replace=False))
    pick |= set(dead_ids[: max(1, n // 10)])  # always some decisions holding a dead candidate
    return df[df["decision_id"].isin(pick)].copy()


def make_fixture(out: Path, pilots: list[Path], games: list[Path], head_games: list[Path]) -> dict:
    """A small composite trained here on real rows, real decisions, and the reference scores."""
    out.mkdir(parents=True, exist_ok=True)
    train_rows = bot_rows(head_games)
    zero = set(train_rows.attrs["zero"])
    feats = sorted(c for c in train_rows.columns if c.startswith("f_")) + sorted(
        c for c in train_rows.columns if c.startswith("d_")
    )
    ch = train_rows[train_rows["chosen"].astype(bool) & ~is_dead(train_rows)]
    heads = ["u_died", "u_dealt_value"]
    small = dict(T.PARAMS, num_leaves=7, min_data_in_leaf=20)
    for lab in heads:
        rows = ch[pd.to_numeric(ch[lab], errors="coerce").notna()]
        m = T.fit(rows[feats], pd.to_numeric(rows[lab]).to_numpy(float), rounds=15, params=small)
        m.save_model(str(out / f"{lab}.txt"))
        T.export_lua(m, feats, zero, out / f"head_{lab}.lua", {"target": lab})
    write_composition(out, heads, zero)
    # the ranker: pilot decisions, the graded label, raw + head features
    pr = pilot_rows(pilots)
    pr = pr[~is_dead(pr)].copy()
    comp = json.loads((out / "composition.json").read_text())
    hcols = []
    rank = pr["bot_rank"].fillna(1e9)
    first = pr.assign(_r=rank).sort_values(["decision_id", "_r", "cand_i"]).drop_duplicates("decision_id")
    for hd in comp["heads"]:
        lab = hd["label"]
        b = lgb.Booster(model_file=str(out / hd["txt"]))
        h = b.predict(_matrix(pr, b.feature_name(), zero))
        pr[f"f_h_{lab}"] = h
        bot_v = pr.loc[first.index].set_index("decision_id")[f"f_h_{lab}"]
        pr[f"f_hb_{lab}"] = h - pr["decision_id"].map(bot_v).to_numpy()
        pr[f"f_hm_{lab}"] = h - pr.groupby("decision_id")[f"f_h_{lab}"].transform("max").to_numpy()
        hcols += [f"f_h_{lab}", f"f_hb_{lab}", f"f_hm_{lab}"]
    rcols = [c for c in feats if c in pr.columns][:40] + hcols
    tr = pr[pr["covered"]].sort_values(["decision_id", "cand_i"])
    groups = tr.groupby("decision_id", sort=False).size().to_numpy()
    rp = dict(imitate.PARAMS, num_leaves=7, min_data_in_leaf=20)
    ds = lgb.Dataset(_matrix(tr, rcols, zero), label=tr["grade"].to_numpy(), group=groups, feature_name=rcols)
    rk = lgb.train(rp, ds, num_boost_round=15)
    rk.save_model(str(out / "ranker.txt"))
    T.export_lua(rk, rcols, zero, out / "ranker.lua", {"target": "fixture ranker"})
    # the decisions and the reference scores (pilot rows with their dead candidates put back: imitate keeps them)
    res = {}
    for name, df in (
        ("pilot", sample_decisions(pilot_rows(pilots), 12)),
        ("bot", sample_decisions(bot_rows(games), 12)),
    ):
        df = df.sort_values(["decision_id"], kind="stable")
        write_decisions(df, zero, out / f"decisions_{name}.lua")
        want = reference_scores(df, out)
        lines = ["return {"]
        for did, g in df.assign(_w=want).groupby("decision_id", sort=True):
            vals = ", ".join("nil" if math.isnan(v) else T.lua_num(float(v)) for v in g["_w"])
            lines.append(f"    {{ id = {json.dumps(did)}, n = {len(g)}, want = {{ {vals} }} }},")
        lines.append("}")
        (out / f"expected_{name}.lua").write_text("\n".join(lines) + "\n", encoding="utf-8")
        res[name] = {
            "decisions": int(df["decision_id"].nunique()),
            "rows": int(len(df)),
            "dead": int(is_dead(df).sum()),
        }
        res[name]["parity"] = parity(df, out, out / f"_check_{name}.lua")
        (out / f"_check_{name}.lua").unlink()
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("action", choices=("describe", "parity", "fixture"))
    ap.add_argument("dir", type=Path)
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--games", nargs="*", type=Path, default=[])
    ap.add_argument("--heads-from", nargs="*", type=Path, default=[])
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--zero", type=Path, default=None, help="describe: a JSON list of the zero-default features")
    args = ap.parse_args(argv)
    if args.action == "describe":
        m = json.loads((args.dir / "metrics.json").read_text())
        zero = set(json.loads(args.zero.read_text())) if args.zero else set(m.get("zero_default") or [])
        write_composition(args.dir, list(m["heads"]), zero)
        print(json.dumps({"written": str(args.dir / "composition.lua"), "heads": list(m["heads"])}))
        return 0
    if args.action == "fixture":
        print(json.dumps(make_fixture(args.dir, args.pilots, args.games, args.heads_from), indent=2))
        return 0
    out = {}
    if args.pilots:
        out["pilot"] = parity(sample_decisions(pilot_rows(args.pilots), args.limit), args.dir, args.dir / "_pr.lua")
    if args.games:
        out["bot"] = parity(sample_decisions(bot_rows(args.games), args.limit), args.dir, args.dir / "_br.lua")
    for p in ("_pr.lua", "_br.lua"):
        if (args.dir / p).exists():
            (args.dir / p).unlink()
    print(json.dumps(out, indent=2))
    return 0 if all(v["ok"] for v in out.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
