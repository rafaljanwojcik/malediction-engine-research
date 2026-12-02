# The fixed test set for a learned bot policy

Stage 0 of `docs/specs/learned_policy_options.md`. Nothing in this directory is ever trained on.

| File | What | Made by |
|---|---|---|
| `human_moves.jsonl` | 262 action-menu decisions of the human-like seat in play-test round 7 (6 games, all won against Hard): 151 moves, 16 charges, 95 other actions taken while a move was on offer. Each row: the position, the bot's ranked answers for the same seat, the answer given, the game result. | `python scripts/policy/extract_human_moves.py` |
| `mistakes.md` | The bot mistakes the testers recorded in rounds 1 to 7, by class and by decision type, with the referee's verdict where one exists. The checklist for "is this class of mistake gone?". | read from the `NOTES.md` files, 2026-11-17 |

How it is used: a candidate policy scores the options in each `human_moves` row (the bot's answers plus the human's
destination) and we report where the human's choice ranks; and each opus play round is read against `mistakes.md`.

Limits: six games by three testers, so the set shows direction, not a rate. The testers are opus agents, not people.
Rounds 1 to 6 have notes and command files but no decision records; replaying them needs the tree of their commit
(`data/play_tests/README.md`).
