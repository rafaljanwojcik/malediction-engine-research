# Rules cross-check: play6 (Q, R, S) notes

Sources: `docs/reference/game_rules.md` (GR), `lua/cards.lua` CARD_DB / SKILL_DB (card text), recorded rulings
(`docs/log.md` 2026-05-28 Phase 2H-50 S9 on Phasing, `engine_contracts.md`, `phase_2h.md`), and the owner statements
in the brief. Verdicts: **V** = VALID, **I** = INVALID, **U** = UNCLEAR, **N** = NOT A RULES MATTER (play judgement;
any rule facts cited are fine). "Facts" = checked against the logs beside the notes (`play6/S/g1_log.txt`,
`g2_log.txt`, `play6/Q/g*/out/*.txt`, `play6/R/g*/out/*.txt`). U-1 to U-8 are the round-5 questions
(`round5.md`); they are referred to here and not re-opened.

Key texts used repeatedly:
- **Protection** (SKILL_DB): L1 *"Once per activation, this unit may absorb damage that would be dealt to a nearby ally. Damage exceeding this unit's health is dealt to the original target."* L2 *"Twice per activation, ..."*, L3 *"Thrice per activation, ..."* (same wording). GR §15: *"Absorbs damage for a nearby ally. All damage from one instance must go to one absorber. Absorbed damage cannot be re-absorbed. Unit can only absorb up to its current health; remainder hits original target."* No level and no glossary line mentions a refreshed / exhausted state.
- Texts that DO name the state, for contrast: Shielded *"While this unit is refreshed"* (round 5, P G1-1); Persist / Distract / Overwatch: *"you may exhaust this unit"* (FAQ §15: *"Cannot exhaust an already exhausted unit"*).
- **Overwatch 2**: *"Whenever an enemy resolves a move nearby or within RNG, you may exhaust this unit. If you do, it performs an attack with +2 POW against that enemy."*
- **Heal**: L2 / L3 *"An ally nearby or within RNG (range stat of the unit) recovers 2 / 3 health (once for each ally per activation). Provokes retaliation"*; GR §20 *"Nearby: Within 1""*.
- **Phasing**: *"Whenever a graze is scored against this unit, it prevents the damage."* GR §6.3 lists *Graze* and *Critical Graze* as separate results.
- **Counterattack**: *"Whenever a hit is scored against this unit, it may retaliate after the damage resolves."*
- GR §12 claim: within 1" of a husk, not engaged, *"No enemies are nearby the husk (within 1")"*. Owner: a claim happens in the End Phase, it is not an action; a block with the last activation is correct play.
- Owner: granted attacks do not provoke; retaliation / Counterattack is a melee attack.

## play6/Q

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1a | R3: nothing struck back at my Revenant after its charge | — | N |
| G1-1b | R4: the Shade, engaged with my Knight, ended its activation with no action; a melee attack was free (provokes nothing) | GR §6.6 triggers: *"Move action / Charge action / Ranged attack / Specific ability ... that states it provokes"*; §6.3 melee *"within 1" and ... LoE"*. Shade: ACC 1, POW 3/1, RNG 0, not null. Facts: Q g1 out/109: Shade (-7.3,8.4) `ENG`, refreshed; Knight_10 (-8.5,9.5), centre 1.63", rim 0.45"; out/110: *"end activation"*. | V (facts support) |
| G1-1c | R4: Stitched Corpse (5 hp) idle with my Revenant at rim 3.9, inside its 6" charge | §6.4 *"target must be within 2× SPD"*; Corpse SPD 3. Facts: centre 5.25" (rim 3.8"), so within 6" by either measurement (U-1). LoS at declaration not verified (Starcast Halls piece at (-12,6)). | V on range / LoS unverified; N as judgement |
| G1-1d | R4: Morrida moved twice instead of move + shot | RNG 8; distances plausible. | N |
| G1-2 | Morrida parked in my reach; four shots (two by Battle Cry) killed her: +10 | GR §11 cost + attachments (Morrida echo_cost 10); Battle Cry *"An ally you own of this unit's rank or lower and within 6 inches performs an attack or a move (once for each ally per activation)"* (elite Commander, two basic Crossbowmen = legal); owner: granted attacks do not provoke. | V (rules) / N (judgement) |
| G1-3 | Spent its last activations early | — | N |
| G1-4 | Fleshripper fed alone; its Death Throes hit the bot's own units; 6 mastery | Death Throes 4 *"units within 3 inches suffer 4 damage"* (any units); Fleshripper echo_cost 6. | V / N |
| G1-5 | Out-and-back; three moves in one activation (Dash) legal | Boots of Celerity carries Dash: *"During this unit's activation, it may perform a free move."* | V (legal) / N |
| G1-6 | Telekinesis put the Shade on husk_2; claim legal and good | Telekinesis *"Place a unit anywhere within 5 inches of its current position ignoring obstacles"*; §14.5 forced movement does not provoke. Facts: (-7.3,8.4) to (-7.36,12.0) = 3.6"; Shade to husk_2 (-9,12) rim 0.50"; to Knight_10 rim 1.57" (not engaged); Knight_10 to husk_2 rim 1.41" (does not contest). | V |
| G1-7 | Bot never bid for initiative | §4.1 *"The player WITHOUT initiative may choose to bid"*: the bot was the non-holder and passing is legal. | N |
| G1-8 | Second Pray wasted by the cap; 12 echo unspent | Sacred Prayerbook Pray 4 *"(up to 4 echo per activation)"*. | V / N |
| Q-E1 | Necromancy raised a Dead-at-Arms although none had died | Soul Tethering *"discard a basic Fallen unit"* (the Corpse discarded Dead-at-Arms from hand, out/53); Necromancy *"Choose a basic Fallen unit from your discard pile"*; Dead-at-Arms = basic, subtype Fallen. | **I** (not a bug: the raise is legal) |
| Q-E1b (new, from G1-2 / out/76) | Units raised by Necromancy arrive exhausted (`Dead-at-Arms_necro ... EXH`) | Necromancy *"Play and deploy it nearby without spending echo"*: no exhausted clause. Cards that want it say so: Convoke Fallen *"play it exhausted"*, Mind Harvest *"deploy it exhausted"*. No rule states the state of a unit deployed in the Action Phase. | U-11 |
| Console | ans() omits charges / Battle Cry | tooling | N |
| Own error | Relic carrier could not claim | §2.4 *"maximum 1 Item + 1 Relic"*. | V |
| G2-1 | Seeker made first contact alone | Seeker kill = 10 + items (§11). | N |
| G2-2 | R6 Battlemaster idle 3.6" from a 6-hp Tragedy; a charge needs 8+ and leaves it at 2 | Battlemaster SPD 5 (charge 10), ACC 3, POW 4/2; Tragedy DEF 11, Phasing (a graze is prevented), Draining Presence (only on an enemy *"engaged with this unit"* when it activates; not engaged at 3.6"). Arithmetic right. Rogarth / TB#3 parked. | V (rules) / N |
| G2-3 | Twinblades#3, engaged, made two 1-AP attacks instead of Onslaught | Onslaught *"This unit performs up to three separate melee attacks"* (2 AP). | V |
| G2-4/5 | Carriers walked away; units fed one or two per round | §11 carrier loss −10. | N |
| G2-6 | Echo hoarding; deck 4 would deck out at the R9 refresh | §4.1 3.1 and §10 *"no cards in their deck → loses"*: 4 → 2 (R7) → 0 (R8) → R9 draw fails. | V / N |
| Did well | Caldera's Fist turned a critical graze into a kill (1+2 = 3 on the 3-hp Penitent); destroying own item gives me its cost | Caldera's Fist *"This attack deals 2 extra damage"*; §6.3 FAQ crit graze: *"effects that say 'deal bonus damage' ... DO still apply"*; §11 FAQ *"Destroying your own item DOES give opponent mastery"*. Initiative bids 4 > 3, 4 > 2 (§4.1). Valorous Command *"An ally performs an attack"*. | V |
| Q-E2 | Is a critical graze "a graze" for Phasing? | Phasing text above; GR §6.3 two separate results; Distract *"that hit becomes a critical graze instead"*. **Recorded owner ruling** (`docs/log.md` 2026-05-28, Phase 2H-50 S9): *"per user rules call, critical grazes are NOT prevented."* The 1 damage on Tragedy matches the ruling. | **I** (not a bug: settled by ruling) |
| Q-E3 | Does a base touching a Boosting piece count as "on" it? (Auric moved 6.39" with SPD 5) | GR §9.2 *"A unit is 'on' terrain if any part of its base is inside the flat area of a terrain piece."* Boosting *"Units on this terrain perform actions with +2 SPD"*. By text, touching the edge is not "inside", and a tall segment is an obstacle, not flat area, so a base reaching only the tall cell is not "on". Whether Auric's base overlapped the flat area cannot be told from the notes. Timing of "on": U-2. | Rule answered (no) / facts U (owner should get a `Terrain` check) |
| Console | Forfeit logged as a face-down bid | console | N |

## play6/R

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| 1 | G1 R5 Thundersteps retreated with my Weaver 9.6" away, inside its 16" flying charge | Thundersteps SPD 6 + Winged Sandals Speed 2 = 8, charge 16 (§6.4); Flying *"While moving, this unit can pass over any obstacle"*, FAQ *"Still needs LoS for charges"*. LoS not verified. | N (judgement; range right) |
| 2 | G2 Berserker out-and-back, then skipped the 5-hp relic carrier Lancer: a 15-point swing | §11: killer gains Lancer cost 5; relic loss *"Owner loses 10 mastery"*. Everlasting Heart *"When this unit is defeated, ... return it to its owner's hand"*: it is still *defeated*, so §11 applies (the FAQ's no-mastery case is returning to hand *without* defeating, §2.7). | V (15 is right) / N |
| 3 | G1 R3 Muq (carrier) walked into the open; standing at husk_3 would have denied my claim | §12 condition 3; a carrier cannot claim a second relic (§2.4) but still contests. | V |
| 4 | R1 claims missed by inches (Thundersteps 2.88" centre-to-centre, 5.4" unused; Raider 3.8") | §12 within 1": 2.88 − 0.89 − 0.55 = 1.44" rim, too far by either measurement (U-1). | V |
| 5 | Reinforced into the kill zone while passing initiative bids; "rule §4.1: whoever has initiative chooses who activates first" | That sentence is §4.3 (*"Initiative player chooses who activates first (or defers)"*), not §4.1; passing as the non-holder is legal (§4.1). | V (wrong section cited) / N |
| Smaller | Ambusher, Raptor, carrier Raider idle; 1.5" / 0.7" moves | — | N |
| G2 R7 | Raider_21 walked through Hazardous to claim | Hazardous *"entering"*. | V |
| E1 | Protection does nothing once the protector is exhausted | Protection L1–L3 and §15 quoted above: no refreshed / exhausted condition, and no exhaust cost. "Once / Twice / Thrice per activation" counts uses within an activation (any unit's: it answers damage in the enemy's activations). Cards that depend on the state say so (Shielded, Persist, Distract, Overwatch). No owner ruling found: the only record is `phase_2h.md` (Vexillum, round 2), where the engine's guard is justified as *"Protection consumes the protector's reaction economy"*, a design note, not a ruling. Facts: R g2 out/99 the absorb was offered on the In'Gor-activation granted shot (Shieldmage refreshed at (-2.6,-1.0), Lancer (-1,1); answered `absorb=false`); out/104 the Shieldmage activated and ended without moving; out/105 two Soulwhisperer hits on the same Lancer in the Soulwhisperer's own (new) activation, no prompt. The per-activation count does not explain the silence. | **V** (engine deviation; facts support) |
| E2 | Chaotic Impulse discarded revealed Heartstab Blast / Gift of Flesh / Adrenaline Rush during my activations | All three are channels. Same question as **U-6** (round 5). Sub-question not asked before: the text's *"Otherwise, discard it"* is about a non-spell; it does not say what happens to a spell that is not played: U-12. | U-6 (+ U-12) |
| Not bugs | Molech's Augury drew on Runefold casts; Heal 2 heals 2 | Molech's Augury *"After you resolve a spell played from your discard pile, reveal the top card ... If it is a spell, draw that card"*; SKILL_DB Heal [2] = 2. | V |
| Guide notes | pick(n) crosses Hazardous; sk() order; raw charge shape | tooling | N |

## play6/S

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| 1 | G1 R6 end phase: Herald (1 AP left) and Knight17 (no action) could each have denied a claim (+20 to me) | §12 condition 3. Facts: g1_log l.473–477: Herald moved once to (0.8,-2.4) and ended (1 AP unused), 3.40" centre from husk_6 (4.1,-3.2), SPD 8 + Flying; Knight17 at (2.8,-5.3) ended with no action, 2.82" centre from husk_7 (5.3,-4.0) (rim 1.68"; one short move). Archer_10 took 5 (l.472) from 8 → 3 hp. l.482–486: both my claims landed, 19 → 39. | V (facts support) |
| 2 | G2 R8 the 4-hp carrier Lancer_6 took a plain move inside the refreshed Sentinel's Overwatch: killed, +5 / −10 | Overwatch text above (a plain move is the clearest case); Sentinel POW 4/2 + 2 = 4 on a graze; Lancer cost 5; §11 relic loss. Facts: g2_log l.351–354: *"rolls a virtual d20 (overwatch)"*, *"graze, damage=4"*, carrier defeated. Measurement note: the end point (-8.2,11.6) is 11.45" centre-to-centre from the Sentinel (0.7,4.4); "within RNG 10" holds only rim-to-rim (U-1). | V (facts support; range depends on U-1) |
| 2b | "It escaped by shift the round before (§6.5 shift is not a move action)" | §6.5 says a Shift *"Does NOT provoke retaliation"*. It does not say a shift is not a move, and Overwatch is not a retaliation. A Shift's step 3 is *"Move to that point in a straight line."* Facts: g2_log l.274 shift, no Overwatch roll followed (the Sentinel may have been exhausted or out of band, or the seat's policy declined). | U-9 (the tester's reason is not in the text) |
| 3 | G1 husk_4 free and uncontested for six rounds | §12. Facts: g1_log l.131 / 211 / 298 *"sigrith -> husk_4 ... rim=6.51 ... unit too far"*; every player1 unit is at rim ≥ 16" from it. Sigrith SPD 5, two moves 10" + 1" claim range from R1 start (rim ≈ 10.3). | V |
| 4 | G1 R2–R3 bait taken by a lone Revenant; Knight8 stopped 2.35" from a 1-hp DaA whose Persist was spent | Persist *"you may exhaust it"*; FAQ *"Cannot exhaust an already exhausted unit"*. Facts: l.191–194 Knight8 spent both AP on two moves, ending (3.7,-6.0); no attack was possible after them, so the miss is the choice of moves. | V (rules) / N |
| 5 | G2 R4–R6 the leading block dithered; echo floated; initiative forfeited | — | N |
| Other | Knight9 carrier died (−10, +5); Sigrith skipped a 13-point DaA_1 kill; Andravon discards; Seeker as claimer "worth 20" | §11 (Knight 5; DaA 3 + 10; Seeker 10 + items to the killer, −10 to the owner). | V / N |
| Other | My seat's Brutal Outburst at the start of the enemy Knight's activation: 2 damage prevented, then *"+3 ACC"* buffed it | Brutal Outburst *"Deal 2 damage to a unit. During this activation, it gets +3 ACC"*; §7.3 sentences resolve one by one, so the second applies even when the first is prevented. | V (card text) / N |
| Did well | Lancer6 shifted out of engagement; Neutralizing Ward on Choice of Brutality and Trample Through; Reversion on Arcane Mirroring; Guardian killed my 4-hp Seeker (+10) | §6.5 no retaliation; Neutralizing Ward *"As a channel is played"* (both are channels); Reversion *"As a spell is played"* (any spell, Mirroring is a swift); Kar-Mamok cost 10. | V |
| Roles | Knights' Protection rarely applied | Protection *"nearby"* = 1" (§20). | V |
| E1 | Sigrith's Heal (RNG 0) reached 4.6" / 7.4" | Heal text above; Sigrith RNG 0 → *"nearby"* (1"). Same as round 5 N/E-1. | V (engine deviation) |
| E1b | Sigrith healed herself: does "an ally" include the unit itself? | Heal says *"An ally"*; other texts exclude the unit explicitly (*"other allies"*: Aura of Fortitude, Inspire; *"each other ally you own"*: Pray), which suggests a plain "ally" may include it, but GR never defines whether a unit is its own ally. | U-10 |
| E2 | Choice of Brutality: I saw the top two cards and made the choices before Neutralizing Ward cancelled it | Neutralizing Ward *"As a channel is played, cancel it before resolving its effects."* GR §7.3: *"1. Declare spell and spend echo. 2. Declare targets for the first sentence. 3. Resolve first sentence"*; *"Swift spells and abilities can interrupt any step of any resolution sequence — declared before resolved."* Looking at the top two cards IS the first sentence's effect, so the counter comes before it. Facts: g2_log l.183–186 show only the cancel; the order is from the tester's own prompts. | V (engine timing; information leak) |
| E3 | Counterattack did not fire on a Dreadful-Command-granted hit | Counterattack text above (a hit trigger, not a provocation); round 5 **U-7** asks exactly this. Facts: g1_log l.159 *"Red Dead-at-Arms vs Armored Revenant (free attack) ... hit, damage=4"*; the Revenant survived (12 − 4 − 4 = 4 hp) and was killed by a later normal hit (l.165, a kill gets no Counterattack: FAQ §15). | U-7 (same question; classify only) |
| Console | validate_charge_destination does not check reach | tooling | N |

## UNCLEAR questions for the owner (new this round)

U-1 to U-8 stand as written in `round5.md`. Q-E3 and S-2 also depend on U-1 / U-2.

- **U-9** Overwatch fires when *"an enemy resolves a move"*. Does a **Shift** count? Reading A: a Shift is a separate action (§6.5) and only the Move action and other "moves" count, so a shift escapes Overwatch. Reading B: a Shift's step 3 is *"Move to that point"* and §6.5 only exempts it from retaliation, so Overwatch answers it. The engine follows B today.
- **U-10** Heal targets *"An ally nearby or within RNG"*. May the healer target **itself**? Reading A: yes, a unit counts as its own ally (the cards that exclude it say "other"). Reading B: no, "an ally" means another unit. The engine allows it.
- **U-11** Is a unit put into play during the Action Phase by **Necromancy** (*"Play and deploy it nearby"*) or Duplicate (*"Play and deploy this copy nearby"*) **refreshed or exhausted**? Reading A: refreshed, since the text names no state and other cards say "exhausted" when they mean it (Convoke Fallen, Mind Harvest). Reading B: exhausted. The engine deploys them exhausted (Q g1 out/76).
- **U-12** (extends U-6) Chaotic Impulse: *"If it is a spell, you may play it. Otherwise, discard it."* When the revealed card is a spell that is **not played** (declined, or not playable), is it discarded, or does it stay on top of the deck? The engine discards it.

## Facts in the notes the logs contradict or qualify

- S-2: "within RNG 10": the Lancer's end point is 11.45" centre-to-centre from the Sentinel. Overwatch fired only because the engine measures rim-to-rim (U-1).
- S-2b: the stated reason (shifts are not moves) is not in the rulebook. The engine does let Overwatch answer a shift, so the R7 shift drawing no roll means the Sentinel was exhausted or out of band, or the seat declined. It does not show that shifts are exempt.
- S-4: Knight8 "did not attack" in R3: it had spent both AP on two moves (l.191–194). It had nothing left to attack with, so the error was its move choice.
- R-5: the initiative rule cited as §4.1 is §4.3.
- Q-E1: the Necromancy raise was legal (Soul Tethering had discarded the Dead-at-Arms).
- No other numbers in the notes conflict with the logs I checked (S-1 positions and the 19 → 39 claims, S-3 rim 6.51, R-E1 out/99–105, Q G1-1b engagement, Q G1-6 rims).

## game_rules.md vs card text

- No new conflicts. Everlasting Heart (return to hand on defeat) vs the FAQ "returning a unit to hand does NOT grant mastery": the FAQ case is return *without defeating* (§2.7), so the two do not collide.
