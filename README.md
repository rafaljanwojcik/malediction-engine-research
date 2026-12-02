# malediction-engine-research

Play-test records and learned-policy studies for [malediction-engine](https://github.com/rafaljanwojcik/malediction-engine),
a fanmade rules engine and AI opponents for the Malediction Tabletop Simulator mod.

This is research material, not part of the game. Nothing here is needed to build, test or play the engine.

## What is here

| Path | What |
|---|---|
| `data/play_tests/` | Games played by hand through the engine's play console against the Hard bot, round by round: per tester the notes (mistakes found, with boards), per game the commands sent, and for later rounds every decision (`decisions.jsonl`). See `data/play_tests/README.md` |
| `data/policy_testset/` | Human moves extracted from those games, as a test set |
| `scripts/policy/` | The learned-policy studies: building decision tables from recorded bot matches, training, offline evaluation, comparison runs. See `scripts/policy/README.md` |
| `docs/` | `learned_policy_options.md` (the plan) and `learned_policy.md` (what was tried and measured) |

What was tried and what each study measured is in `docs/learned_policy.md`. The engine's bots are hand-written; no
model from here is part of the engine.

## Using it with the engine repo

The study scripts start bot matches through the engine repo's harness (`scripts/bot_match.py`) and expect to sit at
`scripts/policy/` inside an engine checkout, with the data at `data/play_tests/` and `data/policy_testset/`.
`link.ps1` creates those links on Windows:

```powershell
powershell -ExecutionPolicy Bypass -File link.ps1 -Engine "C:\path\to\engine\checkout"
```

The engine repo ignores those paths, so nothing from here is committed there. Records name the engine commit they
were played on; those hashes refer to the engine's private development history and are kept as labels.

In the records, the original machine's paths were replaced by `<engine-repo>` and `<user>`.

## Dependencies

`uv sync` (numpy, pandas, lightgbm). `study5_nn.py` also needs PyTorch: `uv sync --extra nn`.

## Licence

Code: GPL-3.0 (see `LICENSE`). Malediction, its card texts and its rules belong to their owners; see `NOTICE`.
