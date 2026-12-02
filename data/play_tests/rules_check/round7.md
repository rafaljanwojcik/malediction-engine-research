# Rules cross-check: play7 (T, U, V) notes

Sources, in authority order: card text (`lua/cards.lua` CARD_DB / SKILL_DB), the July 2026 rulebook copy
(`docs/reference/game_rules.md`, GR) and FAQ (`docs/reference/faq_july2026.md`, verbatim), the owner rulings in
`docs/progress/phase_3m.md` §4, then older rulings. Verdicts: **V** = VALID, **I** = INVALID, **U** = UNCLEAR,
**N** = NOT A RULES MATTER (play judgement; any rule facts it cites are right unless said). Engine items also get
a class: DEFECT BY TEXT / CONSOLE ONLY / CORRECT / UNCLEAR. "Facts" = checked against the `decisions.jsonl` beside
the notes (each line is a full position from the tester's seat; bot moves show as the difference between two
lines). U-1 to U-12 are the round-5 / round-6 questions (`round5.md`, `round6.md`) and are not re-opened.

Key texts used repeatedly:
- **Battle Cry**: *"An ally you own of this unit's rank or lower and within 6 inches performs an attack or a move
  (once for each ally per activation)."* FAQ p26 BATTLE CRY: *"Q: Can a unit being targeted by this ability
  perform an action ability that includes an attack (such as Wild Strike)? A: No."*
- **Reload** (Citadel Crossbowman): *"This unit can perform only one ranged attack per activation."* FAQ p29
  RELOAD: *"Q: Can a unit with this ability perform a ranged attack during another unit's activation? (Such as
  gaining an attack by playing the Valorous Command spell). A: Yes."*
- FAQ p11 ATTACK: *"Q: Can units make ranged attacks while engaged? A: Yes, provoking retaliation."* GR §6.3
  Ranged: *"Target must be within RNG inches and have Line of Sight (LoS)."*
- **Pray 3**: *"For each other ally you own within 6 inches, gain 1 echo (up to 3 echo per activation). Provokes
  retaliation"*.
- **Ark's Vision** (Ark of Lamentation, Londriel's legacy): *"Whenever you look at one or more cards from the top
  of your deck, you may reveal one of them. If it is a spell, draw that card. Otherwise, place it on top of your
  deck and gain 2 echo."* **Rewrite Destiny**: *"Look at the top two cards of your deck. You may place any number of
  them on the bottom of your deck. Place the rest back on top in any order."* FAQ p16 ARK OF LAMENTATION: *"Q: Do
  you reveal cards for Ark's Vision before or after you finish resolving the effect that triggered it? A: Before.
  Follow-up question: Does that mean I can then place it at the bottom of the deck afterward? A: Yes."* FAQ p12
  CARDS: *"Q: When an ability or effect tells me to look at or reveal cards from my deck (such as in the Rewrite
  Destiny spell), are those cards still part of my deck ...? A: Yes."*
- **Frenzied**: *"This unit must be activated before allies you own without Frenzied. During its activation, if
  this unit is not engaged, it must charge an enemy if able."* FAQ p27 FRENZIED: *"Q: If a unit with Frenzied is
  able to charge during its activation, can I play Channels before charging? A: Yes. Follow-up Question: ... can
  that unit perform a free action from an ability (such as Dash) before charging? A: No"*. Charge legality GR §6.4:
  target not engaged with the charger, *"charger must have LoS to any point of target's base"*, rim up to 2x SPD +
  melee reach (RB p22, S128), path inside the traced LoS trajectory (RB p12).
- **Andravon's Protection**: *"Whenever a source would deal damage to an ally you own, you may discard a card to
  prevent up to 3 damage from that source."*
- GR §12 claim (RB p16): within 1" of a husk, not engaged, *"No enemies are nearby the husk (within 1")"*, not
  already carrying a relic; FAQ p14 *"Q: Can a unit intentionally not claim a relic even though it is able to?
  A: No."*; FAQ p26 CLUMSY *"Does a unit with this ability still contest a husk ...? A: Yes."*
- GR §10: *"Mastery threshold: If any player has 40+ mastery → game ends. Player with most mastery wins."* /
  *"Tie or no winner: New round begins."* / *"Immediate Loss: If a player must draw one or more cards but has no
  cards in their deck → that player loses immediately."* GR §4.1 step 3.1: *"Draw 2 cards from deck. If no cards
  to draw → that player loses the game."* GR §2.7 Deck: *"If a player must draw but has no cards, that player
  loses."*

## play7/T

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1 | R2 Boneclaw_3, 5" from the open husk_1, charged across Hazardous instead and fled; did not claim | Hazardous 3: *"Once each activation, non-flying units entering or starting their activation on this terrain suffer 3 damage."*; §12 claim mandatory, +10. Facts: Boneclaw_3 at (9.5,-4.5), 5.1" from husk_1 (12,-9) at R2 start (#26); 12 -> 9 hp in the charge (#39), 5 hp at (7.6,-14.4) after (#42). | V (rules) / N (judgement); facts support |
| G1-2 | R1 Boneclaw_3 stopped 4.5" short of husk_1 | Dash *"During this unit's activation, it may perform a free move."* Route not checkable. Facts: (12.6,10.2) -> (9.5,-4.5) = 15.0" net. | N |
| G1-3 | R3 Boneclaw_11 engaged my Crossbowman with 1 AP + Dash left and did not attack | §6.3 melee *"nearby (within 1") and ... LoE"*, 1 AP. Facts: Boneclaw_11 (3.9,-11.4) ENG with Crossbowman (2.9,-12.2), 1.3" centre; Crossbowman still 8/8 after it (#75-#77), and any graze deals at least 1, so no attack was made. | V (an attack was legal) / N |
| G1-4 | Thundersteps never attacked; at 20-42 walked to the corner | §10 40+ ends the game at the End Phase; §11 Losing Relics *"Owner loses 10 mastery"* — the only way to pull me under 40. | V (rules) / N |
| G1-5 (mistake 4) | Primal Totem Prayed while engaged and died to the retaliation | Pray 3 text above ends *"Provokes retaliation"*; GR §6.6 triggers include *"Specific ability/action that states it provokes retaliation"*. Totem has no ACC/POW/SPD (null stats, GR §5), so its only action is Pray; activating and ending with no action is legal. Facts: Totem 4/8 ENG at (11.1,-2.9) next to the Revenant (10.5,-4.4) in R5 refresh (#129); gone and p1 mastery 32 -> 34 (Totem cost 2) by #132. | V; facts support |
| G1-6 | R1 discarded Retribution for a 3" Relentless Surge | Relentless Surge *"Whenever you activate an ally you own, you may discard a card. If you do, that ally moves up to 3 inches."* Legal. | N |
| G1-7 | Tarok Beast (SPD 10) never contested husk_1 | FAQ CLUMSY (contests). Tarok SPD 10 confirmed. | V / N |
| G1-8 | Mauler_4 carrier idle | — | N |
| Bids | Cheap losing contests (Totem 2 vs 6, Tarok 2 vs 3) | §3.7 *"Highest cost wins. All bid cards are banished."* Legal. | N |
| **E1** | A Battle Cry granted attack offers only melee against an adjacent enemy; a ranged attack is refused, though the same shot is accepted in the unit's own activation | Battle Cry *"performs an attack"* (no type; the FAQ excludes only ability-attacks); FAQ ATTACK *"ranged attacks while engaged? A: Yes, provoking retaliation"*; GR §6.3 needs only RNG + LoS; Reload FAQ: a ranged attack in another unit's activation is allowed; Reload's one-per-activation limit is not reached (no ranged attack by the Crossbowman in the Commander's activation). Facts: #76 ctx lists only `{"attack_type":"melee", target Boneclaw_11}`; Crossbowman RNG 8, target 1.3" centre. Engine side: V G2 R2 shows a granted RANGED shot is offered when the target is not adjacent, so the refusal is the adjacent case only. | **V. ENGINE DEFECT BY TEXT** (quote: Battle Cry "performs an attack"; FAQ "Yes, provoking retaliation"). Sub-question U-15 below |
| E2 | ans() lists only melee against an adjacent enemy in the unit's own activation | tooling | N (CONSOLE ONLY) |
| E3 | "no physical card is bound" / "retry_failed" beacons | harness | N (CONSOLE ONLY) |
| Checked | Hazardous on entering; Divine Retribution after full prevention; Answer the Call deploys a refreshed unit; TS 8" shift on Boosting | Hazardous text; Divine Retribution *"Whenever you fully prevent the damage ..."*; RB p10 units enter play refreshed (GR §6.1); Boosting *"+2 SPD"*, GR §9.2 "on" = any part of the base in the flat area. | V (CORRECT) |
| G2-1 | Thrice Murdered charged alone three rounds; R4 hit absorbed | Protection *"absorb damage that would be dealt to a nearby ally"*. | V (quote) / N |
| G2-2 | Two activations on one husk | §12 *"Remove the husk"* on a claim: one claim per husk. | V / N |
| G2-3 | DaA_2 ended with 1 AP, no R1 claim | — | N |
| G2-4 | Morrida idle at 3 hp | — | N |
| G2-5 | 1-hp Archer activated, so Persist was dead when Twin Flames hit | Persist *"Whenever this unit would suffer lethal damage, you may exhaust it."*; FAQ *"Can I exhaust an already exhausted unit? A: No"*; GR §6.1 activation exhausts. | V / N |
| E4 | Morrida's deck holds Conclave cards; CARD_DB gives her one faction | Same question as **U-3** (round 5): the July FAQ records Seekers bearing several sigils; CARD_DB stores one faction per card. | U-3 (refer) |
| E5 | Bot placements re-planned silently | FAQ DEPLOY *"Can a unit be deployed engaged with an enemy? A: Yes."* | N (CONSOLE ONLY) |
| Checked (G2) | "a Nimble CHARGE would provoke (matches the card 'can move without provoking')" | Nimble *"This unit can move without provoking retaliation."* GR §6.6 lists *"Move action"* and *"Charge action"* as separate triggers; a charge's step 4 is *"Move up to 2× SPD"*. The text does not say whether a charge's movement is "moving" for Nimble. | **U-14** (new). Other checked items (no-measure spells, Empower, Arcane, Runefold, Persist, Knockback then Pull, swap, Spell Recall, Phasing, Protection) V |
| Bids (G2) | 3 beat 2; deferring the first activation | §3.7 highest cost; §4.3 *"chooses who activates first (or defers)"*. | V / N |

## play7/U

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1 | R7 at 41-41 Rogarth walked instead of Dash + two attacks on my 8-hp Priest for 45 | Rogarth has Dash (text above), ACC 4, POW 6/2, SPD 8; Priest DEF 11, HP 8: hit + graze = 8 kills; §10 most mastery wins. Facts: Rogarth activated last in R7 (it moves between #169 and #170), after my Priest moved to (-7.5,-5.5) (#168): 10.2" centre from Rogarth (-8.7,4.6). Dash 8" leaves 2.2" centre, so reach depends on base sizes (not in the record); route not checked. | V (rules) / N; facts plausible |
| G1-2 (mistake 1) | R8 at 41-41 with a 0-card deck the bot attacked nothing; it lost at the R9 draw | GR §10 quoted above: 41-41 at the R7 End Phase is a *"Tie"* -> *"New round begins"*, so R8 is played; R9 refresh step 3.1 *"If no cards to draw → that player loses the game"* (and GR §10 Immediate Loss). FAQ p12: *"if I only have one card in my deck and would be required to draw two cards, do I lose the game? A: Yes."* Facts: 41-41 from #169 (end R7); player2 deck 0 from #170 (R8 refresh); result `empty_deck`, round 9. | V; facts support |
| G1-3 (mistake 2) | Skirmisher_4 made two 1-AP attacks instead of Onslaught, R3 and R4 | Onslaught (2 AP) *"This unit performs up to three separate melee attacks."* FAQ p28 ONSLAUGHT: same or different enemies; FAQ p34 ONSLAUGHT + HIT AND RUN: a Hit and Run move between attacks (the Skirmisher has both). Two attacks = 2 AP, Onslaught = 2 AP for three. | **V**. Facts: the BC was 4 hp after R3; the Skirmisher's third attack (POW 3/2) kills from 4 only on a critical hit (5), so "likely the BC kill" is overstated |
| G1-4 | Auric shifted away from a 4-hp Lancer | — | N |
| G1-5 | Endless Rage refreshed the walked Battlemaster, which walked again | Endless Rage *"Refresh an ally. (It can be activated again later during this action phase.)"* | V (text) / N |
| G1-6 | Carrier out-and-back | — | N |
| G1-7 | Exemplar left Auric | Protection / Shield Wall are *"nearby"* (1"). | V / N |
| G1-8 | Forfeited initiative at 35-35 | §4.1 the holder *"may contest ... or forfeit"*. Legal. | N |
| G1-9 | Mauler 2.4" move, 1 AP unused | — | N |
| G2-1 | husk_1 (12,-9) free for six rounds | §12. Facts: bot units' nearest approach 11.7" (R1-R2), then 12.5"+ ; In'Gor claimed it in R6 (2.0"). The note "none of my units within 13" until R6" is slightly off: my Boneclaw was 11.5" (R1-R2), my Boar 11.1" (R4-R5). | V / N |
| G2-2 | Parked, one attack in six rounds | — | N |
| G2-3 | Six units clumped vs Cataclysmic Blast | Cataclysmic Blast *"Deal 5 damage to all units within 3 inches of that point."* | V (text) / N |
| G2-4, G2-5 | Lone seeker; out-and-back | — | N |
| G2-6 | Somber Surrender paid by Soul Sacrifice: Griza net +2, Kinship -5 | Somber Surrender *"Deal any amount of damage to an ally you own, up to its health. Another ally recovers health equal to the damage"*; Soul Sacrifice *"deal damage to this unit equal to the spell's cost instead of spending echo"* (cost 3). Arithmetic right. | V (text) / N |
| G2-7 | Declined Last Wail | Last Wail *"you may have it perform an action"* — optional. | N |
| **E1** | Rewrite Destiny does not trigger Ark's Vision | Texts above: Rewrite Destiny is *"Look at the top two cards"*; Ark's Vision fires *"Whenever you look at one or more cards from the top of your deck"*; the FAQ uses Rewrite Destiny as its example of looking, and places the Ark reveal before the triggering effect finishes. Facts: #91-#93 echo 4 -> 2 (cost 2, no +2), hand 3 -> 2 (no draw), deck 17 -> 17; the top two were Neutralizing Ward (a spell) and Valcarist Priest. | **V. ENGINE DEFECT BY TEXT** |
| **E2** | Ark's Vision always reveals the first card and is not optional | Ark's Vision *"you may reveal one of them"*: optional, and the player picks which. `legacies.lua` reveals `data.cards[1]` unconditionally. | **V. ENGINE DEFECT BY TEXT** |
| **E3** | Jinx's discard prompt lists the Ravenous Swarm that is still resolving | Jinx *"When this unit is defeated, each opponent discards a card."* GR §7.3: *"1. Declare spell and spend echo ... 8. Place spell on owner's discard pile."*; RB p15 *"When a spell's cost is paid and the spell is played, resolve it ... 3. The spell is resolved and placed on its owner's discard pile."*; GR §20 *"Play: Actively use a card (usually spend echo, reveal from hand)."* No text names the zone a spell occupies between play and step 8. Facts: #140-#143 player2 hand `[Heartstab Blast, Entrap the Mind, Ravenous Swarm, Spirit Shaman]` (one Swarm; it is the card being cast) and echo 16 unchanged through the jinx prompt; after: hand 2, discard 6 -> 8. | **U-13** (new); engine class UNCLEAR |
| E4 | Bot answers: Hazardous-crossing move listed; absorb declined on a carrier; Death Undone not played | Hazardous is legal to enter; Protection *"may absorb"*; swifts are optional. | N (CONSOLE ONLY / judgement) |
| E5 | "no physical card is bound" beacons | harness | N |
| Checked | Granted attacks did not provoke; Phasing; blocked charges; shift squeeze; Stride; cost-only mastery; carrier -10; empty-deck loss | Owner ruling (granted attacks, but see U-15); Phasing *"prevents the damage"*; §8 LoS blocked by units / tall terrain; §6.5; RB p16 cost only; §11; §10. | V (CORRECT) |
| Guide notes | seat arguments, U() prefixes, pick(n) crossing Hazardous | tooling | N |

## play7/V

| # | Claim | Rule / quote | Verdict |
|---|---|---|---|
| G1-1 | R3 no punish of my isolated Prowler_11; Shaman / Kar could walk and attack without a charge | Woe-Caster RNG 4, SPD 7; Kar SPD 6, charge rim reach 12 + 1 = 13 (S128). Move 1 AP + attack 1 AP (§6.2-6.3). | V (rules) / N |
| G1-2 | Shaman parked in the open | — | N |
| G1-3 | Carriers fled; Gorehorn_2 walked through Hazardous | Hazardous *"entering"*. | V / N |
| G1-4 | 9-cost initiative bid bought nothing; Kar could not act first anyway | Frenzied *"must be activated before allies you own without Frenzied"* — true while Gorehorn_2 was refreshed. Facts: Gorehorn_2 was the first bot activation of R5 (#117). | V / N |
| G1-5 | Lone Uncaged in the centre | — | N |
| Did well | Kar at 0.91" rim from the dropped husk contested my claim | §12 *"No enemies are nearby the husk (within 1")"*. | V |
| **E1** | Frenzied Gorehorns only walked with my units 11-16" away | Frenzied text + FAQ above: if not engaged it *"must charge an enemy if able"*; "able" = a legal charge by GR §6.4 (LoS at declaration, rim <= 2x8 + reach = 17", path in the traced trajectory). Activation order was respected every round (no non-Frenzied bot unit exhausted before them). Facts, with the tester's centre block (x -4..4, z -3..3) as the only terrain known: R3 Gorehorn_3 (#51) every centre line to an enemy crosses the block -> consistent. R4 Gorehorn_2 (#86): lines run past husk_5 (0.2,4.4), the Researcher (4.2,4.9), Kar and DaA -> plausibly no clear path. **Two candidates:** R3 Gorehorn_2 at (8.7,4.2) (#59, after Brutal Outburst killed the Uncaged at activation start) vs Prowler_11 at (-3.6,5.6), 12.4" centre, line clear of the block and of the listed units; R5 Gorehorn_2 at (6.6,-3.2) (#117) vs Prowler_6 at (-4.0,-5.0), 10.7" centre, line passes 0.6" below the block's edge. | V (the rule: a refused charge must be impossible, not merely poor) / facts **UNCLEAR** — the two positions need an engine probe (`Movement` charge check) on the real terrain |
| **E2** | A dropped husk has radius 0.55" vs 0.4" for a placed one | RB p17 / GR §11 *"Place a husk centered on the unit's previous position"* — the same game piece as a placed husk; FAQ p14 *"Are husks obstacles? A: Yes."* No text gives a size; nothing makes a dropped husk different. Engine: `Endgame.husk_radius` reads the standee's measured base when the husk has a guid, else the 0.4" fallback; live the model measures 1.18" across (0.59", phase_3m §9). | Rule: same husk. **CONSOLE ONLY** (headless guid-less husks fall back to 0.4"), but it changes headless contest results: Kar's 0.91" rim would be 1.06" with 0.4" |
| E3 | My seat's policy cast swifts and then asked me for the target | console | N (CONSOLE ONLY) |
| E4 | ans() offered no charge; raw destination accepted | console (S117 limit) | N (CONSOLE ONLY) |
| **G2-1** | R3 the bot declined Andravon's Protection on Retribution's lethal 3 to its 3-hp relic carrier, with 3 cards in hand | Andravon's Protection text above: *"a source"* (GR §20 Source: *"any game component"*), so spell damage counts; Retribution *"deal that same amount of damage back to the attacker"* = 3, fully preventable. Result 3 (cost) + 10 (§11 relic loss). Facts: Crossbowman 8 -> 4 (#66) -> 3 (#67), gone by #68 with p1 mastery 10 -> 0 and p2 20 -> 23; bot hand 3. | V; facts support |
| G2-2 | Sigrith, Commander_2, Priests idle; no heal of the 5/8 Priest | Heal 3 *"An ally nearby or within RNG"*, owner ruling reach max(1", RNG) — Sigrith RNG 0 -> nearby only; Aura of Fortitude *"other allies within 6 inches"*. | V (rules) / N |
| G2-3 | Carrier sent to block | Tempest Scepter *"Range +6"* (FAQ p8 erratum); §12 engagement denies the claim. | V / N |
| G2-4 | Commander_3 lone, not within 1" of h1, Battle Cry / Inspire wasted | Battle Cry 6"; Inspire 2 *"other allies within 6 inches"*. | V / N |
| G2-5 | Herald alone | — | N |
| Checked | Kill = unit cost; carrier -10; Shield Wall from Great Shield; Regeneration; Fang; Adrenaline Rush on a non-active ally; relic dominance with the Scepter back in the deck | RB p16; §11; Great Shield erratum *"Shield Wall 1: While other allies are nearby, they get +1[DEF]"*; RB p17 *"If any player has all the relics from the battlefield equipped to allies, the game ends"* (the Scepter was not on the battlefield). | V (CORRECT) |

## UNCLEAR questions for the owner (new this round)

- **U-13** Jinx (*"each opponent discards a card"*) fires while a spell is resolving. Is the resolving spell still
  a card in hand that may be discarded? Reading A: no — once *"the spell is played"* it has left the hand (GR §20
  "Play ... reveal from hand"), so it cannot be the Jinx discard (the engine lists it today). Reading B: the rules
  name only its final zone (*"placed on its owner's discard pile"*), so until then it is still in hand and may be
  discarded.
- **U-14** Nimble (*"can move without provoking retaliation"*): does it cover the movement of a **charge**?
  Reading A: no — the charge is its own provoking action (GR §6.6 lists "Charge action" apart from "Move action").
  Reading B: yes — a charge's step 4 is a move, and Nimble names moving, not the Move action. The engine follows A.
- **U-15** Does the owner ruling "granted attacks do not provoke" hold for an **engaged granted ranged attack**
  (Battle Cry / Valorous Command), given FAQ p11 *"Can units make ranged attacks while engaged? A: Yes, provoking
  retaliation."* and FAQ p29 (an engaged unit's Overwatch ranged shot provokes, applied S125), and "FAQ is above my
  rulings"? Reading A: it provokes (FAQ). Reading B: it does not (the granted-attack ruling). It matters once T-E1
  is fixed and the engine offers that shot.

## Facts in the notes the records contradict or qualify

- U G1-3: "In R3 the third attack was likely the BC kill (+6)": the BC had 4 hp; a Skirmisher hit deals 3, so the
  third attack kills only on a critical hit.
- U G2-1: "none of my units within 13" of husk_1 until R6": my Boneclaw was 11.5" (R1-R2), my Boar 11.1" (R4-R5).
  The point (the bot never went there) stands: its nearest was 11.7" in R1-R2, 12.5"+ after.
- U G1-1: Rogarth activated after my Priest's move, so the target distance is 10.2" (from (-7.5,-5.5)), not from
  the Priest's earlier spot; the Dash-only reach depends on base sizes.
- V E1: two Gorehorn walks (R3 #59-#60, R5 #117) had an enemy inside 17" with a centre line clear of the reported
  centre block; the notes' "no LoS through the centre block" does not cover them.
- No other number in the notes conflicts with the records checked (T G1-1 / G1-3 / G1-5, U G1-2 / E1 / E3,
  V G1-4 / G2-1).

## game_rules.md vs card text

- No new conflicts. The CARD_DB Entrap the Mind text is the pre-erratum one; the FAQ p5 erratum governs (already
  applied S121).
