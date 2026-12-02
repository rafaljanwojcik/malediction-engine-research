"""Learned policy, iteration 7, task A: detectors for named mistakes, validated against results.

    python scripts/policy/study7.py --out DIR --batches B010 B011 B012 B020 --pilots G.. [--labels LABELS_CSV]

Every detector is a flag on a CANDIDATE (so the explore draw can test it) computed from the recorder's own
features; the played candidate's flag is the mistake committed at that decision.

  1 lone        f_lone = 1: the recorder's lone predicate (recorder.lua, game.lua K.lone_at): no own unit within
                5" (rim) of the spot, and the spot within the straight-line reach of >= 2 enemies that can still
                act this round or >= 3 in all
  2 exposed     the deciding unit carries a relic (an attachment that is a relic card) and the spot is within
                the reach of >= 1 enemy that can still act this round (f_threat_now_n >= 1); its health fraction
                is reported
  3 husk        a husk-claim spot was on offer (some candidate with f_husk_in_claim = 1) and the candidate is not
                one; at the round level: the enemy claimed a husk in a round where the deciding side declined
                such a spot
  4 deploy      not computable: deploy decisions (deploy_place) are not in the harness record (see the report)
  5 idle        the candidate is "end" while AP >= 1 and a move, charge or attack was on offer; committed, it is
                also checked in the outcome window: nothing dealt and no claim (u_dealt = 0, u_claim_pts = 0)
  6 hazard      the spot is on Hazardous terrain or the path there crosses it (f_terrain_hazardous = 1 or
                f_hazard_path > 0)
  7 bids        not computable: bids and the hand spent are not in the harness record

Cost (a), causal: over EXPLORED decisions (the recorder's grouped draw, not refused) where the draw could and
could not commit the flag: the Horvitz-Thompson difference E[y | draw commits] - E[y | draw does not] with
p = the draw's probability of committing (sum of q over flagged candidates; train.add_propensity's q from the
recorded list), y = the remaining final mastery difference (final - current) and won. Interval: bootstrap by game.
Cost (b): the mean of study5's out-of-fold y label (the change of the position value from this menu to the
seat's next recorded decision, plus the mastery gained) over played candidates that commit, minus those that do
not, in the same kind of decision (observational).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(HERE))
import build_table  # noqa: E402
import study5  # noqa: E402
import study6  # noqa: E402
import train as T  # noqa: E402

MEM = 1.5e9
DET = ("lone", "exposed", "husk", "idle", "hazard")
WEAK = ("auric", "griza", "liena")


def mem(stage: str) -> None:
    m = study6.rss()
    if m > MEM:
        print(f"STOP: {m / 1e9:.2f} GB above {MEM / 1e9:.1f} GB at {stage}", flush=True)
        sys.exit(3)


def flags(d: dict, c: dict, carrier: bool, claim_on_offer: bool, move_offered: bool) -> dict:
    f = c.get("f") or {}
    k = c.get("kind")
    ap = float((d.get("dfeat") or {}).get("ap") or 0)
    return {
        "lone": float(f.get("lone") or 0) == 1 and k in ("move", "charge", "shift", "end"),
        "exposed": carrier and float(f.get("threat_now_n") or 0) >= 1,
        "husk": claim_on_offer and float(f.get("husk_in_claim") or 0) != 1,
        "idle": k == "end" and ap >= 1 and move_offered,
        "hazard": float(f.get("terrain_hazardous") or 0) == 1 or float(f.get("hazard_path") or 0) > 0,
    }


def game_records(rows: list[dict], pilot_only: bool = False):
    """Per decision: the played candidate's flags, ids, outcomes; per explored decision: the draw's commit
    probability per flag and whether the draw committed."""
    game = next((r for r in rows if r.get("kind") == "game"), {}) or {}
    seekers = study6.seat_seekers(game)
    levels = {pk: (str(game.get(k) or "").split(":") + [""])[1] for pk, k in (("player1", "p1"), ("player2", "p2"))}
    explore_p = float(game.get("explore") or 0)
    result = next((r for r in rows if r.get("kind") == "result"), None)
    final = {pk: float((v or {}).get("mastery") or 0) for pk, v in (result or {}).get("seats", {}).items()}
    winner = result.get("winner") if result and result.get("outcome") == "win" else None
    labels = {r["decision_id"]: r for r in build_table.label_game(rows)[0] if r.get("chosen")}
    claims_by_round: dict = {}
    for r in rows:
        if r.get("kind") == "claim":
            claims_by_round.setdefault((r.get("round"), r.get("owner")), 0)
            claims_by_round[(r.get("round"), r.get("owner"))] += 1
    recs, draws = [], []
    for d in (r for r in rows if r.get("kind") == "decision"):
        seat = d["seat"]
        if pilot_only and not d.get("pilot"):
            continue
        did = f"{d.get('run')}/{d.get('game')}/{d.get('n')}"
        cands = [c for c in d.get("candidates") or [] if not build_table.is_dead_cand(c)]
        if not cands:
            continue
        pos = d.get("position") or {}
        me = next((u for u in pos.get("units") or [] if u.get("id") == d.get("unit")), {})
        carrier = any(a in study5.RELICS for a in (me.get("attachments") or []))
        hp_frac = (float(me.get("hp") or 0) / float(me.get("max_hp") or 1)) if me else np.nan
        claim_on_offer = any(float((c.get("f") or {}).get("husk_in_claim") or 0) == 1 for c in cands)
        move_offered = any(c.get("kind") in ("move", "charge", "attack") for c in cands)
        fl = {c["i"]: flags(d, c, carrier, claim_on_offer, move_offered) for c in cands}
        dfe = d.get("dfeat") or {}
        diff_now = float(dfe.get("mastery_own") or 0) - float(dfe.get("mastery_opp") or 0)
        remain = (final[seat] - final[build_table.other(seat)] - diff_now) if final else np.nan
        won = (1.0 if winner == seat else 0.0) if winner else np.nan
        lab = labels.get(did, {})
        base = {
            "decision_id": did,
            "game": str(d.get("game")),
            "seat": seat,
            "level": levels.get(seat),
            "pilot": d.get("pilot"),
            "seeker": seekers.get(seat),
            "round": d.get("round"),
            "remain": remain,
            "won": won,
            "carrier": carrier,
            "hp_frac": hp_frac,
            "claim_on_offer": claim_on_offer,
            "u_dealt": lab.get("u_dealt"),
            "u_claim_pts": lab.get("u_claim_pts"),
            "enemy_claimed_round": claims_by_round.get((d.get("round"), build_table.other(seat)), 0),
        }
        ch = fl.get(d.get("chosen"))
        ranked = sorted((c for c in cands if c.get("bot_rank") is not None), key=lambda c: (c["bot_rank"], c["i"]))
        bf = fl.get(ranked[0]["i"]) if ranked else None
        if ch is not None:
            rec = {**base, **{f"c_{k}": v for k, v in ch.items()}}
            for k in DET:
                # a penalty would change this decision: the bot's first answer is flagged and an unflagged
                # candidate of a comparable kind (move / charge / end) exists
                rec[f"b_{k}"] = bool(bf and bf[k]) and any(
                    not f[k]
                    for i, f in fl.items()
                    if next(c for c in cands if c["i"] == i).get("kind") in ("move", "charge", "end")
                )
            recs.append(rec)
        drawn = d.get("post_explore_pick")
        if d.get("explored") and drawn is not None and not d.get("post_refused") and drawn in fl:
            groups: dict = {}
            for c in cands:
                groups.setdefault(c.get("group"), []).append(c["i"])
            q = {i: 1.0 / len(groups) / len(m) for m in groups.values() for i in m}
            dr = {
                "decision_id": did,
                "game": base["game"],
                "seat": seat,
                "level": base["level"],
                "seeker": base["seeker"],
                "remain": remain,
                "won": won,
                "explore_p": explore_p,
            }
            for k in DET:
                dr[f"p_{k}"] = sum(q[i] for i, f in fl.items() if f[k])
                dr[f"d_{k}"] = fl[drawn][k]
            draws.append(dr)
    return recs, draws


def load(dirs: list[tuple[Path, bool]]):
    recs, draws = [], []
    for d, pilot in dirs:
        for p in build_table.find_games(d):
            r, dr = game_records(build_table.read_game(p), pilot)
            key = d.name if pilot else d.name
            for x in r + dr:
                x["batch"] = key
            recs.extend(r)
            draws.extend(dr)
        mem(f"loaded {d.name}")
        print("loaded", d.name, flush=True)
    R = pd.DataFrame(recs)
    D = pd.DataFrame(draws)
    for df in (R, D):
        if len(df):
            df["game_key"] = df["batch"] + "/" + df["game"]
    return R, D


def ht(D: pd.DataFrame, k: str, y: str, boot: int = 400, baseline: str | None = None) -> dict:
    x = D[(D[f"p_{k}"] > 0) & (D[f"p_{k}"] < 1) & D[y].notna()]
    if baseline is not None:
        x = x[x[baseline].notna()]
    if len(x) < 30:
        return {"decisions": int(len(x)), "effect": None}
    p = x[f"p_{k}"].to_numpy()
    c = x[f"d_{k}"].to_numpy(float)
    v = x[y].to_numpy(float)
    if baseline is not None:
        # a control variate: a decision-level constant (the out-of-fold value before the draw) leaves the
        # estimate unbiased and removes the game's own swing from its variance
        v = v - x[baseline].to_numpy(float)
    contrib = v * (c / p - (1 - c) / (1 - p))
    g = x["game_key"].to_numpy()
    ug = np.unique(g)
    idx = {u: np.where(g == u)[0] for u in ug}
    rng = np.random.default_rng(T.SEED)
    bs = []
    for _ in range(boot):
        pick = np.concatenate([idx[u] for u in rng.choice(ug, size=len(ug))])
        bs.append(contrib[pick].mean())
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {
        "decisions": int(len(x)),
        "draws_committing": int(c.sum()),
        "effect": round(float(contrib.mean()), 3),
        "ci95": [round(float(lo), 3), round(float(hi), 3)],
    }


def rate(R: pd.DataFrame, k: str) -> dict:
    per_game = R.groupby("game_key")[f"c_{k}"].sum()
    g = per_game.to_numpy(float)
    rng = np.random.default_rng(T.SEED)
    bs = [rng.choice(g, size=len(g)).mean() for _ in range(400)] if len(g) > 1 else [g.mean()]
    return {
        "per_game": round(float(g.mean()), 3),
        "ci95": [round(float(np.percentile(bs, 2.5)), 3), round(float(np.percentile(bs, 97.5)), 3)],
        "share_of_decisions": round(float(R[f"c_{k}"].mean()), 4),
        "games": int(len(g)),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--batches", nargs="+", type=Path, required=True)
    ap.add_argument("--pilots", nargs="*", type=Path, default=[])
    ap.add_argument("--labels", type=Path, default=None, help="study5's labels.csv (out-of-fold y)")
    args = ap.parse_args(argv)
    t0 = time.time()
    R, D = load([(b, False) for b in args.batches])
    P, _ = load([(p, True) for p in args.pilots]) if args.pilots else (pd.DataFrame(), pd.DataFrame())
    mem("loaded all")
    hard = R[R["level"] == "hard"]
    out = {"decisions_hard": int(len(hard)), "games": int(hard["game_key"].nunique()), "explored": int(len(D))}
    # who won each (game, seat)
    out["detectors"] = {}
    yl = None
    if args.labels and args.labels.exists():
        lab = pd.read_csv(args.labels, usecols=["decision_id", "y", "vrem"]).set_index("decision_id")
        yl = lab["y"]
        D["vrem"] = D["decision_id"].map(lab["vrem"])
    for k in DET:
        res = {"hard": rate(hard, k)}
        hw = hard[hard["won"] == 1]
        hl = hard[hard["won"] == 0]
        res["hard_winners"] = rate(hw, k)
        res["hard_losers"] = rate(hl, k)
        if len(P):
            res["pilots"] = rate(P, k)
            pw = P[P["batch"].map(lambda g: study6.PILOT_WON.get(g, False))]
            pl = P[~P["batch"].map(lambda g: study6.PILOT_WON.get(g, False))]
            res["pilot_winners"] = rate(pw, k) if len(pw) else None
            res["pilot_losers"] = rate(pl, k) if len(pl) else None
        res["cost_a_remain"] = ht(D, k, "remain")
        res["cost_a_won"] = ht(D, k, "won")
        cv = "vrem" in D.columns
        if cv:
            res["cost_a_remain_cv"] = ht(D, k, "remain", baseline="vrem")
        res["cost_a_by_seeker"] = {
            s: ht(D[D["seeker"] == s], k, "remain", baseline="vrem" if cv else None) for s in WEAK
        }
        if yl is not None:
            r = R.assign(y=R["decision_id"].map(yl))
            r = r[r["y"].notna()]
            a, b = r.loc[r[f"c_{k}"], "y"], r.loc[~r[f"c_{k}"], "y"]
            res["cost_b_y"] = {
                "commit": round(float(a.mean()), 3),
                "not": round(float(b.mean()), 3),
                "diff": round(float(a.mean() - b.mean()), 3),
                "n_commit": int(len(a)),
            }
        res["penalty_would_change_per_game"] = round(float(hard.groupby("game_key")[f"b_{k}"].sum().mean()), 3)
        c = res.get("cost_a_remain_cv") or res["cost_a_remain"]
        res["validated"] = bool(c.get("effect") is not None and (c["ci95"][1] < 0 or c["ci95"][0] > 0))
        res["total_cost_per_game"] = (
            round(res["hard"]["per_game"] * c["effect"], 3) if c.get("effect") is not None else None
        )
        out["detectors"][k] = res
        print(
            k,
            json.dumps(
                {x: res.get(x) for x in ("hard", "cost_a_remain", "cost_a_remain_cv", "cost_a_won", "validated")}
            ),
            flush=True,
        )
    # the round-level husk definition: an enemy claim in a round where the side declined a claim spot
    hh = hard.groupby(["game_key", "seat", "round"]).agg(
        declined=("c_husk", "any"), enemy_claims=("enemy_claimed_round", "max")
    )
    out["husk_round_level"] = {
        "seat_rounds": int(len(hh)),
        "declined_and_enemy_claimed": int(((hh["declined"]) & (hh["enemy_claims"] > 0)).sum()),
        "per_game": round(float(((hh["declined"]) & (hh["enemy_claims"] > 0)).groupby(level=0).sum().mean()), 3),
    }
    idle = hard[hard["c_idle"]]
    out["idle_confirmed_in_window"] = (
        round(float(((idle["u_dealt"].fillna(0) == 0) & (idle["u_claim_pts"].fillna(0) == 0)).mean()), 4)
        if len(idle)
        else None
    )
    ex = hard[hard["c_exposed"]]
    out["exposed_hp_frac_mean"] = round(float(ex["hp_frac"].mean()), 3) if len(ex) else None
    out["wall_s"] = round(time.time() - t0)
    out["peak_gb"] = round(study6.rss() / 1e9, 2)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "detectors.json").write_text(json.dumps(out, indent=2, default=str))
    print("wall", out["wall_s"], flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
