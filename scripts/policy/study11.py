"""Learned policy, study 11: does whole-board state lift the imitation of the agent pilots?

    python scripts/policy/study11.py [--splits 20] [--hold 5] [--out scripts/cache/policy/study11]

Same data, pickers and split protocol as study10's learning curve at the full training pool (rng seed 10, --hold
test games per split, train on all the rest); only the kind model's inputs change. Feature sets:
  A  study10's (the f_* / d_* columns, activation context, per-kind f_* maxima)
  B  A + the position-value inputs (study9.position_row: v_* aggregates, claims so far), the Seeker pair and both
     seats' standard deck-tag profiles (deck_tags.py)
  C  B + a richer public description (units activated / not, engaged, distances to husks and Seekers, the deciding
     unit's rank and neighbourhood, enemies yet to activate that reach it, the own hand by type / tag / cost against
     echo, what each side did earlier this round)
  Cp C with the B + C extras permuted across decisions (a noise control: same columns, no signal)
  D  C + the pilot model (one-hot)
The candidate rankers (all-candidate and within-kind lambdarank) keep A's inputs and are shared by every set, so
the two-stage top-k differences come from the kind model alone. Everything is read through study5.PublicView at
the menu (claims, activations and earlier decisions strictly before the menu's seq); never post_*, chosen,
bot_rank, the opponent's hand or deck order.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import deck_tags  # noqa: E402
import imitate  # noqa: E402
import study5  # noqa: E402
import study6  # noqa: E402
import study9  # noqa: E402
import study10 as S  # noqa: E402

OUT = HERE.parent / "cache" / "policy" / "study11"
TAGDB = deck_tags.load()
TAGS = list(TAGDB["tags"])
TYPES = ("unit", "channel", "swift", "attachment")
PILOTS = ("opus", "sonnet", "haiku")
SETS = ("A", "B", "C", "Cp", "D")
KEY = ("kind_acc_model", "kind_ll_model", "top1_two", "top3_two")


# ---------------------------------------------------------------------------
# Decision-level extras.
# ---------------------------------------------------------------------------


def dist(a: dict, b: dict) -> float:
    return math.hypot((a.get("x") or 0) - (b.get("x") or 0), (a.get("z") or 0) - (b.get("z") or 0))


def chosen_kind(d: dict) -> str | None:
    c = next((c for c in d.get("candidates") or [] if c.get("i") == d.get("chosen")), None)
    return c.get("kind") if c else None


def num(v, default=0.0) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def board_c(d: dict, view: study5.PublicView, hist: list[tuple], uacts: list[dict]) -> dict:
    """The richer public description (set C) for decision d."""
    seat, s, rnd, uid = d["seat"], d.get("menu_seq", d["seq"]), d.get("round"), d.get("unit")
    units = view.units()
    sides = {"own": [u for u in units if u["owner"] == seat], "opp": [u for u in units if u["owner"] != seat]}
    husks = [h for h in view.husks() if h["active"]]
    seekers = {w: next((u for u in us if u["seeker"]), None) for w, us in sides.items()}
    f: dict = {}
    for w, us in sides.items():
        foe = seekers["opp" if w == "own" else "own"]
        un = [u for u in us if not u["exhausted"]]
        ex = [u for u in us if u["exhausted"]]
        f[f"{w}_n_unact"] = len(un)
        f[f"{w}_n_act"] = len(ex)
        f[f"{w}_hp_unact"] = sum(num(u["hp"]) for u in un)
        f[f"{w}_hp_act"] = sum(num(u["hp"]) for u in ex)
        f[f"{w}_engaged_unact"] = sum(1 for u in un if u["engaged"])
        near = [min(dist(u, h) for h in husks) for u in us] if husks else []
        f[f"{w}_husk_mean"] = float(np.mean(near)) if near else np.nan
        f[f"{w}_husk_within3"] = sum(1 for x in near if x <= 3)
        f[f"{w}_husk_within6"] = sum(1 for x in near if x <= 6)
        f[f"{w}_to_foe_seeker"] = min((dist(u, foe) for u in us), default=np.nan) if foe else np.nan
    me = next((u for u in sides["own"] if u["id"] == uid), None)
    if me:
        st = me.get("stats") or {}
        mates = [u for u in sides["own"] if u["id"] != uid]
        cost = study5.COSTS.get(me["card"], 0.0)
        f["me_husk"] = min((dist(me, h) for h in husks), default=np.nan)
        f["me_opp_seeker"] = dist(me, seekers["opp"]) if seekers["opp"] else np.nan
        f["me_own_seeker"] = dist(me, seekers["own"]) if seekers["own"] and not me["seeker"] else np.nan
        f["me_enemy_min"] = min((dist(me, u) for u in sides["opp"]), default=np.nan)
        f["me_enemy_unact_min"] = min((dist(me, u) for u in sides["opp"] if not u["exhausted"]), default=np.nan)
        f["me_own_within3"] = sum(1 for u in mates if dist(me, u) <= 3)
        f["me_own_within6"] = sum(1 for u in mates if dist(me, u) <= 6)
        f["me_enemy_within6"] = sum(1 for u in sides["opp"] if dist(me, u) <= 6)
        f["me_enemy_within12"] = sum(1 for u in sides["opp"] if dist(me, u) <= 12)
        f["me_rank_cost"] = sum(1 for u in mates if study5.COSTS.get(u["card"], 0.0) > cost) / max(len(mates), 1)
        f["me_rank_hp"] = sum(1 for u in mates if num(u["hp"]) > num(me["hp"])) / max(len(mates), 1)
        f["me_attachments"] = len(me.get("attachments") or [])
        f["me_carrier"] = float(any(a in study5.RELICS for a in (me.get("attachments") or [])))
        f["me_spd"] = num(st.get("spd"))
        reach = 0
        for u in sides["opp"]:
            if u["exhausted"]:
                continue
            us_ = u.get("stats") or {}
            r = max(2 * num(us_.get("spd")) + 1.5, num(us_.get("spd")) + num(us_.get("rng")) + 1.0)
            reach += dist(me, u) <= r
        f["me_reached_by_unact"] = reach
    # the own hand (public to its seat)
    hand = view.side("own", "hand") or []
    echo = num(view.side("own", "echo"))
    cards = [TAGDB["cards"].get(n) for n in hand]
    cards = [c for c in cards if c]
    costs = [num(c.get("cost"), np.nan) for c in cards]
    ok = [c for c, x in zip(cards, costs, strict=True) if not np.isnan(x) and x <= echo]
    for t in TYPES:
        f[f"hand_{t}"] = sum(1 for c in cards if c["type"] == t)
        f[f"afford_{t}"] = sum(1 for c in ok if c["type"] == t)
    for t in TAGS:
        f[f"afford_tag_{t}"] = sum(1 for c in ok if t in c["tags"])
    good = [x for x in costs if not np.isnan(x)]
    f["hand_cost_min"] = min(good) if good else np.nan
    f["hand_cost_max"] = max(good) if good else np.nan
    f["echo_minus_min"] = echo - min(good) if good else np.nan
    f["echo_minus_max"] = echo - max(good) if good else np.nan
    # what each side did earlier this round (decisions strictly before this menu; the bot's from its chosen)
    for w in ("own", "opp"):
        ks = [k for (sq, rd, st_, u, k) in hist if sq < s and rd == rnd and (st_ == seat) == (w == "own")]
        for k in S.KINDS:
            f[f"{w}_round_{k}"] = sum(1 for x in ks if x == k)
        f[f"{w}_round_acts"] = sum(
            1 for r in uacts if r["seq"] < s and r.get("round") == rnd and (r.get("owner") == seat) == (w == "own")
        )
    prev = [k for (sq, rd, st_, u, k) in hist if sq < s and st_ == seat and u != uid and rd == rnd]
    f["own_prev_act_end"] = float(bool(prev) and prev[-1] == "end")
    return f


def game_extras(path: Path) -> dict[str, dict]:
    rows = build_table.read_game(path)
    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    seekers = study6.seat_seekers(game)
    claims = [r for r in rows if r.get("kind") == "claim"]
    uacts = [r for r in rows if r.get("kind") == "uact"]
    decs = [r for r in rows if r.get("kind") == "decision"]
    hist = sorted(
        (d.get("menu_seq", d["seq"]), d.get("round"), d["seat"], d.get("unit"), chosen_kind(d))
        for d in decs
        if chosen_kind(d)
    )
    out = {}
    for d in decs:
        if not d.get("pilot"):
            continue
        seat, s = d["seat"], d.get("menu_seq", d["seq"])
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
        }
        pos = d.get("position") or {}
        fb = study9.position_row(pos, seat, cl, d.get("round"))
        fb.pop("d_round", None)  # already a d_* feature in A
        fb.update(study9.extras(seekers, seat, "tags"))
        fc = board_c(d, study5.PublicView(pos, seat), hist, uacts)
        row = {f"d_b_{k}": float(v) for k, v in fb.items()}
        row.update({f"d_c_{k}": float(v) for k, v in fc.items()})
        row.update({f"d_pilot_{p}": float(d.get("pilot") == p) for p in PILOTS})
        out[f"{d.get('run')}/{d.get('game')}/{d.get('n')}"] = row
    return out


# ---------------------------------------------------------------------------
# Evaluation (study10.fit_eval with the kind model's inputs as the only variable).
# ---------------------------------------------------------------------------


def rank_scores(tr: pd.DataFrame, te: pd.DataFrame, feats: list[str]) -> pd.DataFrame:
    cov = tr[tr["covered"]]
    rk = imitate.fit_rank(cov, feats)
    wk = imitate.fit_rank(cov[cov["kind"] == cov["p_kind"]], feats)
    t = te.copy()
    t["s_rank"] = rk.predict(t[feats].to_numpy(np.float64))
    sw = pd.Series(wk.predict(t[feats].to_numpy(np.float64)), index=t.index)
    grp = [t["decision_id"], t["kind"]]
    lse = sw.groupby(grp).transform("max")
    t["s_within"] = sw - (lse + np.log(np.exp(sw - lse).groupby(grp).transform("sum")))
    t["br"] = t["bot_rank"].fillna(1e9)
    t["hit"] = t["grade"] >= 2
    return t


def eval_set(tr, te, t, kfeats) -> tuple[pd.DataFrame, pd.Series]:
    krows_tr, kcols = S.kind_table(tr, kfeats)
    krows, _ = S.kind_table(te, kfeats)
    km = S.fit_kind(krows_tr, kcols)
    krows["pm"] = S.norm(
        pd.Series(km.predict(krows[kcols].to_numpy(np.float64)), index=krows.index), krows["decision_id"]
    )
    out = pd.DataFrame(index=pd.Index(te["decision_id"].unique(), name="decision_id"))
    tdx = te.drop_duplicates("decision_id").set_index("decision_id")
    out["g"] = tdx["g"]
    out["p_kind"] = tdx["p_kind"]
    top = krows.loc[krows.groupby("decision_id")["pm"].idxmax()].set_index("decision_id")
    out["pred_kind"] = top["kind"]
    out["kind_acc_model"] = top["y"].astype(float)
    true = krows[krows["y"] == 1].set_index("decision_id")
    out["kind_ll_model"] = -np.log(true["pm"].clip(lower=S.EPS, upper=1.0)).reindex(out.index)
    grp = [t["decision_id"], t["kind"]]
    pk = krows.set_index(["decision_id", "kind"])["pm"]
    s_two = np.log(pk.reindex(pd.MultiIndex.from_arrays(grp)).to_numpy().clip(S.EPS)) + t["s_within"].to_numpy()
    tt = t.assign(s_two=s_two)
    p = S.order_pos(tt, ["s_two"], [False])
    out["top1_two"] = (tt["hit"] & (p == 0)).groupby(tt["decision_id"]).any().astype(float)
    out["top3_two"] = (tt["hit"] & (p < 3)).groupby(tt["decision_id"]).any().astype(float)
    gain = pd.Series(km.feature_importance("gain"), index=kcols)
    return out.reset_index(), gain


# ---------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--splits", type=int, default=20)
    ap.add_argument("--hold", type=int, default=5)
    ap.add_argument("--out", type=Path, default=OUT)
    args = ap.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    df, feats, meta = S.load()
    ex: dict[str, dict] = {}
    for g in sorted(meta.index):
        ex.update(game_extras(S.GAMES / g / "decisions" / "game_0.jsonl"))
    X = pd.DataFrame.from_dict(ex, orient="index")
    miss = set(df["decision_id"]) - set(X.index)
    assert not miss, f"{len(miss)} decisions without extras"
    X = X.reindex(sorted(df["decision_id"].unique()))
    bcols = [c for c in X.columns if c.startswith("d_b_")]
    ccols = [c for c in X.columns if c.startswith("d_c_")]
    pcols = [c for c in X.columns if c.startswith("d_pilot_")]
    # the noise control: B + C extras permuted jointly across decisions
    perm = np.random.default_rng(111).permutation(len(X))
    Xp = X[bcols + ccols].iloc[perm].set_axis(X.index)
    Xp.columns = [c.replace("d_", "d_x", 1) for c in Xp.columns]
    df = df.join(X, on="decision_id").join(Xp, on="decision_id")
    for c in [*X.columns, *Xp.columns]:
        df[c] = df[c].astype(np.float64)
    sets = {
        "A": list(feats),
        "B": [*feats, *bcols],
        "C": [*feats, *bcols, *ccols],
        "Cp": [*feats, *Xp.columns],
        "D": [*feats, *bcols, *ccols, *pcols],
    }
    banned = [c for c in sets["D"] if "source" in c or c.startswith("post_") or "bot_rank" in c or "chosen" in c]
    assert not banned, banned
    ins = df[df["in_scope"]]
    games = sorted(meta.index)
    rng = np.random.default_rng(10)  # study10.curve's seed and draw order
    rows, dec, gains = [], [], {k: [] for k in SETS}
    for s in range(args.splits):
        perm_g = list(rng.permutation(games))
        test, pool = perm_g[: args.hold], perm_g[args.hold :]
        te, tr = ins[ins["g"].isin(test)], ins[ins["g"].isin(pool)]
        t = rank_scores(tr, te, feats)
        for name in SETS:
            m, gain = eval_set(tr, te, t, sets[name])
            gains[name].append(gain)
            r = {"split": s, "set": name, "test_dec": len(m), **{k: float(m[k].mean()) for k in KEY}}
            rows.append(r)
            dec.append(m.assign(split=s, set=name))
            print(json.dumps({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    # leave one game out: train on the other 26, test on the held-out game
    lrows, ldec = [], []
    for g_ in games:
        te, tr = ins[ins["g"] == g_], ins[ins["g"] != g_]
        t = rank_scores(tr, te, feats)
        for name in SETS:
            m, _ = eval_set(tr, te, t, sets[name])
            lrows.append({"g": g_, "set": name, "test_dec": len(m), **{k: float(m[k].mean()) for k in KEY}})
            ldec.append(m.assign(set=name))
        print("logo", g_, flush=True)
    lres = pd.DataFrame(lrows)
    lres.to_csv(args.out / "logo_games.csv", index=False)
    ldd = pd.concat(ldec, ignore_index=True)
    ldd.to_csv(args.out / "logo_decisions.csv", index=False)
    lsum = {}
    lpiv = {k: lres.pivot(index="g", columns="set", values=k) for k in KEY}
    for name in SETS:
        x = ldd[ldd["set"] == name]
        e = {"pooled": {k: round(float(x[k].mean()), 4) for k in KEY}}
        for k in KEY:
            d = lpiv[k][name] - lpiv[k]["A"]
            better = (d < 0) if k == "kind_ll_model" else (d > 0)
            worse = (d > 0) if k == "kind_ll_model" else (d < 0)
            e[k] = {
                "game_mean": round(float(lpiv[k][name].mean()), 4),
                "d_vs_A": round(float(d.mean()), 4),
                "se": round(float(d.std(ddof=1) / math.sqrt(len(d))), 4),
                "better": int(better.sum()),
                "worse": int(worse.sum()),
            }
        lsum[name] = e
    res = pd.DataFrame(rows)
    res.to_csv(args.out / "splits.csv", index=False)
    dd = pd.concat(dec, ignore_index=True)
    dd.to_csv(args.out / "decisions.csv", index=False)
    summary: dict = {"features": {k: len(v) for k, v in sets.items()}, "decisions": int(ins["decision_id"].nunique())}
    summary["logo"] = lsum
    # reproduction: A against study10's curve at the full pool
    s10 = pd.read_csv(S.OUT / "curve.csv")
    s10 = s10[s10["n_games"] == s10["n_games"].max()].set_index("split")
    a = res[res["set"] == "A"].set_index("split")
    summary["repro_max_abs_diff"] = {k: float((a[k] - s10.loc[a.index, k]).abs().max()) for k in KEY}
    piv = {k: res.pivot(index="split", columns="set", values=k) for k in KEY}
    summary["sets"] = {}
    for name in SETS:
        e = {}
        for k in KEY:
            x = piv[k][name]
            d = x - piv[k]["A"]
            e[k] = {
                "mean": round(float(x.mean()), 4),
                "sd": round(float(x.std()), 4),
                "d_vs_A": round(float(d.mean()), 4),
                "se": round(float(d.std(ddof=1) / math.sqrt(len(d))), 4),
            }
        summary["sets"][name] = e
    best = max(("B", "C", "D"), key=lambda n: piv["kind_acc_model"][n].mean())
    summary["best"] = best
    g = pd.concat(gains[best], axis=1).mean(axis=1).sort_values(ascending=False)
    summary["top_gain_" + best] = {k: round(float(v), 1) for k, v in g.head(15).items()}
    gb = pd.concat(gains[best], axis=1).mean(axis=1)
    summary["gain_share_" + best] = {
        "A": round(
            float(gb[[c for c in gb.index if not c.startswith(("d_b_", "d_c_", "d_pilot_"))]].sum() / gb.sum()), 3
        ),
        "B": round(float(gb[[c for c in gb.index if c.startswith("d_b_")]].sum() / gb.sum()), 3),
        "C": round(float(gb[[c for c in gb.index if c.startswith("d_c_")]].sum() / gb.sum()), 3),
        "pilot": round(float(gb[[c for c in gb.index if c.startswith("d_pilot_")]].sum() / gb.sum()), 3),
    }
    for tag, src in (("splits", dd), ("logo", ldd)):
        for name in ("A", best):
            x = src[src["set"] == name]
            ct = pd.crosstab(x["p_kind"], x["pred_kind"])
            ct.to_csv(args.out / f"confusion_{tag}_{name}.csv")
            summary[f"confusion_{tag}_{name}"] = ct.to_dict(orient="index")
            ok = x.assign(ok=x["p_kind"] == x["pred_kind"])
            summary[f"recall_{tag}_{name}"] = ok.groupby("p_kind")["ok"].mean().round(3).to_dict()
            summary[f"precision_{tag}_{name}"] = ok.groupby("pred_kind")["ok"].mean().round(3).to_dict()
    (args.out / "results.json").write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")
    print(json.dumps(summary, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
