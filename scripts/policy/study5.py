"""Learned policy, iteration 5: a position-value model V and a reward label y built on it.

    python scripts/policy/study5.py --selftest
    python scripts/policy/study5.py --out DIR --step audit|value|label|scan|judges|export --batches B010 B011 B012
        [--pilots G..] [--export-to DIR]

THE OWNER'S RULE: no hidden information of the opponent enters V. Allowed: everything on the table (units, their
health, stats, attachments, exhausted / engaged, husks), both sides' mastery, echo, hand SIZE, deck size, discard
size, Seeker and legacy (face up), the public event trail (claims so far), round and AP; the deciding seat's own
hand and deck size. Forbidden: the opponent's hand (names), deck order, face-down bids, unrevealed cards. The
reader (PublicView) refuses a forbidden key and the selftest checks it, and that V's input does not move when the
opponent's hand changes.

V (two LightGBM models on one row per decision, from the deciding seat's view): `remain` = final mastery
difference minus the current one (what is still to come), and `won`. Features: the decision's d_* plus the
aggregates of position_features. Holdouts: the last 100 games of the first batch, the last 60 of each other.

y (the reward label) for a decision of seat S at menu seq s, unit u:
    window end  e = u's next activation, its defeat, or the game's result (u_value's window)
    after       A = the first recorded decision of S with menu_seq >= e (any unit of S)
    y = (diff(A) - diff(s)) + Vremain(A) - Vremain(s)        diff = S's mastery minus the other side's
    no A (the game ended first): y = (final diff - diff(s)) + 0 - Vremain(s)  (the final difference realised)
    no result row (an unfinished game): y missing
V values are out of fold by game (5 folds over the training games; the holdout games by the model trained on all
training games). y3 = sign(diff(A or final) - diff(s)): -1 bad, 0 neutral, +1 good.
"""

from __future__ import annotations

import argparse
import gc
import json
import math
import os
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
import train as T  # noqa: E402

SIDE_KEYS_PUBLIC = ("deck_size", "discard_size", "echo", "hand_size", "mastery", "seeker", "legacy")
SIDE_KEYS_OWN_ONLY = ("hand",)
FORBIDDEN_OPP = ("hand", "deck", "deck_order", "bid", "bids", "face_down", "hidden")
UNIT_KEYS = (
    "attachments",
    "card",
    "engaged",
    "exhausted",
    "hp",
    "id",
    "max_hp",
    "owner",
    "placed",
    "seeker",
    "stats",
    "x",
    "z",
)
WIN_AT = 40
V_PARAMS = dict(T.PARAMS, num_leaves=31, min_data_in_leaf=100)
V_ROUNDS = 400


class ForbiddenField(Exception):
    pass


class PublicView:
    """The position as the deciding seat may see it. Every read goes through get()."""

    def __init__(self, position: dict, seat: str):
        self.p = position or {}
        self.seat = seat

    def side(self, who: str, key: str):
        pk = self.seat if who == "own" else build_table.other(self.seat)
        if who == "opp" and (key in FORBIDDEN_OPP or key not in SIDE_KEYS_PUBLIC):
            raise ForbiddenField(f"opponent field {key!r}")
        if who == "own" and key not in SIDE_KEYS_PUBLIC + SIDE_KEYS_OWN_ONLY:
            raise ForbiddenField(f"own field {key!r}")
        return ((self.p.get("players") or {}).get(pk) or {}).get(key)

    def units(self) -> list[dict]:
        out = []
        for u in self.p.get("units") or []:
            out.append({k: u.get(k) for k in UNIT_KEYS})
        return out

    def husks(self) -> list[dict]:
        return [{k: h.get(k) for k in ("active", "id", "x", "z")} for h in self.p.get("husks") or []]


def relic_names() -> set[str]:
    db = json.loads((ROOT / "data" / "card_database.json").read_text(encoding="utf-8"))
    return {c["name"] for c in db["cards"] if c.get("card_type") == "relic"}


def card_costs() -> dict[str, float]:
    db = json.loads((ROOT / "data" / "card_database.json").read_text(encoding="utf-8"))
    out = {}
    for c in db["cards"]:
        try:
            out[c["name"]] = float(c.get("echo_cost"))
        except (TypeError, ValueError):
            continue  # "X" costs and cards without one: worth from the trail only
    return out


RELICS = relic_names()
COSTS = card_costs()


def position_features(view: PublicView, worth: dict[str, float], claims: dict[str, int]) -> dict:
    """The public aggregates of a position, oriented to the deciding seat (own_ / opp_)."""
    f: dict = {}
    seat = view.seat
    units = view.units()
    sides = {"own": [u for u in units if u["owner"] == seat], "opp": [u for u in units if u["owner"] != seat]}
    for who, us in sides.items():
        w = [worth.get(u["id"], COSTS.get(u["card"], np.nan)) for u in us]
        hp = [float(u["hp"] or 0) for u in us]
        mh = [float(u["max_hp"] or 0) or 1.0 for u in us]
        carr = [any(a in RELICS for a in (u["attachments"] or [])) for u in us]
        seek = [u for u in us if u["seeker"]]
        f[f"v_{who}_units"] = len(us)
        f[f"v_{who}_hp"] = sum(hp)
        f[f"v_{who}_hp_frac"] = sum(hp) / sum(mh) if us else np.nan
        f[f"v_{who}_worth"] = float(np.nansum(w)) if us else 0.0
        f[f"v_{who}_worth_unact"] = float(np.nansum([x for x, u in zip(w, us, strict=True) if not u["exhausted"]]))
        f[f"v_{who}_worth_exh"] = float(np.nansum([x for x, u in zip(w, us, strict=True) if u["exhausted"]]))
        f[f"v_{who}_engaged"] = sum(1 for u in us if u["engaged"])
        f[f"v_{who}_carriers"] = sum(carr)
        f[f"v_{who}_carrier_hp"] = sum(h for h, c in zip(hp, carr, strict=True) if c)
        f[f"v_{who}_seeker_hp"] = float(seek[0]["hp"] or 0) if seek else 0.0
        f[f"v_{who}_seeker_hp_frac"] = (float(seek[0]["hp"] or 0) / (float(seek[0]["max_hp"] or 1))) if seek else 0.0
        m = view.side(who, "mastery") or 0
        f[f"v_{who}_mastery"] = float(m)
        f[f"v_{who}_to_win"] = float(WIN_AT - m)
        for k in ("echo", "hand_size", "deck_size", "discard_size"):
            v = view.side(who, k)
            f[f"v_{who}_{k}"] = float(v) if v is not None else np.nan
        f[f"v_{who}_claims"] = float(claims.get(who, 0))
    f["v_mastery_diff"] = f["v_own_mastery"] - f["v_opp_mastery"]
    f["v_worth_diff"] = f["v_own_worth"] - f["v_opp_worth"]
    f["v_hp_diff"] = f["v_own_hp"] - f["v_opp_hp"]
    open_h = [h for h in view.husks() if h["active"]]
    f["v_husks_open"] = len(open_h)
    own_d, opp_d = [], []
    for h in open_h:
        for who, dst in (("own", own_d), ("opp", opp_d)):
            ds = [math.hypot((u["x"] or 0) - h["x"], (u["z"] or 0) - h["z"]) for u in sides[who]]
            dst.append(min(ds) if ds else np.nan)
    f["v_husk_own_min"] = float(np.nanmin(own_d)) if own_d and not np.all(np.isnan(own_d)) else np.nan
    f["v_husk_opp_min"] = float(np.nanmin(opp_d)) if opp_d and not np.all(np.isnan(opp_d)) else np.nan
    f["v_husks_own_closer"] = float(sum(1 for a, b in zip(own_d, opp_d, strict=True) if a < b))
    f["v_husk_margin"] = float(np.nansum([b - a for a, b in zip(own_d, opp_d, strict=True)])) if open_h else 0.0
    return f


# ---------------------------------------------------------------------------
# Per-game tables.
# ---------------------------------------------------------------------------


def game_rows(rows: list[dict]) -> list[dict]:
    """One dict per decision: ids, the public features (d_* and v_*), the targets, the window's ends."""
    result = next((r for r in rows if r.get("kind") == "result"), None)
    uacts = [r for r in rows if r.get("kind") == "uact"]
    defeats = [r for r in rows if r.get("kind") == "defeat"]
    claims = [r for r in rows if r.get("kind") == "claim"]
    worth = {r["unit"]: float(r["worth"]) for r in uacts if r.get("worth") is not None}
    for r in defeats:
        if r.get("worth") is not None:
            worth.setdefault(r["unit"], float(r["worth"]))
    final = None
    if result is not None and result.get("seats"):
        final = {pk: float((v or {}).get("mastery") or 0) for pk, v in result["seats"].items()}
    winner = result.get("winner") if result and result.get("outcome") == "win" else None
    out = []
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat, s, uid = d["seat"], d.get("menu_seq", d["seq"]), d.get("unit")
        view = PublicView(d.get("position") or {}, seat)
        cl = {
            "own": sum(1 for c in claims if c["seq"] < s and c.get("owner") == seat),
            "opp": sum(1 for c in claims if c["seq"] < s and c.get("owner") != seat),
        }
        f = position_features(view, worth, cl)
        for k, v in (d.get("dfeat") or {}).items():
            f[f"d_{k}"] = v
        nxt = [r["seq"] for r in uacts if r["unit"] == uid and r["seq"] > s]
        died = [r["seq"] for r in defeats if r.get("unit") == uid and r["seq"] > s]
        ends = ([min(nxt)] if nxt else []) + ([died[0]] if died else [])
        f.update(
            {
                "decision_id": f"{d.get('run')}/{d.get('game')}/{d.get('n')}",
                "game": str(d.get("game")),
                "seat": seat,
                "menu_seq": s,
                "win_end": min(ends) if ends else math.inf,
                "result_seq": result["seq"] if result else math.inf,
                "final_diff": (final[seat] - final[build_table.other(seat)]) if final else np.nan,
                "won": (1.0 if winner == seat else 0.0) if winner else np.nan,
                "decided": winner is not None,
            }
        )
        out.append(f)
    return out


def load_values(batches: list[Path]) -> pd.DataFrame:
    frames = []
    for i, b in enumerate(batches):
        paths = build_table.find_games(b)
        nums = sorted(int(p.name.split("_")[1].split(".")[0]) for p in paths)
        hold = set(nums[-(100 if i == 0 else 60) :])
        for p in paths:
            g = game_rows(build_table.read_game(p))
            if not g:
                continue
            f = pd.DataFrame(g)
            f["batch"] = b.name
            f["game_no"] = int(p.name.split("_")[1].split(".")[0])
            f["hold"] = f["game_no"].isin(hold)
            frames.append(f)
    df = pd.concat(frames, ignore_index=True)
    df["game_key"] = df["batch"] + "/" + df["game"]
    for c in [c for c in df.columns if c.startswith("d_role_")]:
        df[c] = df[c].fillna(0)
    for c in [c for c in df.columns if c.startswith(("d_", "v_"))]:
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float32)
    df["remain"] = df["final_diff"] - df["v_mastery_diff"]
    return df


def v_feats(df: pd.DataFrame) -> list[str]:
    return sorted(c for c in df.columns if c.startswith("v_")) + sorted(c for c in df.columns if c.startswith("d_"))


def fit_v(tr: pd.DataFrame, feats: list[str], target: str, rounds: int = V_ROUNDS) -> lgb.Booster:
    tr = tr[tr[target].notna()]
    p = dict(V_PARAMS, objective="binary") if target == "won" else V_PARAMS
    return lgb.train(
        p, lgb.Dataset(tr[feats].to_numpy(np.float64), label=tr[target].to_numpy(float), feature_name=feats), rounds
    )


def oof_v(df: pd.DataFrame, feats: list[str], target: str) -> np.ndarray:
    """V out of fold by game: training games by 5 folds, holdout games by the model on all training games."""
    out = np.full(len(df), np.nan)
    trm = ~df["hold"].to_numpy()
    tr = df[trm]
    parts = T.folds_by_game(tr["game_key"].to_numpy(), 5, T.SEED)
    for vg in parts:
        va = df["game_key"].isin(vg).to_numpy() & trm
        m = fit_v(df[trm & ~va], feats, target)
        out[va] = m.predict(df.loc[va, feats].to_numpy(np.float64))
    m = fit_v(tr, feats, target)
    out[~trm] = m.predict(df.loc[~trm, feats].to_numpy(np.float64))
    return out


# ---------------------------------------------------------------------------
# The label.
# ---------------------------------------------------------------------------


def add_label(df: pd.DataFrame, vrem: np.ndarray) -> pd.DataFrame:
    df = df.assign(vrem=vrem)
    df["y"] = np.nan
    df["y_mastery"] = np.nan
    df["after_id"] = None
    for _, g in df.groupby(["game_key", "seat"], sort=False):
        g = g.sort_values("menu_seq")
        seqs = g["menu_seq"].to_numpy()
        for idx, r in g.iterrows():
            end = r["win_end"]
            if not math.isfinite(end) or end > r["result_seq"]:
                end = r["result_seq"]
            j = np.searchsorted(seqs, end, side="left") if math.isfinite(end) else len(seqs)
            if j < len(seqs) and math.isfinite(end):
                a = g.iloc[j]
                dm = float(a["v_mastery_diff"] - r["v_mastery_diff"])
                y = dm + float(a["vrem"]) - float(r["vrem"])
                df.at[idx, "after_id"] = a["decision_id"]
            elif not np.isnan(r["final_diff"]):
                dm = float(r["final_diff"] - r["v_mastery_diff"])
                y = dm - float(r["vrem"])
            else:
                continue
            df.at[idx, "y"] = y
            df.at[idx, "y_mastery"] = dm
    df["y3"] = np.sign(df["y_mastery"])
    return df


# ---------------------------------------------------------------------------
# Steps.
# ---------------------------------------------------------------------------


def step_value(df: pd.DataFrame) -> dict:
    feats = v_feats(df)
    out = {"features": len(feats), "rows": int(len(df)), "holdout_rows": int(df["hold"].sum())}
    tr_games = df.loc[~df["hold"]].drop_duplicates("game_key").sort_values(["batch", "game_no"])["game_key"].tolist()
    ho = df[df["hold"] & df["remain"].notna()]
    rng = np.random.default_rng(T.SEED)
    order = list(rng.permutation(tr_games))
    curve = {}
    for n in (250, 500, len(order)):
        sub = df[df["game_key"].isin(set(order[:n]))]
        m = fit_v(sub, feats, "remain")
        p = m.predict(ho[feats].to_numpy(np.float64))
        y = ho["remain"].to_numpy(float)
        curve[n] = {
            "rmse_final": round(T.rmse(p + ho["v_mastery_diff"], ho["final_diff"]), 3),
            "rmse_baseline": round(T.rmse(ho["v_mastery_diff"].to_numpy(float), ho["final_diff"].to_numpy(float)), 3),
            "spearman_final": round(
                T.spearman(p + ho["v_mastery_diff"].to_numpy(float), ho["final_diff"].to_numpy(float)), 4
            ),
            "spearman_remain": round(T.spearman(p, y), 4),
        }
        print("V curve", n, curve[n], flush=True)
        gc.collect()
    out["curve"] = curve
    m = fit_v(df[~df["hold"]], feats, "remain")
    mw = fit_v(df[~df["hold"]], feats, "won")
    p = m.predict(ho[feats].to_numpy(np.float64)) + ho["v_mastery_diff"].to_numpy(float)
    by = {}
    for rd, g in ho.assign(_p=p).groupby(np.minimum(ho["d_round"].fillna(0), 8)):
        by[int(rd)] = {
            "rows": int(len(g)),
            "rmse_V": round(T.rmse(g["_p"].to_numpy(), g["final_diff"].to_numpy(float)), 3),
            "rmse_baseline": round(T.rmse(g["v_mastery_diff"].to_numpy(float), g["final_diff"].to_numpy(float)), 3),
            "spearman_V": round(T.spearman(g["_p"].to_numpy(), g["final_diff"].to_numpy(float)), 4),
            "spearman_baseline": round(
                T.spearman(g["v_mastery_diff"].to_numpy(float), g["final_diff"].to_numpy(float)), 4
            ),
        }
    out["by_round"] = by
    hw = ho[ho["won"].notna()]
    pw = mw.predict(hw[feats].to_numpy(np.float64))
    cal = []
    for lo in np.arange(0, 1.0, 0.1):
        sel = (pw >= lo) & (pw < lo + 0.1)
        if sel.sum():
            cal.append(
                {
                    "bin": f"{lo:.1f}-{lo + 0.1:.1f}",
                    "n": int(sel.sum()),
                    "pred": round(float(pw[sel].mean()), 3),
                    "won": round(float(hw["won"].to_numpy()[sel].mean()), 3),
                }
            )
    out["won_calibration"] = cal
    out["won_brier"] = round(float(np.mean((pw - hw["won"].to_numpy()) ** 2)), 4)
    out["won_brier_base"] = round(float(np.mean((hw["won"].mean() - hw["won"].to_numpy()) ** 2)), 4)
    out["won_auc"] = round(_auc(hw["won"].to_numpy(int), pw), 4)
    gain = m.feature_importance(importance_type="gain")
    out["remain_top"] = [f for f, _ in sorted(zip(feats, gain, strict=True), key=lambda t: -t[1])][:15]
    return out


def _auc(y, p):
    order = np.argsort(p)
    r = np.empty(len(p))
    r[order] = np.arange(1, len(p) + 1)
    n1 = y.sum()
    n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else float("nan")


def step_label(df: pd.DataFrame, cache: Path) -> dict:
    feats = v_feats(df)
    vrem = oof_v(df, feats, "remain")
    df = add_label(df, vrem)
    keep = [
        "decision_id",
        "game_key",
        "seat",
        "hold",
        "y",
        "y_mastery",
        "y3",
        "vrem",
        "after_id",
        "final_diff",
        "v_mastery_diff",
        "d_round",
    ]
    df[keep].to_csv(cache, index=False)
    lab = df[df["y"].notna()]
    return {
        "decisions": int(len(df)),
        "labelled": int(len(lab)),
        "after_is_a_decision": round(float(lab["after_id"].notna().mean()), 4),
        "after_is_game_end": round(float(lab["after_id"].isna().mean()), 4),
        "y": {"mean": round(float(lab["y"].mean()), 3), "sd": round(float(lab["y"].std()), 3)},
        "y_mastery": {"mean": round(float(lab["y_mastery"].mean()), 3), "sd": round(float(lab["y_mastery"].std()), 3)},
        "y3_share": {str(int(k)): round(float(v), 4) for k, v in lab["y3"].value_counts(normalize=True).items()},
        "vrem_sd": round(float(lab["vrem"].std()), 3),
    }


def bulk(batches: list[Path], cache: Path):
    """Candidate rows (study2's lean loader: chosen rows of training games, every row of holdout games) with y."""
    import study2

    frames, zero = [], set()
    for i, b in enumerate(batches):
        f, z = study2.load_batch(b, 100 if i == 0 else 60)
        frames.append(f)
        zero |= z
    df, feats = study2.finish(frames, zero)
    lab = pd.read_csv(cache).set_index("decision_id")
    for c in ("y", "y_mastery", "y3"):
        df[c] = df["decision_id"].map(lab[c]).astype(float)
    return df, feats, zero


def step_scan(batches: list[Path], cache: Path) -> dict:
    import study2

    df, feats, _ = bulk(batches, cache)
    tr = df[~df["hold"]]
    ho = df[df["hold"]]
    ch = df[df["chosen"]]
    out = {
        "loudness": {
            c: {"sd": round(float(ch[c].std()), 3), "zero_share": round(float((ch[c] == 0).mean()), 3)}
            for c in ("y", "y_mastery", "u_value", "mastery_swing_2")
        },
        "corr": {
            "y_u_value": round(float(ch["y"].corr(ch["u_value"])), 3),
            "y_ms2": round(float(ch["y"].corr(ch["mastery_swing_2"])), 3),
            "y_mastery_ms1": round(float(ch["y_mastery"].corr(ch["mastery_swing_1"])), 3),
        },
    }
    for lab in ("y", "u_value"):
        out[lab] = {}
        for vname in ("A+ipw", "A+explored"):
            f = study2.fit_adv(tr, feats, lab, vname)
            out[lab][vname] = {
                "holdout": study2.judge(f, ho, feats, lab),
                "five_fold": study2.five_fold(tr, feats, lab, vname, [study2.DEFAULT])[0],
            }
            print(lab, vname, out[lab][vname], flush=True)
            gc.collect()
    games = tr.drop_duplicates("game_key")["game_key"].tolist()
    rng = np.random.default_rng(T.SEED)
    order = list(rng.permutation(games))
    out["curve_y_A+ipw"] = {}
    for n in (250, 500, len(order)):
        f = study2.fit_adv(tr[tr["game_key"].isin(set(order[:n]))], feats, "y", "A+ipw")
        out["curve_y_A+ipw"][n] = study2.judge(f, ho, feats, "y")
        print("curve", n, out["curve_y_A+ipw"][n], flush=True)
    return out


def step_judges(batches: list[Path], cache: Path, pilots: list[Path], dest: Path, margin: float) -> dict:
    import study2

    df, feats, zero = bulk(batches, cache)
    tr = df[~df["hold"]]
    ho = df[df["hold"]]
    f = study2.fit_adv(tr, feats, "y", "A+ipw")
    dest.mkdir(parents=True, exist_ok=True)
    f["model"].save_model(str(dest / "model.txt"))
    T.export_lua(f["model"], feats, zero, dest / "model.lua", {"target": "y", "variant": "A+ipw"})
    sample = df[df["hold"]].sample(n=2000, random_state=T.SEED)
    T.write_parity_rows(sample, feats, zero, dest / "parity_rows.lua")
    par = T.parity(dest / "model.lua", dest / "parity_rows.lua", f["model"].predict(sample[feats].to_numpy(np.float64)))
    out = {
        "parity": par,
        "train_rows": f["train_rows"],
        "weights": f["weights"],
        "holdout": study2.judge(f, ho, feats, "y"),
    }
    study2.OUTCOMES = ("u_value", "s_value", "mastery_swing_2", "won", "y")
    h = study2.actions(f, ho, feats)
    out["D"] = study2.dvalue(h, ("won", "mastery_swing_2", "y"), (0.0, margin))
    cc = study2.step_crosscheck(pilots, dest)
    winners = {g for g, w in PILOT_WON.items() if w}
    out["pilot_vs_bot"] = cc["games"]
    rows = []
    for g, x in cc["games"].items():
        rows.append(
            {
                "game": g.split("/")[0],
                "won": g.split("/")[0] in winners,
                "diff": x["mean_diff_all"],
                "diff_when_differs": x["mean_diff_when_differs"],
                "n": x["decisions"],
            }
        )
    t = pd.DataFrame(rows)
    out["winners_vs_losers"] = {
        "winners_mean_diff": round(float(t.loc[t["won"], "diff"].mean()), 4),
        "losers_mean_diff": round(float(t.loc[~t["won"], "diff"].mean()), 4),
        "winners_when_differs": round(float(t.loc[t["won"], "diff_when_differs"].mean()), 4),
        "losers_when_differs": round(float(t.loc[~t["won"], "diff_when_differs"].mean()), 4),
        "games_pilot_above_bot": int((t["diff"] > 0).sum()),
        "games": int(len(t)),
    }
    keys = (
        "model_kind",
        "bot_kind",
        "model_top1",
        "bot_top1",
        "model_top3",
        "bot_top3",
        "model_w3",
        "bot_w3",
        "uniform_top1",
        "model_dist_median",
        "bot_dist_median",
    )
    out["pilot_graded"] = {k: {kk: v.get(kk) for kk in keys} for k, v in cc["pickers"].items()}
    gain = f["model"].feature_importance(importance_type="gain")
    meta = {
        "label": "y",
        "variant": "A+ipw",
        "settings": "train.PARAMS, 300 rounds, clip 50",
        "data": [b.name for b in batches],
        "train_rows": f["train_rows"],
        "parity": par,
        "holdout": out["holdout"],
        "recommended_margin": margin,
        "importance_top20": sorted(zip(feats, gain.tolist(), strict=True), key=lambda t: -t[1])[:20],
        "label_definition": __doc__.split("y (the reward label)")[1].strip()[:1200],
    }
    (dest / "metrics.json").write_text(json.dumps(meta, indent=2, default=str))
    return out


def step_export_value(df: pd.DataFrame, dest: Path) -> dict:
    feats = v_feats(df)
    dest.mkdir(parents=True, exist_ok=True)
    out = {}
    for target in ("remain", "won"):
        m = fit_v(df[~df["hold"]], feats, target)
        m.save_model(str(dest / f"{target}.txt"))
        T.export_lua(m, feats, set(), dest / f"{target}.lua", {"target": target})
        out[target] = {"trees": m.num_trees()}
    meta = {
        "targets": {
            "remain": "final mastery difference minus the current one (the deciding seat's view)",
            "won": "the deciding seat wins (binary; log-odds in Lua)",
        },
        "features": feats,
        "feature_source": "scripts/policy/study5.py position_features (v_*: public aggregates of the stored "
        "position through PublicView) and the decision's d_*; the Lua side has no v_* features today",
        "data": sorted(df["batch"].unique()),
        "train_games": int(df.loc[~df["hold"], "game_key"].nunique()),
        "params": V_PARAMS,
        "rounds": V_ROUNDS,
        "hidden_information": "none: PublicView refuses the opponent hand / deck / bids (study5 --selftest)",
    }
    (dest / "metrics.json").write_text(json.dumps(meta, indent=2, default=str))
    return out


PILOT_WON = {
    "g01": False,
    "g02": True,
    "g03": False,
    "g04": True,
    "g05": True,
    "g06": False,
    "g07": True,
    "g08": True,
    "g09": True,
    "g10": True,
    "g11": True,
    "g12": True,
    "g13": False,
    "g14": True,
    "g15": True,
}


def selftest() -> int:
    pos = {
        "players": {
            "player1": {
                "mastery": 10,
                "echo": 3,
                "hand_size": 2,
                "deck_size": 20,
                "discard_size": 1,
                "hand": ["A", "B"],
            },
            "player2": {"mastery": 5, "echo": 4, "hand_size": 3, "deck_size": 19, "discard_size": 0},
        },
        "units": [
            {
                "id": "u1",
                "owner": "player1",
                "card": "X",
                "hp": 5,
                "max_hp": 10,
                "attachments": [],
                "exhausted": False,
                "engaged": False,
                "seeker": True,
                "x": 0,
                "z": 0,
                "placed": True,
            },
            {
                "id": "u2",
                "owner": "player2",
                "card": "Y",
                "hp": 8,
                "max_hp": 8,
                "attachments": [sorted(RELICS)[0]],
                "exhausted": True,
                "engaged": False,
                "seeker": False,
                "x": 3,
                "z": 4,
                "placed": True,
            },
        ],
        "husks": [{"active": True, "id": "h", "x": 0, "z": 10}],
    }
    view = PublicView(pos, "player1")
    for bad in FORBIDDEN_OPP:
        try:
            view.side("opp", bad)
        except ForbiddenField:
            continue
        raise AssertionError(f"reading the opponent's {bad!r} must be refused")
    f1 = position_features(view, {"u1": 4.0, "u2": 6.0}, {"own": 1, "opp": 0})
    # the opponent's hidden hand changes: V's input must not move
    pos2 = json.loads(json.dumps(pos))
    pos2["players"]["player2"]["hand"] = ["SECRET", "CARDS", "HERE"]
    pos2["players"]["player2"]["deck_order"] = ["Z"]
    f2 = position_features(PublicView(pos2, "player1"), {"u1": 4.0, "u2": 6.0}, {"own": 1, "opp": 0})
    assert json.dumps(f1, sort_keys=True, default=str) == json.dumps(f2, sort_keys=True, default=str)
    assert f1["v_opp_carriers"] == 1 and f1["v_own_seeker_hp"] == 5 and f1["v_mastery_diff"] == 5
    assert f1["v_opp_worth_exh"] == 6 and f1["v_own_worth_unact"] == 4
    assert abs(f1["v_husk_own_min"] - 10) < 1e-9 and abs(f1["v_husk_opp_min"] - math.hypot(3, 6)) < 1e-9
    # no feature name reveals a hand's contents
    assert not [k for k in f1 if "hand" in k and not k.endswith("hand_size")], f1
    print("selftest OK")
    return 0


ARGS = None


def main(argv: list[str] | None = None) -> int:
    global ARGS
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--out", type=Path)
    ap.add_argument("--step", choices=("value", "label", "scan", "judges", "export"))
    ap.add_argument("--batches", nargs="*", type=Path, default=[])
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--export-to", type=Path)
    ap.add_argument("--margin", type=float, default=1.0, help="judges: the second offline-value margin (fixed: 1)")
    ARGS = ap.parse_args(argv)
    if ARGS.selftest:
        return selftest()
    t0 = time.time()
    cache = ARGS.out / "labels.csv"
    ARGS.out.mkdir(parents=True, exist_ok=True)
    if ARGS.step == "scan":
        res = step_scan(ARGS.batches, cache)
    elif ARGS.step == "judges":
        res = step_judges(ARGS.batches, cache, ARGS.pilots, ARGS.export_to, ARGS.margin)
    else:
        df = load_values(ARGS.batches)
        print(f"V rows {len(df)} ({int(df['hold'].sum())} holdout), {len(v_feats(df))} features", flush=True)
        if ARGS.step == "value":
            res = step_value(df)
        elif ARGS.step == "label":
            res = step_label(df, cache)
        else:
            res = step_export_value(df, ARGS.export_to)
    ARGS.out.mkdir(parents=True, exist_ok=True)
    out = {"step": ARGS.step, "wall_s": round(time.time() - t0), "result": res}
    (ARGS.out / f"{ARGS.step}.json").write_text(json.dumps(out, indent=2, sort_keys=True, default=str))
    print("wall", out["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
