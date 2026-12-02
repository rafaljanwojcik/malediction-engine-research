# Learned policy, stage 0: the decision record

Plan: `docs/specs/learned_policy_options.md`. Code: `scripts/bot_match/recorder.lua` (records, inside the
harness), `scripts/policy/build_table.py` (labels and the flat table). Spec: `spec/policy_stage0_record_spec.lua`.

```
python scripts/bot_match.py --a hard --b hard --games 200 --record [--record-gzip] [--explore 0.15] --out DIR
python scripts/policy/build_table.py DIR            # -> DIR/table/decisions.parquet, sample.csv, summary.json
python scripts/bot_match.py --purity-check 40      # proves recording does not change play
```

## What is recorded

One **decision row** per "where does this unit end up" decision of a bot seat: an action menu
(`action_choose_action`) of the active unit with at least one move, charge or shift among the candidates.
A unit with 2 AP usually makes two such decisions in one activation.

The decision answered at the menu is "where does the unit end up": somewhere it can move, charge or shift
to, or here, doing something else instead.

### Candidates

| source | what |
|---|---|
| `offered` | the bot's own final list (after Hard's re-rank, the M6 actions, the round plan): its moves, charges, shifts, and its FIRST answer of each no-move kind |
| `raw` | moves / charges `Bot.legal_actions` produced that the bot's filters then removed (lone / role / hazard charge filters, `PP.rank_moves` dropping moves worse than staying) |
| `wide` | an observation-only fan: 8 directions x (100 %, 50 %) x 0.98 x effective SPD, each accepted by `Movement.validate_move(..., { no_search = true })` (straight line, no path search). Only when the unit may move (AP, not engaged, not Frenzied, not Single Minded on attack). |

`kind` is `move`, `charge`, `shift`, or for a candidate with `no_move = true`: `end`, `attack`, `skill`,
`spell`, `other` -- such a candidate means **"does not relocate; takes this action instead"** (the bot's
first answer of that kind; `label` names it). Its x, z are the unit's own spot.

`group` (for exploration): `no_move`, `offered` (offered movers), `other` (raw + wide).

Merging: an exact duplicate of an offered candidate (same kind, same charge target, < 0.001") is one
candidate (`duplicates` counts the extras). A raw or wide point of the same kind (and charge target) within
0.75" of an existing candidate is that candidate (`in_raw = true` on an offered one). A charge is never merged
into a move.

Per candidate: `i, kind, no_move, source, group, x, z` (TTS units), `path_len` (wide only), `target`
(charge), `bot_rank` (position in the bot's answer list), `offer_rank` (among its offered movers),
`label`, `in_raw`, `duplicates`, the sampler's own fields where the bot attached them (`progress` inches
toward its goal, `remaining`, `routed`, `retreat`, `reposition`, `least_bad`, `deny`, `hazard`),
`bot_reason` (PP.commit's reason string), and `f` (features).

### Decision fields

`n` (decision index in the game), `seq` (row order in the file), `menu_seq` (the order number of the MENU;
labels are computed from it), `seed, p1, p2, seat, level, round, unit, card, from_x, from_z, ap, goal_kind`
(the bot's goal kind for its moves), `position` (every unit / husk / both seats' counters; the deciding
seat's hand by name, the opponent's as a size only), `dfeat`, `candidates`, `chosen` (index of the
candidate played; 0 = none matched), `explored`, `explore_prob`.

### Post-decision columns (never features)

`post_delivered` (label of the answer delivered), `post_landed_x / post_landed_z / post_landed_charge /
post_landed_shift` (where the unit's move resolved), `post_died_in_activation`, `post_refused` (candidate
indices the engine refused before `chosen` was played), `post_explore_pick`, `post_explore_group`.
In the table: the same names (`post_refused` as a count).

### Other rows

`game` (ids, explore P and mode, `zero_default`), `defeat` (round, unit, owner, card, killer_owner),
`round_end` (written when the end phase hands over to the next round's refresh: `round` = the round that
ended, both seats' mastery / echo / hand size, the living units with health), `result` (outcome, winner,
reason, rounds, mastery, seats, units).

### Format 3: the activation trail (`R.FORMAT = 3`, game row `format = 3`, `trail = true`)

Written only when the record is kept (`o.record`; a policy / look-ahead seat's menus-only recorder writes none
of it, `trail = false`). Spec: `spec/policy_stage7_trail_spec.lua`.

- `uact` gains `act`: the activation's id (1, 2, ... per game). A decision row gains `act` and `plays`.
- `answer`: one row per answer any seat delivers (bot and pilot alike, every prompt, setup to game end), in
  order (`i`): `seat`, `pilot`, `type` (the decision type, or `turn:<kind>:<stage>` for a placement turn),
  `round`, `phase`, `act` (the open activation, none between activations), `unit` (the active unit),
  `label`, `value` (the answer's scalars and points), `card` / `skill` / `target`, `x` / `z` (a move's or a
  placement's point), `a_kind` at an action menu (move / charge / shift / attack / skill / spell / end /
  relic / legacy / other), `reask` (the earlier answer row to the same decision: it was refused or re-sent),
  `bot_idx` / `n_options` (the index in the bot's own list, when the bot answered), `menu` (the menu_seq of
  the decision row for that menu, when it has one), `dead` (a generic fallback), `private` (the answer names
  a card the other seat cannot see: a bid, a mulligan, a discard; never a feature of the other seat).
- `plays` (action-menu answers and decision rows): every spell in the deciding seat's OWN hand (`card`,
  `cost`, `affordable`, `legal` / `why` from Spells.can_play_spell), every AP skill the unit has (`legal` /
  `why` from APSkills.can_use_skill), every other verb on the bot's list (relic / legacy buttons); `offered`
  = on the bot's own list, `played` = the one answered; on a decision row the played entry gains `targets`.
- `spell` (on_spell_played: `seat`, `card`, `card_type`, `reactive`, `targets` = { units, points }, `answer`
  = the menu answer row that cast it), `skill` (on_skill_used: `unit`, `skill`, `level`, `targets`),
  `attack` (on_attack_result: `attacker`, `target`, `attack_type`, `result` = hit / graze / crit_hit /
  crit_graze -- the game has no miss --, `damage`, `die`, `total`, `def`), `equip` (on_item_equipped).
- `deploy` (on_unit_deployed): `card`, `owner`, `x` / `z`, `source`, `where` = zone / ambush (a Concealing
  piece outside the zone) / reinforcement (round 2+, beside an own unit from an earlier round: `anchor`,
  `anchor_rim`) / other, or the source when not the deploy phase (spell_deploy, necromancy,
  call_spellbound), `piece` (the terrain piece it stands on), `staged` (the deploy_select answer row).
  A deploy_select answer row carries `deploy`: `options` (each stageable unit with its cost, each unit card
  in hand it cannot afford, and the pass `done`), `echo`, `staged`, `hand_items`, `hand_spells` (own hand).
- `terrain`, once per game (at placement's end): each piece's `card`, `owner`, `x` / `z`, `radius`,
  `bounds`, `skills`, `hazardous` / `boosting` / `obscuring`, `regions` (kind, polygon).
- Candidate feature `loe_enemies`: the enemies with line of effect from their centre to the spot's base
  (Movement.has_loe_to_base: tall terrain only). Always written (not zero-default). About 10 points of game
  CPU; `record.loe_count = false` turns it off.

## Features

All public information, computed for the unit as if it stood at the candidate spot, inside one
`H.scope` (one snapshot). Zero-default features (`R.ZERO_DEFAULT`, mostly counts and flags) are left out of
the JSON when 0; `build_table.py` reads them back as 0. A feature with no value (no enemy, no goal) is empty.

Per candidate (`f_*`):

| feature | how |
|---|---|
| `own_nearest_rim`, `own_within3`, `own_within6` | rim inches to own units (`PP.rim` over the snapshot, the mover excluded) |
| `enemy_nearest_rim`, `enemy_within6` | the same for enemies |
| `enemy_contact`, `engaged_at` | enemies within engagement range and LoE (`PP.near`) |
| `enters_engagement`, `leaves_engagement` | `engaged_at` against `Engagement.is_engaged` now |
| `targets_melee`, `targets_shot` | enemies within the unit's melee reach (+ LoE when the seat's `loe_engage` is on) / within its standing RNG with `Movement.has_loe_to_base` clear |
| `target_best_dmg`, `target_best_pkill` | best expected damage and kill chance over those targets: `PP.line` with key c2 / s2 (2 AP left) or w1 / s1 (1 AP), the bot's damage model |
| `threat_now_n/_dmg`, `threat_next_n/_dmg` | `PP.threats`: enemies whose best 2-AP line reaches the spot, now (not exhausted) / next round, and their summed expected damage against this unit |
| `survive_now` | `PP.survival` of the "now" lines at the unit's health |
| `support_now_n/_dmg`, `support_next_n` | `PP.support`: own units that could attack an enemy standing at the spot |
| `charge_dmg`, `charge_pkill`, `charge_target_hp`, `charge_target_cost` | a charge: `PP.line` key "ch" against its target; the target's health and echo cost |
| `bot_ok, bot_gain, bot_risk, bot_survive, bot_alone, bot_danger_now, bot_danger_next` | the bot's own verdict on ending there: `PP.commit(uid, spot, "move" / "charge" / "stay")` |
| `terrain_hazardous / _boosting / _obscuring / _other` | the base at the spot overlaps such a piece (`Bot._hazard_overlap`, `Terrain._has_skill`) |
| `terrain_nearest` | centre inches to the nearest terrain piece's centre |
| `hazard_stay` | `Bot.hazard_at`: Hazardous damage standing there |
| `husk_rim`, `husk_in_claim` | rim inches to the nearest active husk; within claim range |
| `goal_dist`, `goal_progress` | centre inches to the bot's goal for this menu (`Bot._walk_goals` / the raw moves' goal) and the progress toward it |
| `move_len`, `ap_after` | chord inches moved (every candidate); AP left after the action (charge 0, end 0, attack / skill their cost, spell none) |

Per decision (`d_*`): `round, ap, hp, hp_frac, cost, is_seeker, spd, rng, melee_reach, charge_reach`
(`PP.reach`), `def` (effective), `engaged_now`, `role_*` (every tag `PP.roles` derives; absent = 0),
`mastery_own/opp, echo_own/opp, hand_own/opp` (sizes), `units_own, units_opp, units_opp_unactivated`.

The model reads exactly `summary.json`'s `feature_columns` (the `f_*` and `d_*` columns). `source`,
`group`, `bot_rank`, `path_len` and the other candidate fields are NOT features: they say where a candidate
came from, and at explore 0 the bot only ever plays an offered one.

**Source-leak check.** `build_table.py` (every build, and `--selftest`) computes, for each feature and
each candidate kind, the share of candidates where the feature is missing (or 0, for a zero-default
feature) per source (sources with >= 50 candidates of that kind), and FAILS (exit 3, `summary.json`
`source_leak.flagged`) when two sources differ by more than 0.9 -- a pattern that names the source. It
caught `f_path_len` (set only on the wide fan: 0 % missing there, 100 % on offered and raw), which is no
longer a feature: only the fan's straight-line check measures a path, and a path search for every offered
candidate would cost a find_move_path call each (about 0.17 s live).

## Labels (build_table.py)

For the deciding seat, from the decision's `menu_seq`:

- **Window 1** closes at the `round_end` of the decision's own round; **window 2** at the `round_end` of
  the next round. A window the game did not reach closes at the `result` row when the game was decided
  (outcome win, a winner); in a capped / stuck / errored game it stays empty (`window_w_complete = 0`).
- `mastery_swing_w`: (own - enemy mastery) at the window's close minus at the decision.
- `own_lost_w`, `enemy_lost_w`: units defeated after the menu and up to the close, counted by the
  defeated unit's OWNER (a kill inside the deciding unit's own activation counts).
- `unit_survived_1`: the deciding unit has no defeat row in window 1.
- `won` (1 / 0, empty without a winner), `result_score` (1 win, 0 loss, 0.5 no winner), `result_reason`.
- Targets: `chosen`, `chosen_index`. Weights: `explored`, `explore_prob`.

## Exploration

`--explore P` (with `--record`): with probability P the decision's answer list is re-ordered so one
recorded candidate goes first. `--explore-mode grouped` (default): a group among the non-empty ones
(no-move, offered, other) with equal probability, then a candidate in it uniformly; `uniform`: one
candidate uniformly. `explore_prob` = the probability of that pick given P. Drawn from the recorder's own
Park-Miller stream, seeded per game: dice and shuffles are untouched, and at P = 0 no draw is made. If the
engine refuses the explored answer, it asks again; the pick is not re-drawn, the bot's own first answer is
played next, and the row keeps both (`post_refused`, `chosen`). A refusal is booked only on the watchdog's
own signal: the same decision table answered again, or a re-raised menu that the watchdog itself treats as
a refusal (`Bot._watch` written for the held decision, the same item key -- `R.item_key`, a copy of
bot.lua's `_item_key` pinned by the spec -- and no other decision resolved since). An accepted answer that
leaves the board reading the same is a new decision. Limit: `R.item_key` must follow bot.lua's
`_item_key`; the spec fails if they part.

## Purity

Several bot reads the recorder calls write the bot's memories (PP.commit writes the round's block / close /
joint plans; the evaluator cache; the level canary). The feature pass therefore runs against deep copies
of every bot memory (`R.guard_memory`: every non-function, non-ALL_CAPS field of `Bot` and its module
tables), and the harness's terrain counters are restored after it. The recorder's own time does not
count toward the game's deadline. `python scripts/bot_match.py --purity-check N` plays N games (mixed
levels, every seeker) three times each in one deterministic process -- plain, plain, recorded -- tracing
every delivered answer with the state fingerprint AND a flat digest of every bot memory
(`R.memory_digest`: one entry per leaf path; a subtree deeper than 3 or wider than 32 entries is one value;
tables of the current State read `<state>`, those of a finished game `<old-state>`), and fails on any step
where the recorded run's answers or memories differ from plain while plain replays itself. Exactly the leaf
paths that differ between the two plain runs at that step (per-game counters, a memory's game epoch) are
left out; nothing is blanked by name. Each game gets a 600 s deadline there; a game that still times out is reported inconclusive
(a deadline is timing, and timing does not replay).

`--deterministic` turns the two clock reads off (the spells.lua unit-id clock, the terrain search's
slice clock): a game then replays exactly inside one process. Across processes it still does not:
Lua 5.4 seeds its string hash per process, and `pairs` order follows it.

## Known limitations

- The recorder's time (the feature pass, every event tap, the delivery hook, writing rows) is left out of
  the game's deadline; the bot's own work inside the wrapped calls is not.

- **The mover stands at its old spot in the snapshot** while a candidate is scored. Attackers, supporters
  and allies are read with the mover excluded, and line-of-effect traces are terrain-only, so its own body
  blocks nothing. But reads inside `PP.commit` (alone, husk stakes, plans) see it where it stands. The bot
  has no cheap "as if moved" read (its own scorers have the same limit).
- The wide fan is straight-line only (no path search), so legal curved moves round an obstacle are
  missing from it.
- The bot's numeric move score (`PP.rank_moves`) is local to bot.lua and not recorded; `bot_rank`,
  `progress` and the `bot_*` verdict stand in for it.
- `target_best_*` counts an attack from the spot with the AP left after the move, not the activation's
  later options.
- Features are the bot's model, not the truth: e.g. threat reach is the bot's straight-line bound.

# Stage 1: the research loop

```
python scripts/policy/train.py BATCH [BATCH ...] --out DIR      # model.txt, model.lua, metrics.json, importance.json
python scripts/policy/compare.py DIR/model.lua --games 40       # policy vs hard, and hard vs hard, same seeds
python scripts/policy/loop.py BATCH [BATCH ...] --name step_N   # train -> export -> parity -> compare -> results.jsonl
python scripts/bot_match.py --a hard --b hard --a-policy DIR/model.lua [--record --explore P]
```

## Training (`train.py`)

- **Rows**: the chosen candidate of every decision (the only one with an observed outcome).
- **Target**: `mastery_swing_2`, fixed up front. `mastery_swing_1` and `won` are trained the same way and
  reported as secondary validation numbers only.
- **Model**: LightGBM regression, `num_leaves` 15, `min_data_in_leaf` 200 (outcomes are dice-loud: a leaf
  should average a few hundred decisions), learning rate 0.03, 300 rounds (fixed: early stopping would
  peek at the fold), feature and row bagging 0.8, L2 10, seed 1, deterministic, one thread.
- **Validation**: 5 folds grouped by game. Per fold and mean: RMSE vs the training-mean baseline, Spearman,
  the same on explored rows, and a decision-features-only (`d_*`) model to show what the candidate's own
  features add.
- **Refuses** when `build_table.py`'s source-leak check flags any batch.
- **Export**: `model.lua` (every tree as node arrays, thresholds and leaves as round-trip doubles).
  **Parity**: 2000 real candidate rows (every kind, as the recorder hands them over) scored by
  `scripts/bot_match/policy.lua` (via `scripts/policy/parity.lua`) against LightGBM; > 1e-6 fails the step.

## The evaluator (`scripts/bot_match/policy.lua`)

Lua 5.2, no dependencies. A split follows LightGBM's `NumericalDecision`: a NaN reads 0 unless the node's
missing type is NaN; missing Zero sends |x| <= 1e-35 the default way, missing NaN sends NaN the default way;
otherwise `x <= threshold` goes left. A score is the sum of leaf values. Feature vectors are read as
`build_table.py` reads the JSON: an absent zero-default `f_` feature and an absent `d_role_*` tag are 0,
everything else absent is missing. Spec: `spec/policy_stage1_eval_spec.lua` (a committed 12-tree fixture
model, 300 rows and LightGBM's predictions; plus hand-built splits for every branch).

## The policy seat (`--a-policy` / `--b-policy`)

At each recorded decision of that seat (the recorder's candidates, including the no-move kinds) every
candidate is scored and the answers go in score order, then the bot's own list: a refused pick falls down
the score order, then to the bot. A no-move candidate plays the bot's own first answer of that kind;
everything outside these decisions stays the bot's (the seat's `--a` level). The scoring runs inside the
recorder's pass: the memory guard, and the excluded clock. Works with `--record` (rows carry
`policy_score` per candidate and `policy`, `policy_pick`, `bot_pick`) and `--explore` (the explored pick goes
first, the policy order after it). Each game's result carries `policy = { decisions, differ, fallbacks,
faults }`.

## Comparing (`compare.py`) and the loop (`loop.py`)

`compare.py` plays the same N seat-swapped games twice in one invocation: policy(hard) vs hard, and hard vs
hard as the noise floor. Reported per run: A's win rate over decided games with a Wilson 95 % interval, the
mean mastery margin (A minus B), timeouts / errors / capped; for the policy run the share of decisions where
the pick differs from the bot's first answer, and fallbacks. `loop.py` runs one step and appends a row to
`scripts/cache/policy/results.jsonl`.

## Known limits of stage 1

- **Training on chosen rows mixes two populations.** At `--explore 0.2` about 80 % of the chosen rows are the
  bot's own pick (always an offered candidate); raw and wide candidates appear only through exploration
  (batch_000: 816 wide and 245 raw chosen rows, all explored, of 14012). The model can only learn how good a
  wide / raw spot is from those few rows, yet the argmax picks one in 54 % of decisions (batch_000 model,
  in-sample). No reweighting by `explore_prob` is done yet.
- **Most of the score is the position, not the spot**: 94.5 % of the model's score variance on batch_000 is
  between decisions (mastery, units, hand, echo lead the gain table); the within-decision spread that the
  argmax uses is small (median 3.2 mastery points). The target says more about who is winning than about
  where to stand.
- Live features are full precision; the training rows went through JSON (3 decimals). A value on a split
  threshold can fall the other way live (rare, harmless for a comparison).

## Stage 1 variants and the offline value

`train.py` (and `loop.py`) options, recorded in `metrics.json` (`variant`, `variant_name`) and the results row:

- `--target-mode raw` (V0, the baseline) or `advantage` (A): the target is the outcome minus a
  decision-only (`d_*`) model's out-of-fold prediction (by game; nested inside each validation fold, so no
  residual saw its own game). Only the spot model is exported: a per-decision constant cannot move an argmax.
  An advantage variant's validation numbers are on the residual (`cv.target_is`).
- `--rows explored` (B): train only on explored decisions.
- `--weight ipw` (B): weight each played candidate by 1 / pi, pi = P * q + (1 - P) * [it is the bot's own
  pick], clipped at 50; `weights` reports the clip count and the effective sample size. Refused draws are
  left out (the played candidate's propensity is then unknown).
- `q` (the recorder's grouped draw) = 1 / (non-empty groups among no_move / offered / other) / (group size);
  `uniform` mode 1 / candidates. Checked against a batch's own draws:
  `python scripts/policy/offline_eval.py BATCH --check-propensity` (batch_000: every group share within
  |z| <= 1.6, the in-group position 0.497 +- 0.007, the bot pick drawn 21.9 % vs 20.9 % predicted).
- `within_decision` (E): the share of score variance inside decisions, the median / p90 score spread, the
  in-sample argmax by source and how often it is the bot's pick.
- `offline` (D, `scripts/policy/offline_eval.py`): on held-out games, the IPS / self-normalised IPS value
  of playing the model's action once at an explored decision (margin 0 and 1.0, fixed before any number was
  seen), against the bot (mean outcome of the unexplored decisions; and the IPS of "play the bot pick" as a
  check) and uniform exploration, with 95 % bootstrap intervals by game, for Y = mastery_swing_2 and won.
  A match count under 100 is flagged `too_small`.

`--policy-margin M` (bot_match.py, compare.py, loop.py): a policy seat overrides the bot's own first answer
only when the top score beats the bot pick's score by >= M; `policy.overrides` / `override_share` count it.

Limits of D: it values ONE deviation with the bot playing on; a policy seat deviates at every decision, so
D does not predict a policy seat's win rate. On 100 games its intervals are about +-1.5 to 2 mastery
points wide.

## The unit trail and the unit labels (added after batch_002)

Recorder rows (additive; older batches still build, their `u_*` labels are empty):
`uact` (an activation starts: unit, owner, worth = Combat.defeat_mastery = cost, max_hp, hp), `dmg`
(target, amount, `by` = the attacker of the last attack in this activation when it was at this target,
else none; the target's worth and max hp), `claim` (unit, points = Config.RELIC_CLAIM_MASTERY_BONUS),
and `defeat` gains `killer` (the engine's killer_id), `worth`, `carrier`.

`build_table.py` labels, from the decision's menu to the same unit's next activation start, its defeat,
or the game's end (`u_window_complete` 0 then when the game was not decided): `u_dealt`, `u_taken`
(health points), `u_dealt_value` / `u_taken_value` (each health point worth cost / max hp of the unit it
belongs to), `u_kills`, `u_kill_worth`, `u_died`, `u_worth_lost`, `u_claim_pts`, and the composite fixed up
front: `u_value = u_claim_pts + u_dealt_value - u_taken_value` -- the unit's account in mastery points
(a defeat gives its cost, a claim 10); kills count through the damage that made them, never twice.

What the events cannot attribute: damage with no attack result before it (terrain, spells, auras, the
engine's free hits that report no attack result) has no dealer; Overwatch / retaliation damage is
attributed only when the engine fires an attack result for it; damage beyond the target's remaining
health is capped at its max hp, not its remaining hp; mastery a seat gains from Legacies or spells is
not attributed to any unit.

## Features added against the mistake classes (data/policy_testset/mistakes.md)

| Class | Already expressible | Added (engine reads; not back-fillable) |
|---|---|---|
| C01 alone | own_nearest_rim, own_within3/6, bot_alone | `f_lone` (the harness's lone predicate at the spot), `f_reach_now_n`, `f_reach_all_n` (enemies whose straight-line reach covers the spot), `f_group_centre_dist` |
| C02 carrier / Seeker endangered | threat_* at the spot, d_role_king | `f_king_rim` (to the nearest own Seeker / carrier), `d_king_threat_now`, `d_carriers_own`, `d_carriers_opp`, `f_threat_now_max` |
| C03 idle activation | the no-move kinds, d_ap, goal_progress | (nothing new) |
| C04 / C05 objective ignored | husk_rim, husk_in_claim | `f_husk_enemy_near`, `f_husk_own_near` (at the husk nearest the spot) |
| C17 Hazardous | hazard_stay | `f_hazard_path` (the chord's hazard cost) |

Measured cost: none visible (2 games, same seed: recorder 21.54 s vs 21.52 s for 381 decisions, 56 ms a
decision either way); rows per game +75 % (the trail), bytes +10 %.

`label_scan.py` (which label is learnable within a decision) and `curve.py` (held-out learning curve on a
fixed set of games) are the tools of that round.

# The intent seat (`--a-intent DIR` / `--b-intent DIR`)

A model predicts what a unit's whole activation is for (scripts/policy/study12.py's intents) at the first
action menu of each activation of the seat's units (`--intent-mode replan`: at every menu); every menu of that
activation then plays the bot's first answer CONSISTENT with the intent (scripts/bot_match/intent.lua
`I.consistent`, the rules of study12's labeler turned into filters over the bot's own list), the bot's own
answer when none is (a fallback, counted). `--intent-allow a,b` lets only those intents override;
`--intent-min-p P` leaves the bot alone under that probability. Spec: spec/policy_stage8_intent_spec.lua.

- DIR: `model.lua` (a LightGBM multiclass export through train.py `export_lua`, `meta.num_class` = K, tree
  t belongs to class (t - 1) mod K) and `meta.json` (`features`, `classes`; any other key raises).
- Inputs: the grammar in scripts/policy/intent_features.py (the Python reference; Lua: intent.lua
  `I.inputs`, parity on real recorded menus in the spec): `d_*`, `v_*`, `kmax_<kind>__<f>`,
  `kmin_<kind>__<f>`, `kn_<kind>`, `has_<kind>`, `hand_<tag>`, `hand_affordable_<tag>`, `rnd_own_done`,
  `rnd_opp_done`, `rnd_own_left`, `rnd_round`. A name outside it raises at load.
- Plays: only the bot's own play answers (its spell / skill / verb answers) count as the intent's play; a
  legal spell the bot did not list is never cast by the seat.
- The block in the result (`intent`): activations, menus, predicted (histogram), constrained and consistent
  menus per intent, fallbacks, overrides of the bot's first answer, below_p, not_allowed, faults.
- Tiny fixture: `python scripts/policy/intent_features.py --tiny-fixture spec/fixtures/policy_intent --batch
  <format-3 batch>` (not a real model).
