"""Learned policy, stage 1: compare a policy seat against the bot, with the noise floor in the same run.

    python scripts/policy/compare.py MODEL --games 40 [--seed 1] [--workers 4] [--out DIR]
        [--policy-margin M] [--policy-mode full|kind|spot]

MODEL is a model.lua or a composite model directory (composition.lua; scripts/policy/composite.py). Or, with no
MODEL, --a-lookahead VALUE_DIR plays side A by look-ahead (scripts/bot_match/branch.lua; --la-k, --la-n,
--la-leak passed through); the control run then plays the same table-held dice (--rng lua), so the pairs match.

Plays two seat-swapped runs of the same games (same --seed, so the same game seeds and seekers):
  policy  A = hard + MODEL_LUA (the model plays A's "where does this unit end up" decisions) vs B = hard
  control A = hard vs B = hard (the noise floor: how far a "win rate" moves when nothing changed)
and reports, per run: A's win rate over decided games with a Wilson 95% interval, the mean mastery margin
(A minus B, every game), timeouts / errors; for the policy run also the share of policy decisions whose
pick differs from the bot's own first answer and the fallbacks (a refused pick that fell down the score
order), the picks by kind and the kind changes (from the bot's first answer's kind to the played one).
Writes DIR/compare.json; the two runs' bot_match outputs are DIR/policy and DIR/control.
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

HERE = Path(os.path.abspath(__file__)).parent
ROOT = HERE.parent.parent
BOT_MATCH = ROOT / "scripts" / "bot_match.py"


def wilson(k: int, n: int, z: float = 1.959964) -> tuple[float, float]:
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def run(
    out: Path,
    games: int,
    seed: int,
    workers: int,
    policy: Path | None,
    timeout: int,
    margin=None,
    mode=None,
    kind_allow=None,
    lookahead: dict | None = None,
    rng: str | None = None,
    intent: dict | None = None,
) -> dict:
    cmd = [
        sys.executable,
        str(BOT_MATCH),
        "--a",
        "hard",
        "--b",
        "hard",
        "--games",
        str(games),
        "--seed",
        str(seed),
        "--workers",
        str(workers),
        "--timeout",
        str(timeout),
        "--out",
        str(out),
    ]
    if policy:
        cmd += ["--a-policy", str(policy)]
        if margin is not None:
            cmd += ["--policy-margin", str(margin)]
        if mode:
            cmd += ["--policy-mode", mode]
        if kind_allow:
            cmd += ["--policy-kind-allow", kind_allow]
    if lookahead:
        cmd += ["--a-lookahead", str(lookahead["dir"])]
        for flag in ("la_k", "la_n", "la_leak", "la_depth", "la_m"):
            if lookahead.get(flag) is not None:
                cmd += ["--" + flag.replace("_", "-"), str(lookahead[flag])]
        if lookahead.get("la_true_dice"):
            cmd += ["--la-true-dice"]
        if margin is not None and not policy:
            cmd += ["--policy-margin", str(margin)]
    if intent:
        cmd += ["--a-intent", str(intent["dir"])]
        for flag in ("intent_mode", "intent_allow", "intent_min_p"):
            if intent.get(flag) is not None:
                cmd += ["--" + flag.replace("_", "-"), str(intent[flag])]
    if rng:
        cmd += ["--rng", rng]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    wall = time.time() - t0
    gpath = out / "games.jsonl"
    if not gpath.exists():
        raise SystemExit(f"bot_match failed ({p.returncode}): {p.stderr[-800:]}")
    rs = [json.loads(line) for line in gpath.read_text(encoding="utf-8").splitlines() if line.strip()]
    return summarise(rs, wall)


def summarise(rs: list[dict], wall: float) -> dict:
    decided = [r for r in rs if r.get("outcome") == "win"]
    a_wins = sum(1 for r in decided if r.get("a_won"))
    lo, hi = wilson(a_wins, len(decided))
    margins = []
    for r in rs:
        m = r.get("mastery") or {}
        a, b = r.get("a_seat"), ("player2" if r.get("a_seat") == "player1" else "player1")
        if a in m and b in m:
            margins.append((m.get(a) or 0) - (m.get(b) or 0))
    pol = [r.get("policy") for r in rs if isinstance(r.get("policy"), dict)]
    las = [r.get("lookahead") for r in rs if isinstance(r.get("lookahead"), dict)]
    ins = [r.get("intent") for r in rs if isinstance(r.get("intent"), dict)]
    dec = sum(p.get("decisions") or 0 for p in pol)
    out = {
        "games": len(rs),
        "decided": len(decided),
        "a_wins": a_wins,
        "a_rate": round(a_wins / len(decided), 4) if decided else None,
        "wilson95": [round(lo, 4), round(hi, 4)],
        "mastery_margin_mean": round(sum(margins) / len(margins), 2) if margins else None,
        "timeouts": sum(1 for r in rs if r.get("outcome") == "timeout"),
        "errors": sum(1 for r in rs if r.get("outcome") in ("error", "stuck")),
        "capped": sum(1 for r in rs if r.get("outcome") == "capped"),
        "wall_s": round(wall, 1),
    }
    if pol:
        out.update(
            {
                "policy_decisions": dec,
                "differ_share": round(sum(p.get("differ") or 0 for p in pol) / dec, 4) if dec else None,
                "override_share": round(sum(p.get("overrides") or 0 for p in pol) / dec, 4) if dec else None,
                "fallbacks": sum(p.get("fallbacks") or 0 for p in pol),
                "policy_faults": sum(p.get("faults") or 0 for p in pol),
                "policy_mode": sorted({p.get("mode") or "full" for p in pol}),
                "picks": _sum(p.get("picks") for p in pol),
                "kind_changes": _sum(p.get("kind_changes") for p in pol),
                "blocked": _sum(p.get("blocked") for p in pol),
                "picks_by_ap": {
                    ap: _sum(
                        (p.get("picks_by_ap") or {}).get(ap) if isinstance(p.get("picks_by_ap"), dict) else None
                        for p in pol
                    )
                    for ap in ("2", "1", "0")
                },
            }
        )
    if las:
        dec = sum(p.get("decisions") or 0 for p in las)
        out.update(
            {
                "lookahead_decisions": dec,
                "override_share": round(sum(p.get("overrides") or 0 for p in las) / dec, 4) if dec else None,
                "branches_per_decision": round(sum(p.get("branches") or 0 for p in las) / dec, 2) if dec else None,
                "branch_s_per_game": round(sum(p.get("branch_s") or 0 for p in las) / len(las), 1),
                "opp_reactions": sum(p.get("opp_reactions") or 0 for p in las),
                "opp_prompts": sum(p.get("opp_prompts") or 0 for p in las),
                "restore_violations": sum(p.get("digest_violations") or 0 for p in las),
                "lookahead_faults": sum(p.get("faults") or 0 for p in las),
                "picks": _sum(p.get("picks") for p in las),
                "kind_changes": _sum(p.get("kind_changes") for p in las),
            }
        )
    if ins:
        menus = sum(p.get("menus") or 0 for p in ins)
        out.update(
            {
                "intent_activations": sum(p.get("activations") or 0 for p in ins),
                "intent_menus": menus,
                "intent_predicted": _sum(p.get("predicted") for p in ins),
                "intent_constrained": _sum(p.get("constrained") for p in ins),
                "intent_consistent": _sum(p.get("consistent") for p in ins),
                "intent_fallbacks": sum(p.get("fallbacks") or 0 for p in ins),
                "intent_overrides": sum(p.get("overrides") or 0 for p in ins),
                "intent_override_share": round(sum(p.get("overrides") or 0 for p in ins) / menus, 4) if menus else None,
                "intent_faults": sum(p.get("faults") or 0 for p in ins),
            }
        )
    return out


def _sum(dicts) -> dict:
    out: dict = {}
    for d in dicts:
        if isinstance(d, dict):  # an empty Lua table arrives as []
            for k, v in d.items():
                out[k] = out.get(k, 0) + (v or 0)
    return dict(sorted(out.items(), key=lambda t: -t[1]))


def kind_table(changes: dict) -> str:
    """The kind changes as a from x to table (rows: the bot's first answer's kind; columns: played)."""
    pairs = [k.split("->") for k in changes]
    if not pairs:
        return "kind changes: none"
    rows = sorted({a for a, _ in pairs})
    cols = sorted({b for _, b in pairs})
    w = max(8, *(len(c) for c in cols + rows))
    lines = ["kind changes (bot's kind -> played kind):", " " * w + "".join(c.rjust(w) for c in cols)]
    for r in rows:
        lines.append(r.ljust(w) + "".join(str(changes.get(f"{r}->{c}", "")).rjust(w) for c in cols))
    return chr(10).join(lines)


def compare(
    model: Path,
    out: Path,
    games: int,
    seed: int,
    workers: int,
    timeout: int = 60,
    margin=None,
    mode=None,
    kind_allow=None,
    lookahead: dict | None = None,
    intent: dict | None = None,
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    # a look-ahead seat plays the table-held dice: so does the control, or the pairs are not the same games
    rng = "lua" if lookahead else None
    res = {
        "model": str(model) if model else None,
        "lookahead": {k: str(v) for k, v in lookahead.items()} if lookahead else None,
        "intent": {k: str(v) for k, v in intent.items()} if intent else None,
        "seed": seed,
        "margin": margin,
        "mode": mode or "full",
        "kind_allow": kind_allow,
        "policy": run(
            out / "policy", games, seed, workers, model, timeout, margin, mode, kind_allow, lookahead, rng, intent
        ),
        "control": run(out / "control", games, seed, workers, None, timeout, rng=rng),
    }
    (out / "compare.json").write_text(json.dumps(res, indent=2, sort_keys=True), encoding="utf-8")
    return res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "model", type=Path, nargs="?", default=None, help="a model.lua (train.py) or a composite model directory"
    )
    ap.add_argument("--a-lookahead", type=Path, default=None, help="a value model directory (study9.py)")
    ap.add_argument("--la-k", type=int, default=None)
    ap.add_argument("--la-n", type=int, default=None)
    ap.add_argument("--la-leak", choices=("full", "own"), default=None)
    ap.add_argument("--la-depth", type=int, choices=(1, 2), default=None)
    ap.add_argument("--la-m", type=int, default=None)
    ap.add_argument("--la-true-dice", action="store_true", help="look-ahead on the real dice (clairvoyant; comparison)")
    ap.add_argument("--a-intent", type=Path, default=None, help="an intent model directory (model.lua + meta.json)")
    ap.add_argument("--intent-mode", choices=("plan", "replan"), default=None)
    ap.add_argument("--intent-allow", default=None, help="only these intents (comma-separated) may override")
    ap.add_argument("--intent-min-p", type=float, default=None)
    ap.add_argument("--games", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--policy-margin", type=float, default=None)
    ap.add_argument("--policy-mode", choices=("full", "kind", "spot"), default=None)
    ap.add_argument("--policy-kind-allow", default=None, help='kind mode: "from>to,..." transitions allowed')
    args = ap.parse_args(argv)
    if not (args.model or args.a_lookahead or args.a_intent):
        ap.error("a MODEL, --a-lookahead or --a-intent is needed")
    intent = None
    if args.a_intent:
        intent = {
            "dir": args.a_intent.resolve(),
            "intent_mode": args.intent_mode,
            "intent_allow": args.intent_allow,
            "intent_min_p": args.intent_min_p,
        }
    lookahead = None
    if args.a_lookahead:
        lookahead = {
            "dir": args.a_lookahead.resolve(),
            "la_k": args.la_k,
            "la_n": args.la_n,
            "la_leak": args.la_leak,
            "la_depth": args.la_depth,
            "la_m": args.la_m,
            "la_true_dice": args.la_true_dice,
        }
    base = args.model or args.a_lookahead or args.a_intent
    out = args.out or (base.parent / "compare")
    res = compare(
        args.model.resolve() if args.model else None,
        out,
        args.games,
        args.seed,
        args.workers,
        args.timeout,
        args.policy_margin,
        args.policy_mode,
        args.policy_kind_allow,
        lookahead,
        intent,
    )
    print(json.dumps(res, indent=2, sort_keys=True))
    print(kind_table(res["policy"].get("kind_changes") or {}))
    for ap, d in (res["policy"].get("picks_by_ap") or {}).items():
        n = sum(d.values())
        if n:
            print(f"AP {ap}: picks {d} -- end {d.get('end', 0) / n:.0%}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
