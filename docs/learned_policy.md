# Learned policy: progress

Plan and option list: `docs/specs/learned_policy_options.md`. Schema of the decision log: `scripts/policy/README.md`.

## Stage 0. Groundwork (2026-11-17, no behaviour change)

Nothing under `lua/` changed. The bot plays as before; the recorder is off unless `--record` is given.

### What exists

| Piece | Where | Numbers |
|---|---|---|
| Decision recorder | `scripts/bot_match/recorder.lua`, `--record` on `scripts/bot_match.py` | one row per action-menu decision: the position, 2 to 24 candidates (median 11) with 93 features each, the choice, what followed |
| Exploration | `--explore P`, `--explore-mode grouped\|uniform` | with probability P the harness plays a random candidate; `explore_prob` is recorded |
| Table builder | `scripts/policy/build_table.py` (`--selftest`) | 40 hard-vs-hard games: 5665 decisions, about 60,000 candidate rows, parquet 3.2 MB |
| Labels | same | mastery swing, own and enemy units lost, unit survived, each after 1 and 2 rounds; the result |
| Purity check | `--purity-check N`, `scripts/bot_match/purity.lua` | plays each game plain, plain, recorded in one process; compares answers, state and bot memories |
| Source-leak check | `build_table.py`, in `summary.json` | fails when a feature's missing rate differs by more than 0.9 between candidate sources |
| Fixed test set | `data/policy_testset/` | 262 human-like decisions (151 moves, 16 charges, 95 other) from 6 round-7 games; 515 recorded bot mistakes in 20 classes |
| Specs | `spec/policy_stage0_record_spec.lua` | 22 tests |

### Measured

- **Speed.** 16 hard-vs-hard games in 70 s on 4 cores, about 800 games an hour. Recording costs about 30 % on top.
  A recorded game is 1.5 MB plain, 0.1 MB with `--record-gzip`.
- **The bot offers few moves.** In 51 % of decisions it materialised at most one move or charge, and it always plays
  its first answer. So imitating it teaches nothing about position, and outcome learning needs `--explore`. The
  recorder adds candidates of its own (a fan of legal destinations) for that reason.
- **Labels are loud.** Mastery swing per decision: mean below 1, standard deviation 7 to 12.
- **Replay.** `--deterministic` makes games replay exactly inside one process. Across processes it does not (Lua's
  per-process string hash changes `pairs` order): the same seed matched in 5 of 10 games. Comparisons stay paired.
- **Mistakes by decision type** (`data/policy_testset/mistakes.md`): move 252, claim or objective 72, spell or skill
  55, deploy 52, other 51, activation order 17, target 16. This supports starting with moves.

### Review, in order

1. Review: recording changed the bot's memories (blocker); labels missed defeats inside the deciding unit's own
   activation; recorder time counted against the 60 s game deadline. All fixed. The bot's memories are now deep-copied
   around the feature pass.
2. Independent check: the three fixes hold (12 games on a fresh seed, identical with and without recording). It found
   that `path_len` was filled only for the recorder's own candidates, which the bot never picks, so the column gave
   away the candidate's source. Dropped from the features; the source-leak check is permanent.
3. Second fix round: the leak, cover for a unit dying in its own activation, all recorder time off the deadline, a
   refusal recognised by the bot watchdog's own signal, exact-path blanking in the memory digest.

Gates: luacheck 0/0, busted 12795/0 plain and shuffled, `build_table.py --selftest` OK, purity 12/12 (seed 2027; all
levels and seekers). No build or live check: no engine file changed.

### Known limits

- While candidates are scored the mover still stands at its old spot (no cheap "as if moved" read).
- A refusal is recognised through the bot watchdog's state; the engine has no refusal flag. A spec pins the key.
- With the guard off, play diverged in few games; the purity check mostly sees memory differences. It is a detector,
  not a proof.
- `python scripts/bot_match.py --selftest` times out; it did before this work. Not looked into.
- The test set is six games by opus testers, all won: direction, not a rate.

## Stage 1. The research loop (2026-11-17 to 2026-11-18, harness only)

Asked for by the owner: small steps (record, train, export, compare), each one judged before more compute is spent;
bulk bot games and agent games both allowed. Nothing under `lua/` changed and nothing plays in the TTS mod. Tools and
schema: `scripts/policy/README.md`. Models and recordings are in `scripts/cache/policy/` (not tracked).

### Result in one paragraph

No learned model beats the Hard bot yet. The pipeline works end to end (the Lua evaluator equals LightGBM exactly, a
model seat plays in the harness), and the night answered what to model: outcome labels about the team are too loud,
outcome labels about the unit are learnable but are the wrong thing to maximise, and what winning agent players do
differently from the bot is mostly the KIND of action (they hold units back), not the spot.

### Data recorded

| Set | Games | Decisions | Note |
|---|---|---|---|
| batch_000 to 002 | 100 + 500 + 15 | 14,012 + 76,416 | first recorder: team labels only, 20 % random choices; batch_002 stopped by low memory |
| batch_010 | 400 hard vs hard | 63,783 (19,223 random) | unit trail, 12 more features, 30 % random choices |
| batch_011 | 300 hard vs normal | 41,770 (12,533 random) | hard won 58.7 % |
| batch_012 | 300 hard vs punisher | 42,861 (12,786 random) | hard won 59.9 % |
| agent games g01 to g15 | 15, one seat piloted against Hard | 897 in scope | archived in `data/play_tests/round8/` with notes, command files, both decision records and the pilot handbook |

Agent games against Hard: 11 wins of 15. With the pilot handbook (g04 to g15): 10 of 12. Sonnet 7 of 8 (one a win on
empty decks while behind on mastery), Opus 4 of 6, Haiku 0 of 1. A game takes 20 to 55 minutes; two took 2.5 hours.

### Iterations

| # | What was tried | Offline | In play against Hard (floor: Hard vs Hard 54 to 57 of 100) | Verdict |
|---|---|---|---|---|
| 0 | Score = expected mastery swing after 2 rounds, trained on the played option (100 games) | only 5.5 % of score variance is within a decision | 1 of 4, margin -28.8 (smoke) | learns who is winning, not where to stand |
| 1 | The same with the position subtracted (advantage), random-choice rows, inverse-propensity weights | spot features predict nothing (Spearman 0.09) | not played | the team label is too loud (sd 12 against an effect near 1) |
| 2 | Unit labels: value dealt, taken, died, claim points until the unit's next activation; `u_value` = claims + dealt - taken | Spearman 0.52 held out (claims 0.69, dealt 0.76); curve still rising at 300 games | margin 1 (8 to 12 % overrides): 52 of 99, and 58 of 100 once dead answers were filtered. Margin 0 (73 % overrides): 31 of 98, margin -9.7 | predictable, but not what wins |
| 3 | More data (540 games, both seats), larger trees | Spearman 0.60; offline value unchanged | not played | better prediction, no better choice |
| 4 | Side-level value in the same window | 3 times louder, a third as predictable; correlates 0.81 with a 1-round mastery swing | not played | dropped |
| 5 | Imitation of the agents (graded by distance to the agent's destination), leave one game out | top pick 0.49 against the bot's 0.26, but within 3" of the agent's spot 0.30 against the bot's 0.43 | `spot` mode 51 of 100, margin +3.1 (floor +6.7); `kind` mode 5 of 40 | picks "end" 74 to 91 % of the time: one end option against eight move options |
| 6 | Consequence heads from bot games as inputs to the agent ranker | no change in the above | as row 5 | the heads mostly predict the state |
| 7 | A separate model for the KIND of action, spot left to the bot | kind agreement 0.61 against the bot's 0.44; ends at the agents' rate | see row 8 | the only variant that matches agents where they differ from the bot |
| 8 | The kind model in play (iter4), spot left to the bot | as row 7 | 41 of 100, margin -0.7 (floor 56, +6.3) | it removed nearly every spell the bot wanted (spell to end 297, to move 190, to attack 147) |
| 9 | The kind model allowed only move to end and end to move | as row 7 | 51 of 100, margin +3.3 (floor 53, +5.3); 953 holds | level with the bot: holding as the agents do neither helps nor hurts |

Rows 8 and 9 close the night: every learned variant is level with the Hard bot or worse. The holds of row 9 are late-game holds (mean round 7.1, a third of them relic carriers) by units already standing with their group, not "wait for the group". Agents cast a spell or skill at 21 % of the menus that offer one, the bot at 93 %; 58 of 128 agent casts never reached a training row (0-AP menus, menus without a move, answers the bot did not offer).

### Findings worth keeping

- **The bot offers few moves.** In 51 % of decisions it materialised at most one move or charge and always plays its
  first; learning needs the recorder's own fan of destinations and random choices.
- **Label noise decides everything.** Mastery swing after 2 rounds: within-decision Spearman 0.24. The unit's own
  outcome until its next activation: 0.52 to 0.76.
- **Maximising the unit's own short-term value loses games** (31 of 98). It also rated the winning agents' choices
  below the bot's own in about 4 of 5 decisions.
- **Agents differ from the bot in kind, not in place.** An agent's activation is a single "end" in 39 % of
  activations (bot: 5 %); the bot's most common activation is move then move. Winning agents wait and give up a
  little claim value; losing agents move more and take more damage. This is the owner's first proposal (a model that
  picks attack / reposition / hold) and the data supports it better than "where does the unit end up".
- **More agent games stop helping after about five** for the ranker (top pick 0.44 at 5 games, 0.46 at 10).
- **Offline policy value (inverse propensity) did not predict play.** It called `u_value` at margin 1 mildly positive;
  play said level. It values one deviation with the bot playing on.
- **Five generic fallback answers of the bot were recorded as options and are always refused** (989 of 989). They
  were a third of one model's overrides. They are dropped from candidates now.
- **Recorder checks held all night:** purity 12 of 12 and 8 of 8 after each recorder change; the source-leak check
  caught one feature; Lua and LightGBM scores agree to 0.0 on every exported model.

### Reported by agents, not checked (for a rules-referee pass)

- The engine gives the game to the initiative holder when neither seat can draw two cards; an agent did not find
  this in the rulebook text it read and won a game by steering to it (g05). Owner to rule.
- Price of Devotion was not played by the piloted seat's automatic swift policy when a relic carrier took lethal
  damage (two agents).
- Rebounding Throw refused for a thrower with range 0; Tempest Scepter's free attack hit the caster's own unit on
  the line; Liastrum Transmuter prompted after some kills and not others; Guardian's Aegis Resistance showed no
  effect on two hits; Swap Spellbound listed at 1 AP where its text says 0; a 2-health unit survived a hit printed as
  3 damage.
- Console: the path check does not route around the pilot's own units (units boxed in by their own screen cannot
  move); `chg()` answers "no charge" where a raw charge works; menu order changes between prompts.

### Limits

- Every comparison is 100 paired games (about plus or minus 10 points); small effects are invisible.
- All play is bot against bot in the harness. No agent has yet played against a learned model.
- The agent decisions are 897 in scope from 15 games; 23 % of them are the bot's own first answer.
- `scripts/bot_match/terrain_fixture.lua` was reformatted by stylua in `63050b0` (formatting only).
- No separate review workflow was run on the stage 1 tooling; the builder's work was mutation-checked and gated, the
  stage 0 recorder was independently verified.

## Stage 1, continued (2026-11-18, day): position value, afterstates, deck profiles

Owner's proposals: reward = mastery gained minus conceded; a value model over the whole board (no hidden information
of the opponent); deck priors; more bulk data. PyTorch 2.15 (CPU) installed with the owner's OK. Tools:
`scripts/policy/study5.py`, `study5_nn.py`, `study6.py`.

**Data added:** batch_020 (500 hard vs hard, 30 % random choices); batch_021 stopped at about 200 of 500 by the
low-memory safeguard (not restarted; ignore it). Four more agent games, g16 to g19 (two wins, two losses; g16 is
flagged: its console loop died and the pilot revived it). Agents against Hard overall: 13 of 19 (Opus 6 of 8, Sonnet
7 of 10, Haiku 0 of 1). g16 to g19 are still in the session scratchpad, not archived.

**Hidden-information audit.** Every stored field was listed. The opponent's side holds only public values (hand
size, deck size, discard size, echo, mastery, Seeker, legacy); units and husks are on the table. `PublicView` in
`study5.py` refuses any other opponent key and a selftest checks that changing the opponent's hand does not move the
model's input. Initiative and the deployment edge are not stored.

**The position-value model works** (220 held-out games; baseline = current mastery difference, RMSE 20.55):

| Model | Training games | RMSE of the final difference | Spearman | Winner AUC |
|---|---|---|---|---|
| Trees | 780 | 17.87 | 0.665 | 0.804 |
| Net (4,902 weights: units as a set, card embedding, pooled per side) | 250 / 500 / 780 | 18.07 / 17.40 / 17.05 | 0.671 / 0.687 / 0.705 | 0.819 / 0.826 / 0.833 |

The net gains about 1 RMSE point from 250 to 780 games, the trees 0.3: more bulk data is worth more to the net.

**Three ways to turn it into a move choice, none of which ranks spots:**

| # | What | Within-decision signal on held-out games | Winners test (agent's pick against the bot's) | Offline |
|---|---|---|---|---|
| 10 | Reward = mastery change until the unit's next activation + change in expected future mastery | Spearman 0.12 (unit value: 0.54); sd 9.2 | prefers the bot's pick in 14 of 15 games | level with the bot |
| 11 | Three classes of the raw mastery change (bad 36 %, neutral 26 %, good 38 %) | not better than row 10 | not run | not run |
| 12 | Afterstate value: score the board with the unit moved to each spot (trees; RMSE 16.99 at 1,220 games) | relation between its ranking of a randomly played spot and what followed: Spearman 0.031 [0.014, 0.050], rising from 0.021 at 780 games | agent's pick scores higher in 6 of 19 games | level with the bot |

Nothing was exported for play from rows 10 to 12. The net version of row 12 stopped on its own 2.5 GB limit while
assembling unit sets; it needs a streamed loader.

**The Seeker drawn explains much of who wins.** Hard-seat win rate over 2,389 seats in decided games: Polinore 0.82,
Sigrith 0.71, Morrida 0.64, In'Gor 0.61, Thundersteps 0.61, Londriel 0.50, Vorendal 0.47, Liena 0.40, Griza 0.29,
Auric 0.23. Sigrith beat Auric 19 of 20; Morrida beat Griza 24 of 26. Hard against Normal wins 0.587 and against the
punisher 0.599 (with random choices on both seats). This is how the bot plays each deck, not deck strength.

**Deck profiles** (computed from each standard deck: unit count, mean cost, ranged share, speed, fliers, healing,
prevention, damage spells, counters, draw, Seeker stats; counters and draw are crude keyword matches): in the value
model they carry at least what Seeker identity carries (winner AUC 0.830 base, 0.847 with the Seeker pair, 0.851
with profiles) and they generalise to unseen decks. The opponent's profile equals its exact deck only because the
harness plays standard decks; with imported decks only its Seeker is public.

Public material found (2026-11-18): no official playstyle or difficulty tags; the official Play Network deck page
ranks lists by win rate on 6 to 12 matches each; the Adepticon 2026 write-up describes the winning Sigrith list as a
"resilient defensive core built on healing and prevention" and the second-placed Londriel list as 10 units with
card cycling.

**Later on 2026-11-18** (`study7.py`, `study8.py`; 1,220 training games, 280 held out):
- **Mistake detectors, checked on random-choice decisions:** only "ended the activation with AP unused while a move
  or attack was on offer" has a cost whose interval excludes zero (win rate -0.021 [-0.033, -0.009] per occurrence,
  13 to 14 times per seat-game). Hazardous terrain is borderline; lone advance, exposed relic carrier and unclaimed
  husk show no measurable cost. Winning agents end with AP unused more often than the bot (about 24 a game), so a
  penalty is only safe where the bot itself ranks a move or attack next. Deploys and bids are not recorded, so
  "expensive unit deployed into the enemy" and "hand spent on bids" could not be checked.
- **The net with a streamed loader** fits in 1.1 GB and is level with the trees once the trees get the Seeker pair
  and deck profiles (V: RMSE 17.14 against 17.08, winner AUC 0.849 against 0.850). As an afterstate value its
  ranking of a randomly played spot against what followed is Spearman 0.024 [0.002, 0.046] (trees 0.031). A straight
  line through two or three noisy points puts 0.10 at roughly 4,300 to 7,100 training games, or far more.
- **Winners test, first sign in the right direction:** the net scores winners' picks closer to the bot's (-0.08)
  than losers' (-0.38), but both below the bot's own, so it still fails.
- **Why the afterstate is weak by construction:** between the candidates of one decision only the mover's position
  and AP change. What the move leads to (damage, the reply, a claim) is not in it. A model cannot rank what it is
  not shown; this needs real next positions, which means letting the harness try a candidate and roll it back.
- **Agents with the bot's three weakest decks:** Opus won with Auric 40-16 and with Kar-Mamok 47-10, Sonnet with Griza
  55-29. Agents against Hard: 16 of 22. From `313b37c` every pilot answer is a row (`scope = "pilot_all"`) and the
  pilot seat's swift windows are recorded. The bot's reaction policy never plays Price of Devotion (it plays only
  wards and counters), and it answers for the piloted seat too.

### Reading of the whole loop so far

Four different formulations of "which spot is better" (team outcome, unit outcome, imitation, position value) all
come out level with the bot or worse, and none prefers the winning agents' spots. The simplest explanation: the spot
of a single move, given the bot's other choices, moves the result very little, and the agents do not win through
better spots. What the data does show as large: the Seeker and matchup, the kind of action (hold, cast), and
specific named mistakes (an exposed relic carrier, a unit sent in alone, an uncontested husk, an expensive unit
deployed into the enemy). The next step should target those, not the move scorer.

### What I would do next (for the owner to decide)

1. **Read the agents' notes, not only their clicks.** Fifteen `NOTES.md` files in `data/play_tests/round8/` name the
   bot's mistakes with boards: exposed relic carriers, units sent in alone, expensive units deployed into the enemy,
   husks left uncontested, hands spent on small preventions. Several are deploy, bid and spell decisions, outside
   the move scope. A referee pass, then a count by class, says which decision type to model first.
2. **Labels from the mistake classes instead of outcomes or clicks.** "This unit ended within two moves of an enemy
   group with no ally near and died before its next activation" is checkable from the recorded trail, is exactly a
   named mistake, and can be learned from the 1,000 bot games as "predict the mistake, then avoid it".
3. **Let agents play against a learned model** only once one is at least level in a 400-game comparison; the
   100-game comparisons of this night cannot see less than about 10 points.
4. **Fix the recorder's scope for agent answers** (0-AP menus, menus without a move) before more agent games.
5. Not recommended: more bot games of the same kind, or more agent games for the click-imitation ranker (its curve
   is flat after five games).

## Stage 2. Look-ahead seat (2026-11-18, harness only)

Built on the try-and-roll-back probe (`scripts/bot_match/branch_probe.lua`). Nothing under `lua/` changed.

- **`scripts/bot_match/branch.lua`:** snapshot, restore, play a branch to the end of the unit's activation (the bot's
  own ticks answer both seats), digest, a dice offset per branch, a table-held dice generator (`--rng lua`, implied by
  a look-ahead seat; the default generator is unchanged).
- **`scripts/bot_match/value.lua`:** the position value V in Lua, from public information only (an opponent field
  outside the public list raises). Parity with LightGBM to 1e-6. Model: `study9.py`, 1,660 games (batches 010, 011,
  012, 020, 026), exported to `scripts/cache/policy/models/value2/` (untracked).
- **Seat:** `--a-lookahead DIR` / `--b-lookahead`, `--la-k` (dice seeds per branch that rolled), `--la-n` (fan and raw
  moves added, by the bot's own gain), `--la-leak full|own`, `--la-debug` (digest check after every restore). Every
  offered candidate is branched, valued from the seat to move (negated for the opponent), and the best is played; a
  tie keeps the bot's answer. `compare.py` passes the flags through and puts the control on the same dice.
- **Hidden information:** with `own`, the opponent's swift reactions inside a branch are answered "decline"; `full`
  lets the bot play them from the real hand and exists only to measure what the hand is worth. Open: the opponent's
  other prompts inside a branch are still answered by the bot with full knowledge (not yet audited).
- **V holdout:** RMSE 16.85 against a 20.31 baseline, winner AUC 0.859. Tag profiles equal keyword profiles; both add
  almost nothing beyond Seeker identity (AUC 0.857 with ids only, 0.829 without).
- **Recorder format 2:** the game row carries `format`; `build_table.py` adds the column (old batches read 1).
- **Spec:** `spec/policy_stage6_lookahead_spec.lua` (13 tests; fixture `spec/fixtures/policy_value/` is a tiny model
  made by `study9.py --tiny-fixture`, 136 KB). Wrong-value mutations: 12 of 12 and 9 of 9 caught.
- **Cost:** about 6 candidates per menu, 58 to 100 s per game with two workers on a loaded machine.
- **Limits:** one activation deep; the opponent's reply is left to V; inside a branch the bot plays both seats.
- **Strength (100 paired games each, seed 5151, K = 1, N = 3, margin 0, table-held dice on every run):** control Hard
  against Hard 56 of 100; look-ahead `own` 57 of 100 (pairs 18 swept, 21 split, 11 lost); look-ahead `full` 62 of 100
  (20 / 22 / 8). The legal setting is level with Hard; `full` is inside the noise of 100 games.
- **What it changes:** overrides 33 % of 5,011 menus; move to charge 198, move to end 116, end to move 90, spell to
  move or end 102. Against Hard per game: charges 3.75 against 1.69, claims 2.52 against 1.94, lone commits 3.89
  against 1.96, idle activations 2.76 against 1.53, echo unspent 9.83 against 7.08.
- **Reactions:** 750 opponent reaction windows inside branches with `own` (all declined); with `full` 887 windows, 101
  reactions played from the real hand. 0 restore violations, 0 faults in 200 games. 81 to 83 s of CPU per game.
- **Reading:** V scores positions well but the branch stops before the opponent's reply, so exposed charges are
  over-valued. Next test: branch through the opponent's answering activation as well.
- **Shuffle note:** a snapshot walks everything reachable from `_G`, so it is much slower late in a full busted run
  than in a harness process; the spec's menu search runs without the 60 s game deadline for that reason.

### Look-ahead, second round (2026-11-18, evening)

- **Dice leak in the first test.** With K = 1 a branch rolled exactly the dice the real game was about to roll
  (restoring the state rewinds the dice stream), so the seat chose knowing its own rolls. The 57 and 62 of 100 above
  were measured with that leak and are probably inflated. Every branch now rolls on a shifted stream;
  `--la-true-dice` reproduces the old behaviour. Reruns in progress.
- **Depth 2 (`--la-depth 2`, `--la-m 3`):** the top M candidates by depth-1 value, always with the bot's own answer,
  are branched on through the opponent's next activation (stops at round end, game end, or when control returns
  without an opponent activation). The choice is among the depth-2 values.
- **Hidden information with `own` at depth 2:** the opponent's activation inside a branch may not play cards from
  hand (46 plays with `full`, 0 with `own` in 4 games). Still leaked: the opponent bot's own choices are computed by
  a bot that knows its hand; Hammerhaft's Heritage draws the real next card; Andravon's Protection discards from the
  real hand. The other opponent prompts read public state only.
- **Cost at depth 2:** 136 to 174 s of CPU per game, 9.2 branches per decision; depth 2 changed the depth-1 pick in
  26 of about 200 decisions. Spec 17 tests; seven wrong-value mutations caught.
- **Agent games, learning curve (`study10.py`, 27 games, 1,486 comparable decisions):** kind-of-action accuracy 0.54
  at 4 training games, 0.60 at 16, 0.61 at 22 (majority 0.39, Hard bot 0.47); exact move top-1 0.46, top-3 0.70 from
  12 games on (bot 0.28 / 0.58). Flat: ten more games buy about one point. Won and lost games teach the same; Opus
  and Sonnet pilots differ (Sonnet games score 0.60 from Sonnet training games, 0.48 from Opus ones). Only g23 to g27
  carry the `pilot_all` scope.
- **Recording finished:** batches 022 to 027, 3,000 games, 0 without a record.

### Evening results and the change of direction (2026-11-18)

- **Look-ahead depth 2, `own`, dice fixed:** 22 of 40 against a 21 of 40 control on the same games (seed 6262);
  146 s of CPU per game, 32 % overrides. Level. The look-ahead line is dropped as a bot; the code stays as a way to
  check a model's suggestion by trying it. The depth-1 rerun with fixed dice was cancelled (owner: not worth the
  compute to confirm a worse number).
- **Local language model (owner's question: transfer from a pretrained model):** Qwen 2.5 7B (4-bit, Ollama, GTX
  1080 Ti, about 38 tokens/s) piloted three games through `scripts/play_console/llm_pilot.py` with the handbook:
  one win 35 to 30 on the bot's empty deck, losses 26 to 43 and 10 to 40, on pairings the Claude pilots won 49 to 10,
  41 to 20 and 42 to 10. 94 % of answers valid first time, 6 to 7 s a decision; reasoning generic and often false
  (invented stats, wrong husk, Seeker left undeployed). Not a sensible player untrained. Ollama and the model were
  removed afterwards; the games are in `scripts/cache/local_llm_games/`.
- **Jev-style decision models (owner's question):** state + question + options in, a probability per option out.
  The open JEV-27B does not fit an 11 GB card; no independent evidence of game strength found. Not pursued.
- **Richer state for the kind model (`study11.py`, leave one game out, 27 games):** kind accuracy 0.593 with the old
  inputs, 0.603 with whole-board aggregates, Seeker pair and deck tags (no better than the same columns permuted),
  0.609 with a fuller public state (own hand, what the side did this round, distances; 16 games better, 6 worse),
  0.607 with the pilot added. Exact move top-1 unchanged at 0.477. Spell recall is 0 under every set: a menu records
  one spell candidate only.
- **Console finding:** at an action menu with AP left after an attack the console offers the bot's dead fallback
  answers ("first target"); picking one repeatedly ends the game. To fix in the console.
- **Direction agreed with the owner:** predict a meaningful action type for the whole activation (an intent / plan)
  from rich state, not the gain of an action and not the mechanical kind. Owner's draft intents: attack the weakest
  enemy, attack the most valuable enemy, reposition behind obstructing terrain, reposition to own units, set up a
  combo with a spell or legacy, defend a weak ally, keep distance and shoot, rush to claim a relic, save the relic
  carrier, play an offensive spell during the activation, move with every speed boost, charge with every attack and
  damage boost. Pre-train on bot decisions, fine-tune on agent decisions (small neural net). Order within the
  activation to be tested three ways: ordered plans as classes; step by step with a recurrent net (LSTM) carrying
  memory; plan first, then steps conditioned on it with a re-check after each step. `study12.py` (labeler) in
  progress.

## Stage 3. Intent per activation (2026-11-18 night to 2026-11-19, harness only)

Owner's direction: predict what a unit sets out to do in its whole activation from rich public state; pre-train on
bot decisions, fine-tune on agent decisions; later let the predicted intent drive the Hard bot.

- **Labeler (`scripts/policy/study12.py`):** 16 activation intents by priority plus "other" (owner's: boosted
  attack, boosted move, offensive spell, kite, attack weakest, attack most valuable, claim husk, guard ally, take
  cover, regroup; added: plain attack, support ally, resource play, retreat, advance, hold). Pilots hold in 34 % of
  activations, the Hard bot in 7 %; the bot retreats about four times as often. The owner's caveat: holding is partly
  a counter to an over-aggressive opponent, so any result must be judged per intent and play-tested beyond Hard.
  The archived transcripts hold no pilot reasoning (thinking was not kept), so labels cannot be checked against it.
- **Recorder format 3 (`recorder.lua`, `spec/policy_stage7_trail_spec.lua`):** an answer row for every answer of
  every seat with its activation id; `plays` = every castable card, AP skill, relic and legacy verb at a menu with
  cost, affordable, legal, offered, played, targets; trail rows for spell, skill, attack (hit / graze / crit; the
  game has no miss), equip, deploy (zone / ambush / reinforcement and anchor) and terrain; deploy decisions with
  every stageable unit; candidate feature `loe_enemies`. Cost 44.7 % of game CPU (33.8 % before; the line-of-effect
  count is about 10 points), 1.55 MB a game. Purity 8/8; spells 202 / 202 and attacks 728 / 728 against the game's
  own counters on 20 games. Cross-process `--deterministic` replay is not exact (Lua 5.4 orders `pairs()` per
  process), with or without recording.
- **Console:** records the same; no longer offers the bot's dead fallback answers at an action menu (picking one
  four times ended a game).
- **Agent games in format 3:** 26 of 27 replayed answer for answer with identical public positions at every pilot
  decision (`scripts/cache/agent_games_full/format3/`); g16 diverges after its hand-made revival and keeps its old
  record.
- **Deployment (rules: zone in any round; reinforcement from round 2 within 1 inch and in line of effect of an
  unengaged own unit; Concealing terrain only with Ambush; no spells in the deploy phase):** labels zone / front
  reinforcement / rear reinforcement / ambush, and holding back an affordable unit. Round 2+ placements: bot 35 %
  front, 62 % rear, 4 % zone; agents 54 front, 95 rear, 5 zone.
- **Bot re-recording:** 369 format-3 Hard v Hard games in `batch_040` (plain jsonl) before the low-memory safeguard
  stopped it; not restarted without the owner.
- **Models (`scripts/policy/study13.py`):** plan as one class (LightGBM; a 17.8k-weight set encoder), step by step
  with a GRU carrying the round (44k weights), plan then steps (46k). Development numbers on 20 bot games, 9 grouped
  folds of agent games: plan accuracy 42 % fine-tuned against 33 % majority and 24 % bot-only; next step 56 %
  against 51 %; whole activation exact 33 % against 18 %; plan conditioning does not help the steps. Fine-tuning
  learns "agents hold" (recall 92 %) and gives up the bot's movement intents. Final run on 389 games: see
  `scripts/cache/policy/study13/report.md`.
- **Intent seat (`scripts/bot_match/intent.lua`, `--a-intent DIR`, `--intent-mode plan|replan`, `--intent-allow`,
  `--intent-min-p`):** predicts at the first menu of an activation, plays the first answer of the bot's own list
  that is consistent with the intent, falls back to the bot otherwise. Python and Lua agree on about 900 inputs a
  menu. It can only choose among answers the bot lists. Open at this commit: 15 of 21 mutations and the 4-game
  crash check (cut short by the memory safeguard).

### Stage 3 results (2026-11-19)

- **Models, final run (386 format-3 bot games, 29,361 Hard activations; 27 agent games, 914 pilot activations, 26
  from format-3 replays; 9 grouped folds):** plan accuracy 43.6 to 47.1 % for the fine-tuned LightGBM, 45.0 % for the
  plan-then-steps GRU, 43.5 % for the set-encoder net, against 32.5 % majority and about 30 % bot-only. Pre-training
  does nothing for the trees (fine-tuned minus agent-only -0.2 points) and helps the nets (+5.5 points; the GRU's
  plan head 32.7 to 45.0 %). Next step 60.6 % against 51.3 % majority; whole activation exact 39.0 % against 18.1 %;
  conditioning the steps on a plan adds nothing (-0.4 points). More than about 100 bot games adds little. Recall is
  weak on guard_ally (9 %) and retreat (16 %). The exportable tree model loses 1.5 points.
- **Seat parity:** study13's own builder and the live seat give the same class on 150 of 151 activations; the
  differing husk features differ by rounding only. Fixed: the seat now predicts at the first menu with a movement
  candidate, as the training rows do (`waited` counter).
- **The model over-predicts hold in bot positions:** about half of the activations (agents 34.7 %, bot 6.0 %).
- **Play test, `models/intent1`, Hard against Hard, paired seeds:**

  | setting | seed 7373, 100 games | seed 8484, 200 games |
  |---|---|---|
  | control | 42 | 99 |
  | intent, full | 39 | |
  | intent, min p 0.5 | 35 | |
  | intent, hold not allowed | 54 | 92 |

  The 54 against 42 did not replicate: 92 against 99 on 200 games. Pooled 146 of 300 against 141 of 300: level.
  With hold not allowed the seat overrides the bot's first answer at only 5 % of menus (the bot's own first answer
  is usually consistent with the intent), so the lever is small by construction. Settings that allow hold are below
  the control both times, which agrees with the owner's reading that the pilots' holding is a counter to an
  aggressive opponent and with the idle-end detector (stage 1).
- **Reading:** the intent is predictable well above chance and the step model reproduces whole activations twice as
  often as the baseline, but routed through "the first consistent answer of the bot's own list" it changes too
  little to move the result. What is left to try on this line: let the step model choose the concrete answer
  (kind and target class per step) instead of filtering the bot's list, with hold down-weighted; and widen the
  executor beyond the answers the bot lists (it cannot cast a card the bot does not offer).

## Decision (owner, 2026-11-19): learned policy parked, connector next

Owner: the training approaches are not getting anywhere and Hard is always on par with them; build the connector
that lets a chat agent play a seat and talk about its moves. Also from the owner: a Hard-against-Hard control is a
draw around 50 % and adds only noise, so a variant is judged against 50 % directly; and the target is agent-level
strength (19 of 27, 70 %), so a 55 % bot is not a goal and 100 games suffice to see what matters.

**Connector, stage 1 (`scripts/agent_bridge/`, `docs/dev/agent_bridge.md`), harness only:**
- Owner's choices: the chat app as a tool (MCP) on the player's subscription; commentary in the chat window only;
  build and measure against the harness first, then the mod.
- Verified in live TTS: `WebRequest` GET and POST with a JSON body to 127.0.0.1 return in 0.05 to 0.2 s, and a
  request held 20 s returns while the game stays responsive.
- Agent-facing core: `wait_for_turn`, `act(plan)` for a whole activation (stops on a refusal, a vanished target or
  an unexpected prompt), `state`, `rules`, `handbook`; single-option and routine prompts answered by the Hard bot;
  a compact public view (479 tokens full, 147 a turn update) that never reads the opponent's hand or deck
  (`spec/agent_bridge_view_spec.lua`). The options add every legal spell, skill and charge, since the bot's answer
  list is not the legal set.
- Transports: an MCP stdio server (answers both the 2026-07-28 discovery and the older initialize handshake) and a
  CLI over the same core. `HANDBOOK.md` and a generated `DECKS.md` (per-Seeker guide).
- Security: request data never enters Lua source; answer values are shape-checked; the local endpoint needs a
  per-session bearer token, refuses requests with an Origin header, binds 127.0.0.1 and whitelists functions.
  Planned mod pairing: a one-time 6-digit code.
- Measured baseline from the 27 archived games: 6 to 8 s a console step, 20 to 60 minutes of agent time a game.
  A scripted pilot through the CLI completes a game (375 wake-ups, 67 auto-answers); whole-activation plans should
  bring a real agent near 150 wake-ups. Agent games through the bridge: next.
