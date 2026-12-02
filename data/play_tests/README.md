# Play-test records

Games played by hand (Claude and helper agents piloting one seat through `scripts/play_console/`) against the Hard bot
during the positional work of `docs/progress/phase_3l.md`. Kept as training and test data for a later learned policy
(`docs/progress/backlog.md` item 2).

| Round | Bot version (commit) | Result (humans - bot) |
|---|---|---|
| 1 | old Hard (before `e5bc580`) | 6 - 5 |
| 2 | step 2 (`89910ab`) | 5 - 1 |
| 3 | step 4 (`8ea92ef`) | 4 - 2 |
| 4 | step 6 (`b7f526e`) | 5 - 1 |
| 5 | step 8 (`e97095d`) | 6 - 0 |
| 6 | step 11 (`232fec1`) | 5 - 1 |
| 7 | final, July 2026 rules (`e391d36`) | 6 - 0 (every decision recorded in `decisions.jsonl`) |
| 8 | `0cd9e8f` (2026-11-18, one game per agent; `g01` to `g15`) | 11 - 4 (Sonnet 7 of 8, Opus 4 of 6, Haiku 0 of 1; 10 of 12 with `PILOT_HANDBOOK.md`); also `decisions/game_0.jsonl.gz`, the harness-format record `scripts/policy/build_table.py` reads |

Per tester: `NOTES.md` (the mistakes found, with boards), and per game the command files (`cmd/`, in order) that
were sent to the console. Replaying a game's `cmd/` files against the tree of its commit, with the same seed and
seats, rebuilds the game; with the S119 console that also writes `decisions.jsonl` (format:
`docs/dev/play_console.md`). Games played with the S119 console carry their `decisions.jsonl` already.

`rules_check/`: the rules referee's verdict on each tester claim (valid, invalid, unclear), with rulebook quotes.
Claims marked invalid must not be used as labels.

Archive a new round with `python scripts/play_console/archive.py <play dir> data/play_tests/roundN`.

Limit of the record: the console answers the piloted seat's swift reactions (for example Retribution, Brutal Outburst) with the bot policy; those answers are not in `decisions.jsonl` and were not the tester's choice.
