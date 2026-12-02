"""Build the fixed test set of human "where does this unit end up" decisions.

Reads every decisions.jsonl under data/play_tests (written by the play console, docs/dev/play_console.md) and keeps
the piloted seat's answers to the action menu that are a move, a charge, or another action taken while moves were on
offer. Writes data/policy_testset/human_moves.jsonl: one row per decision with the position, the bot's ranked answers
for the same seat, the answer given, and the game's result for the piloted seat.

This set is for TESTING a learned policy (does it rank the human's destination high?). It must never be trained on.

Usage: python scripts/policy/extract_human_moves.py [--src data/play_tests] [--out data/policy_testset]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

MOVE_ACTIONS = {"move", "charge"}


def _action(value):
    return value.get("action") if isinstance(value, dict) else None


def _bot_offers_move(bot_answers) -> bool:
    return any(_action((a or {}).get("value")) in MOVE_ACTIONS for a in bot_answers or [])


def extract(src: Path) -> tuple[list[dict], dict]:
    rows: list[dict] = []
    stats = {"games": 0, "decisions": 0, "kept": 0, "move": 0, "charge": 0, "other_with_moves_on_offer": 0}
    for path in sorted(src.rglob("decisions.jsonl")):
        game = path.parent.relative_to(src).as_posix()
        lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        result = next((r for r in lines if r.get("kind") == "result"), None)
        stats["games"] += 1
        for r in lines:
            if r.get("kind") != "decision":
                continue
            stats["decisions"] += 1
            decision = r.get("decision") or {}
            if decision.get("type") != "action_choose_action":
                continue
            answer = r.get("answer") or {}
            act = _action(answer.get("value"))
            if act in MOVE_ACTIONS:
                stats[act] += 1
            elif _bot_offers_move(r.get("bot_answers")):
                stats["other_with_moves_on_offer"] += 1
            else:
                continue
            me = r.get("me")
            won = None
            if result is not None and result.get("winner") is not None:
                won = result.get("winner") == me
            rows.append(
                {
                    "game": game,
                    "n": r.get("n"),
                    "seed": r.get("seed"),
                    "p1": r.get("p1"),
                    "p2": r.get("p2"),
                    "me": me,
                    "unit_id": (decision.get("context") or {}).get("unit_id"),
                    "ap": (decision.get("context") or {}).get("ap"),
                    "human_action": act,
                    "answer": answer,
                    "bot_answers": r.get("bot_answers"),
                    "bot_rank_of_answer": r.get("bot_rank_of_answer"),
                    "position": r.get("position"),
                    "human_won": won,
                    "result_reason": result.get("reason") if result else None,
                }
            )
            stats["kept"] += 1
    return rows, stats


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--src", default="data/play_tests")
    ap.add_argument("--out", default="data/policy_testset")
    args = ap.parse_args()
    rows, stats = extract(Path(args.src))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "human_moves.jsonl").open("w", encoding="utf-8", newline="\n") as fh:
        for row in rows:
            fh.write(json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n")
    print(json.dumps(stats))


if __name__ == "__main__":
    main()
