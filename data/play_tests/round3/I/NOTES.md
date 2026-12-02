# Play-test round 3, helper I

## Game 1: me Thundersteps (p1, corner 15,-15) vs Hard Liena / Kar-Mamok (p2, corner -15,15), seed 221

Board: 8 Hazardous-3 pieces (Noxious Fleshgardens); husks (14,2) [mine side], (9,12), (-14,-2), (-9,-12).
Setup bid tie (2 v 2), bot won roll, took deployment zone; I had R1 initiative.

### Round 1
- Bot deploy: Kar-Mamok + Seal of the Nexi, Uncaged Experiment, Arcane Sentinel, all in home corner (-11..-14, 10..13).
  Sentinel in the home corner: RNG 10 covers no husk (nearest husk (-14,-2) is 13.5" away) -> rule 14 (not yet changed, known).
- I deferred. Uncaged Experiment (Single Minded) ran 15" alone (-10.5,12.9)->(3.5,12.3), 5.5" short of husk_1 (9,12),
  ended alone. Not a claim this round; sets up a R2 claim. Lone runner, 15" from its friends (rule 1/21); OK as a
  compelled cheap claim runner if R2 claim works. Count: lone commit (cheap) 1.
- Sentinel activated 2nd and ended at once: no enemy could enter 10", so a harmless waiting move (rule 6 GOOD).
- Kar-Mamok: one 3.5" move (-13.3,11.4)->(-13.5,7.9) toward husk_4, ended with 1 AP unused. Husk_4 out of reach this
  round anyway; a half move = short move (rule 21 fine, but wasted AP). Short move 1.
- My Boneclaw claimed husk_3 (14,2) uncontested (bot had nothing in reach). Me 10 - 0.
- R2 initiative: bot (without initiative) passed the bid; nothing at stake for it in R2 first activation? Its Uncaged
  claim on husk_1 depends on not being charged first -- arguable.

### Round 2 (me 13 - 0 after)
- Bot deploy: Paxos Gorehorn (Frenzied) at (3.5,10.1), next to the Uncaged. Forced charge 16": it charged
  Thundersteps (7.3,-4.6) 15" away, alone, onto my Seeker + a Totem + Berserker 3.6" away (rule 1, 4). Compelled unit:
  the fault is the DEPLOYMENT (unit_roles: place it where the forced charge is worth it) -- deployment not yet changed.
  It hit for 4, then died to my Boneclaw. Lone commit 2 (cheap, compelled). Bot -3.
- Uncaged Experiment (5 left after walking INTO Hazardous 3 at (7.7,13.2)): ONE move (3.5,12.3)->(7.7,13.2), then
  ended with 1 AP + its free Single-Minded move unused; it ended 1.8" from husk_1 (9,12) centre. Self-harm: it took 3
  from Hazardous for a spot it could have reached around the hazard (rule 19). It did set up a claim (my Berserker then
  moved within 1" of the husk to contest it -> no claim).
- Arcane Sentinel activated and ended again (nothing in 10"): harmless waiting move.
- **Kar-Mamok idle activation: ended without moving at (-13.5,7.9).** husk_4 (-14,-2) is 10" away = two moves, no
  unit of mine within 20" of it. A free uncontested claim (+10) missed (step-4 "always take a claim you cannot
  contest" did NOT fire). Missed claim 1 (big). Possibly king-stricter / Shielded-hold logic over-applied (passivity).
- R3 initiative: bot passed the bid again (echo 8, hand 5) though my Berserker stands 3.3" from its 5-hp Uncaged
  next to the husk; going first would let it save / use it (rule 7, 10). Odd bid 1.
- CONSOLE TRAP: at `relentless_surge`, `send({action="spell", card_name="Thunderous Devastation"})` was taken as the
  DISCARD answer: my Devastation was discarded for a 3" hop. `pl("decline")` returned "no label decline" although the
  label reads "generic decline". Console artefact, not the bot.
- Charge on the Uncaged from (9,3.5) not offered (LoS through husk_1 at (9,12) presumably) -- engine-plausible.

### Round 3 (me 26 - 0 after)
- Bot deploy (echo 8): a 2nd Arcane Sentinel, home corner (-13.6,5.8). Husk_4 (-14,-2) is 7.8" from it -- inside RNG
  10, so it at least covers that husk (partly role-correct, rule 14). Kept 4 echo, 6 cards; cast nothing all game so far
  (rule 25, known).
- I went first; my reinforced Boneclaw killed the 5-hp Uncaged on husk_1 (+3) and stood on the husk.
- **Both Sentinels activated early and ended** (sentinel_3 2nd activation, sentinel_10 3rd), each with nothing in 10".
  This EXHAUSTED both, so Overwatch was off for the rest of the round: I then walked Thundersteps 12" and the Berserker
  16" across the open middle (to (-3.5,-4.7) and (-2.5,4.2), the Berserker inside sentinel_10's 10") with no Overwatch
  shot. Rule 6 / unit_roles "hold": a Sentinel must be activated LAST while enemies can still move within 10". The
  "waiting move" logic is using the turrets as tempo fillers and disarming them. Role misuse 2.
- **Kar-Mamok idle again** (end, no move) at (-13.5,7.9). husk_4 still free and uncontested (my nearest unit 10.8"
  away, exhausted). Missed claim 2 (same husk). Kar-Mamok has done 3.5" of movement in 3 rounds. PASSIVITY confirmed.
- I claimed husk_1 with the reinforced Boneclaw (+10). Bot denial: none possible (it had no unit within reach).
- R4 initiative: bot passed again (echo 12, hand 6) while 26-0 down. Rule 22 (behind: complicate) not read. Odd bid 2.
- Console: my `pick(1)` hit "discard Retribution" at relentless_surge twice because the answer order changes when a
  discardable card is in hand (decline is [2] then). Lost both Retributions. My error, but a trap worth a line in the doc.

### Round 4 -- GAME OVER: I won 46-0, relic dominance (all 4 relics), round 4
- Bot deploy (echo 12): Woe-Caster Shaman (6) reinforced at home (-13.7,4.0). Kept 6 echo, 5 cards. No spell all game.
- I deferred to see whether its group would advance. **It did not.** Sentinel_10 shot my Berserker twice (2+4) at
  ~11" -- correct use of a turret (rule 12), and it took my Berserker to 7.
- Woe-Caster: ONE move (-13.7,4.4)->(-14.4,1.6) toward husk_4 (-14,-2), ended 3.6" from the husk centre with 1 AP
  unused -- not within 1", so no claim. A second move would have put it on the husk; my Mauler then could only contest.
  Short move 2 / missed claim 3.
- Sentinel_3 activated and ended (nothing in reach) -- 3rd time it disarmed its own Overwatch before my moves.
- **Kar-Mamok idle a 4th time** (end, no move). Whole game: 3.5" of movement, zero attacks, zero claims, Seeker
  never left the corner while it was 0-26 behind. Rule 22 ("behind: complicate") and rule 23 (count the race) fail
  completely; step-4's "read the score" did not move it.
- Denials missed: I walked Thundersteps to husk_2 (-9,-12) and the Mauler to husk_4 (-14,-2) (2.4" from its
  Woe-Caster, 10" from Kar-Mamok) and claimed BOTH at round end for relic dominance. Bot had Kar-Mamok activating LAST
  (after my Thundersteps reached husk_2), with husk_4 10" away = it could have stood on husk_4 or engaged the Mauler
  after it arrived... (the Mauler moved after Kar-Mamok's activation, so that one was my last-activation edge, rule 9).
  But the Woe-Caster (2nd-to-last bot activation) ended 3.6" from husk_4 instead of on it, which would have denied it.
  Denials missed 2 (husk_2 couldn't be reached; husk_4 could, by the Woe-Caster).
- Hard's advice from MY seat was sharper than its own play: it sent my Thundersteps toward husk_4 to deny and offered
  a charge on the Woe-Caster; for my 7-hp Berserker it offered only moves TOWARD the enemy (-6.4,3.4) (rule 15/7: a
  wounded unit should leave).

### Game 1 tally (bot)
- Lone commits: 2 (Uncaged runner R1, Gorehorn forced charge R2) -- both cheap/compelled, both died for 4 dmg dealt.
- Idle activations: Kar-Mamok 3 of 4 (plus one 3.5" half move); Sentinels 5 "end" activations (3 of them disarmed
  Overwatch while my units were still to move); 
- Short moves: 3 (Kar R1 3.5", Uncaged R2 one move of three, Woe-Caster R4 one move).
- Claims made 0; free claims missed 3 (husk_4 R2, R3 by Kar-Mamok; R4 by the Woe-Caster); denials made 0 (only an
  accidental contest), denials missed 1-2.
- Initiative: passed 3 of 3 bids while behind 0-10 / 0-16 / 0-26 with echo 5-12 (rules 10, 22, 26).
- Spells cast: 0 (hand 5-6 all game).
- Good plays: Sentinel_10 shooting the Berserker in range (R4); R1 Sentinel waiting move (harmless).
- Verdict: the step-2/4 changes made Liena PASSIVE. Its Seeker never moved, its claim runner was Single Minded and
  died alone, and it never tried a claim of its own after R1.

## Game 2: me Vorendal (p1, corner 15,15) vs Hard Sigrith (p2, corner -15,-15), seed 222

Husks (9,-12) [bot side], (14,0) [mine], (-14,0) [bot side], (-9,12). Terrain: Boosting / Concealing, no hazards.
Setup bid tie 2-2, I won the roll, took the zone; bot had initiative and made me deploy first each round.

### Round 1 (bot 10 - me 0)
- Bot deploy: Sigrith, Priest, Revenant, Knight in its corner. Priest PRAYED first while all allies were within 6"
  (rule 8/13 GOOD -- step 3 support-first works).
- Revenant (-12.2,-12.2)->(-2.9,-10.3) 10", then Knight followed to (-4.8,-8.6): a grouped advance toward husk_1
  (rule 1/17 GOOD).
- **Sigrith walked 10" alone to husk_4 (-14,0) and claimed it**: my nearest unit was 25" away, so a claim I could not
  contest -> "take the free claim" fired (GOOD). Free claims made 1.

### Round 2 (10 - 10)
- Bot passed initiative to me / I passed. Bot made me deploy first again (fine).
- Crossbowman reinforced at (-0.8,-10.6); then walked 8" FORWARD alone to (7.4,-10.4), 2.3" from husk_1 centre:
  short of the 1" claim ring (no claim). A shooter used as a lone claim runner (rule 12, 21). Short of the goal.
- Revenant: one 5" move (-2.9,-10.3)->(0.2,-6.4), ended with 1 AP: stops ~9.5" from Vorendal, i.e. at the edge of my
  reach (rule 3 dance -- plausibly GOOD for a Counterattack front that wants to be charged).
- Priest: moved to the group, then Prayed (GOOD). Sigrith (carrier now) walked back from the husk toward its group
  (-13.8,-1.8)->(-9.3,-7.2) (rule 15 GOOD: carrier goes behind its front).
- Knight_8 to (-4.8,-4.6): 5" from Sigrith -- the bodyguard is not within 1" of the king/carrier it should guard
  (unit_roles bodyguard). Role misuse 1.
- I claimed husk_3 with DaA, uncontested (bot had nothing within 18").

### Round 3 (10 - 10)
- Initiative: I bid Shadow Shroud (2); the bot (holder, echo 12) FORFEITED without contesting. Going first was worth
  a husk_1 claim to it (its Crossbowman 2.3" from the husk, my units 11"+ away). Rule 10. Odd bid 3 (both games).
- Bot deploy: **Knight_11 reinforced next to its Crossbowman at (9.2,-10.4), 1.6" from husk_1** -- the reinforce-to-
  claim routine (GOOD). Warfront Commander reinforced at (-5.3,-2.8).
- I deferred. Commander moved to the middle (-3.8,-7.9) and spent Battle Cry on a MOVE for the Priest (low value; no
  ally was in reach of an attack) -- rule 13 commander's order wasted-ish.
- Priest Prayed then stepped back (GOOD). Sigrith: one 2.8" move, 1 AP unused (short move 1).
- Revenant: (0.2,-6.4)->(4.7,-4.3)->(6.4,-8.1): a dog-leg that ended back beside the husk claimers (net 2.5" toward
  husk_1). Guarding the claim = acceptable; the forward-and-back path is a dither (old fault E).
- **Crossbowman: moved 6" FORWARD (7.4,-10.4)->(6.0,-4.7) and shot my DaA from there (graze 3), ending 6.4" from
  Vorendal inside my melee reach** (rule 12: shoot from range then step AWAY; Reload = one shot, so the second AP
  should be the retreat). It also left the husk it was meant to claim. Role misuse 2.
- I punished: Vorendal moved next to it, Brutal Outburst (2) + a hit (6). **Bot declined Andravon's Protection on
  both** (hand 6, echo 12): the second was lethal-looking; preventing 3 would also have given Divine Retribution.
  (Note: the Crossbowman then shows 5/8, not dead -- see engine issues.)
- Knight_8 then charged Vorendal from 10" (graze 2, Aura of Fear -2): a charge onto my Seeker next to its wounded
  shooter -- protective, not alone (Crossbowman and Revenant within 5"). Acceptable.
- **Knight_11, its claimer, was held to the last activation** (rule 9 GOOD in principle), but I bound it with Dark
  Bindings (exhaust a basic) and engaged it with DaA (Dash + Boots), so husk_1 was denied. The bot could not have
  foreseen the spell, but it had left the claim to ONE unit with my DaA 13" away and a free Dash (rule 24).
- Free Hard advice from MY seat this round: charge Knight_11 at the husk to deny (GOOD deny logic), and retreat the
  7-hp DaA carrier (GOOD king logic).

### Round 4 (after: me 8 - bot 33)
- Bot deploy: Herald of Salvation + Great Shield reinforced at (7.2,-10.1) beside husk_1 and its Knight -- a 2nd
  claimer on the contested husk, Protection 3 for the Knight (GOOD). Spent to echo 1.
- I went first: Death's Call (3 to every non-Fallen) + Vorendal Onslaught killed Knight_8 and the Crossbowman (+8).
  **Bot declined Andravon's Protection 12 times in a row** (Death's Call hits, the two lethal Onslaught hits) with 5
  cards and 9 echo; Divine Retribution unused. Rule 24/25.
- Commander again spent Battle Cry on a Priest MOVE ((-5.2,-6.9)->(-6.3,-1.5)), then the Priest walked 12" to husk_2
  (-9,12) and claimed it: an uncontested free claim, my nearest unit 17" away (GOOD, "take what cannot be contested").
- Sigrith healed itself + the Priest, stayed back (rule 13/15 GOOD).
- Revenant attacked my cheap Corpse that pinned it (fine). Knight_11 attacked my DaA carrier.
- **Herald, last bot activation: flew in, killed my 3-hp DaA carrier (me -10, bot +3) and ended within 1" of husk_1,
  claiming it** (+10) -- a likely kill on a carrier taken + a claim: GOOD (rule 4, 15 for the opponent). Husk from the
  carrier dropped at (10.4,-9.0) (fixed: not at (0,0) any more).
- My errors: chained `pick(1) ... fin()` activated and ENDED my DaA by accident (it lost its Persist/last-move role);
  my Disciple could only contest one of the two husks.

### Round 5 -- GAME OVER: bot won 48-8, relic dominance, round 5
- Bot deploy: Crossbowman (+Great Shield -- an item meant for a Knight's Shield Wall, on a shooter) and a 2nd
  Commander at (11.9,-9.4)/(12.4,-11.7), both next to husk_5: claimers for the last husk (GOOD), odd item.
- Commander_17: two Battle Cries -> granted attacks for Revenant (on Vorendal) and Knight (on my 1-hp Disciple):
  correct commander use this time (rule 13 GOOD).
- Andravon's Protection finally used: fully prevented my Corpse's attack and Divine Retribution killed the Corpse
  (GOOD combo), and again on a Disciple shot.
- At 35-38 (rule 22 "ahead: protect"): Sigrith, the 18-hp carrier king, walked 9" FORWARD to (0.9,-8.7) toward the
  fight; the Priest carrier walked back to its group (GOOD). Herald (carrier) waited ("end") beside the husk -- a
  correct hold.
- Knight_11 (2 hp) killed my 1-hp Disciple that was contesting husk_5, then stepped onto husk_5 and claimed it: 4/4
  relics = relic dominance. Clean finish (rule 9, 20 GOOD).
- Hard's advice from MY seat when 8-33 behind: retreat Vorendal (10.2,3.0) -- the opposite of rule 22 "behind:
  complicate".

### Game 2 tally (bot)
- Lone commits: 1-2 (Crossbowman walking alone to husk_1 R2 and forward into my reach R3). No lone charges by
  melee units; the Knight_8 charge on Vorendal R3 was next to two allies.
- Claims made 4 (husk_4 R1 Sigrith, husk_2 R4 Priest, husk_1 R4 Herald, husk_5 R5 Knight), 3 of them uncontestable
  free claims; claim missed 1 (R3 husk_1, my Dark Bindings + DaA; partly unforeseeable).
- Denials: it removed my contester twice by kills (DaA R4, Disciple R5) -- GOOD.
- Support: Priest prayed 3 times while allies were near, Sigrith healed, Commander gave 2 good + 2 wasted Battle Cries.
- Initiative: forfeited R3 when its claim depended on going first (odd bid).
- Reactions: Andravon's Protection declined ~15 times incl. lethal hits on a 3-cost shooter, then used twice in R5.
- Short moves: Sigrith 2.8" R3, Revenant one 5" move R2 (plausibly a deliberate edge-of-reach stop).
- The bot won mainly by reinforcing claimers onto husks (G strength, unchanged) and by taking free claims.

## Engine / console issues (not bot flaws)
1. CONSOLE: at `relentless_surge`, `send({action="spell", card_name=X})` is taken as the DISCARD choice (X discarded).
2. CONSOLE: `pl("decline")` -> "no label decline" though the label is "generic decline"; `send("decline")` at an
   action_choose_action re-prompts ("no branch handles this answer"). The answer list order at relentless_surge
   changes ([1] discard when a card is in hand, else [1] decline): `pick(1)` is a trap.
3. g2 R3: Vorendal's Onslaught/attack on the 6-hp Crossbowman (after Brutal Outburst 2) read "hit, damage=6" but the
   Crossbowman showed 5/8 afterwards (8-2-6 should be 0). Unexplained (Protection absorb not logged?). Then Death's
   Call took it to 2 and Onslaught killed it.
4. g2 R4: Death's Call (a damage-dealing spell cast in Vorendal's activation) did NOT offer Dreadful Command, while
   Brutal Outburst and Forced March did. Maybe a ruling (Seeker's activation? the card hits all), worth a check.
5. g1 R3/R4: reinforced unit positions differ from the answered position (my Mauler placed at "(-5.873,-4.101)" by
   the Hard answer shows at (-2.6,-6.9); Arcane Sentinel_10 asked at (-14.1,10.1) appears at (-13.6,5.8)). Either the
   placement door re-projects silently or the log prints the pre-projection point.
6. Relic table-check spam ("no physical card is bound") on every claim -- headless artefact.
7. g1: hard's hard-placement answers sometimes offered a spot that then failed ("would overlap ...", "base not fully
   inside deployment zone"), i.e. `ans()` lists points the commit door refuses.
