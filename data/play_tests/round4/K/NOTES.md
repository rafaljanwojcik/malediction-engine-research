# Play-test K: two hand-played games against the Hard bot (snapshot snap_s6)

Results
- G1: me = player1 Sigrith, bot = player2 Thundersteps:hard, seed 4101. **I won 52-20 in round 7** (mastery).
- G2: me = player2 In'Gor, bot = player1 Morrida:hard, seed 4102. **I won 44-29 in round 7** (mastery). The bot led 20-0
  after round 2 and 29-26 during round 7. I was 3 cards from decking out.

Coordinates are (x,z) in inches. My corner was (-15,-15) in G1 and (15,-15) in G2. The bot's `[OPP]` log lines are
quoted from the console. "Sure" means I would stake the verdict on it; "likely" means a strong player would almost
always do the other thing; "maybe" means it depends on things I could not see.

---------------------------------------------------------------------------------------------------------------
## Game 1: Sigrith (me) vs Thundersteps:hard, seed 4101

Terrain: Hazardous 3 at (0,0), (-4,-12), (8,-10), (-12,-6); Boosting at (10,6), (-12,4), (-4,12), (13,-4).
Husks: (-12,9), (-2,14), (2,-14), (12,-9). Bot corner (15,15).

### R1
- What it did well: deployed 24/25 echo (Thundersteps, Raider, 2 Maulers). Mauler_4 discarded Retribution for a
  Relentless Surge hop and reached husk (-2,14), then claimed it at the end of R1 (+10).
- Thundersteps went to (10.5,3.4), on Boosting terrain. Raider went to (10.2,-4.3), toward husk (12,-9).

### R2: MISTAKE 1, the Seeker charges alone through Hazardous terrain (sure)
Board before the charge:
  me: Knight_6 (0,-8.2), Sigrith (-5.6,-6.2), Commander (-3,-8.6), Knight_7 (-7.2,-5), Crossbow (-7,-8)
  bot: Thundersteps (10.5,3.4), Mauler_3 (2.7,9.4), Mauler_4 (-0.3,13.4), Raider (10.2,-4.3), Totem (4,7.5)
- `[OPP] charge deployed_knight_of_astaris_6 {destination={1.2,-6.9}}`, then "Thundersteps crosses Noxious
  Fleshgardens -- Hazardous 3". The 20-HP Seeker paid 3 HP to dive alone into a 5-unit block. It dealt 9 (Brutal
  Charge +2); I prevented 3.
- No follow-up. Both Maulers then walked to the far corner around husk (-12,9). The Raider walked to husk (12,-9).
  By the end of R2 I had Thundersteps on 7 HP, surrounded by Knight_6, Knight_7, Sigrith and the Commander.
- R3: the bot bid Retribution (3) for initiative to save it. I outbid with Valcarist Priest (4) and Sigrith Smite
  killed it with the first activation. 10 mastery to me, and it set the bot's tempo back by 10 echo.
- A strong player would have held Thundersteps outside my 10-12" reach until the Maulers and Raider could arrive in
  the same round, which is what the deck plan in unit_roles.md says ("a charging wave that arrives together").
  Failing that, it would not path through Hazardous terrain.
- R2: Totem used Pray (+3 echo) as a cheap first activation. That was good.

### R3: MISTAKE 2, double move into contact with no attack (sure)
- The Bloodfrenzy Berserker was deployed at (-8.5,6.6). `[OPP] move (-6.9,-1.3)`, then `move (-2.3,-5.1)`, then
  `end`. It walked 16" into my block (engaged with Sigrith and the Commander) and did not attack. A charge costs the
  same 2 AP and adds +2 POW and Knockback 5. I took it from 16 to 9 HP that round.
- Raider (relic carrier, 12 HP): ran 18" to (2.4,-11.2) next to my Knight_6 at husk (2,-14). That denied my claim,
  which was correct, but it then sat alone inside my block. Mixed: the denial was right, the exposure was the cost.
- R3 end: Mauler_3 claimed husk (-12,9). Bot 30-10 with 3 of 4 relics; one claim from both win conditions.
- R3/R4: the Totem passed several times with no Pray, because no ally was within 6". That is a deliberate pass, fine.

### R4: MISTAKES 3 and 4, wrong target and dithering (sure)
- The Berserker (9 HP), adjacent to my Revenant (DEF 12), Commander (13) and Sigrith (15), cast Hunter's Sense and then
  Wild Strike TWICE on **Sigrith, DEF 15, at -2 ACC** (needs 14+). The Revenant needed 11+. It did 2+6 to the
  hardest target on the board.
- Mauler_4 dithered: `move (-3.5,7.9)`, then `move (-7.5,8.6)`, then `end`. Net 0.7". A wasted activation while the
  game was decided at husk (2,-14).
- The bot needed only husk (2,-14) to win outright (relic dominance and 40). Thundersteps (redeployed at the Totem)
  moved away east. Nothing contested my claim after the Raider fled at 4 HP (shift and move to (13.9,-13.5); good
  self-preservation). I claimed: 27-30.

### R5: MISTAKE 5, the game-ending claim is ignored for 4 activations (sure, the biggest one)
Board after my first activation:
  me: Herald (12.5,-13.4) adjacent to the NEW husk (13.9,-13.5) left by the Raider I killed. Score 33-20, so a claim
  makes 43 and ends the game.
  bot (all unactivated): Thundersteps (11.7,0.2), Muq'Tovor (10.1,-2.2), Mauler_4 (-7.5,8.6), Mauler_3 (-6.9,10.4),
  Totem.
- Mauler_4 `move (-1.5,9.1)`, then `move (3.4,5.7)` (walked to the Totem).
- Thundersteps `move (13.6,-2.7)`, then `move (7.9,-2.0)`, then `end`. It **dithered**: toward the husk, then back,
  net 3.8" west, no contest.
- Totem Pray x2; Mauler_3 walked to the Totem.
- Only the last unit, Muq'Tovor, went in (through Hazardous 3 again) and engaged the Herald, which saved the game for
  one round.
- The bid on this round was also poor: the bot was the holder and bid Unstoppable Rush (4) against my Valcarist (4).
  A tie goes to the challenger, so it lost both the card and initiative.

### R6/R7: idle activations, wasted bids
- R6: Muq'Tovor (adjacent to my Knight_7 on 8 HP and to the Herald) `end`, with no attack. Rend's second hit would
  have killed the knight (+5 mastery). Mauler_18 `end`; Farsight Ambusher `end` (it was deployed R6 and never fired
  in two rounds). (sure)
- R6: the Tarok Beast charged alone through Hazardous 3 for a graze. (likely a mistake)
- R6: Thundersteps `move` and `attack` on the Revenant instead of a charge (2 AP either way; it lost +2 POW). My full
  prevention then triggered Divine Retribution for 4 back. (likely)
- R7: the bot bid Bloodfrenzy Berserker (7) for initiative, then spent the first activation on Muq'Tovor `end`
  (regenerate only). Sigrith Smite killed Muq'Tovor (42), and then it shifted everyone away. (sure)
- What it did well in G1: the R1 Surge claim; Pray as a pass; the Raider's denial and its escape at 4 HP; Muq'Tovor's
  last-ditch block; Consume Carcass cast as a quickened swift during MY activation to heal.

---------------------------------------------------------------------------------------------------------------
## Game 2: In'Gor (me, player2) vs Morrida:hard, seed 4102

Terrain: Arcane (Starcast Halls, an obstacle footprint) at (0,0), (-10,-6), (6,12), (12,6); Hazardous 3 at (10,-6),
(-10,6), (0,-12), (-2,10). Husks: (-14,-2), (-9,-12), (9,12), (14,2). Bot corner (-15,15).

### MISTAKE 6, units end moves inside Hazardous terrain, again and again (sure, systemic)
- R1: Dead-at-Arms `move (-14.0,6.0)` "crosses Noxious Fleshgardens -- Hazardous 3", then `move (-10.7,8.8)`. Net
  2.7" with a reversal. It ENDED inside the hazard and lost 3 more at the start of R2 ("starts its activation on
  Noxious Fleshgardens"): 10 down to 4 HP before contact.
- R1: Deadeye Archer_4 `move (-14.2,5.4)`, then `move (-10.8,10.0)` "enters ... Hazardous 3". Same reversal pattern,
  and it also started R2 inside the hazard: 8 down to 2 HP.
- R6 and R7: Archer_3 (relic) moved into the hazard at (-12,3.8) to contest a husk (the contest was right), and it
  lost 3 more at the start of R7.
- In total the bot took about 15 HP from its own hazard moves in G2. The pattern is "manoeuvre" moving away and then
  back through, or into, a hazard. The piloted seat's own ranked answers show the same bias: Hard proposed moving my
  In'Gor to (12.66,-5.15), and `try` reports `haz 3 3` there.

### R1-R3: claims (good) and dithers
- Good: Archer_3 claimed husk (-14,-2) and the Shade (deployed R2 at the husk) claimed (-9,-12). The bot was 20-0
  after R2 while I mis-routed around the hazards.
- R1/R2: Morrida (the Seeker) walked alone toward husk (9,12) and stopped 7" short. In R2 she used one move and ended
  when 12" would have reached the husk. (likely a mistake)
- R2: Stitched Corpse `move (3.1,6.0)`, then `move (2.7,9.0)`, net 0.6": a dither. (sure)
- R3: Archer_3 (relic) `move (-8.3,-2.2)`, then `move (-12.6,2.0)`: a dither. (sure)
- R3: Archer_4 on 2 HP walked 12" to (4.1,5.7), inside my reach, and did not shoot. I killed it next round. (sure)
- R3: Sacred Prayerbook (3 echo, Pray 4) was equipped on Dead-at-Arms with 4 HP. I killed it in R4 for 6 mastery
  (unit plus item) and cut the echo engine. unit_roles.md says the Prayerbook belongs on Morrida. (likely)

### R4: double move into contact with no attack, again (sure)
- Fleshripper_12 `move (9.0,0.3)`, then `move (10.5,0.7)`, then `end`. It engaged my relic Spirit Shaman (12 HP,
  DEF 10) and did not attack. A charge was available. It charged correctly in R5, which shows it can.
- The Duplicate copy of a Fleshripper was placed next to my area. That was fine.
- R4: the Shade (relic, 10 HP) attacked my Raptor twice and hit. That was fine.

### R5: MISTAKE 7, suicide by activation (sure)
- The Shade (relic carrier) was on 2 HP and engaged with my Bloodfeast Raptor (Dire 3: an engaged enemy suffers 3
  when it activates). The bot activated it: `[OPP] action_select_unit -> activate deployed_umberland_shade_9`, then
  "Carrier ... left play (defeat)". It killed its own relic carrier: bot 27 to 17, me +3.
- A strong player never activates that unit. Leaving it unactivated keeps the relic.
- R5 good: Morrida shot my husk contester twice and killed it (Death Throes then hurt her own reinforcements). Then
  Fleshripper_12 and the Duplicate charged my shamans and killed my relic Shaman (10 back to the bot). That was the
  bot's best round: punishing, focused, relic-aware.
- R5: Dead-at-Arms and Shade_16 were reinforced right next to my Fleshripper, inside its Death Throes 4 radius, so my
  Fleshripper's death hit both. Maybe a mistake (it was contesting husk (9,12)).
- R5: Archer_3 (relic) took Dire 3, then shifted away with no attack. That was OK.

### R6/R7
- R6: Dead-at-Arms_17 moved 12" and ended near my Raptor with no attack (the same "move, move, end" pattern). Later it
  moved through Hazardous 3 to engage my Boneclaw, which was a correct contest of the husk.
- R6/R7: the Duplicate Fleshripper `end` twice while sitting on husk (12.7,-2.3). Holding the husk was defensible.
- R7 initiative: the bot bid Spell Plunder (3) and I forfeited. Fine.
- R7: Morrida, with my Soulwhisperer standing on husk (9,12) (a free +10 for me), shot my Berserker instead of moving
  6.4" to contest. Archer_23, the last activation with me on 34 (a claim meant 44 and the game), shot a Soulwhisperer
  instead of contesting. I had partly body-blocked the east approach, so this one is "likely", not "sure".
- R7: Thrice Murdered (8 cost) was deployed into engagement with my Berserker and died to my shooting before it ever
  activated. The bot ordered its activations so that its 8-cost hitter acted last. (maybe)

---------------------------------------------------------------------------------------------------------------
## Engine and console findings (with reproduction steps)

1. **Entrap the Mind had no effect.** Possible engine bug, possibly a console limitation; I have not settled which.
   G2 seed 4102, R7. Activate `deployed_soulwhisperer_21`, then
   `send({action='spell', card_name='Entrap the Mind'})` and `send({target_id='deployed_deadeye_archer_3'})`. The
   archer was EXHAUSTED. Echo was paid (22 to 19), the card left my hand and `channel_played=true`, but no control
   prompt appeared. Afterwards `State.units.deployed_deadeye_archer_3.owner == 'player1'`,
   `_entrapped_true_owner == nil` and `granted_actions == {}`. So `Legacies.resolve_entrap_the_mind` either never ran
   or returned early (`targets[1]` nil?), or the grant was consumed silently. Worth a spec with an exhausted target.
2. **Chaotic Impulse offers "play" and then refuses it.** Minor; arguably correct by the rules, but inconsistent.
   G2 R5. The active Cursehost Boar casts Gift of Flesh on ITSELF. Chaotic Impulse reveals Cataclysmic Blast and
   offers `play`. I picked play, and the engine printed "[Chaotic Impulse] Cataclysmic Blast cannot be played (the
   activation ended) -- discarded". It should either not offer play for a channel when the active unit died, or let
   it resolve before the activation ends.
3. **Counterattack did not fire on a crit.** Maybe; it may have been the bot declining. G1 R4. A Battle-Cry-granted
   free attack crit (`crit_hit`) on a Boneclaw Raider with Vengeance and Retribution (Counterattack) produced no
   retaliation offer. `hit_against` in templates.lua accepts crit_hit, so check whether granted or free attacks emit
   `on_attack_resolved` for the defender's Counterattack.
4. **Cosmetic:** a graze against Phasing prints "damage=1" while 0 is applied (G2 R5, Boar vs Umberland Shade).
5. **Harness noise:** every relic claim and relic carrier death prints "no physical card is bound ... Move it under the
   unit by hand" or "orphaned", plus `[Bot] table check ... desync`. This is expected headless, but it is a lot of
   noise.
6. **Console:** `dist(a,b)` errors on a husk id ("arithmetic on nil 'bx'").

No illegal move was accepted. Damage arithmetic matched the rules everywhere I checked, including Brutal Charge +2,
Rites +X, Smite +5 on a graze, Phasing and Persist.

---------------------------------------------------------------------------------------------------------------
## What the bot did well
- Claims: an R1 Surge claim (G1), and three relics in three rounds in both games.
- Pray and Totem passes as tempo. The Raider's denial of my claim (G1 R3). Low-HP carriers fleeing (Raider at 4 HP).
- Muq'Tovor's last-ditch block of a game-ending claim. A quickened Consume Carcass heal during my turn.
- G2 R5-R6: focused fire on my husk contester and then my relic Shaman (two good kills).
- Archer_3 contesting my Boneclaw's claim in R6 (correct, even though it paid for the hazard).

## Verdict
Neither too passive nor reckless across the board. It is **incoherent**: it is passive exactly when it must act
(game-ending claims ignored, adjacent kills skipped with "end", a whole round of walks and Pray while a claim decides
the game) and reckless exactly when it should wait (a lone Seeker charge through a hazard, "move, move, end" into
contact, activating a 2-HP carrier into Dire, ending moves on Hazardous terrain). The group attack plan did not show:
both games had the first contact made by one unit, with the rest walking elsewhere. "Manoeuvre" mostly reads as
dithers (out and back, net under 1-4").
