# Play-test Q: two hand-played games vs Hard (snapshot snap_s11)

Coordinates are (x, z); my corner in game 1 was (-15,-15), the bot's (+15,+15).
"Rim" = rim-to-rim distance (the engine's convention). Base radii read from
`Movement.base_radius_of`: Knight / Crossbow / Shade / Corpse 0.59, Sigrith / Revenant /
Commander / Morrida 0.89, Fleshripper 1.18, husk 0.55.

## Game 1 -- me player1 Sigrith, bot player2 Morrida:hard, seed 6101

**Result: I won 49-20 in round 5 (mastery).** The bot did not make a single attack in
five rounds (0 attack rolls in the whole log; my units took damage only from my own
Fleshripper kill's Death Throes).

Board: Starcast Halls (Arcane) pieces at (0,0), (-10,-6), (-12,6), (-4,10); Astarian
Pathways (Boosting) at (6,-10), (12,4), (4,12), (-4,-12). Husks husk_4 (-14,2),
husk_2 (-9,12), husk_1 (9,-12), husk_3 (14,-2).

Setup: both bid 2 (tie), bot won the roll and took deployment zone, I got initiative.
The bot never bid for initiative (passed rounds 2-5), so I kept initiative all game and
deferred / went first as I liked.

### Attackers per round (bot units that made any attack)

| Round | Bot attackers | Bot activations | What the bot did instead |
|---|---|---|---|
| 1 | 0 | 3 | all three walked to the centre, Dead-at-Arms alone furthest forward at (1.9,3.9) |
| 2 | 0 | 5 | gathered at the centre; Dead-at-Arms walked back east and claimed husk_3 |
| 3 | 0 | 6 | Fleshripper walked into my reach and stopped; archer prayed twice + Duplicate; Corpse idle; Morrida Necromancy |
| 4 | 0 | 8 | Fleshripper #2 walked away from its engaged partner; Corpse/Shade idle; Telekinesis Shade onto husk_2; two late claims |
| 5 | 0 | 5 | retreats east; Morrida Necromancy, then died standing still |

**First contact: never by the bot.** I made first contact in round 3 (Revenant charge on
the Fleshripper that had walked in). The block never arrived anywhere together: it
gathered at the centre in rounds 1-2 and then sat there, 9-13" from my block.

### Bot mistakes, game 1

G1-1. **No attack in five rounds, with attacks available** (rounds 3-5). Play judgement +
rules 6.3/6.4. Examples, all checked against positions:
- R3, Fleshripper (-7.7,4.4) after my Revenant charged it: the bot had Archer, Morrida
  left that activation; nothing struck back. R4 the engaged Fleshripper never got to act
  (the bot activated Fleshripper #2 first and moved it AWAY to (0.3,2.4)), and it died.
- R4, Umberland Shade engaged with my Knight (Shade 2 hp, Knight adjacent): activation
  ended with no action. A melee attack provokes nothing (6.6: only move / charge / ranged
  provoke) and was free. Then Telekinesis moved it anyway.
- R4, Stitched Corpse (-4.3,4.7), 5 hp: ended its activation with no action although my
  Revenant was at rim 3.9 (charge range 2x3 = 6). Same Corpse also idled in R3 (tethered
  Persist, no move, no attack).
- R4 Morrida from (1.9,-2.7): moved twice to (2.6,3.6) instead of move + shot (RNG 8,
  my Revenant (-9.5,3.1) was about rim 5 after one 6" move).
  Sure: high (the counts are from the log; individual "could have" lines medium).

G1-2. **Seeker parked in my shooting reach, exhausted, for two rounds, and killed for 10**
(R4-R5). Morrida stood at (2.6,3.6) at the end of R4 and in R5 used her activation on
Necromancy (raising an archer that arrived exhausted) without moving. Two Crossbowmen
moved 6 and shot (rim 7.0 / 7.6, RNG 8), then Battle Cry granted two more shots (granted
attacks don't provoke) -- 14 damage, Morrida dead, +10 mastery to me (rule 11: cost 10).
That kill took me from 29 to 39 and the claim to 49. A strong player keeps the Seeker
behind the block or out of 6+8" of enemy shooters once the enemy has more activations
left (I had 6 vs 0 after the bot's last activation). Play judgement; sure: high.

G1-3. **Activation count ignored: the bot spent its last activations early and left me 4-6
free activations at the end of R4 and R5.** R5: after the bot's Fleshripper (its last) I
had 6 activations with no response possible; that is what killed Morrida. The bot cannot
change the count, but it can avoid ending the round with its Seeker and relic carriers
inside the reach of the units still to act. Play judgement; sure: medium-high.

G1-4. **Fed units one at a time / stopped short in my reach.** R3 Fleshripper #1 walked to
(-7.7,4.4), rim 2.1 from my Revenant and 6" from my block, and ended there without
attacking; the rest of the block stayed 3-8" behind it. It took 18 damage over R3-R4 and
died (6 mastery to me), and its Death Throes (4 to units within 3", card text) hit the
bot's own Archer, both Corpses and the Shade. Play judgement; sure: high.

G1-5. **Out-and-back / pointless moves.** Dead-at-Arms #2: R1 (10.2,12.6)->(1.9,3.9)
(alone, furthest forward), R2 back to (12.5,-1.3) for husk_3, R3 back to the centre
(2.6,5.5), R4 to (1.5,0.6), R5 back to (5.9,6.5) carrying a relic. Dead-at-Arms (necro)
R5: three moves in one activation (two moves + Dash, legal: Boots of Celerity "Dash:
free move") (9,-10.4)->(7.6,-2.5)->(4.9,2.3)->(7.7,2.6): the last leg walks back east
2.8". Fleshripper #2 R4 (-5.9,6.2)->(0.3,2.4) away from the fight, R5 to (1.1,10.5) with
no target. Play judgement; sure: medium (the R5 back-leg is a clear out-and-back).

G1-6. **Husk race: bot gave me husk_4 for free and only took the two it could walk to
uncontested; its late claims were good.** R2: no bot unit went toward husk_4 / husk_2.
R4: Telekinesis on the Shade to (-7.36,12.0) next to husk_2 plus the necro Dead-at-Arms
walking to husk_1 with the last activation = two claims (+20). That was the bot's best
moment. Rule 12; sure: high (it is a "did well" item too).

G1-7. **Initiative never bid** (R2-R5, rule 4.1). With me deferring every round the bot
always activated first into my larger activation pool. Bidding a cheap card once (it held
4-6 cards) would have let it choose order. Play judgement; sure: medium.

G1-8. **Echo / cards:** R5 the bot deployed nothing with 12 echo and ended the game with
12 echo and 4 cards unused. Archer equipped Sacred Prayerbook (Inspire 2, Pray 4) and then
spent both AP on Pray (second Pray capped by "up to 4 echo per activation") while my
Revenant was in its range (rim ~5.3). Play judgement; sure: medium.

### What it did well (game 1)
- Telekinesis to put a unit on a husk and a planned last-activation claimer (R4): +20.
- Duplicate on Fleshripper (a free 6-cost unit) and two Necromancies: card value was good.
- Kept units out of my charge range in R1-R2.

### Engine items (game 1) -- none confirmed
- Q-E1 (question). Morrida's R3 Necromancy raised a Dead-at-Arms although no Dead-at-Arms
  had died. The bot's Corpse had just used Soul Tethering naming "Dead-at-Arms (Persist)",
  which presumably discarded that card from hand, so the discard pile held it. Necromancy
  text: "Choose a basic Fallen unit from your discard pile." If Soul Tethering discards
  the named card, this is legal. Not verified -- question only.
- Console note (not engine): `ans()` never lists charges for my seat even when legal;
  `send({action="charge", destination={x,1.1,z}})` works. `chg()` therefore fails; Battle
  Cry is also missing from `ans()` once (send `{action="skill", skill_name="Battle Cry"}`).
- My own error, not the bot's: I walked a relic-carrying Knight to husk_2 in R3; it could
  not claim ("unit already has a relic", rule 2.4: max 1 relic).

## Game 2 -- me player2 Griza, bot player1 Auric:hard, seed 6102

**Result: I lost 33-41 in round 6 (mastery).** Bot mastery: 30 from three claims (husk_1 R1,
husk_3 R2, husk_4 R3), +5 Penitent, +3 Tragedy of Greed, +3 Kinship. Mine: 10 claim (husk_2
R1), +4 helmet/gauntlets the bot destroyed itself (Caldera's Fist), +4 Mauler, +4 Twinblades,
+9 Rogarth. Auric ended at 7/20 hp engaged in my block.

Board: all Astarian Pathways (Boosting, "+2 SPD to actions while on it") at (0,0), (6,-10),
(-12,-4), (12,4), (-6,12), (4,12), (-6,-12), (-12,6). Husks husk_4 (-12,1), husk_2 (-9,-12),
husk_1 (9,12), husk_3 (12,1). I won the setup bid (tie, roll) and took corner 4 (-15,-15);
bot corner 1 (+15,+15). I played passive R1-R3 as briefed (stayed in the corner, took only
husk_2, which needed no move), then fought from R4.

Guide errors I hit (not the bot's): `go()` after `C.buf={}` loses the bot's log lines -- I
lost two bot activations' text that way and reconstructed them from `show()`; positions on
`U()` are arrays (`pos[1]`, `pos[3]`), not `.x/.z`.

### Attackers per round (bot units that attacked)

| Round | Attackers | Target(s) | Notes |
|---|---|---|---|
| 1 | 0 | - | Auric walked alone to (9.5,6.9); Twinblades sat on husk_1 and claimed |
| 2 | 0 | - | Auric alone to (-1.3,3.1); Exemplar+Twinblades#1 to the centre; Twinblades#2 claims husk_3 |
| 3 | 0 | - | Auric alone to (-9,-3), 7.6" from my block; Exemplar claims husk_4; Twinblades#1 zig-zags away |
| 4 | 2 (Auric, Mauler) | Penitent (killed), Tragedy | **first contact: the Seeker alone**, Mauler only via Valorous Command + Wild Strike; Rogarth, TB#3 idle/parked |
| 5 | 3 (Auric, Mauler, TB#3) | Tragedy, Kinship | Rogarth walked to rim ~2" of Kinship15 and stopped; relic carriers walked away |
| 6 | 2 (Rogarth, Auric) | Greed (killed), Kinship16 (killed) | Battlemaster idle 3.6" from 6-hp Tragedy; both Exemplars and both relic Twinblades never attacked |

Passive-phase answer: the bot did NOT close in as a group by R3. It won the claim race
instead (30 vs 10 by end of R3) and parked its block at the centre 10-13" from me; only the
Seeker advanced every round. When contact came (R4) it was the Seeker first and alone.

### Bot mistakes, game 2

G2-1. **Seeker made first contact alone, into six enemy units (R4).** Auric moved
(-9,-3)->(-8.7,-9.4) into my corner block (Tragedy, Penitent, Custodian, Kinship, Epher,
Griza all within 3") and attacked; no other bot unit attacked that round except through
Valorous Command. The brief's own design says "a Seeker that charges only to win or where
nothing reaches it". Auric then stayed engaged R4-R6, took 13 damage (to 7/20) and would have
died to a slightly better roll (Seeker kill = 10 + items, rule 11). It paid off only because
Caldera's Fist turned a crit graze into a kill. Play judgement; sure: high (it happened);
medium that it was wrong in outcome terms.

G2-2. **Idle / parked activations with attacks available, at 38-41 mastery when any kill won
the game.** R6 Astaris Battlemaster (fresh, 6 cost) at (-6.6,-7.3) ended its activation with
no action; my Tragedy of the Wronged (6 hp, cost 7) stood 3.6" away -- a charge (range 10 = 2x SPD 5)
that hits (needs 8+ vs DEF 11) takes it to 2, leaving it for the two Exemplars that acted
after (they walked instead); any kill at that point won the game (bot needed 2 mastery). R5 Rogarth
(SPD 8 + Dash) moved to (-6.0,-10.1), rim about 2" from Kinship15, and did not attack.
R4 Twinblades#3 at (-11.2,-3.4) ended with no action. Rule 6.4 (charge within 2x SPD) /
play judgement; sure: high.

G2-3. **Onslaught not used when engaged (R5).** Twinblades#3, already engaged with my Kinship15
(10 hp), made two 1-AP attacks (hit, hit: 3+3) instead of Onslaught ("This unit performs up
to three separate melee attacks", 2 AP) -- the same 2 AP for one attack fewer. A third hit (3)
would have left the Kinship at 1, not dead, so the cost was ~2.4 expected damage, not a kill.
Card text cited; sure: high (that it is strictly worse); impact small.

G2-4. **Relic carriers spent the whole fight walking away.** Twinblades#1 (Reaper's Edge +
Feral Gauntlets), Twinblades#2 (Fang of the Damned) and Exemplar (Everlasting Heart + Ring of
Vitality) made zero attacks in six rounds. Examples: TB#1 R3 (-3.5,4.6)->(-1.4,8.7)->(3.5,2.4)
(out-and-back), R6 (-3.3,-5)->(2.6,-12.8); TB#2 R4 (-7.5,-2.4)->(-7.5,5.6)->(-0.2,2.5), R6 to
(8.6,-4.7); Exemplar#9 R6 moved away again. Guarding a carrier (each loss is -10, rule 11) is
reasonable, but two Onslaught skirmishers with SPD 8 were the bot's best damage and were
never joined to the fight. Play judgement; sure: medium.

G2-5. **The block never joined the Seeker; units fed one or two per round** (R4: Auric +
Mauler; R5: Auric, Mauler, TB#3; R6: Rogarth, Auric), while 4-6 other bot units parked within
reach. Play judgement; sure: high.

G2-6. Echo hoarding: the bot ended R5 with 16 and R6 with 19 echo unspent (26 at the start of
R6 deploy) while its deck fell to 4 cards (it would have decked out at the R9 refresh, rule
10 "no cards to draw -> loses"). Play judgement; sure: medium.

### What it did well (game 2)
- Won the claim race cleanly while I was passive: three husks by R3, each with the unit
  already on or next to the husk (Twinblades sitting on husk_1 R1 without moving).
- Caldera's Fist used twice to destroy its own item for +2 damage exactly when that made a
  kill (Penitent 3 hp, Kinship16 7 hp). Net +1 each time after my +2 item mastery (rule 11:
  destroying your own item gives the opponent its cost).
- Initiative bids R5 and R6 with a 4-cost card (Cabra Mauler) beat my 3 and 2.
- Valorous Command to let the engaged Seeker strike in another unit's activation.

### Engine items / questions (game 2)
- Q-E2 (question). **Phasing vs a critical graze.** Phasing: "Whenever a graze is scored
  against this unit, it prevents the damage." R5: my Custodian's Distract turned Auric's hit
  on Tragedy of the Wronged into a critical graze ("that hit becomes a critical graze") and
  Tragedy lost 1 hp (10 -> 9); a normal graze on the same unit was prevented earlier ("Phasing
  ... prevents the graze damage (3 -> 0)"). Rules 6.3 list Critical Graze as its own result.
  Is a critical graze "a graze" for Phasing? Repro: g2 log round 5, Auric's first attack.
- Q-E3 (question, low confidence). R4 Auric moved (-9.0,-3.0)->(-8.668,-9.379) in ONE move =
  6.39" with SPD 5. Legal only if Auric was "on" the Boosting piece at (-12,-4) (rule 9.2: any
  part of the base inside the flat area; Auric radius 0.89 reaches x=-9.89, and the map cell
  at (-10,-3) is the piece's tall part). Worth a `Terrain` check of whether a base touching a
  tall segment counts as "on".
- Console (not engine): the initiative holder's forfeit was logged as "a face-down bid"
  before the reveal (R3), then "[revealed] generic forfeit".

## Cross-game summary
- Bot attacks: game 1 = 0 in 5 rounds; game 2 = 0 in R1-R3, then 2 / 3 / 2 units per round.
- The block never arrived together in either game. Game 1: gathered at the centre and
  stayed. Game 2: the Seeker went in alone, the rest parked or walked carriers away.
- Strongest bot skill: end-of-round claims (game 1 +20 in R4 incl. Telekinesis onto a husk;
  game 2 +30 by R3).
