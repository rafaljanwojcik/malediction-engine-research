# Rules cross-check — play4 (K, L, M) + play5 (N, O, P) notes and the planner brief

Sources: `docs/reference/game_rules.md` (GR), `lua/cards.lua` CARD_DB / SKILL_DB (card text), recorded rulings
(`docs/architecture/deferred_interactions.md` R-13, `engine_contracts.md` G31 / R-S63-1, `phase_3c.md` S86), and
the owner statements in the brief. Verdicts: **V** = VALID, **I** = INVALID, **U** = UNCLEAR, **N** = NOT A RULES
MATTER (play judgement; the rule facts cited, if any, are fine). "Facts" = checked against the logs beside the notes.

Key texts used repeatedly:
- Hazardous 3 (Noxious Fleshgardens): *"Once each activation, non-flying units entering or starting their activation on this terrain suffer 3 damage."* Ruling R-S63-1 / G31: crossing = entering.
- Boosting (Astarian Pathways): *"Units on this terrain perform actions with +2 SPD"*.
- GR §12: claim needs *"within 1" of a husk", "not engaged", "No enemies are nearby the husk (within 1")"*. FAQ: Clumsy still contests.
- GR §6.3 / §6.6: ranged attack while engaged *"provokes retaliation from all engaged enemies"*, resolves before the roll. Owner: granted attacks do not provoke.
- GR §11: opponent gains *"defeated unit's cost + cost of all equipped attachments"*; relic carrier defeated → husk at its position, relic to deck bottom, *"Owner loses 10 mastery"*. GR §2.4 relics *"Have no cost"*. Every seeker card has echo_cost 10.

## Planner brief (bot agent is working from it)

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| B1a | Joint commit = units that can deliver a strike this round (charge, move+attack, shot, damage skill/spell) | Move 1 AP + attack 1 AP = 2 AP; charge 2 AP (§6.2-6.4). GR §4.3 *"Players alternate activating one unit each"* — the opponent activates between every unit of the commit. Channel: *"Maximum one Channel per activation"*, only in an ally's activation (§7.1). | N (legal as a plan; note the alternation) |
| B1b | Order: shooters/debuffs first, chargers, finisher last | Frenzied: *"This unit must be activated before allies you own without Frenzied. ... if this unit is not engaged, it must charge an enemy if able."* A Frenzied charger (Paxos Gorehorn) cannot go after shooters. | N, with a HARD rule constraint the brief omits (Frenzied order) |
| B2a | A Seeker's death gives 10 mastery to the enemy, plus its relic | GR §11 cost + attachments; relics have no cost (§2.4); relic loss = *"Owner loses 10 mastery"*, not a gain for the killer. Seeker returns to the Seeker zone (§2.1). | **I** in part: killer gets 10 + ITEM cost; the relic is a −10 to the owner (same 20-point swing in a race, but the enemy's total does not rise by the relic) |
| B2b | Killing a relic carrier drops a husk where it died; whoever meets the claim conditions in the End Phase claims it | §11 *"Place a husk centered on the unit's previous position ... The new husk can be claimed as normal."* | V |
| B3a | Protection reaches 1" | Protection: *"absorb damage that would be dealt to a nearby ally"*; §20 *"Nearby: Within 1""*. | V (see U-1 on how 1" is measured) |
| B3b | Sigrith's aura gives +1 DEF | Aura of Fortitude: *"While other allies are within 6 inches, they get +1 DEF"*. | V — OTHER allies only (not Sigrith), range 6" |
| B3c | Aura/command ranges come from the card | Battle Cry 6", Spirit Master 6", Pray/Curse 6", Shield Wall "nearby", Protection "nearby". | V |
| B4 | Claimer stopped only by being engaged, an enemy within 1" of the husk, or dying / being moved away; a shot does not contest | §12 three conditions. Also: Clumsy *"cannot equip attachments"* (cannot claim); §2.4 *"maximum 1 Item + 1 Relic"* (a carrier cannot take a second). A shot changes none of the three. | V but incomplete (add Clumsy and "already carries a relic") |
| B5a | Engaged ranged attack provokes every engaged enemy, before the shot | §6.3 step 3; FAQ §6.6 *"ALL engaged enemies may individually retaliate"*. Exception (owner): granted attacks do not provoke. | V (+ granted-attack exception) |
| B5b | Ending a move on / moving through Hazardous deals damage | Card: *entering* or *starting their activation on*, once each activation, non-flying. Ending a move is not a trigger; a shift only if its line crosses (§6.5). | **I** in part: "ending on it" is not the trigger — entering (incl. crossing) is, and the NEXT activation start on it is |
| B5c | Dire N damages an engaged enemy when that enemy activates | Dire: *"Whenever an enemy engaged with this unit activates, that enemy suffers N damage."* | V |
| B5d | Initiative-bid tie goes to the challenger | §4.1 *"Tie → the player without initiative wins."* | V |
| B5e | The setup bid cannot be passed | §3.7 *"Players bid ..."*, bidding: *"each participating player places one card"*; only §4.1 gives an option not to bid. | V (by omission; no pass is described) |
| B5f | Charge needs LoS at declaration, moves up to 2×SPD | §6.4 + FAQ *"LoS is only required at declaration"*. Also: target within 2×SPD, not engaged with the charger, path stays in the LoS trajectory. | V |
| B5g | Boosting gives +2 SPD | Card text above: only while the unit is ON the piece when it performs the action. | V with U-2 |
| B5h | Battle Cry: attack or move to an ally of this rank or lower within 6", once per ally per activation | Battle Cry text verbatim; FAQ §15 the attack *"cannot be an ability-attack ... Must be a standard attack"*; "ally you own". | V |

## play5/N

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1 | Ambusher idle with a 3-hp Revenant in LoS at 9.35" | RNG 12; Pinpoint *"can trace line of sight through other units"*. Revenant's Counterattack cannot reach (FAQ range clause). Legal shot existed. | N |
| G1-2 | Thundersteps charge left the Seeker exposed (+13 to me) | 10 + item = 13 matches §11. | N |
| G1-3 | Unstoppable Rush on itself, 1 AP unused | Card: *"An ally performs an action ... up to 2AP"*. Divine Retribution after my full prevention is rules-correct. | N |
| G1-4 | Mauler out-and-back | — | N |
| G1-5 | Mauler_2 entered the hazard to claim (3), then started its next activation on it (3) | Hazardous text: both ticks are correct. Facts: on this board husk_2 (-9,-12) is reported INSIDE the hazard (play4/M G2, same board), so a claim spot off the piece may not exist; "standing on it was not fine" may be unavoidable. | V (rules) / facts UNCLEAR |
| G1-6/7/8 | No block; no endgame all-in; empty hand, passed bids | Only the non-holder bids (§4.1). | N |
| E-1 | Sigrith's Heal (RNG 0) reaches allies 6" away | Heal 3: *"An ally nearby or within RNG (range stat of the unit)"*; Sigrith range = 0 → nearby (1") only. | V (engine deviation) |
| E-2/E-3 | Charge not offered by ans(); hazard routing in suggestions | tooling | N |
| G2-1 | R1 three units near an uncontested husk, none within 1" | §12 within 1". | V |
| G2-2 | R2 DaA_1 3.5" away ended idle | §12. | V |
| G2-3..6, 8 | Out-and-back, staging, echo hoarding, bids | — | N |
| G2-7 | Engaged Ranged-Only archer ended with no action | Ranged Only; shot provokes (§6.3); Shift does not (§6.5). | N |
| E-4 | A defeated (0 hp) unit offered as Ravenous Swarm's ally target | §11 *"When a model is removed ... It ceases to be a target"*; Chaotic Impulse fires *"Whenever a defeated unit enters your discard pile"* (after removal). | V |
| E-5 | Decks break the faction restriction | §18 *"only ... if your Seeker bears ALL those sigils"*; CARD_DB: Morrida = Legion of the Fallen, Telekinesis = Conclave; In'Gor = Primal Blood, Gift of Flesh / Soulwhisperer / Entrap / Fleshripper = Legion. CARD_DB stores one faction per card. | U-3 |

## play5/O

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| D-1 | Console shows the bot's bid card before I answer | §3.7 bids are *"face-down. Reveal simultaneously"*. Harness leak. | V |
| D-2..4 | Layout per match-up; equip id; ans() omits Twin Flames / charges | Dual Spell: *"if you played a channel from your hand you may play a second one"* — Twin Flames was legal. | N |
| G1-1 | Split army, Cabra died before acting | — | N |
| G1-2 | Auric 1.7" rim gap from Exemplar: neither Protection 2 nor Shield Wall applied | Both say "nearby" = 1". Twin Flames *"Deal 2 damage"* — no roll. | V |
| G1-3..6 | Barter swap, reinforcement in range, out-and-back, Barter-only activation | — | N |
| G2-1..3, 5 | Out-and-back, singles, parked Seeker, Griza short of husk | — | N |
| G2-4 | Custodian_9 could have claimed husk_5 and blocked my claim | §12 claim + contest. (Holds if the Custodian carried no relic.) | V |
| G2-6 | Penitent (Decaying 2, 1 hp) "must activate" and killed itself; Deadly Bargain banish gave no mastery | Decaying *"Whenever you activate this unit, deal 2 damage"*; FAQ *"Banishing without defeating does NOT give mastery"* (V). Whether activation is compulsory: U-4. | V / U-4 |
| E-1 | Placement silently moved 9.4" | §4.2: the deploying player places the model; no rule relocates a reinforcement (the nearest-valid-point rule is for Place/Swap, §14.5). | V |
| E-2 | Tempest Scepter hits my own unit — bug? | Card: *"against each unit through which line of sight was traced"* + Pinpoint. "Each unit" includes allies. | **I** (behaviour is rules-correct; only the missing result print is a console matter) |
| E-3 | Harness noise; Warding Insight bottom ignored | harness | N |
| E-4 | Fumes / Bestow Regeneration measured rim-to-rim "consistent with the convention" | GR §13 *"Measurements trace from center of the unit's base (unless specified otherwise)"* vs the engine's rim-to-rim convention. | U-1 |

## play5/P

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1 | Kar-Mamok's last-activation carrier kill threw the game | Facts check out: +3 (Disciple) / −10 (relic loss), husk at the carrier's spot (§11), Shielded *"While this unit is refreshed"* (off when exhausted), Recoil *"Whenever this unit resolves an attack, deal 1 damage"*, Kar = 10 + Goredrinker Axe 1 = 11; 44−10+11+10 = 55 vs 48+3 = 51. | V (rule consequences right; the "don't" is judgement) |
| G1-2 | Out-and-back (incl. Frenzied Paxos) | Frenzied *"must charge an enemy if able"* — tester found no legal charge, so no violation. Single Minded's extra move is legal. | N |
| G1-3, 5, 6, 7 | Idle Seeker / idle activations / walk-in no attack / no reinforcements | — | N |
| G1-4 | Uncaged walked through Hazardous for nothing | Hazardous (entering; Uncaged has Nimble/Single Minded, not Flying). Route-around fact not verified. | V |
| E1 | Dreadful Command does not trigger on Corpse Explosion | Dreadful Command: *"whenever you play a damage-dealing spell"*; Corpse Explosion: *"Deal 3 damage to all other units within 3 inches"*. It is a damage-dealing spell by text. (Sub-question whether a blast that hits nobody counts — text says "play a damage-dealing spell", so the type decides.) | V |
| E2 | Vexillum absorb answer shape | console | N |
| Bait, G2-1..3, 6..8 | Lone Herald, Crossbowman ahead, out-and-back, card economy, idle, Priest | Andravon's Protection *"you may discard a card to prevent up to 3"* — legal. | N |
| G2-4 | Sigrith (aura +1 DEF within 6") never near the fight | Aura text quoted above. | V |
| G2-5 | Revenant charge crossed hazard (3); Crossbowman shifted into it (2 shown) | Hazardous + §6.5 *"Terrain effects apply ONLY if the traced shift line crosses through the terrain"* — both trigger. | V |
| Did-well | Divine Retribution after Shield of Andravos; Commander's two Battle Cries | Divine Retribution *"Whenever you fully prevent the damage..."*; Battle Cry *"once for each ally"* — two different basic allies of an elite Commander are legal. | V |
| Move gen | ans() offers 0-1 moves | tooling | N |

## play4/K

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| M1 | Lone Seeker charge through Hazardous | Hazardous entering (3); Brutal Charge (Storm's Eye) *"+2 POW and ... Knockback Level 5"*; R3 bid Retribution 3 < Priest 4 loses (§3.7 highest cost). | V (rules) / plan N |
| M2 | Berserker double move into contact, no attack; a charge costs the same 2 AP and adds +2 POW, Knockback 5 | Brutal Charge text; both 2 AP. (Berserker has no Frenzied.) | V |
| M3 | Wild Strike on Sigrith DEF 15 at −2 ACC (needs 14+), Revenant needed 11+ | Wild Strike *"-2 ACC. On a hit ... 2 extra"*. Aura does not apply to Sigrith herself (correct), but the Revenant within 6" of Sigrith is DEF 13 → 12+, not 11+. Conclusion still holds. | V (one number slightly off) |
| M4 | Mauler dither; bot needed only husk (2,-14) to win outright | §10 relic dominance (*"ALL remaining relics"*) and 40+. | V / N |
| M5 | Game-ending claim ignored; holder tied 4-4 and lost | §10 40+; §12 contest; Unstoppable Rush 4 = Valcarist Priest 4; §4.1 tie → non-holder. | V |
| R6/R7 | Muq idle (Rend), Ambusher idle, Tarok through hazard, Thundersteps move+attack instead of charge, Divine Retribution | Rend *"second melee hit ... 3 extra"*; Brutal Charge only *"While performing a charge"*; Divine Retribution text. | V (rules) / N (judgement) |
| M6 | Units end moves in Hazardous and lose 3 again at activation start | Hazardous: entering + *starting their activation on*. | V |
| R1-R3 | Morrida short of husk, Corpse dither, Archer_4 no shot, Prayerbook placement | — | N |
| R4 | Fleshripper double move into contact, no attack | — | N |
| M7 | Shade (2 hp, relic) activated into Dire 3 = suicide; "never activate that unit" | Dire text — the death is correct. Whether a player may simply not activate a refreshed unit: U-4. | V / U-4 |
| R5 | Death Throes hit the reinforcements | *"units within 3 inches suffer 4 damage"*. | V |
| R6/R7 | Duplicate holds husk; Morrida/Archer did not contest; Thrice Murdered deployed engaged | FAQ §4.2 *"A unit CAN be deployed engaged"*. | N |
| E-1 | Entrap the Mind on an EXHAUSTED enemy: echo paid, nothing happened | Card: *"choose a non-Seeker enemy to control. It can use up to 2 AP ... as if it were its own activation"* (owner S86: 2 AP budget). §6.1 *"Only refreshed units can activate"*. | U-5 (and, either way, paying with no effect and no refusal is wrong) |
| E-2 | Chaotic Impulse offers "play" for a channel then refuses (activation ended) | Chaotic Impulse *"If it is a spell, you may play it"*; §7.1 *"Some abilities allow playing a Channel outside normal restrictions"* vs *"Played during the activation of an ally you own"*. The engine let N's Ravenous Swarm (channel) be played this way during the OPPONENT's activation — inconsistent. | U-6 |
| E-3 | Counterattack did not fire on a Battle-Cry crit | Log: Knight of Astaris *"(free attack) — d20=20 ... → crit_hit, damage=6"*, melee, Raider survived (4 hp). Counterattack *"Whenever a hit is scored against this unit, it may retaliate"*; a natural 20 is a "Critical Hit" (§6.3). Recorded R-13: a FREE attack provokes no counter-retaliation. | U-7 |
| E-4..6 | Phasing print; harness noise; dist on husk | Phasing *"prevents the damage"* (applied 0 = correct). | N |

## play4/L

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| D-1 | Dropped husk at the carrier's position | §11. | V |
| D-2 | Setup bid is mandatory | §3.7 (see B5e). | V |
| D-3 | Starting echo differs by legacy | §2.2 *"Specifies the player's starting echo"*. | V |
| G1-1 | Polinore shot twice while engaged with Rogarth and died to retaliation; shift / spells / melee were safe | §6.3, FAQ all engaged retaliate; §6.5 Shift *"Does NOT provoke"*; §6.6 triggers (spells not listed); Ironclad *"+2 DEF against ranged attacks"*. | V |
| G1-2 | Devourer shot while engaged (for Pull) | Same + Pull *"Whenever this unit scores a ranged hit"*. | V |
| G1-3 | Gargoyle's charge ended 2.2" from husk_5; within 1" would have denied every claim and won 41-35 | §12 enemy within 1" blocks; §10. Caveat: my Cabra_3 had Knockback 4 (*"may push the defender up to 4 inches"*) and was unactivated, so it could still have pushed a contester off — "every claim" is not guaranteed. | V (overstated) |
| G1-4, 6, 7 | Missed claim, Polinore in Rogarth's reach (Dash free move), Gargoyle to corner | Dash *"may perform a free move"*. | N |
| G1-5 | Liastrum Discharge before the attack | *"If a hit was scored against it during this activation, deal 4 damage instead."* | V |
| E-1 | Wild Strike hits never offer Knockback | Knockback *"Whenever this unit scores a hit"*; Wild Strike *"performs a melee attack ... On a hit"*. No exception in text; no ruling found. | V |
| G2-1..3, 5..7 | Lone Seeker, dithering corner units, lone Custodian, missed claim, far reinforcements, Lantern bid | Any hand card may be bid (§3.7). | N |
| G2-4 | Deadly Bargain feed (17 points) | Deadly Bargain + Soul Sacrifice legal; Tragedy 7 + husk 10. | N |
| E-2/E-3 | Husk-4 pocket; LoS blocked by my own Seeker | §8 LoS *"Blocked by: other units"*. | N / V |

## play4/M

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-a/b | Kar idle with free husk 8.8"; Nariev forward alone | — | N |
| G1-c | Uncaged walked through Hazardous with a route around | Hazardous entering. | V |
| R4 Trample | Trample Through put Nariev into my army; it then shot while engaged and ate a free hit | Trample *"An ally performs a shift that can pass over ... Deal 3 damage to each unit it passes over"*; §6.3 engaged shot provokes. | V / N |
| R4 Paxos | Frenzied Paxos there-and-back; no LoS charge | Frenzied *"if able"* — no LoS = not able; log: Paxos activated before the non-Frenzied allies each round. | N |
| R4 others | Woe-Caster no attack; Uncaged zig-zag (Single Minded); Kar idle | Single Minded *"may perform a free action of that kind"*. | N |
| R5 bid | Bot won initiative with a 6-card then deferred: "the bid bought nothing" | §4.3 *"chooses who activates first (or defers)"*; initiative also chooses the deploy order (§4.2 *"The initiative player chooses who deploys first"*), the End-Phase claim order (§4.4) and concurrent triggers (§14.4). | **I** in part (deferring is legal and initiative buys more than the first activation; whether it was worth 6 is judgement) |
| R6 bid | My 4 vs its 4 tie — challenger wins | §4.1. | V |
| R6 Paxos | Retreated through Hazardous (9→6) | Hazardous entering. | V |
| R6 Sek'Takar / end | Carrier shot (+3 / −10 / husk); Corpse Explosions; spend activations late | §11; FAQ own-unit defeat gives the opponent mastery. | V / N |
| E-1 | Charge door misses landings | tooling | N |
| E-2 | Spell Immunity never ignores the owner's own spell | *"Whenever a spell would affect this unit, it may ignore that spell."* No owner exception — the bot policy forfeits a legal choice. | V |
| E-3/E-4 | Raw charge skips hazard check; husk at real position | §11. | N / V |
| G2 Knight R2 | Knight there-and-back while my Boneclaw claimed husk_1 | §12 (within 1" of the husk, or engage the claimer). | V |
| G2 Revenant / Knight R5 / Commander / Herald / Sigrith corner / banked echo | — | — | N |
| G2 Knight R3 | Retreat through Hazardous | Hazardous. | V |
| G2 Priest R4 | Walked into hazard next to a husk my units contested — could not claim | §12 condition 3; Hazardous. | V |
| G2 Andravon | Discarding to stop chip damage | Legal; card economy judgement. | N |
| G2 husk_2 R5 | Let me claim free | §12. | V |
| E-1 | A reinforcement placement overlapping a tall obstacle was accepted | §6.2 cannot move through *"any terrain section taller than the unit's base"*; §15 Ambush FAQ *"Cannot deploy partially inside terrain"*; no deployment clause on obstacles. | U-8 |
| E-2 | A granted ranged attack by an engaged unit does not provoke (rule deviation) | Owner statement: granted attacks do not provoke (engine R-13 records the same for free attacks). | **I** |
| E-3/E-4 | Move generator misses moves; two husk radii | tooling / engine consistency | N |
| E-5 | Dropped husk at the carrier's position | §11. | V |
| Traps | Taroks/Totems Clumsy cannot claim but contest; Hazardous tick at activation start | Clumsy; FAQ §12; Hazardous. | V |

## UNCLEAR questions for the owner

- **U-1** GR §13 says *"Measurements trace from center of the unit's base (unless specified otherwise)"*, but the engine measures every "within N" / "nearby" rim-to-rim (Phase 2H-17.5). Is "within N" centre-to-rim/centre-to-centre as §13 reads, or rim-to-rim as the engine does?
- **U-2** Boosting (*"Units on this terrain perform actions with +2 SPD"*): is a charge then 2 × (SPD + 2) or 2 × SPD + 2, and is "on this terrain" checked at the action's declaration only?
- **U-3** CARD_DB gives each seeker one faction; are Morrida's / In'Gor's precon decks (with Conclave / Legion cards) legal because the seekers bear more sigils than CARD_DB records, or do the fixtures break §18?
- **U-4** May a player decline to activate a refreshed unit (e.g. a 2-hp carrier engaged with Dire 3, or a 1-hp Decaying unit), or must every refreshed unit activate before the Action Phase ends (§4.3 *"When no units remain to activate on either side, the action phase ends"*)? The testers assumed both.
- **U-5** Can Entrap the Mind take control of an EXHAUSTED enemy (it acts *"as if it were its own activation"* vs §6.1 *"Only refreshed units can activate"*), and if not, should the cast be refused before payment?
- **U-6** Does Chaotic Impulse's *"you may play it"* let a revealed Channel be played outside an ally's activation (as §7.1's "Extra Channels" clause allows; the engine permitted it during the opponent's activation in play5/N), or not (as it refused when the active unit had died in play4/K)?
- **U-7** Does Counterattack (*"Whenever a hit is scored against this unit"*) fire on a hit — including a critical hit — from a Battle-Cry-granted / free attack, or does recorded ruling R-13 (free attacks provoke no counter-retaliation) stand?
- **U-8** May a deployment place a model so its base overlaps a tall obstacle section (no deployment rule forbids it; movement rules and the Ambush FAQ imply bases cannot be inside obstacles)?

## game_rules.md vs card text

- §13 centre-of-base measuring vs the engine's rim-to-rim convention (U-1). This is the rulebook copy against the engine, not against a card.
- §15 glossary "Ambush: Can deploy on concealing terrain. Can deploy engaged" vs SKILL_DB Ambush *"+1/+2 POW on attacks against refreshed enemies"*; the deploy permission is on the Concealing terrain card (*"Units with Ambush may use this terrain as a deploy zone"*). The glossary leaves out the POW clause. That is an omission, not a conflict.
- Counterattack (*"retaliate after the damage resolves"*) vs §6.6 (retaliation *"Resolves BEFORE the provoking action"*). §14.3 says card text overrides the rulebook, so this is not a real conflict.
- Found no other direct contradiction.
