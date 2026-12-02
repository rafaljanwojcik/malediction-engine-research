# A learned policy for the bot: options and the order to try them

Written 2026-11-17 from a survey of how bots for comparable games are built and from the owner's proposal. Stage 0
is built (`docs/progress/learned_policy.md`). Backlog item 2 (`docs/progress/backlog.md`) is the task; this page is its option list and roadmap.

## 1. What we need and what limits us

- **The game.** Turn-based, two seats, miniatures on a table: position, reach and terrain decide most fights; dice
  decide the rest; each seat hides a hand and a deck.
- **The problem with today's bot.** 88 hand-written switches in `lua/bot.lua` that veto each other and do not weigh.
  Fix rounds moved it between feeding units one at a time and not attacking at all (`phase_3l.md` sections 10 to 13).
- **Limits.**
  - Live play runs in MoonSharp inside Tabletop Simulator: no native code, no neural-net runtime, and the engine
    cannot look ahead (it moves physical objects). One `Movement.find_move_path` call costs about 0.17 s live.
  - Training runs offline: the headless harness (`scripts/bot_match.py`) and Python.
  - The harness is not exactly replayable (same seed varies by about 2 games in 200), so every comparison is paired
    and re-measured (memory note "bot tuning lessons").
  - The owner's rule: **beating bots is not the goal.** A change is judged by play against human-like opponents.

## 2. The owner's proposal

A simple decision model, for example gradient-boosted trees (GBT), over a simplified description of the position:
distance to the nearest ally, distance to terrain and whether that terrain helps, how far and how strong the enemies
are and how close they stand to each other. Enemy types either embedded or sorted into categories. The model picks an
action for a unit ("attack", "reposition", "hide"), which is then turned into a concrete move; or it predicts the
best destination among the options the solver offers.

## 3. Every option considered

| # | Option | Known from | Verdict | Why, and what would change the verdict |
|---|---|---|---|---|
| A | **Score concrete candidates with a learned model** (the bot lists legal options, each becomes a feature row, the best score is played) | Backgammon (TD-Gammon), the Race for the Galaxy and Dominion apps | **Start here** | Fits every limit: the candidate list exists already, trees export to Lua tables, training is offline. |
| B | **Classify an intent per unit** ("attack / reposition / hide"), then interpret it | The owner's first variant | Later, as a layer above A | The interpretation step needs hand rules again, and the labels must be invented. Useful once A exists, as a feature or as a per-round plan (option F). |
| C | **Tune the weights of the existing hand heuristics** (evolution, bandit search) | Card-game AI competitions | Fallback | Cheap, but it keeps the vetoes; S100 measured nine such levers at 50.0 % together. |
| D | **Imitate recorded play** (learn to rank the option a strong player chose first) | Blood Bowl AI competition: the first learned bot to beat a scripted one began by imitating it | Use as the seed for A | We have few human-like games; imitation of the current bot only copies its faults. Good for a warm start and for "never do this" examples. |
| E | **Learn from outcomes of self-play** (label each decision with what followed) | TD-Gammon; Race for the Galaxy (about 30,000 self-play games, one secondary source) | The training signal for A | Needs deliberate randomness in the choices, and thousands of games because dice are loud. |
| F | **Shallow search over joint plans** (a few whole-round plans, a cheap outcome model, the enemy's best reply) | Chess engines with learned evaluation; the first sketch in the backlog | Stage 3 | Needs a simplified model of the game because the engine cannot look ahead live. The scorer from A is its evaluation. |
| G | **Sample the hidden cards and search** (determinization, information-set search) | Commercial card games (Spades) | Stage 4, offline first | Many simulations per decision; not possible live today. Offline it can label positions ("what would have been best had we known"). |
| H | **Deep self-play with tree search** (AlphaZero style) | Go, chess | Not feasible | Needs a fast simulator, millions of games and a neural net at play time. |
| I | **Equilibrium methods** (CFR and relatives) | Poker, Stratego | Not feasible | Built for bluffing games; far beyond our compute and unnecessary for a positional game. |
| J | **Pure reinforcement learning from nothing** | Blood Bowl AI competition, years 1 and 2 | Not feasible | Learned bots there could not beat scripted ones until one started from imitation. |
| K | **A small neural net distilled into Lua** | Mobile board-game apps | Open | A few hundred weights run fine in Lua. Only worth it if trees prove too coarse for geometry. |
| L | **Embeddings for unit types** | The owner's question | Not now | About 60 unit cards and little data. Numbers (cost, health, damage, speed, range) plus the role tags of `docs/reference/unit_roles.md` describe a unit and cover new cards. |

## 4. The plan: start small, then widen

Each stage ends with the checks of section 5 and the owner's decision to go on.

**Stage 0. Groundwork (no behaviour change).**
- A decision log from the harness in one table: position features, the candidate list with per-candidate features,
  the choice, and what followed (mastery swing after 1 and 2 rounds, units lost and killed, the result). The play
  console already writes `decisions.jsonl`; the harness gets the same record.
- Measure harness speed (games per hour) and the cost of each feature live.
- A fixed test set that never trains: the play-test games of `data/play_tests/` and the mistakes recorded there
  (referee-invalid claims excluded).

**Stage 1. One decision: where a unit moves.**
- Candidates: the destinations the bot already generates, pruned to a few dozen.
- Features per candidate, all from public information: distance to the nearest ally and to the group; enemies that
  can reach the spot and their summed damage; own targets in reach from it; terrain effect there (helps, hurts,
  blocks sight); distance to the husk or claim that matters; health and worth of the unit; round and mastery race.
- Model: gradient-boosted trees ranking candidates; exported to a Lua table; behind a switch like every bot step.
- Training: outcome labels from self-play with some random choices; warm start by imitating the current bot.

**Stage 2. Widen the decision space,** one decision type at a time, each behind its own switch: attack or hold and
which target; which unit activates next; spell and swift choices; deploy positions. The intent classifier (option B)
is tried here if stage 1 shows that a unit needs a goal that single moves do not express.

**Stage 3. Plans instead of single moves** (option F): a handful of whole-round plans scored by the stage 1 and 2
models on a simplified game model, with the enemy's best reply.

**Owner's idea, 2026-11-18 (belongs to stage 3; do not lose it):** once next-move prediction is solid, search a few steps ahead: the model predicts the moves of BOTH players, the search rolls several moves forward along those predictions and the bot picks its own move by where the lines lead. Needs first: a move predictor that beats the bot's own first answer on held-out games, a value model to score the end of each line (the net of `docs/progress/learned_policy.md` already reaches winner AUC 0.83), and more data. The opponent model must use public information only.

**Stage 4. Hidden information** (option G): offline first, to label positions; live only if it proves cheap.

**Stage 5. Only if needed:** a small distilled net (option K).

**Fallback, owner's idea of 2026-11-18 (if no learned bot works): an LLM opponent inside the mod.** A connector lets
the player plug their own chat-agent subscription (Claude, ChatGPT or another) into the running TTS mod on their
computer: the agent plays the other seat and explains its decisions in the chat window.
- What exists already: the bridge that calls the mod's own handlers from outside (`scripts/tts_test_bridge.py`), the
  play console's command set (read the board, list answers, answer; `docs/dev/play_console.md`), and the measured
  strength of agents through it: 13 wins of 19 against Hard, 10 of 12 with the pilot handbook
  (`docs/progress/learned_policy.md`).
- What it would need: a small local service that exposes the piloted seat's view and its legal answers as tools the
  agent can call; the pilot handbook and rules as its instructions; the explanation written to the game chat; the
  player's own account or key (never stored in the repo); swift reactions offered to the agent, which the console
  does not do today.
- Costs to state up front: a game took an agent 20 to 55 minutes and about 300,000 to 450,000 tokens through the
  console, so turns are slow and each game costs the player money; it needs an internet connection.
- Hidden information: the agent gets only its own seat's view, as a player would.
- Owner, 2026-11-18: acceptable as a paid extra the player knows they pay for. Possible addition: linking the player's own ElevenLabs subscription so the agent speaks its explanations live instead of only writing them in chat (the project already has a narration client, `scripts/elevenlabs_client.py`; the key stays in the player's own `.env`). Parked: the learned bot comes first.

## 5. How a change is judged

Beating the old bot is necessary, never sufficient.

1. **Paired bot games.** New against old in one run, paired by game number, with the Wilson lower bound; all ten
   seekers; the punisher seat included. This only shows that nothing broke and gives a direction.
2. **Games against opus subagents, at every stage gate and whenever bot-vs-bot numbers look too good.** Subagents
   play one seat through the play console (`docs/dev/play_console.md`) the way the play-test rounds did: a fixed
   panel of matchups, both sides of each, the same number of games against the old bot and the new one. Each player
   writes notes with the board at every decision it thinks the bot got wrong.
3. **A separate referee** checks each claimed bot mistake against the rules before it counts
   (`data/play_tests/rules_check/`).
4. **What those games feed back.** Besides the score: every confirmed mistake becomes a labelled position in the test
   set, and is read for what the model could not see. A mistake the features cannot express means a new feature; a
   good move that was never among the candidates means a wider candidate list; a plan no single move expresses means
   stage 2 or 3. This reading is a stated output of every round, not an extra.
5. **The owner's own play** stays the final judge.

A stage ships only when the opus rounds do not get worse and at least one recorded class of mistake is gone.

## 6. Risks

- **Learning to beat bots.** Countered by section 5; also by keeping human-like games out of training and in test.
- **Loud dice.** Outcome labels are noisy; expect thousands of games per model, and measure before believing.
- **Feature cost live.** Path-finding dominates; features must reuse what the bot computes already.
- **Opus players are not humans.** They are patient and literal; they miss things a person would try. They stand in
  between owner games, they do not replace them.
- **Two bots to maintain.** The current bot stays behind its switches for comparison until a stage replaces a part.

## 7. Decisions

- **Normal against Hard** (by model, randomness or search depth): deferred by the owner on 2026-11-17 until it is
  known whether the approach works.
- **Scope of stage 1** (agreed by the owner, 2026-11-17): "where does this unit end up", with charges among the
  candidates because a charge is a move and an attack in one. What a spot lets the unit attack is a feature of the
  spot. Choosing between several targets already in reach stays with the current bot until stage 2: measured in S87
  to S91, target and combat levers each moved the win rate by less than 3.5 points, while every play-test failure was
  positional; and one changed decision at a time keeps a result attributable.
- **Size of an opus round** (agreed by the owner, 2026-11-17): 10 games against the new bot (5 matchups, both seats)
  and 5 against the old one as a reference. Ten games do not measure a win rate; the round's value is the list of
  confirmed mistakes.

## Sources

- MimicBot, Bot Bowl: https://arxiv.org/pdf/2108.09478 ; https://njustesen.github.io/botbowl/bot-bowl-i ;
  https://njustesen.github.io/botbowl/bot-bowl-iii
- Race for the Galaxy and Dominion AI: https://gametek.substack.com/p/big-brain-small-phone-ai-for-dominion ;
  https://bennycheung.github.io/game-architecture-card-ai-3
- TD-Gammon: https://link.springer.com/content/pdf/10.1007/BF00992697.pdf
- Card-game AI competition (Legends of Code and Magic): https://arxiv.org/html/2305.08234v4
- Information-set search: https://eprints.whiterose.ac.uk/75048/1/CowlingPowleyWhitehouse2012.pdf
- Learning an evaluation from search: https://neurips.cc/virtual/2009/poster/1641
