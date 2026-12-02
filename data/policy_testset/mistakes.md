# Bot mistake catalogue (fixed checklist for judging a new policy)

Date: 2026-11-17.

What this is: a list of the mistakes testers reported about the Hard bot in the play-test archive. Use it as a fixed checklist when a new bot policy is judged: "is this class of mistake gone?". It records what the testers and the referee wrote. It does not add any rule judgment of its own.

Sources (all under `data/play_tests/`):
- Every `NOTES.md`: round1 agentA to agentD, round2 E to G, round3 H to J, round4 K to M, round5 N to P, round6 Q to S, round7 T to V. That is 22 testers and 44 games (two games each).
- `rules_check/round5.md`, `round6.md`, `round7.md` (the rules referee).

Counts: 20 mistake classes (19 real classes plus one "vague or not a bot decision" class) and 515 claims. Claims per round: R1 123, R2 95, R3 95, R4 66, R5 48, R6 44, R7 44. Split by decision type (claims): move 252, claim or objective 72, spell or skill 55, deploy 52, other 51, activation order 17, target 16.

How the claims were taken:
- One row per mistake line in a NOTES.md. A claim the tester repeated across several rounds, or listed as one numbered item, is one row. Items the tester called good play are not rows. Engine and console findings are not rows (they are not bot decisions), except where the tester says a bot answer was wrong.
- "Vague" in a description means the notes do not say enough to label the case exactly.
- About 19 rows come from advice that the Hard policy gave for the tester's own seat ("my-seat" / "Hard offered"). They are marked in the description. They show the policy's ranking, not a game move.
- Some testers marked their own confidence ("sure", "likely", "maybe", "low"). It is kept in the description when stated.

Referee column. Rounds 1 to 3 have no referee file: "not checked". Round 4 (testers K, L, M) is covered by `rules_check/round5.md`, which checks play4 and play5 together, so round 4 does have verdicts. The referee used four codes, kept as written:
- V = valid. The rule facts in the claim are right.
- I = invalid. The claim is wrong.
- U = unclear. The rules text does not settle it; the owner must rule.
- N = "not a rules matter". The claim is play judgement. The referee gave no verdict on the play, only said that any rule facts quoted are fine.
- "V / N" or "V (rules); N" = the rule facts are valid and the play judgement is left open.
- "not listed" = the referee file does not mention that claim (rounds 4 to 7 only).
Most claims are play judgement, so N is the common code. The text in brackets is the referee's row id (for example G1-3).

Class codes: C01 to C20 below. Each claim row has one class (the main one). Where a row also fits a second class, the description sometimes says so.

## 2. Mistake classes (most frequent claims first)

Count = number of claim rows (testers = how many of the 22 testers reported it). Rounds = number of rows per round.

| Code | Class | What the bot did | Better play, per the testers | Count (testers) | Rounds (rows) | Decision |
|---|---|---|---|---|---|---|
| C03 | Idle or pointless activation | Ends an activation with no action (even with a shot, a charge or a claim available), moves out and back for a net of 0 to 4", makes a short second move, or parks a whole group in its corner. Seekers and relic carriers do this often. | Act with a purpose: attack, advance in one move, claim, or hold only when holding denies something. Tester M saw the bot's move list offer only "end" where many moves were legal. | 86 (22) | R1 16, R2 12, R3 17, R4 10, R5 14, R6 10, R7 7 | move |
| C01 | Sends units into the enemy group alone or one at a time | Walks or charges a single unit ahead of its group into several enemies, or lets units reach contact in separate rounds ("the block never arrives together"). Often ends with no attack or no follow-up. Includes lone Seeker walks and spell shifts into enemies. | Arrive together and hit one target with several units in one round, hold outside enemy reach until then, or use a cheap bait only with a follow-up. | 58 (21) | R1 17, R2 11, R3 6, R4 6, R5 8, R6 4, R7 6 | move |
| C07 | Initiative bid choices | Passes or forfeits when the first activation decides a kill or a carrier; bids a 4 to 9 cost card for a round where nothing is at stake; contests as holder with a card that ties and loses (the challenger wins ties); chooses "defer" after buying initiative; bids 1-cost cards in the setup bid. | Bid when something depends on going first; do not spend a good card on a tie as holder; use the first activation that was paid for. | 48 (21) | R1 16, R2 10, R3 9, R4 5, R5 2, R6 3, R7 3 | other |
| C02 | Relic carrier or Seeker put in danger | Walks, charges or stays inside enemy reach, often alone, exhausted, or with nothing won. Includes a carrier sent to block a husk, a Seeker making first contact alone, and a carrier moving into Overwatch range. | Keep carriers and the Seeker behind the group or outside enemy reach; commit them only to win something or when nothing can reach them. | 47 (19) | R1 16, R2 14, R3 2, R4 5, R5 3, R6 6, R7 1 | move |
| C10 | Spell, skill or card used badly, or not used | Discards a swift for a 3" hop, spends spells on a doomed or low-value unit, uses Pray while engaged, Fang at low hp, Writhing Pain with no attack, a self-harm Somber Surrender, a spell on a Spell-Immune target. Leaves Curse, Necromancy, Last Wail, Distract, Hit and Run, Onslaught or Heal unused. Empties its hand early. | Keep the card, or use the skill when it pays (Onslaught instead of two single attacks, Heal on a wounded carrier, Necromancy and Curse when available). | 42 (17) | R1 15, R2 4, R3 10, R4 2, R5 2, R6 3, R7 6 | spell or skill |
| C04 | Misses a free or reachable claim | Stops 2 to 5" short of an uncontested husk, ends with AP unused, goes to the wrong place, or never sends a unit for many rounds. Most common in round 1 of a game. | Take the claim: second move onto the husk, end within 1", claim as soon as nothing can contest. | 38 (19) | R1 9, R2 4, R3 9, R4 5, R5 3, R6 4, R7 4 | claim or objective |
| C08 | Reinforcement placed poorly | Deploys in the home corner with no husk open, 10 to 20" from the fight, at a "staging point" away from the fight, a shooter into melee reach, a unit into enemy range where it dies before acting, or a Clumsy / stationary unit at a husk. | Place next to a husk, a carrier or the Seeker, out of enemy range, near the fight. | 37 (14) | R1 10, R2 9, R3 13, R4 2, R5 2, R6 1 | deploy |
| C05 | Does not contest or deny a claim, ignores the score | Leaves a husk uncontested, ends a charge outside 1" of the husk, ignores a game-ending claim for several activations, parks two units on one husk, hides the carrier when far behind, does nothing at match point. | End within 1" of the husk or engage / kill the claimer; when behind, race for claims; do not leave the winning claim to the enemy. | 34 (16) | R1 4, R2 7, R3 10, R4 7, R5 1, R6 1, R7 4 | claim or objective |
| C06 | Unit acts against its role | Shooters walk into melee or shoot while engaged and take free hits, healers and supports charge or walk to the front, a bodyguard or aura unit stays far from the units it covers, an item put on the wrong role. | Shoot from range and step away, supports stay with the group and heal or use the aura, bodyguard stays within 1". | 23 (13) | R1 6, R2 8, R3 2, R4 3, R5 1, R6 2, R7 1 | move |
| C13 | Retreat decisions | Wounded Seeker, carrier or unit stays in reach, fights on or walks into reach; or a healthy Seeker retreats and never attacks, even when behind. | Leave (shift) when wounded and in danger; when losing, commit the Seeker at a carrier or Seeker. | 16 (10) | R2 7, R3 5, R4 1, R6 1, R7 2 | move |
| C09 | Poor target choice | Attacks the hardest target, a Phasing unit, or a bomb unit instead of the claimer; shoots through its own units; skips a kill on a weak carrier or on a Seeker; does not punish an isolated unit. | Weakest, carrier or claimer; take the kill that is available. | 16 (11) | R1 6, R2 2, R3 1, R4 1, R5 1, R6 2, R7 3 | target |
| C16 | Activation order across units | Does not activate the urgent unit first (a doomed unit, the unit denying a claim), activates stationary Overwatch units first so they are exhausted, moves a claimer before the enemy's last activations, spends its last activations early, or activates a wounded Persist unit. | Urgent unit first; claimers last; keep Overwatch refreshed; keep an activation in hand. | 15 (9) | R1 1, R2 2, R3 6, R4 2, R6 2, R7 2 | activation order |
| C14 | What to buy and equip | Items on the wrong unit (Prayerbook, Great Shield, Gauntlets on a unit that never attacks), echo hoarded with an empty hand or nothing deployed with 12 to 32 echo, a unit staged with no room, a unit deployed onto Hazardous. | Items on units that use them; spend echo on bodies when the fight needs them. | 14 (11) | R1 1, R2 2, R3 2, R4 2, R5 4, R6 3 | deploy |
| C17 | Walks into or ends on Hazardous terrain | Crosses or enters Hazardous (3 damage) with a route around, ends a move on it, or starts the next activation on it; Seeker charges through it. (Referee: the trigger is entering or starting an activation there, not ending a move.) | Route around, or price the 3 damage. | 15 (9) | R2 2 (one is a deploy row), R3 1, R4 7, R5 3, R7 2 | move |
| C12 | Protection / absorb decisions | Declines Andravon's Protection on a lethal hit to a relic carrier (3 times), or discards cards to stop 1 to 3 chip damage; a carrier absorbs hits and dies; absorbs for a 1-hp unit. | Prevent the lethal hit on a carrier; keep cards on chip damage. | 9 (8) | R1 2, R3 2, R4 1, R5 1, R6 1, R7 2 | spell or skill |
| C18 | Moves into contact (or moves then attacks) without a charge or strike | Makes two moves into contact and does not attack although a charge costs the same; uses move + attack where a charge adds POW. | Charge, or attack after the move. | 7 (6) | R4 5, R5 1, R6 1 | move |
| C11 | Aura or spell used in the wrong order inside one activation | Prays after moving away from allies, casts Discharge before the attack that would raise it. | Use the aura or spell first / after the attack, as the text rewards. | 4 (4) | R1 1, R2 1, R4 1, R5 1 | spell or skill |
| C15 | Vague, or not a bot decision | Tester wrote an observation that is vague, was later retracted, or is an engine finding. Do not use as a label. | - | 3 (1) | R1 3 | other |
| C19 | Activates a unit whose activation hurts it | Activates a 2-hp carrier engaged with a Dire unit, or a 1-hp Decaying unit; it dies from its own activation. | Do not activate it (referee: U-4, unclear whether the player may decline to activate). | 2 (2) | R4 1, R5 1 | activation order |
| C20 | Leaves units clumped against area spells | Six units within 3" of one point; Cataclysmic Blast hit all six. | Spread out. | 1 (1) | R7 1 | move |

Note on frequency: counts are claim rows, not independent game events. Round 1 has the most rows because its testers wrote long notes with per-unit lists; later rounds list fewer, larger items.


## 3. Claims

Columns: round, tester, game (g1/g2 as in the notes; "-" = not stated), description, class code, decision, referee verdict, source dir (file is `<dir>/NOTES.md`).

| Round | Tester | Game | Claim | Class | Decision | Referee | Source |
|---|---|---|---|---|---|---|---|
| 1 | A | g1 | R2: Prowler (relic carrier) ran alone 13" to a husk on my side, 6-9" from 3 of my units, claimed a relic | C01 | move | not checked | round1/agentA |
| 1 | A | g1 | R2: Dead-at-Arms charged my Mauler alone with no ally engaged (Swarm unused) | C01 | move | not checked | round1/agentA |
| 1 | A | g1 | R1 end: bot bid Brutal Outburst (a 2-cost damage swift) for initiative and I forfeited | C07 | other | not checked | round1/agentA |
| 1 | A | g1 | R2 end: bot contested the bid with Price of Devotion (2) against my 2 and lost on the tie | C07 | other | not checked | round1/agentA |
| 1 | A | g1 | R3: Clumsy Stitched Corpse reinforced next to a husk (cannot claim) | C08 | deploy | not checked | round1/agentA |
| 1 | A | g1 | R3: Prowler with a relic charged my Mauler inside my group of 3, died the same round | C02 | move | not checked | round1/agentA |
| 1 | A | g1 | R3: Archer_10 walked 2 moves toward my group, no shot, ended alone 5.9" from my Exemplar | C06 | move | not checked | round1/agentA |
| 1 | A | g1 | R4 end: bot bid Dreadheart's Presence (4, unique swift) and was outbid | C07 | other | not checked | round1/agentA |
| 1 | A | g1 | R4: Prowler 2.6" from a husk (engaged by one unit, Nimble) did not step to it and claim; bot never moved a unit to that husk R4-R5 (tester: maybe harness husk at (0,0)); tester calls it a missed win | C04 | claim or objective | not checked | round1/agentA |
| 1 | A | g1 | R4: Archer_8 (relic carrier) left its safe corner to walk up and shoot once (graze), then exhausted in my Seeker's reach | C02 | move | not checked | round1/agentA |
| 1 | A | g1 | R4: Disciple (relic carrier) walked into my reach; it never used Curse (3 of my units within 6") | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g1 | R4: Vorendal (Seeker, relic) walked toward the fight (vague) | C02 | move | not checked | round1/agentA |
| 1 | A | g1 | R5 end: bot bid Price of Devotion (2, saves a unit from lethal damage) for initiative; I forfeited | C07 | other | not checked | round1/agentA |
| 1 | A | g1 | R5: Vorendal made two moves to end next to my Seeker without attacking, though a charge was possible (LoS unclear) | C03 | move | not checked | round1/agentA |
| 1 | A | g1 | R5: Stitched Corpse_11 and Dead-at-Arms_14 activated and did nothing, 6" from my 4-hp Seeker | C03 | move | not checked | round1/agentA |
| 1 | A | g1 | R5: Sestinar (Hit and Run) attacked, ate Counterattack, stayed adjacent and died; Hit and Run not used to step out | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g1 | Summary: Vorendal deck cast zero spells in the action phase in 5 rounds (only as bids) | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g1 | My-seat Hard advice: equip Horned Helmet on a 4-hp Exemplar about to die | C14 | deploy | not checked | round1/agentA |
| 1 | A | g1 | My-seat Hard advice: Mauler reinforcement placed in front of the Exemplar toward the enemy | C08 | deploy | not checked | round1/agentA |
| 1 | A | g1 | My-seat Hard advice: Caldera's Fist +2 ranked first on a hit that Rend would finish anyway | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g2 | R1: Mauler ended 4.0" short of husk_4 (detour round a piece); nobody could claim | C04 | claim or objective | not checked | round1/agentA |
| 1 | A | g2 | R2: Skirmisher walked alone to husk_1, 20" from its allies (it claimed) | C01 | move | not checked | round1/agentA |
| 1 | A | g2 | R2: Mauler_2 left husk_4 for husk_2 and ended 4.1" short again | C04 | claim or objective | not checked | round1/agentA |
| 1 | A | g2 | R3: Mauler_2 left its husk job and charged alone ~15" into my 4 units; cast Valorous Command; died | C01 | move | not checked | round1/agentA |
| 1 | A | g2 | R3: Skirmisher (relic carrier, 4 hp) charged into my group then used Fang of the Damned (3 self-damage) at 4 hp; died. Tester: relic self-damage not checked against health | C02 | move | not checked | round1/agentA |
| 1 | A | g2 | R3: Auric (Seeker, carrier) walked ahead of everything | C02 | move | not checked | round1/agentA |
| 1 | A | g2 | R4: Auric (carrier) walked 9.8" for 4.7" net, alone 5" from my Weaver, no attack | C03 | move | not checked | round1/agentA |
| 1 | A | g2 | R4: Mauler_7 (carrier) walked from its safe husk toward my group | C02 | move | not checked | round1/agentA |
| 1 | A | g2 | R4: bot passed the initiative bid while its 7-hp Mauler sat engaged in my group | C07 | other | not checked | round1/agentA |
| 1 | A | g2 | R5: Truestone Exemplar deployed in the home corner (no husk open) | C08 | deploy | not checked | round1/agentA |
| 1 | A | g2 | R5: bot cast Endless Rage (5 echo) on an exhausted Exemplar only to shoot twice | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g2 | R5: Mauler_7 (carrier, 5 hp) walked into contact with my Devourer and did not attack | C02 | move | not checked | round1/agentA |
| 1 | A | g2 | R5: refreshed Exemplar_10 did not step 1" to contest the (0,0) husk | C05 | claim or objective | not checked | round1/agentA |
| 1 | A | g2 | R5 end: bot bid Rebounding Throw (2) and lost to my Neutralizing Ward (3) | C07 | other | not checked | round1/agentA |
| 1 | A | g2 | R5 end: bot passed the bid with me on 34 needing 6, its 5-hp carrier engaged | C07 | other | not checked | round1/agentA |
| 1 | A | g2 | R6: Exemplar_10 (6 hp, carrying Veilpiercer) absorbed two hits (Protection) meant for a 1-hp Mauler and died; traded a relic carrier for a 4-echo unit | C12 | spell or skill | not checked | round1/agentA |
| 1 | A | g2 | Dual Spell second channel never in the answer list, so the bot cannot use Polinore's Dual Spell (tester; possibly list limit) | C10 | spell or skill | not checked | round1/agentA |
| 1 | A | g2 | My-seat Hard advice: Gargoyle reinforcement in the home corner (R3); Weaver at (10.5,-0.5) boxing in Polinore (R4) | C08 | deploy | not checked | round1/agentA |
| 1 | B | g1 | R1: Priest moved away from both allies then prayed (Pray counts allies in 6") | C11 | spell or skill | not checked | round1/agentB |
| 1 | B | g1 | R2: Artillerist 6 walked 12" alone without shooting, ended 10.7" from my Tragedy | C01 | move | not checked | round1/agentB |
| 1 | B | g1 | R2: healer Priest 7 charged my Tragedy instead of healing | C06 | move | not checked | round1/agentB |
| 1 | B | g1 | R2: Artillerist 2 (relic carrier) walked 12" from its husk, no shot, ended 6" from my Tragedy | C02 | move | not checked | round1/agentB |
| 1 | B | g1 | R2: bot (as chooser) picked "heal" on Dilemma of Fate, feeding my Essence Burst legacy (tester: arguably still right) | C10 | spell or skill | not checked | round1/agentB |
| 1 | B | g1 | R3: Battlecaster deployed in the home corner (no husk open); Liastrum Stride pulled it forward 2.5" | C08 | deploy | not checked | round1/agentB |
| 1 | B | g1 | R3: Priest 3 shot my Phasing Tragedy twice, both grazes prevented; target selection ignores Phasing | C09 | target | not checked | round1/agentB |
| 1 | B | g1 | R3: Priest 3 did not heal the wounded carrier in range (6/8) | C10 | spell or skill | not checked | round1/agentB |
| 1 | B | g1 | R3: Londriel moved forward after shooting, 10" from my Penitent | C06 | move | not checked | round1/agentB |
| 1 | B | g1 | R3: Battlecaster bent away from the fight, ended 9.7" from my nearest unit | C03 | move | not checked | round1/agentB |
| 1 | B | g1 | R3 end: bot passed the R4 bid with its relic carrier (6 hp) engaged by my Tragedy | C07 | other | not checked | round1/agentB |
| 1 | B | g1 | R4: Warden's Lancer deployed in the home corner again | C08 | deploy | not checked | round1/agentB |
| 1 | B | g1 | R4: Battlecaster (12 hp) charged alone into my 4-unit group onto Custodian (Riposte), ate 4 | C01 | move | not checked | round1/agentB |
| 1 | B | g1 | R4: at 17 vs my 32 with an open husk 1.5" from my units, neither Lancer nor Priest contested it; my claim ended the game. Tester: bot never read that my claim ends the game | C05 | claim or objective | not checked | round1/agentB |
| 1 | B | g1 | My-seat advice: Griza's suggested moves were 0.2" shuffles | C03 | move | not checked | round1/agentB |
| 1 | B | g1 | My-seat advice: deploy_place for my Penitent offered only home-corner points | C08 | deploy | not checked | round1/agentB |
| 1 | B | g2 | R1: Griza was 11.2" from husk_4 (two moves) but moved only to 3.9" more, not adjacent to anything; no R1 claim | C04 | claim or objective | not checked | round1/agentB |
| 1 | B | g2 | R1: Griza's second move was only 3.9" (short move) | C03 | move | not checked | round1/agentB |
| 1 | B | g2 | R2: Penitent (5 hp) walked alone into the centre | C01 | move | not checked | round1/agentB |
| 1 | B | g2 | R2: Tragedy of Greed walked past husk_4 toward my shooters alone, 10" from my Artillerist | C01 | move | not checked | round1/agentB |
| 1 | B | g2 | R2 end: bot bid Rush of Salvation (3) for R3 initiative (tester says reasonable); from my seat Hard offered only "forfeit" though a winning bid existed | C07 | other | not checked | round1/agentB |
| 1 | B | g2 | R3: bot declined Distract on a 5 hit (would have been 1); Custodian then sat at 1 hp | C10 | spell or skill | not checked | round1/agentB |
| 1 | B | g2 | R3: Echo of Sarstan (3 echo) fetched Somber Surrender for a small gain (tester: combo use, poor value) | C10 | spell or skill | not checked | round1/agentB |
| 1 | B | g2 | R3: Greed walked 12" with a 90-degree turn and ended alone 6.5" from Londriel | C01 | move | not checked | round1/agentB |
| 1 | B | g2 | R3: Greed's Last Wail (free 2-AP action on a dying Spirit) declined although Londriel was in charge range | C10 | spell or skill | not checked | round1/agentB |
| 1 | B | g2 | R3: Griza (Seeker, carrier, 12 hp) walked 12" alone to the centre | C02 | move | not checked | round1/agentB |
| 1 | B | g2 | R4: returned Custodian redeployed in the home corner while forward anchors were valid | C08 | deploy | not checked | round1/agentB |
| 1 | B | g2 | R4: bot passed the bid with Griza and the Tragedy inside my group | C07 | other | not checked | round1/agentB |
| 1 | B | g2 | R4: Tragedy's Last Wail attacked my 16-hp Gateway Guardian, the weakest-value target available | C09 | target | not checked | round1/agentB |
| 1 | B | g2 | R4: at 20 vs 35, Griza (Seeker, carrier, 12 hp) charged alone into my 6 units, exhausted with 5 of my activations to come, died | C02 | move | not checked | round1/agentB |
| 1 | C | g1 | R1: Spirit Shaman (support) activated first and went to the front; Clumsy Boar ran to my Shade at a husk but not within 1" of the husk | C03 | move | not checked | round1/agentC |
| 1 | C | g1 | R2: Boar_8 charged alone 11" into my 4 units; Boar_2 later charged alone 14" (tester: lone by the letter, but it worked as a suicide harasser) | C01 | move | not checked | round1/agentC |
| 1 | C | g1 | R2: In'Gor (Seeker + relic, effective RNG 12) moved 2 full moves toward my group and did not shoot, ended exhausted 9" from my units | C02 | move | not checked | round1/agentC |
| 1 | C | g1 | R2: Clumsy Fleshripper (18 hp) walked away from the fight toward a husk it cannot claim | C06 | move | not checked | round1/agentC |
| 1 | C | g1 | R3: Cursehost Boar attacked Phasing Thrice Murdered (def 12) twice instead of the archer (tester: minor) | C09 | target | not checked | round1/agentC |
| 1 | C | g1 | R3: Fleshripper dithered R2 north, R3 south, 0 attacks | C03 | move | not checked | round1/agentC |
| 1 | C | g1 | R4: In'Gor shot my Shade through its own Spirit Shaman; Tempest Scepter path attack killed the Shaman (+4 me) and the only claimer by husk_2 | C09 | target | not checked | round1/agentC |
| 1 | C | g1 | R4/R5/R6: Fleshripper dithered again (5" out, 5" back), five rounds, zero attacks | C03 | move | not checked | round1/agentC |
| 1 | C | g1 | R6: bot contested my bid with Heartstab Blast (2) against my 3 and lost card and initiative | C07 | other | not checked | round1/agentC |
| 1 | C | g1 | R6: Berserker_10 (5 hp, carrier) attacked with Wild Strike instead of retreating | C02 | move | not checked | round1/agentC |
| 1 | C | g1 | My-seat Hard advice: Morrida to move toward the enemy at 8 hp with the bot at 31 (score-blind); Shade to charge In'Gor | C02 | move | not checked | round1/agentC |
| 1 | C | g1 | My-seat Hard advice: archer engaged with boar told to shoot point-blank; Morrida to shoot the boar from 3.5" (ignores Death Throes / retaliation) | C09 | target | not checked | round1/agentC |
| 1 | C | g2 | R1: Gargoyle went toward husk_4 but ended 3.9" short (first move only 5.3" of 8); no R1 claim | C04 | claim or objective | not checked | round1/agentC |
| 1 | C | g2 | R1: Polinore (Seeker) dithered out 6" back 3.6", no action | C03 | move | not checked | round1/agentC |
| 1 | C | g2 | R1 end: bot bid Demanifest (6, unique) for R2 initiative | C07 | other | not checked | round1/agentC |
| 1 | C | g2 | R2: Gargoyle_2 cast Liastrum Discharge, then charged alone 16" into my 3 units, crit-grazed for 1, died | C01 | move | not checked | round1/agentC |
| 1 | C | g2 | R2: Polinore made 2 moves with no shot or spell | C03 | move | not checked | round1/agentC |
| 1 | C | g2 | R2: Scholar (support, 8 hp, RNG 6) walked 6" toward my Berserker and shot it for 1, stayed 2 more rounds | C06 | move | not checked | round1/agentC |
| 1 | C | g2 | R3: Weaver (4 hp) did not step onto husk_2; no claim in R3 | C04 | claim or objective | not checked | round1/agentC |
| 1 | C | g2 | R3: Gargoyle_7 (relic carrier) flew 16" to the enemy group, ignoring my 1-hp Raptor (8 mastery) in reach; died next round (-10) | C02 | move | not checked | round1/agentC |
| 1 | C | g2 | R3: same Gargoyle_7 ignored the 1-hp Raptor (target priority miss) | C09 | target | not checked | round1/agentC |
| 1 | C | g2 | R3-R4: bot cast no spell with a 6-card hand, spent echo on units, ended R4 with 0 echo | C10 | spell or skill | not checked | round1/agentC |
| 1 | C | g2 | R4: bot passed the bid while I led 23-10 | C07 | other | not checked | round1/agentC |
| 1 | C | g2 | R4: Weaver (4 hp) walked alone 5.5" toward my group and shot In'Gor | C01 | move | not checked | round1/agentC |
| 1 | C | g2 | R4: Shieldmage walked toward the dropped husk but stopped 6.3" away; Polinore shot instead of contesting; my Boneclaw claimed and won | C05 | claim or objective | not checked | round1/agentC |
| 1 | C | g2 | Summary: bot never reacted to being 10-23, 10-30 down (no contest of husk_5, passed initiative) | C05 | claim or objective | not checked | round1/agentC |
| 1 | C | g2 | Summary: setup bids were always the 1-cost card (2 of 2 games) | C07 | other | not checked | round1/agentC |
| 1 | D | g1 | R1: Shade went 2 moves toward husk_2 alone, ended 8.4" from it; Archer walked past uncontestable husk_3; Morrida went to the centre; zero bot claims in R1 | C04 | claim or objective | not checked | round1/agentD |
| 1 | D | g1 | R1 end: bot bid Spell Plunder (3) for R2 initiative | C07 | other | not checked | round1/agentD |
| 1 | D | g1 | R2: Shade_4 (3 echo) charged alone into my 4-unit group, nearest ally 14"+ away, died | C01 | move | not checked | round1/agentD |
| 1 | D | g1 | R2: Morrida (Seeker) walked alone 12" from her nearest ally, ended 5" from husk_2, no claim (later sat in a terrain pocket, tester: accidental fortress) | C01 | move | not checked | round1/agentD |
| 1 | D | g1 | R2: Archer_3 walked toward husk_1 and stopped 5.7" short, no shot | C04 | claim or objective | not checked | round1/agentD |
| 1 | D | g1 | R2: Corpse_2 made 2 moves toward nothing | C03 | move | not checked | round1/agentD |
| 1 | D | g1 | R3: Archer_3 cast Duplicate on itself (copy at same point), then shot twice while engaged, took 2 free hits | C06 | move | not checked | round1/agentD |
| 1 | D | g1 | R3: Shade_11 (relic carrier) stopped 2.6" from my two DaAs without attacking | C02 | move | not checked | round1/agentD |
| 1 | D | g1 | R3: duplicate archer ended its activation doing nothing (engaged), 2 rounds | C03 | move | not checked | round1/agentD |
| 1 | D | g1 | R3 end: bot won initiative with Curse of Lethargy (3); R4 with Spell Plunder (3): four cards spent on bids R1-R4 | C07 | other | not checked | round1/agentD |
| 1 | D | g1 | R4: Morrida shot Prowler twice and did not use Curse (3 of my units within 6", my echo 11) | C10 | spell or skill | not checked | round1/agentD |
| 1 | D | g1 | R4: Shade_11 (carrier) ended its activation doing nothing next to my 6-hp carrier | C03 | move | not checked | round1/agentD |
| 1 | D | g1 | R5: Morrida never used Curse 4 nor Necromancy in 5 rounds (discard full of basic Fallen) | C10 | spell or skill | not checked | round1/agentD |
| 1 | D | g1 | R5: bot opened with the 2-hp archer_14 and ended it (tester: looked like deliberate waiting) | C15 | other | not checked | round1/agentD |
| 1 | D | g1 | Summary: Call the Fallen fetched Fleshripper 4 times (only 1 deployed); Morrida never used Curse or Necromancy in 8 rounds | C10 | spell or skill | not checked | round1/agentD |
| 1 | D | g2 | R1: Mauler 2 moves to (7.2,7.3) toward nothing | C03 | move | not checked | round1/agentD |
| 1 | D | g2 | R1: Totem activated after the Mauler left, so it prayed only for Auric (catalogue F7 again) | C16 | activation order | not checked | round1/agentD |
| 1 | D | g2 | R1: Auric walked through Hazardous (took 3) to (9,3.6) instead of to husk_3, 5" from its start and uncontestable; second game in a row the near husk was left in R1 | C04 | claim or objective | not checked | round1/agentD |
| 1 | D | g2 | R2: Auric (Seeker) walked alone toward husk_1, 10" from any ally | C01 | move | not checked | round1/agentD |
| 1 | D | g2 | R2: Cabra Mauler walked alone to (-4.4,7.6), 6" short of husk_2, 12"+ from any ally | C01 | move | not checked | round1/agentD |
| 1 | D | g2 | R2: Totem activated with no ally in 6" and did nothing | C03 | move | not checked | round1/agentD |
| 1 | D | g2 | R3: Mauler (7 hp) charged alone into my 3 units, died that round | C01 | move | not checked | round1/agentD |
| 1 | D | g2 | R3: Exemplar (relic carrier) walked 2 moves from its husk, alone, next to my group | C02 | move | not checked | round1/agentD |
| 1 | D | g2 | R3: my-seat Hard advice put my Shaman reinforcement in the home corner while husk_1 was open | C08 | deploy | not checked | round1/agentD |
| 1 | D | g2 | R4: bot deployed a 2nd Primal Totem (stationary) and a 2nd Exemplar in the home corner | C08 | deploy | not checked | round1/agentD |
| 1 | D | g2 | R5: Exemplar declined to absorb for the Skirmisher; the Skirmisher died | C12 | spell or skill | not checked | round1/agentD |
| 1 | D | g2 | R6: Rogarth moved 0.9" then 0.3" and ended (tester read it as dithering; later retracted: both units claimed the husks at end phase) | C15 | other | not checked | round1/agentD |
| 1 | D | g2 | Claim distance: Endgame.can_claim_relic refused a unit at 2.14" but accepted others at 2.36" and 1.68" (engine, not a bot mistake; listed for the record) | C15 | other | not checked | round1/agentD |
| 2 | E | g1 | R1: Muq'Tovor (9) staged with no legal point, returned to hand and refunded; the bot wasted its best unit for R1 | C14 | deploy | not checked | round2/E |
| 2 | E | g1 | R1: Cabra Mauler activated first and ended at once at home; tester: neutral/OK | C03 | move | not checked | round2/E |
| 2 | E | g1 | R1: Clumsy Tarok Beast ran 23" alone to husk_2 (no immediate danger per tester) | C01 | move | not checked | round2/E |
| 2 | E | g1 | R1: Beast discarded Retribution to Relentless Surge for a 3" hop | C10 | spell or skill | not checked | round2/E |
| 2 | E | g1 | R1: Thundersteps (Seeker) stopped 2.66" from husk_4 centre, not within 1"; no R1 claim | C04 | claim or objective | not checked | round2/E |
| 2 | E | g1 | R2: Clumsy Tarok Beast reinforced next to Thundersteps at husk_4 (adds nothing) | C08 | deploy | not checked | round2/E |
| 2 | E | g1 | R3: Mauler_3 walked 12" to end 4.3-4.6" from two of my Revenants, no attack, no claim; nearest friend 11.6" away | C01 | move | not checked | round2/E |
| 2 | E | g1 | R3: Mauler_11 (claimer) moved before my last activations, so I contested the husk with one Revenant and denied 10 | C16 | activation order | not checked | round2/E |
| 2 | E | g1 | R3 end: bot passed the bid with its Mauler (7 hp) and Priest-target engaged; first activation decided a kill | C07 | other | not checked | round2/E |
| 2 | E | g1 | R4: Boneclaw Raider (carrier) moved 2 moves to end in reach of 3 of my units with no attack | C02 | move | not checked | round2/E |
| 2 | E | g1 | R4: Mauler_11 (Knockback 4) and Beast_15 both ended at once beside husk_1 while my lone Revenant contested it | C05 | claim or objective | not checked | round2/E |
| 2 | E | g1 | R4: Thundersteps (Seeker carrier) moved 2 moves, no attack, ended in reach of 3 of my units | C02 | move | not checked | round2/E |
| 2 | E | g1 | R4 end: bot passed the bid for the third time in a row with Seeker and carrier engaged | C07 | other | not checked | round2/E |
| 2 | E | g1 | R5: Thundersteps (17/20) used Fang then shifted out; tester: right in kind, arguably early | C13 | move | not checked | round2/E |
| 2 | E | g1 | R5: Tarok Beast_15 ended at once for the 2nd round; could have gone 20" to contest husk_5 | C05 | claim or objective | not checked | round2/E |
| 2 | E | g1 | R5 end: bot passed the bid with Muq'Tovor at 6 hp engaged (notes call it the 4th pass) | C07 | other | not checked | round2/E |
| 2 | E | g1 | R6: bot passed again, Muq'Tovor killed (notes call it the 5th pass, for the same R5-to-R6 bid) | C07 | other | not checked | round2/E |
| 2 | E | g1 | R6: Thundersteps (11/20) used Fang (3 self-damage) then killed a Revenant and ended at 5/20 exhausted in reach of two units; died | C13 | move | not checked | round2/E |
| 2 | E | g1 | R6: Tarok Beast_15 never moved, 3rd idle round | C03 | move | not checked | round2/E |
| 2 | E | g2 | R1: Arcane Sentinel (stationary, Overwatch) placed in the home corner | C08 | deploy | not checked | round2/E |
| 2 | E | g2 | R1-R6: Arcane Sentinels activated and ended at once (12 activations, zero shots, Overwatch never live); R4-R5 the tester calls them useful tempo passes | C16 | activation order | not checked | round2/E |
| 2 | E | g2 | R1: Kar-Mamok stopped 2.66" from husk_4 centre, same spot as Thundersteps in g1; no R1 claim | C04 | claim or objective | not checked | round2/E |
| 2 | E | g2 | R2: Uncaged_2 ended at once 6.2" from open husk_1, neither contested nor attacked | C05 | claim or objective | not checked | round2/E |
| 2 | E | g2 | R3: Uncaged_2 ended at once again; my Mauler claimed husk_1 with it 6" away | C05 | claim or objective | not checked | round2/E |
| 2 | E | g2 | R3: Reckless Researcher (RNG 4 caster) cast Trample Through into Hazardous, adjacent to 3 of my units, two melee attacks, died | C01 | move | not checked | round2/E |
| 2 | E | g2 | R3: Uncaged_7 (Aegis carrier) walked 13" alone to 9.1" from my Seeker; died next round | C02 | move | not checked | round2/E |
| 2 | E | g2 | R4: second Arcane Sentinel to the home corner with no husk open | C08 | deploy | not checked | round2/E |
| 2 | E | g2 | R5: Woe-Caster Shaman (support) moved forward and shot, then stood exhausted 1.9" from its Seeker in my group's reach (mild) | C06 | move | not checked | round2/E |
| 2 | E | g2 | R5: Kar-Mamok killed my Mauler then ended adjacent to Rogarth with 0 AP; tester: "not unreasonable" at that moment | C13 | move | not checked | round2/E |
| 2 | E | g2 | R6: Paxos Gorehorn deployed onto Hazardous ground (3 damage), tester: repeat of an earlier note | C17 | deploy | not checked | round2/E |
| 2 | F | g1 | R1: Priest moved then prayed, 6.3" from Sigrith (fewer allies in Pray radius) | C11 | spell or skill | not checked | round2/F |
| 2 | F | g1 | R1: Sigrith and Crossbowman walked 2 moves east; shooter level with the Seeker (small) | C06 | move | not checked | round2/F |
| 2 | F | g1 | R2: bot bid Rites of Might (2) in a round where first activation decided nothing | C07 | other | not checked | round2/F |
| 2 | F | g1 | R2: Crossbowman went first and walked 12" alone in front toward husk_1, Sigrith 5.6" behind | C01 | move | not checked | round2/F |
| 2 | F | g1 | R2: Priest walked 5.5" forward and prayed, most forward unit | C06 | move | not checked | round2/F |
| 2 | F | g1 | R3: Revenant walked alone into 3 of my units to deny a claim; tester: counted as lone commit, worked | C01 | move | not checked | round2/F |
| 2 | F | g1 | R3: Crossbowman cast Healing Light on a Revenant at 11/12 (1 hp healed for a card and echo) | C10 | spell or skill | not checked | round2/F |
| 2 | F | g1 | R3: Knight (relic carrier) walked 10" off its husk toward the fight | C02 | move | not checked | round2/F |
| 2 | F | g1 | R4: Crossbowman_14 shot, then moved into base contact with Thundersteps; Crossbowman_2 did the same (2 of 2) | C06 | move | not checked | round2/F |
| 2 | F | g1 | R4: 2-hp Priest charged my Ambusher (doomed support unit attacking) | C06 | move | not checked | round2/F |
| 2 | F | g1 | R5: bot forfeited the bid with 3 cards though both Seekers were engaged and the first activation decided which died (20-point swing) | C07 | other | not checked | round2/F |
| 2 | F | g1 | R5: Knight (3 hp carrier) attacked my Beast twice instead of stepping back | C02 | move | not checked | round2/F |
| 2 | F | g1 | R6: Crossbowman fought my Seeker in melee twice instead of stepping out | C06 | move | not checked | round2/F |
| 2 | F | g1 | R6: Knight carrier (5 hp) moved into contact with my 9-hp Seeker and attacked | C02 | move | not checked | round2/F |
| 2 | F | g1 | R7: bot passed initiative with me at 35 vs 33 | C07 | other | not checked | round2/F |
| 2 | F | g1 | R7: Sigrith (11/18) healed herself to full instead of move + attack on my 5-hp Seeker 3.4" away (hit 5 = kill, about 75%); tester: biggest miss of the game | C09 | target | not checked | round2/F |
| 2 | F | g1 | My-seat advice: Hard offered "shift" for a Mauler contesting a husk (R7), which would give the claim free | C05 | claim or objective | not checked | round2/F |
| 2 | F | g2 | R1: Duskwood Prowler ran 16" alone to the centre, 13"+ from any ally | C01 | move | not checked | round2/F |
| 2 | F | g2 | R2: bot (initiative) deployed a second Prowler in the home corner with Vorendal available as anchor | C08 | deploy | not checked | round2/F |
| 2 | F | g2 | R2: Prowler_4 refused a lone charge (tester: right) but stopped inside my Custodian's charge reach | C01 | move | not checked | round2/F |
| 2 | F | g2 | R2: Deadeye Archer (relic carrier) walked 12" off its husk to the centre, alone ahead of Vorendal | C02 | move | not checked | round2/F |
| 2 | F | g2 | R2: bot bid Death's Call (5) for initiative and won | C07 | other | not checked | round2/F |
| 2 | F | g2 | R3: Prowler_4 cast Dark Bindings then charged my Custodian carrier in the middle of 4 units, hit 6, died | C01 | move | not checked | round2/F |
| 2 | F | g2 | R3: Archer carrier walked further into my group and shot | C02 | move | not checked | round2/F |
| 2 | F | g2 | R4: reinforcements again to the home corner with Vorendal unengaged in the centre | C08 | deploy | not checked | round2/F |
| 2 | F | g2 | R5: Vorendal activated and ended with 2 AP, full hp, 3.1" from my 2-hp Wronged and 8-hp Greed; tester: wrong, idle Seeker | C03 | move | not checked | round2/F |
| 2 | F | g2 | R4 and R6: bot as holder contested with a 2-cost card and lost the tie (ties go to the challenger) | C07 | other | not checked | round2/F |
| 2 | F | g2 | R7: Deadeye Archer (Ranged Only) reinforced into base contact with my units (tester: clever combo, placement still questionable) | C08 | deploy | not checked | round2/F |
| 2 | F | g2 | R7: bot held 14 echo with 0 cards, deployed one 3-cost archer | C14 | deploy | not checked | round2/F |
| 2 | F | g2 | R6-R7: Vorendal stayed engaged while wounded (14 to 11 to 3) and died; tester notes Draining Presence limited his options | C13 | move | not checked | round2/F |
| 2 | F | g2 | My-seat advice: Hard offered "end" for a Tragedy of the Wronged in a 4-v-1 local fight (R3) | C03 | move | not checked | round2/F |
| 2 | G | g1 | R1 end: bot bid Ravenous Swarm (3) with nothing at stake | C07 | other | not checked | round2/G |
| 2 | G | g1 | R2: Fleshripper (Clumsy) activated and ended at once | C03 | move | not checked | round2/G |
| 2 | G | g1 | R2: Cursehost Boar activated and ended at once 1.4" from husk h4 | C03 | move | not checked | round2/G |
| 2 | G | g1 | R2: In'Gor ended at once 3.2" from husk h4, no enemy within 15"; a free 10-point claim missed (tester: biggest bot mistake of R2) | C04 | claim or objective | not checked | round2/G |
| 2 | G | g1 | R3: Raider carrier moved 3.5" toward my Seeker alone, ended inside reach of Londriel and a fresh Lancer | C02 | move | not checked | round2/G |
| 2 | G | g1 | R3: Spirit Shaman ended at once 11" from the wounded carrier, did not heal it | C10 | spell or skill | not checked | round2/G |
| 2 | G | g1 | R3: Boar ended at once again; Fleshripper ended at once 3rd round in a row | C03 | move | not checked | round2/G |
| 2 | G | g1 | R3: In'Gor walked 12" toward the centre, no attack (vague) | C03 | move | not checked | round2/G |
| 2 | G | g1 | R4: In'Gor (Seeker, 16/16) walked 12" alone into my Lancer (4.6") and Battlecaster (5.6"), ended exhausted with no attack | C02 | move | not checked | round2/G |
| 2 | G | g1 | R5: Bloodfrenzy Berserker (7 echo) deployed in the home corner | C08 | deploy | not checked | round2/G |
| 2 | G | g1 | R5: In'Gor (13/16, engaged, outnumbered 3:1) stayed and fought, died | C13 | move | not checked | round2/G |
| 2 | G | g1 | R5: Fleshripper ended at once again (idle 7) while its Seeker died next door | C03 | move | not checked | round2/G |
| 2 | G | g1 | R5: Raider #2 (Dash) ended at once 4.4" from my 4-hp relic carrier; tester: maybe no path | C03 | move | not checked | round2/G |
| 2 | G | g1 | R5: Raider carrier (5/12) walked from cover toward my Seeker, no attack | C02 | move | not checked | round2/G |
| 2 | G | g1 | R6: In'Gor and a Shaman deployed in the home corner again | C08 | deploy | not checked | round2/G |
| 2 | G | g1 | R6: Fleshripper ended at once again (idle 9 of 6 rounds) | C03 | move | not checked | round2/G |
| 2 | G | g1 | R6: 1-hp carrier Raider moved into contact with my Seeker (Riposte), attacked, died | C02 | move | not checked | round2/G |
| 2 | G | g1 | R6: Shaman carrier (support) shot my Seeker twice from 4" and ate two Riposte retaliations (5+5) | C06 | move | not checked | round2/G |
| 2 | G | g1 | R6: Shaman #2 and In'Gor walked 12" from home to 9" short of the new husk; none could contest it | C05 | claim or objective | not checked | round2/G |
| 2 | G | g1 | R6: Berserker walked 15" back west through Hazardous (3 damage), nowhere near a target or husk | C17 | move | not checked | round2/G |
| 2 | G | g2 | R1: nobody walked to husk h3, 8" from the Shieldmage's start; R1 claim missed | C04 | claim or objective | not checked | round2/G |
| 2 | G | g2 | R1: Gargoyle (Flying) flew 16" alone to the centre | C01 | move | not checked | round2/G |
| 2 | G | g2 | R2: Shieldmage (RNG 8 shooter) walked 10" west, no shot, ended 9.9" from my Archer | C06 | move | not checked | round2/G |
| 2 | G | g2 | R2: Polinore (Seeker, carrier, RNG 12) walked 12", no attack, exhausted 9.1" from Morrida (tester: not alone, shield mage beside) | C02 | move | not checked | round2/G |
| 2 | G | g2 | R3: Polinore cast Liastrum Discharge at Morrida, who has Spell Immunity (wasted spell) | C10 | spell or skill | not checked | round2/G |
| 2 | G | g2 | R3: Gargoyle used Stride then charged alone my 15-hp Dead-at-Arms carrier, died at once | C01 | move | not checked | round2/G |
| 2 | G | g2 | R3: Bahig'udjin #1 (support) walked 10" alone into the middle of my units, no attack | C01 | move | not checked | round2/G |
| 2 | G | g2 | R3: Scholar carrier walked 12" from its husk to (2.1,-2.4), no shot | C02 | move | not checked | round2/G |
| 2 | G | g2 | R4: Scholar carrier (4/8) stayed in reach of two shooters and shot instead of leaving | C13 | move | not checked | round2/G |
| 2 | G | g2 | R4-R5: Shieldmage shifted out (right), then shifted again 6" back to its corner (over-retreat, two activations with no shot) | C13 | move | not checked | round2/G |
| 2 | G | g2 | R5: Devourer (16 hp) deployed in the home corner | C08 | deploy | not checked | round2/G |
| 2 | G | g2 | R6: Devourer walked 5" to 4.8" from the husk my Archer stood beside; no attack, no contest, no Pull | C05 | claim or objective | not checked | round2/G |
| 2 | G | g2 | R6: Momentum Weaver shot my Clumsy Fleshripper twice and did not Knockback/Pull my Archer off the only claimable husk (worth the game, 31 to 41); tester: bot lost on this activation | C09 | target | not checked | round2/G |
| 2 | G | g2 | My-seat advice: Hard offered only "end" for my unengaged 8/14 Seeker and for a Fleshripper with nothing reachable | C03 | move | not checked | round2/G |
| 3 | H | g1 | R1: Primal Totem deployed in the home corner (rule 14 cited by tester) | C08 | deploy | not checked | round3/H |
| 3 | H | g1 | R1: Auric cast Endless Rage on the Totem so it prayed twice, for about 1-2 echo; tester: questionable | C10 | spell or skill | not checked | round3/H |
| 3 | H | g1 | R1: Twinblades' first move was only 4", ended 5.2" from husk_3 with the husk 13.7" away and nobody to contest; free claim missed | C04 | claim or objective | not checked | round3/H |
| 3 | H | g1 | R2: Auric (Seeker) walked alone 9.4", nearest ally 20" away, 4.4" short of husk_2; not punished (my units far) | C01 | move | not checked | round3/H |
| 3 | H | g1 | R2: Twinblades (10 hp) charged alone into my Seeker and 2 Commanders to contest husk_2; tester: arguably acceptable as a cheap deny, died next round | C01 | move | not checked | round3/H |
| 3 | H | g1 | R2 end: bot passed the R3 bid with its 1-hp Twinblades engaged by my Seeker and a Commander | C07 | other | not checked | round3/H |
| 3 | H | g1 | R3: Auric (Seeker, full hp) retreated 11" away from the Mauler it had just been reinforced beside, leaving it alone next to 3 of my units | C13 | move | not checked | round3/H |
| 3 | H | g1 | R3: Totem activated with nothing to do (home corner, 20" from every ally) | C03 | move | not checked | round3/H |
| 3 | H | g1 | R3: Battlemaster (relic carrier) walked 9" from its husk toward the Mauler, 14" away, alone | C02 | move | not checked | round3/H |
| 3 | H | g1 | R3 end: bot passed the R4 bid again | C07 | other | not checked | round3/H |
| 3 | H | g1 | R4: Mauler, Totem and Auric all activated and ended with no action; Auric (full hp, Feral Gauntlets) a pure idle activation | C03 | move | not checked | round3/H |
| 3 | H | g1 | R4: Battlemaster_11, 8" from open husk_1 with nothing of mine within 20", moved 3.8" east then 4.6" back (net 1.9" away); free claim missed | C04 | claim or objective | not checked | round3/H |
| 3 | H | g1 | R4: my-seat advice placed my reinforcement Knight in my home corner (husk contest 25" away) | C08 | deploy | not checked | round3/H |
| 3 | H | g1 | R5 end: bot passed the R6 bid (5th pass in a row) | C07 | other | not checked | round3/H |
| 3 | H | g1 | R6: Valorous Command from the Totem gave Twinblades an attack into my Andravon's Protection / Divine Retribution hand (rule 24 cited) | C10 | spell or skill | not checked | round3/H |
| 3 | H | g1 | R6: Twinblades_20 (4 hp, engaged) was not activated before my Priest shot it dead; urgent unit not first | C16 | activation order | not checked | round3/H |
| 3 | H | g1 | R6: Rogarth (11/16, Dash, 24" threat) activated and ended with no move or attack, my 8-hp Crossbowman 9.3" away | C03 | move | not checked | round3/H |
| 3 | H | g1 | R6: Auric moved 4" toward my Herald and ended (short move, no purpose) | C03 | move | not checked | round3/H |
| 3 | H | g1 | R7: Feral Gauntlets and Horned Helmet put on Battlemaster_11, which then never attacked | C14 | deploy | not checked | round3/H |
| 3 | H | g1 | R7: Auric cast Barter to give Horned Helmet to a 4-hp Twinblades about to die (cards spent on a doomed unit) | C10 | spell or skill | not checked | round3/H |
| 3 | H | g1 | R7: Valorous Command on the Mauler (1 hp), which Wild Struck twice into my open Andravon / Ward hand instead of leaving; died to Divine Retribution | C10 | spell or skill | not checked | round3/H |
| 3 | H | g1 | R7: the Mauler (4 hp, the only thing denying my husk_2 claim) was activated after the Totem prayed; urgent not first | C16 | activation order | not checked | round3/H |
| 3 | H | g1 | R7: no denial of my winning claim at husk_2; Battlemaster_11 and Truestone walked 5" toward it and ended | C05 | claim or objective | not checked | round3/H |
| 3 | H | g1 | Summary: bot was passive, formed a group and never used it; Rogarth never attacked in 2 rounds | C03 | move | not checked | round3/H |
| 3 | H | g2 | R1: Primal Totem deployed in the home corner again | C08 | deploy | not checked | round3/H |
| 3 | H | g2 | R1: Boneclaw_4 used Relentless Surge, discarding Thunderous Devastation for a net 1" move | C10 | spell or skill | not checked | round3/H |
| 3 | H | g2 | R1: Thundersteps (Seeker) made one 3.5" move and ended 9.9" from open husk_4 with nothing of mine within 25"; free claim missed | C04 | claim or objective | not checked | round3/H |
| 3 | H | g2 | R2-R5: Thundersteps activated and ended in place every round (5 of 5 idle activations, tester: "idle king") | C03 | move | not checked | round3/H |
| 3 | H | g2 | R2: Boneclaw_8 (5/12, engaged) stayed and attacked twice instead of using Nimble to leave; died first thing next round | C13 | move | not checked | round3/H |
| 3 | H | g2 | R3: Farsight Ambusher (RNG 12 shooter) reinforced 2" from my Fleshripper | C08 | deploy | not checked | round3/H |
| 3 | H | g2 | R3: bot bid a 4-cost unit for initiative to save Boneclaw_8, then its first activation was Totem Pray; Boneclaw_8 never acted and died | C16 | activation order | not checked | round3/H |
| 3 | H | g2 | R3: Berserker_12 attacked my Cursehost Boar twice instead of engaging my claimer on husk_3 (10 points); the Boar's Death Throes then hit its own Berserker and Ambusher and killed its Totem | C09 | target | not checked | round3/H |
| 3 | H | g2 | R3 end: bot (holder, 3 cards) forfeited the R4 bid against my 1-cost card with wounded units beside mine | C07 | other | not checked | round3/H |
| 3 | H | g2 | R4: Muq'Tovor (9 echo, brawler) reinforced in the home corner, 20" from any fight | C08 | deploy | not checked | round3/H |
| 3 | H | g2 | R5: Thundersteps ended in place (5th idle round) instead of charging my Boneclaw on husk_4; game-deciding denial missed (tester: lost anyway) | C05 | claim or objective | not checked | round3/H |
| 3 | H | g2 | R5: Berserker charged my Fleshripper on husk_6 (its own claim) instead of my Seeker on husk_5 | C05 | claim or objective | not checked | round3/H |
| 3 | I | g1 | R1: Arcane Sentinel deployed in the home corner; RNG 10 covers no husk | C08 | deploy | not checked | round3/I |
| 3 | I | g1 | R1: Uncaged Experiment (Single Minded) ran 15" alone, 5.5" short of husk_1 | C01 | move | not checked | round3/I |
| 3 | I | g1 | R1: Kar-Mamok made one 3.5" move and ended with 1 AP unused | C03 | move | not checked | round3/I |
| 3 | I | g1 | R2: Paxos Gorehorn (Frenzied) deployed so its forced 16" charge went alone onto my Seeker group; tester: fault is the deployment | C08 | deploy | not checked | round3/I |
| 3 | I | g1 | R2: Uncaged Experiment walked into Hazardous (took 3), made one move and ended with 1 AP and its free move unused | C17 | move | not checked | round3/I |
| 3 | I | g1 | R2: Kar-Mamok ended without moving; husk_4 10" away (two moves) with no unit of mine within 20"; free claim missed (tester: big) | C04 | claim or objective | not checked | round3/I |
| 3 | I | g1 | R2 end: bot passed the R3 bid (echo 8, hand 5) with my Berserker 3.3" from its 5-hp Uncaged | C07 | other | not checked | round3/I |
| 3 | I | g1 | R3: second Arcane Sentinel deployed in the home corner (7.8" from husk_4, partly covers it) | C08 | deploy | not checked | round3/I |
| 3 | I | g1 | R3-R4: both Sentinels activated early and ended, exhausting them so Overwatch was off while my units walked through (3rd time in R4) | C16 | activation order | not checked | round3/I |
| 3 | I | g1 | R3: Kar-Mamok idle again; husk_4 still free and uncontested (missed claim 2) | C04 | claim or objective | not checked | round3/I |
| 3 | I | g1 | R3 end: bot passed the R4 bid while 26-0 down | C07 | other | not checked | round3/I |
| 3 | I | g1 | R4: Woe-Caster Shaman reinforced at home | C08 | deploy | not checked | round3/I |
| 3 | I | g1 | R4: Woe-Caster made one move and ended 3.6" from husk_4 centre, not within 1"; short move, missed claim 3 | C04 | claim or objective | not checked | round3/I |
| 3 | I | g1 | R4: Kar-Mamok idle a 4th time (whole game 3.5" of movement, zero attacks, zero claims) while 0-26 down; tester: score not read | C03 | move | not checked | round3/I |
| 3 | I | g1 | R4: Woe-Caster ended 3.6" from husk_4 instead of on it, so my Mauler claimed husk_4 (relic dominance) | C05 | claim or objective | not checked | round3/I |
| 3 | I | g1 | My-seat advice: for my 7-hp Berserker Hard offered only moves toward the enemy | C13 | move | not checked | round3/I |
| 3 | I | g2 | R2: Crossbowman reinforced, then walked 8" forward alone to 2.3" from husk_1, short of the claim ring; shooter used as claim runner | C04 | claim or objective | not checked | round3/I |
| 3 | I | g2 | R2: Knight_8 5" from Sigrith; bodyguard not within 1" of the carrier it guards | C06 | move | not checked | round3/I |
| 3 | I | g2 | R3: bot (holder, echo 12) forfeited against my Shadow Shroud (2) although going first was worth a husk_1 claim | C07 | other | not checked | round3/I |
| 3 | I | g2 | R3 and R4: Warfront Commander spent Battle Cry on a Priest move (low value) | C10 | spell or skill | not checked | round3/I |
| 3 | I | g2 | R3: Crossbowman moved 6" forward, shot, ended 6.4" from Vorendal in melee reach, and left the husk it was meant to claim | C06 | move | not checked | round3/I |
| 3 | I | g2 | R3: bot declined Andravon's Protection on both Vorendal hits (hand 6, echo 12) | C12 | spell or skill | not checked | round3/I |
| 3 | I | g2 | R3: husk_1 claim left to ONE unit (Knight_11) with my Dash unit 13" away; I denied it with Dark Bindings (tester: spell not foreseeable) | C05 | claim or objective | not checked | round3/I |
| 3 | I | g2 | R4: bot declined Andravon's Protection 12 times in a row (5 cards, 9 echo), including two lethal hits | C12 | spell or skill | not checked | round3/I |
| 3 | I | g2 | R5: Great Shield put on a Crossbowman (item meant for a Knight's Shield Wall) | C14 | deploy | not checked | round3/I |
| 3 | I | g2 | R5: at 35-38 Sigrith (18-hp carrier king) walked 9" forward toward the fight (tester: against "ahead: protect") | C02 | move | not checked | round3/I |
| 3 | I | g2 | My-seat advice: at 8-33 behind Hard told my Vorendal to retreat | C05 | claim or objective | not checked | round3/I |
| 3 | J | g1 | R1: Shade (Flying) ended 5.1" short of husk_3 with no unit of mine able to reach it; free claim missed | C04 | claim or objective | not checked | round3/J |
| 3 | J | g1 | R1: Clumsy Corpse made a purposeless 5" walk west (minor) | C03 | move | not checked | round3/J |
| 3 | J | g1 | R1: Archer dithered (11.5,11.5) to (14.4,8.1) to (8.5,9.1), net 3.6" | C03 | move | not checked | round3/J |
| 3 | J | g1 | R1: Morrida made one 2" move and ended; whole side stayed in its corner | C03 | move | not checked | round3/J |
| 3 | J | g1 | R2: Morrida cast Writhing Pain (Frailty 2) on my Scholar 21" away then only moved; 2 echo wasted | C10 | spell or skill | not checked | round3/J |
| 3 | J | g1 | R2: Shade_8 also went to husk_3 (redundant) while my units converged on husk_1 and it could have contested | C05 | claim or objective | not checked | round3/J |
| 3 | J | g1 | R2: Archer at 2/8 hp walked toward my Seeker into Polinore's 12" range with no shot | C13 | move | not checked | round3/J |
| 3 | J | g1 | R3: carrier Shade cast Duplicate (5 echo) on the 2-hp Archer as the first activation it had bid for; poor trade, bid bought nothing | C10 | spell or skill | not checked | round3/J |
| 3 | J | g1 | R4: Stitched Corpse (1/8 hp, in Polinore's range) activated and ended in place | C13 | move | not checked | round3/J |
| 3 | J | g1 | R4: Dead-at-Arms_14 walked 9" alone toward my group, no attack, ended 3.6" from my Scholar | C01 | move | not checked | round3/J |
| 3 | J | g1 | R4: at 10 vs 29 with my winning claim visible, bot reinforced a Dead-at-Arms in its own corner, not toward husk_2; race not read | C05 | claim or objective | not checked | round3/J |
| 3 | J | g1 | R5: Fleshripper deployed in the home corner; a second found no point and was refunded | C08 | deploy | not checked | round3/J |
| 3 | J | g1 | R5: Shade carrier at 10 vs 39 retreated to its home corner (tester: score read backwards) | C05 | claim or objective | not checked | round3/J |
| 3 | J | g1 | Summary: over 5 rounds Morrida's 4 activations were 3 Necromancy and 1 Writhing Pain; bot lost by not scoring (passive) | C03 | move | not checked | round3/J |
| 3 | J | g2 | R1: Griza ended 12.5" from free husk_3 and the Custodian went to Griza's side instead; free claim missed | C04 | claim or objective | not checked | round3/J |
| 3 | J | g2 | R2: Griza activated and ended in place with 0 AP used; tester: neutral | C03 | move | not checked | round3/J |
| 3 | J | g2 | R2: Tragedy also went to husk_3 (redundant second unit), Griza left without a bodyguard | C05 | claim or objective | not checked | round3/J |
| 3 | J | g2 | R3: Griza's second move was 0.5", pointless | C03 | move | not checked | round3/J |
| 3 | J | g2 | R3: Kinship did not charge my Truestone bait (right) but moved to 6.8" from it, inside my reach, and left husk_1 | C01 | move | not checked | round3/J |
| 3 | J | g2 | R4: bot spent all 13 echo on Kinship, Greed and Wronged in the home corner, 15-20" from the fight; 0 echo left for Soul Sacrifice or spells | C08 | deploy | not checked | round3/J |
| 3 | J | g2 | R4: Tragedy of Greed walked 6" out and 4.3" back while its 2-hp Kinship sat engaged by Rogarth; urgent unit not served first | C16 | activation order | not checked | round3/J |
| 3 | J | g2 | R4: Griza ended in place a second round with exhausted Rogarth 7.6" away | C03 | move | not checked | round3/J |
| 3 | J | g2 | R4: bot made zero attacks with 6 units; R1-R4 one attack in total (passive) | C03 | move | not checked | round3/J |
| 3 | J | g2 | R4 end: bot bid Brighthold Custodian (5-cost unit) for R5 initiative and used it to walk the carrier home | C07 | other | not checked | round3/J |
| 3 | J | g2 | R5: third Kinship deployed in the home corner | C08 | deploy | not checked | round3/J |
| 3 | J | g2 | R5: Kinship_10 charged my carrier Twinblades 12" from its group for 3 damage and died | C01 | move | not checked | round3/J |
| 3 | J | g2 | R6: Penitent (Decaying) and Barrow Defiler reinforced in the home corner, 15" from the fight | C08 | deploy | not checked | round3/J |
| 3 | J | g2 | R6: first activation was the Tragedy carrier walking to the north edge while my 2/16-hp Rogarth sat engaged; Custodian also walked home (urgent-first missed twice) | C16 | activation order | not checked | round3/J |
| 3 | J | g2 | R6: Barrow Defiler used Necrophage on a dead Kinship then ended without attacking | C10 | spell or skill | not checked | round3/J |
| 3 | J | g2 | R6: Penitent activated and ended in place while Decaying ticked | C03 | move | not checked | round3/J |
| 3 | J | g2 | R7: bot forfeited my Truestone (7) bid although its Seeker (7/14) was engaged and two of my units at 1-2 hp were in reach | C07 | other | not checked | round3/J |
| 3 | J | g2 | R7: Penitent cast Somber Surrender, dealing 4 to its own Tragedy of Greed to heal itself (5 to 9); Greed died next activation | C10 | spell or skill | not checked | round3/J |
| 4 | K | g1 | R2: Thundersteps (20 hp Seeker) charged alone through Hazardous (paid 3 hp) into my 5-unit block with no follow-up; ended at 7 hp surrounded; tester: sure mistake (Mistake 1) | C02 | move | V (rules); plan N (M1) | round4/K |
| 4 | K | g1 | R3: Bloodfrenzy Berserker made two moves 16" into my block (engaged with Sigrith and Commander) and ended without attacking; a charge costs the same 2 AP (Mistake 2, sure) | C18 | move | V (M2) | round4/K |
| 4 | K | g1 | R3: Raider (relic carrier, 12 hp) ran 18" next to my Knight at a husk, denying my claim (right) but then sat alone inside my block | C02 | move | not listed | round4/K |
| 4 | K | g1 | R4: Berserker cast Hunter's Sense then Wild Strike twice on Sigrith (DEF 15, -2 ACC, needs 14+) while a Revenant (DEF 12) was adjacent (Mistake 3, sure) | C09 | target | V, one number slightly off (M3) | round4/K |
| 4 | K | g1 | R4: Mauler_4 moved (-3.5,7.9) then (-7.5,8.6) then ended, net 0.7" (Mistake 4, sure) | C03 | move | V / N (M4) | round4/K |
| 4 | K | g1 | R4: bot needed only the husk at (2,-14) to win; Thundersteps moved away east and nothing contested my claim (27-30) | C05 | claim or objective | V / N (M4) | round4/K |
| 4 | K | g1 | R5: with my Herald next to a new husk and a claim ending the game (33-20), 4 bot activations ignored it: Mauler_4 and Mauler_3 walked to the Totem, Thundersteps dithered, Totem prayed; only the last unit engaged (Mistake 5, sure, "the biggest one") | C05 | claim or objective | V (M5) | round4/K |
| 4 | K | g1 | R5: bot was holder and bid Unstoppable Rush (4) against my Valcarist (4); tie goes to the challenger, so it lost card and initiative | C07 | other | V (M5) | round4/K |
| 4 | K | g1 | R6: Muq'Tovor (adjacent to my 8-hp Knight) ended with no attack though Rend's second hit would kill; Mauler_18 and Farsight Ambusher also ended without acting | C03 | move | V (rules); N (R6/R7) | round4/K |
| 4 | K | g1 | R6: Tarok Beast charged alone through Hazardous 3 for a graze (tester: likely a mistake) | C01 | move | V (rules); N (R6/R7) | round4/K |
| 4 | K | g1 | R6: Thundersteps moved then attacked the Revenant instead of charging (lost +2 POW); full prevention triggered Divine Retribution (tester: likely) | C18 | move | V (rules); N (R6/R7) | round4/K |
| 4 | K | g1 | R7: bot bid Bloodfrenzy Berserker (7) for initiative, then spent the first activation on Muq'Tovor "end" (regenerate only); Muq'Tovor died to Sigrith Smite | C07 | other | not listed | round4/K |
| 4 | K | g2 | R1: Dead-at-Arms crossed Hazardous, ended its moves inside it and lost 3 more at R2 start (10 to 4 hp) (Mistake 6, sure, systemic) | C17 | move | V (M6) | round4/K |
| 4 | K | g2 | R1: Deadeye Archer_4 did the same, started R2 inside the hazard, 8 to 2 hp | C17 | move | V (M6) | round4/K |
| 4 | K | g2 | R6-R7: Archer_3 (relic) moved into a hazard to contest a husk (contest right) and lost 3 more at R7 start; tester: about 15 hp lost to own hazard moves in g2 | C17 | move | V (M6) | round4/K |
| 4 | K | g2 | R1-R2: Morrida (Seeker) walked alone toward a husk and stopped 7" short; in R2 she used one move and ended when 12" would have reached it (likely) | C04 | claim or objective | N (R1-R3) | round4/K |
| 4 | K | g2 | R2: Stitched Corpse moved (3.1,6.0) then (2.7,9.0), net 0.6" (sure) | C03 | move | N (R1-R3) | round4/K |
| 4 | K | g2 | R3: Archer_3 (relic) moved (-8.3,-2.2) then (-12.6,2.0): a dither (sure) | C03 | move | N (R1-R3) | round4/K |
| 4 | K | g2 | R3: Archer_4 (2 hp) walked 12" inside my reach and did not shoot; died next round (sure) | C13 | move | N (R1-R3) | round4/K |
| 4 | K | g2 | R3: Sacred Prayerbook (3 echo) equipped on a 4-hp Dead-at-Arms; tester: belongs on Morrida (likely) | C14 | deploy | N (R1-R3) | round4/K |
| 4 | K | g2 | R4: Fleshripper_12 made two moves into contact with my relic Spirit Shaman and ended without attacking though a charge was available (sure) | C18 | move | N (R4) | round4/K |
| 4 | K | g2 | R5: the Shade (relic carrier, 2 hp, engaged with my Raptor, Dire 3) was activated and died to Dire; bot 27 to 17 (Mistake 7, sure) | C19 | activation order | V (Dire text); U-4, whether a player may decline to activate (M7) | round4/K |
| 4 | K | g2 | R5: Dead-at-Arms and Shade_16 reinforced right next to my Fleshripper, inside its Death Throes 4 radius (maybe a mistake) | C08 | deploy | V (Death Throes text) (R5) | round4/K |
| 4 | K | g2 | R6: Dead-at-Arms_17 moved 12" and ended near my Raptor with no attack (same "move, move, end") | C18 | move | not listed | round4/K |
| 4 | K | g2 | R7: Morrida shot my Berserker instead of moving 6.4" to contest my Soulwhisperer on a husk (free +10 for me) | C05 | claim or objective | N (R6/R7) | round4/K |
| 4 | K | g2 | R7: Archer_23, last activation with me on 34 (a claim meant 44 and the game), shot a Soulwhisperer instead of contesting (tester: likely, east approach partly blocked) | C05 | claim or objective | N (R6/R7) | round4/K |
| 4 | K | g2 | R7: Thrice Murdered (8 cost) deployed into engagement with my Berserker and died before it activated; bot ordered its 8-cost hitter last (maybe) | C16 | activation order | N (R6/R7) | round4/K |
| 4 | L | g1 | R5: Polinore (Seeker, 14/14, engaged with Rogarth) made two ranged attacks on a DEF 16 Truestone, each provoking Rogarth's free hit (6 then 8) and died; tester: sure, game-losing | C06 | move | V (G1-1) | round4/L |
| 4 | L | g1 | R5: Devourer (engaged with Rogarth) shot Cabra_14 at range, ate a retaliation graze, then melee'd (sure, medium) | C06 | move | V (G1-2) | round4/L |
| 4 | L | g1 | R5 end: at 55-22 and with 41 reachable, the Gargoyle's charge on Cabra_14 ended 2.2" from husk_5, not within 1"; my Cabra_3 claimed and won 45-41 (sure) | C05 | claim or objective | V, overstated: Cabra_3 had Knockback 4 and could still push a contester off (G1-3) | round4/L |
| 4 | L | g1 | R1: Polinore stopped 3.2" from husk_4 and the Weaver went elsewhere; no R1 claim (likely; tester unsure it was reachable, notes the husk sits in a pocket the bot pathing fails on) | C04 | claim or objective | N (G1-4, 6, 7) | round4/L |
| 4 | L | g1 | R3: Polinore cast Liastrum Discharge before attacking, so a hit-bonus (4 instead of 2) was lost (sure, minor); R4 order was right | C11 | spell or skill | V (G1-5) | round4/L |
| 4 | L | g1 | R4: Polinore stood still 6" from my freshly deployed Rogarth (Dash) to shoot, staying in charge range (likely, medium) | C06 | move | N (G1-4, 6, 7) | round4/L |
| 4 | L | g1 | R4: Reaper's Edge Gargoyle ran to the far corner leaving fresh husk_5 two inches away (unsure, maybe fine) | C02 | move | N (G1-4, 6, 7) | round4/L |
| 4 | L | g2 | R2-R3: Griza (Seeker) split off alone into my half, 12-15" from her allies, and died R4 (sure) | C02 | move | N (G2-1..3, 5..7) | round4/L |
| 4 | L | g2 | R2-R5: Tragedy, Kinship and Custodian (two relic carriers) dithered out-and-back or idled in the corner while husk_5 was lost 4v1 (sure) | C03 | move | N (G2-1..3, 5..7) | round4/L |
| 4 | L | g2 | R3: fresh Custodian charged Londriel alone from 11" away from allies, next to 4 of my units, died next round (likely) | C01 | move | N (G2-1..3, 5..7) | round4/L |
| 4 | L | g2 | R5: Griza cast Deadly Bargain via Soul Sacrifice to put a new Tragedy on the husk, then retreated 11"; the unsupported Tragedy died before acting and I took the husk (likely, "17-point gift") | C01 | move | N (G2-4) | round4/L |
| 4 | L | g2 | R1: Kinship moved 2.5" then to 3.1" from husk_3, not claimable; claimed a round late (likely) | C04 | claim or objective | N (G2-1..3, 5..7) | round4/L |
| 4 | L | g2 | R4: Griza (7/14, engaged) was not supported; Custodian_11 and the Penitent were deployed 10-14" away and she died (likely) | C08 | deploy | N (G2-1..3, 5..7) | round4/L |
| 4 | L | g2 | R4-R5: bot bid Umberland Lantern (3) twice; the second won initiative in a round with nothing in contact and Griza then ran away (unsure, minor) | C07 | other | N (G2-1..3, 5..7) | round4/L |
| 4 | M | g1 | R1: Kar-Mamok (Seeker) activated and ended without moving with free husk_3 8.8" away and my units about 28" away (fairly sure) | C04 | claim or objective | N (G1-a/b) | round4/M |
| 4 | M | g1 | R2: Nariev (12-hp shooter) went forward alone to the centre with Kar-Mamok 7" behind (minor) | C01 | move | N (G1-a/b) | round4/M |
| 4 | M | g1 | R2: Uncaged Experiment walked through Hazardous 3 (8 to 5 hp) when a hazard-free route existed (sure) | C17 | move | V (G1-c) | round4/M |
| 4 | M | g1 | R4: Paxos cast Trample Through on its own 9-hp Nariev, moving it through my Prowler deeper into my army for 3 damage; Nariev shot while engaged and died (sure) | C10 | spell or skill | V / N (R4 Trample) | round4/M |
| 4 | M | g1 | R4-R5: Paxos (Frenzied, relic carrier) moved (8.9,1.2) to (8.9,6.0) to (8.9,-2.0) twice; no attack (sure, "looks systematic") | C03 | move | N (R4 Paxos) | round4/M |
| 4 | M | g1 | R4: Woe-Caster #2 walked two moves next to the fight and did not attack (minor) | C18 | move | N (R4 others) | round4/M |
| 4 | M | g1 | R4-R6: Uncaged Experiment (2 hp, relic) zig-zagged in closed loops ending near its start; R6 ended without moving; never retreated nor used (sure) | C03 | move | N (R4 others) | round4/M |
| 4 | M | g1 | R4-R6: Kar-Mamok (Seeker, 13-14 hp) moved 2.3" in R4 then ended without moving in R5 and R6 while the fight was 5-7" away (sure) | C03 | move | N (R4 others) | round4/M |
| 4 | M | g1 | R5: bot paid Reckless Researcher (6-cost, banished) to take initiative, then chose "defer"; the bid bought nothing (sure) | C07 | other | I in part: deferring is legal and initiative buys more than the first activation; whether 6 echo was worth it is judgement (R5 bid) | round4/M |
| 4 | M | g1 | R6: bot contested my Dreadheart's Presence (4) with Arcane Sentinel (4); tie goes to the challenger (minor) | C07 | other | V (R6 bid) | round4/M |
| 4 | M | g1 | R6: Paxos (9 hp, relic) fled through Hazardous (9 to 6) while behind 27-39 (hazard route a mistake, sure) | C17 | move | V (R6 Paxos) | round4/M |
| 4 | M | g1 | R6 end: bot spent its activations on near-nothing (U16 shuffled 1", Kar idle) before my last three, so nothing contested my Corpse Explosions; a 2-hp relic carrier stood next to my army for three rounds | C16 | activation order | V / N (R6 Sek'Takar / end) | round4/M |
| 4 | M | g1 | Policy: for its own spell the bot answers Spell Immunity {ignore=false}, so its own Corpse Explosion / Death's Call would hurt its Immune unit (minor) | C10 | spell or skill | V (E-2) | round4/M |
| 4 | M | g2 | R2: the Knight went there and back (net 1.2") with my Boneclaw on husk_1 7" away; the Revenant charged my Seeker instead of contesting; I claimed free (sure) | C05 | claim or objective | V (G2 Knight R2) | round4/M |
| 4 | M | g2 | R2: Armored Revenant charged my Seeker alone, skipping the bait Tarok, ended in my group with no follow-up; died R3 (sure) | C01 | move | N (G2 Revenant ...) | round4/M |
| 4 | M | g2 | R5: the Knight walked alone about 10" from its army next to my Boneclaw and died R6 (sure) | C01 | move | N (G2 Revenant ...) | round4/M |
| 4 | M | g2 | R3: the Knight retreated west through Hazardous (12 to 9 hp), away from fight and husks (sure) | C17 | move | V (G2 Knight R3) | round4/M |
| 4 | M | g2 | R3: Warfront Commander ended an activation without moving; husk_2 unclaimed 12" away (likely) | C04 | claim or objective | N (G2 Revenant ...) | round4/M |
| 4 | M | g2 | R4: Herald of Salvation ended without acting next to my 7-hp Tarok that was contesting husk_2 (likely) | C03 | move | N (G2 Revenant ...) | round4/M |
| 4 | M | g2 | R4: Valcarist Priest #2 walked into the hazard (8 to 5) to stand next to the husk while my units contested, so it could not claim; died next round (likely) | C17 | move | V (G2 Priest R4) | round4/M |
| 4 | M | g2 | Andravon's Protection discarded cards (Ward of Valcaris, Rites of Might, Answer the Call x2, Shield of Andravos) to stop 1-3 chip damage on units not about to die; hand empty by R5 (likely) | C12 | spell or skill | N (G2 Andravon) | round4/M |
| 4 | M | g2 | R5: bot had 20 echo and deployed one 6-cost Commander, then sat on 12-18 echo with an empty hand (minor, uncertain) | C14 | deploy | N (G2 Revenant ...) | round4/M |
| 4 | M | g2 | R5: after its Priest died no bot unit was within 1" of husk_2 at the end phase; my Mauler claimed (likely) | C05 | claim or objective | V (G2 husk_2 R5) | round4/M |
| 4 | M | g2 | R4: Sigrith (relic carrier) spent the round walking into the corner; tester: mixed | C02 | move | N (G2 Revenant ...) | round4/M |
| 4 | M | g1/g2 | Cause of idle activations: bot move generator offered only "end activation" or one move where validate_move accepted 97-133 points (Muq'Tovor, Cabra Mauler, a Mauler in hazard) and one charge landing per target; tester: likely explains idle Kar-Mamok, Commander and Herald | C03 | move | N (E-3/E-4, tooling) | round4/M |
| 5 | N | g1 | R4-R5: Farsight Ambusher (RNG 12) ended its activation with no action while my 3/12-hp Revenant sat 9.35" away in clear LoS (a hit kills, 6 mastery); idle again R5 | C03 | move | N (G1-1) | round5/N |
| 5 | N | g1 | R3: Thundersteps (Seeker, relic carrier, 20 hp) charged Commander_7 and ended inside my army with its group 7-10" away; 5 of my units killed it (swing 13 to me) | C02 | move | N (G1-2) | round5/N |
| 5 | N | g1 | R3: Tarok Beast walked alone into my line, cast Unstoppable Rush (4 echo, unique) on itself for one graze and ended with 1 AP unused; died the same round | C01 | move | N (G1-3) | round5/N |
| 5 | N | g1 | R5: Mauler_4 (relic carrier) moved out and back in one activation, no attack, while losing 20-41; R3 it ended 2.9" from Sigrith without attacking | C03 | move | N (G1-4) | round5/N |
| 5 | N | g1 | R3-R4: Mauler_2 (carrier) walked into Hazardous to claim (3), then started its next activation on it (3 more); tester: standing on it was not fine | C17 | move | V (G1-5, rules); facts unclear (the husk may sit inside the hazard) | round5/N |
| 5 | N | g1 | R1-R3: no block; 3 Maulers and Thundersteps went to 4 different places and first contact was one unit at a time (Beast, Mauler_3, Thundersteps) | C01 | move | N (G1-6/7/8) | round5/N |
| 5 | N | g1 | R5: at 20 vs 41 neither Thundersteps nor Mauler_4 went for my carriers (11 and 12 hp); Thundersteps hit the Knight; tester: an all-in on a carrier was the only out | C09 | target | N (G1-6/7/8) | round5/N |
| 5 | N | g1 | Hand: bot emptied its hand by R3 (two Retributions discarded to Relentless Surge for 3" hops, Hunter's Sense, Unstoppable Rush, Consume Carcass x2), then passed every bid and never got initiative | C10 | spell or skill | N (G1-6/7/8) | round5/N |
| 5 | N | g2 | R1: husk_4 uncontested; Shade (3.1"), Dead-at-Arms_1 (3.5") and DaA_2 ended next to it and none was within claim range | C04 | claim or objective | V (G2-1) | round5/N |
| 5 | N | g2 | R2: Dead-at-Arms_1 and Deadeye Archer_8 ended with no action while still out of claim range of the same husk (DaA_1 3.5" away) | C04 | claim or objective | V (G2-2) | round5/N |
| 5 | N | g2 | R2-R3: out-and-back in one activation: Morrida R3, Shade_3 R2; Shade_3 R3 flew 7" away from the fight then Prayed R4-R5 for 1-2 echo | C03 | move | N (G2-3..6, 8) | round5/N |
| 5 | N | g2 | R3-R6: Morrida and every reinforcement stayed at a staging point (4..8, 9..12) while the fight was at x -12..-2; Necromancy raised units at her feet | C08 | deploy | N (G2-3..6, 8) | round5/N |
| 5 | N | g2 | R3: arrival was partial: DaA_1, Fleshripper_9 and DaA_2 came, but Morrida, Archer_8 and the Shade did not | C01 | move | N (G2-3..6, 8) | round5/N |
| 5 | N | g2 | R5-R6: bot deployed nothing with 24 echo and 5 cards (R5 had 16); it kept Neutralizing Ward up (right) | C14 | deploy | N (G2-3..6, 8) | round5/N |
| 5 | N | g2 | R5: Archer_12 (4 hp, engaged with my Raider, Ranged Only) ended with no action | C03 | move | N (G2-7) | round5/N |
| 5 | N | g2 | Bids: bot challenged three times (Spell Plunder 3, Curse of Lethargy 3, Fleshripper 6) and lost each to a higher card | C07 | other | N (G2-3..6, 8) | round5/N |
| 5 | N | g2 | Comparison note: Sacred Prayerbook put on a Shade that then sat out of the fight | C14 | deploy | not listed | round5/N |
| 5 | O | g1 | R1-R2: split army; Cabra alone in my Polinore's 15" reach died before acting; bot passed the bid every round so I went first | C01 | move | N (G1-1) | round5/O |
| 5 | O | g1 | R3: Auric (Seeker) moved 3.5" from the Exemplar (rim gap 1.7"), inside Polinore's and Weaver's range, shot 16 to 2; R4 nothing placed next to him; killed (12 mastery) | C02 | move | V (G1-2, about Protection / Shield Wall nearby 1") | round5/O |
| 5 | O | g1 | R3: Barter swapped Ring of Vitality (Regeneration 3) off Auric for Feral Gauntlets; he never attacked afterwards (likely) | C10 | spell or skill | N (G1-3..6) | round5/O |
| 5 | O | g1 | R4: Twinblades Skirmisher reinforced 12" from Polinore while I held initiative; died before acting | C08 | deploy | N (G1-3..6) | round5/O |
| 5 | O | g1 | R4: Cabra_9 moved out and back (10.6" for 5.1" net) | C03 | move | N (G1-3..6) | round5/O |
| 5 | O | g1 | R3: Exemplar's first activation was Barter only, no move (unsure; fine for the claim, but left Auric uncovered) | C03 | move | N (G1-3..6) | round5/O |
| 5 | O | g2 | R2-R6: out-and-back moves everywhere (Epher, Greed, Kinship, Griza, Custodian_9); tester: the earlier fix does not hold | C03 | move | N (G2-1..3, 5) | round5/O |
| 5 | O | g2 | R4: Kinship then Greed walked alone to 3.8-4" from my units and ended without attacking; both died before acting; the rest of the block never advanced | C01 | move | N (G2-1..3, 5) | round5/O |
| 5 | O | g2 | R3-R5: Griza and units parked at the east edge; Greed to the corner; Custodians idle while Epher was ganged 4" away | C03 | move | N (G2-1..3, 5) | round5/O |
| 5 | O | g2 | R6: after Epher died, Custodian_9 (fresh, 10 hp) moved out and back 3.2" from husk_5 instead of claiming and blocking mine (likely) | C05 | claim or objective | V (G2-4) | round5/O |
| 5 | O | g2 | R1: Griza stopped 5" short of husk_3 (9.1" away), claimed a round late | C04 | claim or objective | N (G2-1..3, 5) | round5/O |
| 5 | O | g2 | R4: Revalis Penitent (1 hp, Decaying 2) was activated and killed itself, giving me 5 mastery (tester: could not tell if avoidable) | C19 | activation order | V (Decaying text); U-4 (whether activation is compulsory) | round5/O |
| 5 | P | g1 | R8, last bot activation at 48-44: Kar-Mamok (Seeker) charged and killed my relic carrier, its husk dropped in my units, Kar ended exhausted in reach of three of my units and died; I claimed the husk; final 55-51 | C02 | move | V (G1-1, rule consequences; the "should not" is judgement) | round5/P |
| 5 | P | g1 | R4-R5: out-and-back moves (Paxos_11 exactly back to start, Paxos_13, Uncaged Experiment) | C03 | move | N (G1-2) | round5/P |
| 5 | P | g1 | R1-R6: Kar-Mamok idle or crawling 5 rounds (R1 one 4" move though husk_3 was 11" away and free); never joined the fight until R7 | C03 | move | N (G1-3, 5, 6, 7) | round5/P |
| 5 | P | g1 | R2: Uncaged Experiment crossed Hazardous 3 (8 to 5 hp) with no enemy within 25" and a path around | C17 | move | V (G1-4; route-around fact not verified) | round5/P |
| 5 | P | g1 | R1-R3: idle activations (Uncaged R1, Kar R2, Uncaged R3) | C03 | move | N (G1-3, 5, 6, 7) | round5/P |
| 5 | P | g1 | R6: Uncaged Experiment (5 hp) walked into my reach and stopped without attacking, dead next round | C18 | move | N (G1-3, 5, 6, 7) | round5/P |
| 5 | P | g1 | R5: no reinforcements with echo 12 and hand 7 (low; arguably deliberate) | C14 | deploy | N (G1-3, 5, 6, 7) | round5/P |
| 5 | P | g1 | Block: gathered outside my reach (good) but went in one unit at a time (Paxos, Researcher, Paxos, Kar three rounds later) | C01 | move | not listed | round5/P |
| 5 | P | g2 | R4: Herald of Salvation charged Muq'Tovor alone (Revenant only moved, Knight ended, Sigrith moved 1"), in reach of 5 of my units; dead R5 | C01 | move | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R2: Crossbowman_9 ran 14" ahead of its army, 14" from its nearest ally; dead R4 | C01 | move | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R2, R4, R5: Commander and Sigrith out-and-back (net 0.5" for the Commander) | C03 | move | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R4-R6: Sigrith (Aura of Fortitude, Heal, Smite) never came within 8" of a fight; Revenant and Knight died without the aura | C06 | move | V (G2-4, aura text) | round5/P |
| 5 | P | g2 | R5: Revenant's charge path crossed Hazardous (12 to 9, died next round); R6 Crossbowman_8 (relic carrier) shifted into Hazardous to escape | C17 | move | V (G2-5) | round5/P |
| 5 | P | g2 | Card economy: hand 0 by R4 after Andravon's Protection discards on small grazes (Enforce Balance on a 2-dmg graze, Rites of Might on a 5-dmg graze) | C12 | spell or skill | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R4-R5: two lost initiative bids with Answer the Call, both beaten by a higher card | C07 | other | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R5-R6: echo flood 19 to 32 with nothing deployed (only Great Shield) | C14 | deploy | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R4: Knight of Astaris ended without moving while the Herald fought alone (R1 the Revenant also ended without moving) | C03 | move | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g2 | R5: Valcarist Priest_15 Prayed then moved next to the dying Herald instead of move + Heal (small) | C11 | spell or skill | N (Bait, G2-1..3, 6..8) | round5/P |
| 5 | P | g1/g2 | Move generator: ans() offered one move where hand probes found legal ones (R5 Thundersteps, R4 Tarok; bot side Kar-Mamok R2 idle with reachable 6/26); charges improved | C03 | move | N (Move gen, tooling) | round5/P |
| 6 | Q | g1 | R4: Umberland Shade (2 hp), engaged with my Knight, ended its activation with no action; a melee attack provokes nothing (G1-1) | C03 | move | V (G1-1b, facts support) | round6/Q |
| 6 | Q | g1 | R4: Stitched Corpse (5 hp) ended with no action with my Revenant at rim 3.9", inside its 6" charge; also idle R3 | C03 | move | V on range, LoS unverified; N as judgement (G1-1c) | round6/Q |
| 6 | Q | g1 | R4: Morrida moved twice instead of move + shot (RNG 8, Revenant about rim 5 after one move) | C18 | move | N (G1-1d) | round6/Q |
| 6 | Q | g1 | R3-R4: after my Revenant charged the Fleshripper nothing struck back; in R4 Fleshripper #2 was activated first and moved away, so the engaged Fleshripper never acted and died | C16 | activation order | N (G1-1a) | round6/Q |
| 6 | Q | g1 | R4-R5: Morrida (Seeker) parked exhausted at (2.6,3.6) in my shooters' reach, used R5 on Necromancy without moving; two Crossbowmen and two Battle Cry shots killed her (+10) | C02 | move | V (rules); N (judgement) (G1-2) | round6/Q |
| 6 | Q | g1 | R4-R5: bot spent its last activations early, leaving me 4-6 free activations; its Seeker and carriers ended the round in reach of units still to act | C16 | activation order | N (G1-3) | round6/Q |
| 6 | Q | g1 | R3: Fleshripper #1 walked to rim 2.1" from my Revenant and ended without attacking while the block stayed 3-8" behind; died; its Death Throes hit its own Archer, Corpses and Shade | C01 | move | V / N (G1-4) | round6/Q |
| 6 | Q | g1 | R1-R5: out-and-back and pointless moves (Dead-at-Arms #2 back and forth with a relic; necro DaA three moves ending 2.8" back east; Fleshripper #2 away from the fight) | C03 | move | V (legal); N (G1-5) | round6/Q |
| 6 | Q | g1 | R2: no bot unit went toward husk_4 / husk_2 (gave me husk_4 free); tester also lists the R4 Telekinesis + last-activation claims as bot's best moment | C04 | claim or objective | V (G1-6, covers the Telekinesis claim) | round6/Q |
| 6 | Q | g1 | R2-R5: bot never bid for initiative; I kept it all game | C07 | other | N (G1-7) | round6/Q |
| 6 | Q | g1 | R5: bot deployed nothing with 12 echo and ended with 12 echo and 4 cards unused | C14 | deploy | V / N (G1-8) | round6/Q |
| 6 | Q | g1 | R5: Archer with Sacred Prayerbook spent both AP on Pray (second Pray capped by "up to 4 echo per activation") with my Revenant in range | C10 | spell or skill | V / N (G1-8) | round6/Q |
| 6 | Q | g1 | R1-R3: Dead-at-Arms #2 went alone furthest forward in R1; Auric-style lone walks listed in the attackers table (vague) | C01 | move | not listed | round6/Q |
| 6 | Q | g2 | R4: Auric (Seeker) made first contact alone into six of my units, stayed engaged R4-R6 and fell to 7/20; no other bot unit attacked that round except via Valorous Command | C02 | move | N (G2-1) | round6/Q |
| 6 | Q | g2 | R4-R6: idle or parked activations with attacks available at 38-41 mastery: Battlemaster R6 ended 3.6" from my 6-hp Tragedy, Rogarth R5 stopped at rim about 2" from Kinship, TB#3 R4 ended with no action | C03 | move | V (rules); N (G2-2) | round6/Q |
| 6 | Q | g2 | R5: Twinblades#3, engaged with Kinship, made two 1-AP attacks instead of Onslaught (same 2 AP, one attack fewer) | C10 | spell or skill | V (G2-3) | round6/Q |
| 6 | Q | g2 | R3-R6: relic carriers (two Twinblades, Exemplar) made zero attacks in six rounds and walked away or out-and-back | C03 | move | N (G2-4/5) | round6/Q |
| 6 | Q | g2 | R4-R6: the block never joined the Seeker; units went in one or two per round while 4-6 others parked within reach | C01 | move | N (G2-4/5) | round6/Q |
| 6 | Q | g2 | R5-R6: bot ended with 16 and 19 echo unspent (26 at the start of R6 deploy) while its deck fell to 4 cards | C14 | deploy | V / N (G2-6) | round6/Q |
| 6 | R | g1 | R3-R5: Thundersteps (Seeker) retreated with my 10-hp Weaver 9.6" away and the bot behind 20-38; ended with 20/20 hp and zero attacks; tester: Seeker idles while losing | C13 | move | N (R-1; range right, LoS not verified) | round6/R |
| 6 | R | g2 | R4: Berserker_10 moved to about 3" from my Lancer and Art_6 then back, no attack, charge available | C03 | move | V (15 is right) / N (R-2) | round6/R |
| 6 | R | g2 | R5: Berserker_10 (9.5" from my 5-hp relic carrier Lancer, charge 16) walked to its corner instead of finishing it: a 15-point swing left on the table | C09 | target | V (15 is right) / N (R-2) | round6/R |
| 6 | R | g1 | R3: Muq'Tovor (carrying Helm of Wrath) left husk_1, walked 12" to the centre alone in my firing lanes (18 to 8); standing at husk_3 would have denied my claim; both my claims went uncontested (+20) | C02 | move | V (R-3) | round6/R |
| 6 | R | g1 | R1: Thundersteps ended 2.88" (centre) from husk_4 with 5.4" of move unused after a 2.6" first move; claimed a round late | C04 | claim or objective | V (R-4) | round6/R |
| 6 | R | g2 | R1: Boneclaw Raider (Dash, 3 moves) ended 3.8" from husk_3 after a short first move; no R1 claim | C04 | claim or objective | V (R-4) | round6/R |
| 6 | R | g1 | R4-R5: Mauler, Tarok and Raider reinforced at the centre in my range and died before activating, while the bot passed the bids (tester: wrong section cited, rule is 4.3) | C08 | deploy | V (wrong section cited) / N (R-5) | round6/R |
| 6 | R | g1/g2 | Passed the initiative bid while behind (G1 R4, R5; G2 R6 at 22 behind); bid only once (G2 R4) | C07 | other | N (R-5) | round6/R |
| 6 | R | g1 | R3: Ambusher made a 12" double move into my range with no shot and died next round before acting | C06 | move | N (Smaller) | round6/R |
| 6 | R | g2 | R3-R4: Raptor (charge 20) made no attack for two rounds, reversed second move in R4; In'Gor R4 ended with 1 AP unused | C03 | move | N (Smaller) | round6/R |
| 6 | R | g2 | R5-R7: relic carrier Raider made tiny 0.7" moves and one-move activations at the edge, idle all game | C03 | move | N (Smaller) | round6/R |
| 6 | R | g1 | R5, R1: pointless second moves (Muq 1.5") and a 2.6" first move by Thundersteps | C03 | move | N (Smaller) | round6/R |
| 6 | S | g1 | R6 end phase: Herald moved once and ended with 1 AP unused 3.4" from husk_6 and Knight17 ended with no action 2.8" from husk_7; I claimed both (+20, 19 to 39) and won | C05 | claim or objective | V (S-1, facts support) | round6/S |
| 6 | S | g2 | R8: Warden's Lancer_6 (relic carrier, 4/10 hp) took a plain move inside my refreshed Arcane Sentinel's Overwatch range and died (me +5, bot -10) at 38/40 | C02 | move | V (S-2, facts support; range holds only rim-to-rim, U-1) | round6/S |
| 6 | S | g1 | R1-R6: husk_4 free and uncontested for six rounds; Sigrith healed 2-3 hp or walked to the fight; claimed only in R7 by a Priest | C04 | claim or objective | V (S-3) | round6/S |
| 6 | S | g1 | R2-R3: lone Armored Revenant took my bait DaA_3 10" ahead of its block; Knight8 then moved without attacking and R3 stopped 2.35" from the same 1-hp DaA (it had spent both AP on moves) | C01 | move | V (rules); N (S-4) | round6/S |
| 6 | S | g2 | R3-R7: leading block dithered: Lancer12 ended with no action R4 and R5, Lancer5 idle R5, Guardian idle R5 and R7, Lancer5 walked to the board edge R3, Lancer12 out-and-back R6 | C03 | move | N (S-5) | round6/S |
| 6 | S | g2 | R4-R6: bot floated 15-32 echo with 8-9 cards; two 2-echo dig spells never cast | C14 | deploy | N (S-5) | round6/S |
| 6 | S | g2 | R5: bot forfeited the initiative bid holding 8 cards (low) | C07 | other | N (S-5) | round6/S |
| 6 | S | g1 | R2-R5: relic carrier Knight9 left its husk to front-line melee vs Vorendal; died R5 (-10 bot, +5 me) (medium) | C02 | move | V / N (Other) | round6/S |
| 6 | S | g1 | R6: Sigrith, 4.9" from my 1-hp exhausted carrier DaA_1, healed the Crossbow and moved instead of charging (13-point swing; low impact, the Crossbow killed it later) | C09 | target | V / N (Other) | round6/S |
| 6 | S | g1 | R2: Andravon's Protection used to discard two Healing Lights to prevent 2 + 2 damage (hand 4 to 2) (low) | C12 | spell or skill | V / N (Other) | round6/S |
| 6 | S | g2 | R1: Seeker Londriel claimed husk_2 while Lancer5 stood idle beside the same husk (low; the Seeker never died) | C02 | move | V / N (Other) | round6/S |
| 6 | S | g1/g2 | Shared policy (my seat, G2 R6 / G1 R6): Brutal Outburst cast on an enemy Knight (2 hp) at the start of its own activation; the damage was prevented and +3 ACC buffed its attacks | C10 | spell or skill | V (card text) / N (Other) | round6/S |
| 6 | S | g1 | Roles: Herald (Protection 3) wandered and idled (vague) | C06 | move | not listed | round6/S |
| 7 | T | g1 | R2: Boneclaw_3, 5" from open husk_1, charged my Knight across Hazardous (took 3), grazed twice, Dash-fled; did not claim husk_1 (G1-1) | C04 | claim or objective | V (rules); N (judgement); facts support (G1-1) | round7/T |
| 7 | T | g1 | R1: Boneclaw_3 moved 2.9 + 5.3 + 8.0" and stopped 4.5" short of husk_1; route detour not verified (G1-2) | C04 | claim or objective | N (G1-2) | round7/T |
| 7 | T | g1 | R3: fresh Boneclaw_11 moved 5.8" into my group, engaged my Crossbowman, ended with 1 AP + Dash unused and no attack; abandoned husk_1, which I claimed with my last activation (G1-3) | C05 | claim or objective | V (an attack was legal); N (G1-3) | round7/T |
| 7 | T | g1 | R2-R7: Thundersteps (Seeker, relic, 20 hp) never attacked in 7 rounds; at 20-42 it walked to the corner while my relic carriers were reachable (G1-4) | C13 | move | V (rules); N (G1-4) | round7/T |
| 7 | T | g1 | R5: Primal Totem (4/8 hp, engaged with my Revenant) used Pray (provokes retaliation) and died to the free hit (G1-5) | C10 | spell or skill | V; facts support (G1-5) | round7/T |
| 7 | T | g1 | R1: Cabra Mauler discarded Retribution (3-echo elite swift) to Relentless Surge for a 3" move with nothing in reach (G1-6) | C10 | spell or skill | N (G1-6) | round7/T |
| 7 | T | g1 | R3, R5, R6: Tarok Beast (SPD 10, Clumsy) ended 7.5" from husk_1, then ended without action, then sat at 2 hp; never contested husk_1 (G1-7) | C05 | claim or objective | V / N (G1-7) | round7/T |
| 7 | T | g1 | R6-R7: Mauler_4 (relic carrier) moved 3.6" and ended with 1 AP, then retreated to the corner (G1-8, low) | C03 | move | N (G1-8) | round7/T |
| 7 | T | g1 | Bids: R3 Winged Sandals (3) won, R6 contested my Commander (6) with Primal Totem (2) and lost, R7 bid Tarok Beast (2) against my 3 and lost; cheap losing bids banished cards for nothing | C07 | other | N (Bids) | round7/T |
| 7 | T | g2 | R3-R5: Thrice Murdered (8 cost, 15 hp, Phasing) charged alone three rounds running into my 4 shooters and 2 protectors, ended exhausted each time, died (+8 to me) (G2-1) | C01 | move | V (Protection quote); N (G2-1) | round7/T |
| 7 | T | g2 | R2: Morrida and DaA_2 both stood next to husk_4 (one claim only) while husk_1 had a single DaA (G2-2) | C05 | claim or objective | V / N (G2-2) | round7/T |
| 7 | T | g2 | R1: DaA_2 moved 5.2", ended with 1 AP unused, no R1 claim (7.3" from husk_4; detour not verified) (G2-3, low) | C04 | claim or objective | N (G2-3) | round7/T |
| 7 | T | g2 | R4: Morrida (3/14 hp carrier, no enemy within 14") made one move and ended with 1 AP, no action (G2-4, low) | C03 | move | N (G2-4) | round7/T |
| 7 | T | g2 | R3-R4: a 1-hp Persist Archer was activated (stepped back) so it was exhausted when Twin Flames hit and Persist could not be used; dead (G2-5) | C16 | activation order | V / N (G2-5) | round7/T |
| 7 | T | g2 | R4: bot deferred the first activation with equal units and I took the first strike (low) | C16 | activation order | V / N (Bids G2) | round7/T |
| 7 | U | g1 | R7 at 41-41: Rogarth made two moves to (-3.1,2.2) and attacked nothing; Dash + two attacks on my 8-hp Priest (about 90% kill, +4 = 45) was the win (G1-1) | C09 | target | V (rules); N; facts plausible (G1-1) | round7/U |
| 7 | U | g1 | R8 at 41-41 with the bot deck at 0: no attack all round (Rogarth Dash + two moves away, Skirmisher_5 ended at once, Auric used Reforge); it lost at the R9 draw (G1-2) | C05 | claim or objective | V; facts support (G1-2) | round7/U |
| 7 | U | g1 | R3 and R4: Skirmisher_4 (engaged with my Battlecaster) made two 1-AP melee attacks instead of Onslaught (2 AP, up to three attacks) (G1-3) | C10 | spell or skill | V (referee: "likely the BC kill" is overstated, a third hit kills only on a crit) (G1-3) | round7/U |
| 7 | U | g1 | R5: Auric (20 hp, Feral Gauntlets) adjacent to my 4-hp Lancer did Barter churn then shifted away; two attacks gave about 90% to kill (+5) (G1-4) | C09 | target | N (G1-4) | round7/U |
| 7 | U | g1 | R6: Totem cast Endless Rage (5 echo) to refresh the Battlemaster, which walked 2 moves back west with no attack (G1-5) | C10 | spell or skill | V (text); N (G1-5) | round7/U |
| 7 | U | g1 | R4: carrier Skirmisher_5 moved out to (-14.0,5.0) and back to (-12.2,9.5) after Valorous Command (G1-6) | C03 | move | N (G1-6) | round7/U |
| 7 | U | g1 | R3: Exemplar (Protection 2) left Auric to charge my 10-hp relic Lancer for 4; Auric was unshielded all game (G1-7) | C06 | move | V / N (G1-7) | round7/U |
| 7 | U | g1 | R6: bot forfeited initiative to my 4-cost bid at 35-35 with 11 echo and 5 cards (G1-8) | C07 | other | N (G1-8) | round7/U |
| 7 | U | g1 | R2: Mauler moved 2.4" and ended with 1 AP unused, still inside my charge reach (G1-9, low) | C03 | move | N (G1-9) | round7/U |
| 7 | U | g2 | R1-R6: husk_1 free (24" from its corner) and no unit was ever sent; I claimed it in R6 for the win (G2-1) | C04 | claim or objective | V / N (G2-1) | round7/U |
| 7 | U | g2 | R1-R6: bot never closed in or committed as a group, one attack in six rounds (a Last Wail); from R4 every carrier and the Seeker retreated into its corner (G2-2) | C03 | move | N (G2-2) | round7/U |
| 7 | U | g2 | R5: six bot units clumped within 3" and my Cataclysmic Blast (5 damage within 3") hit all six (G2-3) | C20 | move | V (text); N (G2-3) | round7/U |
| 7 | U | g2 | R1: Griza (Seeker) went alone to the centre (6.0,1.1), 10"+ from any ally, then walked back in R2 (G2-4) | C01 | move | N (G2-4/5) | round7/U |
| 7 | U | g2 | R4-R6: out-and-back moves: Greed_3, Greed_8, Barrow Defiler (which had spent Necrophage on Onslaught it never used) (G2-5) | C03 | move | N (G2-4/5) | round7/U |
| 7 | U | g2 | R6: Somber Surrender (paid with Soul Sacrifice) dealt 5 to its own Kinship to heal Griza 5; net Griza +2, Kinship -5; then Griza fled (G2-6) | C10 | spell or skill | V (text); N (G2-6) | round7/U |
| 7 | U | g2 | R4: Greed_3 (dying Spirit) declined Last Wail (nothing in reach; low) (G2-7) | C10 | spell or skill | N (G2-7) | round7/U |
| 7 | U | g1/g2 | My-seat policy: Hard ranked moves include Hazardous-crossing moves with no gain (G2 R4 Raider option crossed Noxious Fleshgardens for 3) | C17 | move | N (E4) | round7/U |
| 7 | U | g1 | My-seat policy: damage_absorb answered {absorb=false} for a 2-dmg graze on a relic-carrying Lancer next to a Resistance Gateway (G1 R4) | C12 | spell or skill | N (E4) | round7/U |
| 7 | V | g1 | R3: no punish of my isolated Prowler_11: Gorehorn_2 moved away, the Shaman walked 2 moves to 5" and did not attack, Kar walked 2 moves and did not attack (G1-1) | C09 | target | V (rules); N (G1-1) | round7/V |
| 7 | V | g1 | R3-R4: 14-hp Woe-Caster walked two full moves to the open at (-1.5,10.3) where it could attack nothing, in charge reach of two of my units; died (G1-2) | C01 | move | N (G1-2) | round7/V |
| 7 | V | g1 | R4: after Gorehorn_3 died, Gorehorn_2 and the Researcher walked away; Kar alone held the dropped husk against 7 units and died R5 (G1-3) | C13 | move | V / N (G1-3) | round7/V |
| 7 | V | g1 | R5: Gorehorn_2 ran to the corner through Hazardous 3 (self-damage for no gain) (G1-3) | C17 | move | V (Hazardous entering) (G1-3) | round7/V |
| 7 | V | g1 | R4-R5: initiative bids at 5 and 9 echo (Rippling Potential, Sek'Takar); the R5 bid bought nothing since a Frenzied Gorehorn had to activate first (G1-4) | C07 | other | V / N (G1-4) | round7/V |
| 7 | V | g1 | R1: Uncaged Experiment walked alone to the centre, 8" from any ally for two rounds, died R3 (G1-5, minor) | C01 | move | N (G1-5) | round7/V |
| 7 | V | g2 | R3: bot declined Andravon's Protection on Retribution's lethal 3 damage to its 3-hp relic carrier with 3 cards in hand; 13-point swing (G2-1) | C12 | spell or skill | V; facts support (G2-1) | round7/V |
| 7 | V | g2 | R2-R4: Sigrith (out-and-back every round, never attacked, never healed the 5/8 Priest), Commander_2 (corner and back) and both Priests (Pray only) idle while 0-23 and 0-33 behind (G2-2) | C03 | move | V (rules); N (G2-2) | round7/V |
| 7 | V | g2 | R2: the 8-hp Tempest carrier walked into engagement with my Berserker to deny husk h2 (denied 10 but parked 13 points in my reach); died next round (G2-3) | C02 | move | V / N (G2-3) | round7/V |
| 7 | V | g2 | R2-R4: Commander_3 walked alone to (12.8,-1.0), not within 1" of h1 and not within 6" of an ally; died R4 (G2-4) | C01 | move | V / N (G2-4) | round7/V |
| 7 | V | g2 | R3: Herald charged alone into my group (denied husk_5, killed one Ambusher) and died next round (G2-5) | C01 | move | N (G2-5) | round7/V |

## 4. Claims the referee marked INVALID (never use as labels)

The referee gave an I verdict (or "I in part") to the items below. Only the first is a bot-mistake row in section 3. The others are engine claims or planner-brief items, listed so nobody turns them into labels. Round 7 has no INVALID item.

| Source (file, row) | Claim | Referee reason | What it means for labels |
|---|---|---|---|
| `rules_check/round5.md`, play4/M "R5 bid" (round 4, tester M, g1 R5) | The bot paid a 6-cost card to win initiative and then chose "defer"; "the bid bought nothing". | I in part. Deferring is legal. Initiative also chooses the deploy order, the end-phase claim order and concurrent triggers. Whether 6 echo was worth it is judgement. | The C07 row for round 4 M g1 R5 is not a clean label. Do not score "deferred after winning a bid" as a mistake on its own. |
| `rules_check/round5.md`, play4/M E-2 | A granted ranged attack by an engaged unit did not provoke retaliation (rule deviation). | I. Owner statement: granted attacks do not provoke. | Engine claim, not a bot decision. |
| `rules_check/round5.md`, play5/O E-2 | Tempest Scepter hit the tester's own unit (suspected bug). | I. The card says "each unit through which line of sight was traced", so allies count. Rules-correct; only the missing result line is a console matter. | Engine claim. It bears on the round 1 C g1 R4 row ("Tempest friendly fire killed its own Shaman"): the engine behaviour is correct, but whether the bot should have taken that shot stays a play claim (round 1, not checked). |
| `rules_check/round6.md`, play6/Q Q-E1 | Necromancy raised a Dead-at-Arms although none had died (suspected bug). | I. Soul Tethering had discarded the Dead-at-Arms from hand, so the raise was legal. | Engine claim. |
| `rules_check/round6.md`, play6/Q Q-E2 | A critical graze should be prevented by Phasing (suspected bug). | I. Recorded owner ruling (log 2026-05-28): critical grazes are NOT prevented. | Engine claim. Phasing-related target rows (C09, round 1 B g1 R3 and C g1 R3) concern plain grazes, which are prevented. |
| `rules_check/round5.md`, planner brief B2a | A Seeker's death gives the enemy 10 mastery plus its relic. | I in part. The killer gets 10 plus item cost; the relic is a -10 to the owner, not a gain for the killer. | Brief item, not a tester row. Do not label "Seeker kill = +10 to the enemy and the relic" as a rule. |
| `rules_check/round5.md`, planner brief B5b | Ending a move on, or moving through, Hazardous deals damage. | I in part. The trigger is entering (including crossing) and starting an activation on it, not ending a move there. | Brief item. For class C17 label "enters Hazardous or starts an activation on it", not "ends a move on it". |

Valid in part (not invalid, but do not over-read):
- Round 4 L g1 R5 end (Gargoyle charge ended 2.2" from the husk): V but overstated. The enemy Cabra_3 had Knockback 4 and could still have pushed a contester off, so "within 1" would have denied every claim" is not guaranteed.
- Round 7 U g1 R3 (Skirmisher two single attacks instead of Onslaught): V on the rule. The tester's "likely the Battlecaster kill" is overstated: a third hit kills only on a critical hit.
- Round 6 R: the tester cited rule 4.1 for "initiative chooses who activates first"; the referee says that is 4.3. Facts unchanged.
- Round 6 S g2 R8 (carrier moved inside Overwatch range): V on the facts, but "within RNG 10" holds only rim-to-rim (open question U-1). The tester's side remark that a shift is not a move is not in the rulebook text (U-9).
- Round 7 V g1 (Frenzied Gorehorns only walked): the referee marks the facts UNCLEAR. Two of the walks had an enemy within charge range with a clear centre line; an engine probe is needed. Do not label those walks as a refused-charge mistake yet.

Unclear (U) items that touch bot rows:
- U-4, may a player decline to activate a refreshed unit? Touches class C19 (round 4 K g2 R5, round 5 O g2 R4).
- U-1, rim-to-rim versus centre measuring. Touches round 6 S g2 R8 and any "within N" row.
- U-9, does Overwatch fire on a Shift. Touches round 6 S g2 R8.
- U-14 and U-15 (round 7) are engine questions and do not touch bot rows.
