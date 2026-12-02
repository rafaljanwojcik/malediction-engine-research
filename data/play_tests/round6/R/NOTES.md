# Play-test notes — tester R (snapshot snap_s11, Hard bot)

Both games played to the end through `scripts/play_console` (server + c.py from the snapshot). Coordinates are (x, z), with
the 30"x30" board running from -15 to 15. The board is the same in both games (terrain does not depend on the seed): a
Starcast Halls (Arcane) piece at the centre with tall bits, a Hazardous piece at (10,-6), a Hazardous piece at (-10,6) and
so on.

## Results
| Game | Me | Bot (Hard) | Seed | Result |
|---|---|---|---|---|
| 1 | player1 Polinore | player2 Thundersteps | 6201 | **WIN 40–20, round 5** (mastery) |
| 2 | player2 Londriel | player1 In'Gor | 6202 | **WIN 43–24, round 7** (mastery) |

## Attackers per round (bot units that dealt damage to my units, by attack or spell)
| Round | Game 1 (Thundersteps) | Game 2 (In'Gor) |
|---|---|---|
| R1 | 0 | 0 |
| R2 | 0 | 1 (In'Gor: Cataclysmic Blast spell, 5 dmg to 2 Artillerists; no attacks) |
| R3 | 0 | 1 (In'Gor alone: 2 ranged shots on Londriel, 16→6) |
| R4 | 0 | 0 (6 bot units in a block at x 4–13, none attacked) |
| R5 | 0 | 2 on one target: Soulwhisperer (a granted shot via In'Gor's Adrenaline Rush, plus 2 shots) and Raptor (charge), all on my relic carrier Lancer (15→3) |
| R6 | — | 2 on one target: Berserker_17 (2 melee) and Soulwhisperer (shots) on Art_7, killed |
| R7 | — | 2 on different targets (Soulwhisperer shots; Fleshripper charged the Shieldmage) |

**First contact:** Game 1: **never**. The bot made zero attacks in 5 rounds. Game 2: R3, by one unit (its Seeker). The first
round where 2 or more units struck the same target was R5.

## Game 1 log (bot = Thundersteps, Primal Blood)
- R1: Muq'Tovor (relic-less, 18 hp, Regeneration 3, Rend 5) used Relentless Surge, a discard and two moves to go alone to
  the centre (0.9,3.7). Thundersteps moved only 2.6" with its first move, then 8", and ended at (-13.8,0.9), **2.88"
  centre-to-centre from husk_4**: no claim in R1 (it claimed only in R2). It had 16" of movement (Winged Sandals) and used
  10.6".
- R2: Tarok Beast was deployed next to Muq at the centre. I shot it 10→2 and killed it with Polinore. Tarok's only move was a
  2" step behind the centre terrain, while my Weaver at 12" was within its 20" charge. Muq went back to husk_1, Thundersteps
  went to husk_4, and both claimed: 20–2.
- R3: **Muq (now carrying Helm of Wrath) left husk_1 and walked 12" to the centre (-0.4,3.1), alone**, then stood exhausted
  in range of 3 of my shooters (shot 18→8). Thundersteps (carrier) retreated to its corner (-13.7,13). The Ambusher
  (rng 12) double-moved to (-1.3,6.3) without a shot. Nobody contested: my Gargoyle claimed husk_3 and my Bahig'udjin
  claimed husk_2 (+20, 22–20). Muq could have stood at husk_3 instead (9.7" from husk_1).
- R4: The bot passed the initiative bid while behind. Mauler was reinforced at the centre. I killed the Ambusher (Twin
  Flames x2 via Dual Spell + Runefold, then a shot) and the Mauler before it activated. Muq retreated behind terrain
  (good). Thundersteps swapped Everkeep Reliquary for Reaper's Edge and moved, with no attack. 32–20.
- R5: The bot passed the initiative bid again (20–32). Tarok and Boneclaw Raider were reinforced at the centre and both died
  before activating (Twin Flames x2, a shot, Liastrum Discharge, a shot). **Thundersteps at (-3,12) had my Weaver_4 (10 hp)
  9.6" away and the Shieldmage 9.5" away, inside its 16" flying charge, and retreated to (-9.8,9.7).** Muq retreated
  (-5.4,7.4)→(-6.9,13.2)→(-5.4,13.4) (the second move was 1.5", pointless). Final score 40–20.

## Game 2 log (bot = In'Gor, Primal Blood + Legion)
- R1: Cursehost Boar went alone to the centre. Boneclaw Raider (Dash, 3 moves) moved 2.0", 5.4" and 5.9" and **ended 3.8" from
  husk_3: no claim in R1**. I claimed husk_4 with the Lancer (Everlasting Heart). 10–0.
- R2: The bot deployed nothing. I killed the Boar at range. In'Gor cast Cataclysmic Blast on my two Artillerists (8→3 each),
  a good play, then walked to (9.9,2.5) without reaching husk_3. The Raider claimed husk_3. 12–10.
- R3: Raptor (spd 10, flying, charge 20) was deployed. It cast Chaotic Bargain, moved 2.6" and made no attack. In'Gor
  double-shot Londriel 16→6 (good). The Raider (carrier) retreated 3".
- R4: The bot bid for initiative with Spirit Shaman (4); I won with Gateway Guardian (9). It deployed Berserker, Boar and
  Shaman, which made a tight 6-unit block at x 7–13. **Berserker_10: (7,-2.1)→(1.9,1.6), within about 3" of my Lancer and Art_6,
  then back to (4.5,3.0), with no attack (out-and-back, a charge available).** In'Gor moved 3.6" and ended with 1 AP unused.
  The Raptor moved (9.2,-1.2)→(6.8,6.3)→(8.7,6.9): the second move went back east, and it made no attack. I killed the Boar
  (Death Throes hit 3 of their own units). 14–10.
- R5: In'Gor's Adrenaline Rush gave the Soulwhisperer a shot on the Lancer. Soulwhisperer x2 and the Raptor's charge left
  the Lancer at 3, healed to 5: a good focus on my carrier. **Berserker_10 (9.5" from the 5-hp Lancer, charge 16) then
  walked to its corner (8,12) instead of finishing it.** I killed the Raptor (16→0) with Londriel (a crit), the Priest and an
  Artillerist. The Raider (carrier) went to the board edge, its third move 0.7". 22–10.
- R6: The Shaman was killed. Berserker_17 (deployed engaged with Art_7) and the Soulwhisperer killed Art_7 (good: 2 units on
  1 target). In'Gor: (10.6,9.5)→(9.6,7.8)→(9.3,2.2), no attack. I claimed husk_2 (Tempest Scepter). 36–14. The bot passed
  initiative while 22 behind.
- R7: I killed Berserker_17 (14→0) → 43. Raider_21 walked through Hazardous (−3) to claim husk_1 (hazard priced, fine).
  Final score 43–24.

## Bot mistakes (ranked)
1. **G1 R5 (also R3–R4): its Seeker idles while it is losing and has targets in reach. Play judgement, high confidence.**
   Thundersteps, Hard's main threat (Berserk, Cleave, Devastate, Winged Sandals: Flying + Speed 2 → 16" charge), retreated
   with my 10-hp Weaver 9.6" away and the bot behind 20–38. It ended the game with 20/20 hp and zero attacks. The brief's
   "Seeker charges only to win or where nothing reaches it" was met only in the narrow sense: at 20–38 a charge was the only
   way to win, and my exhausted units could hardly have punished it.
2. **G2 R4 Berserker_10 out-and-back with a charge available; G2 R5 Berserker_10 skips the kill on my 5-hp relic carrier.
   Play judgement plus §11 (the owner loses 10 on a carrier kill; the killer gains the unit's cost). High confidence.** In
   R4 it moved within about 3" of my Lancer and Art_6, then 2.6" back, with no attack. In R5 it walked to its corner while
   my Lancer (Everlasting Heart) sat at 5/15, engaged with the Raptor: a 15-point swing left on the table.
3. **G1 R3: a lone relic carrier walks into the open; claims given away. Rule §12 (a claim needs no enemy within 1" of the
   husk), high confidence.** Muq (Helm of Wrath) left husk_1 and walked 12" to the centre, alone in my firing lanes (18→8).
   Moving to husk_3 (9.7" away) would have denied my Gargoyle's claim. Both my claims (husk_3, husk_2) went uncontested,
   +20 for me in one round.
4. **G1 R1 and G2 R1: R1 claims missed by inches. Rule §12 (within 1" of the husk), medium-high confidence.** Thundersteps
   ended 2.88" (centre to centre) from husk_4 with 5.4" of movement unused. In G2 the Raider (Dash, 3 moves) ended 3.8"
   from husk_3. Both opened with a short (2–2.6") first move. The claims came a round late.
5. **Reinforcing into the kill zone while passing every initiative bid it was behind on (G1 R4–R5; G2 R6–R7). Play
   judgement, medium confidence.** In G1, Mauler, Tarok and Raider were each placed at the centre in my range and **died before
   activating**, because I kept initiative (rule §4.1: whoever has initiative chooses who activates first) and shot first.
   The bot bid only once (G2 R4).

Other, smaller:
- G1 R3, the Ambusher: a 12" double move into my range with no shot (no target was reachable that turn, but it ended in the
  open and died next round before acting).
- G2 R3–R4, the Raptor (charge 20): two rounds without an attack, with a reversed second move in R4. In'Gor R4 ended with
  1 AP unused.
- G2 R5–R7, the relic carrier Raider: tiny 0.7" moves and one-move activations at the edge. Safe, but idle all game.
- Pointless second moves: G1 R5 Muq (1.5"); G1 R1 Thundersteps' 2.6" first move.

## What it did well
- Hiding behind tall terrain: G1 Muq (Polinore could not target it in R5) and G2 the whole block behind the Starcast Halls
  (my Shieldmage and Battlecaster had no line of sight for two rounds). Carriers retreated when hurt.
- G2: Cataclysmic Blast on two clustered Artillerists; In'Gor double-shot my Seeker; Adrenaline Rush lent the
  Soulwhisperer a shot; R5–R6 put 2 units on one target (my carrier, then an Artillerist, killed). The quickened Consume
  Carcass (G1) healed Muq in reaction.
- G2 R7: priced the Hazardous crossing and took the claim. Good deploy-time reinforcement engaged with my Art_7 (R6).

## Engine items
- **E1 (likely a bug; for the referee): Protection does nothing while the protector is exhausted.**
  `lua/effects/templates.lua` `_create_protection_handler`: `if not protector or protector.exhausted then return end`.
  The card text (Akhenzan Shieldmage's Protection 1) is "Once per activation, this unit may absorb damage that would be dealt
  to a nearby ally. Damage exceeding this unit's health is dealt to the original target." It has no refreshed / exhausted
  condition, and §15 Protection adds none. Repro: G2, seed 6202, R5. While the Shieldmage (-2.6,-1.0) was still refreshed, a
  granted shot on my Lancer (-1,1) raised `damage_absorb`. After the Shieldmage had activated, the Soulwhisperer's two hits
  on the same Lancer, same positions, raised none. It affects the bot's Protection units too.
- **E2 (question): Chaotic Impulse discards revealed channels.** The legacy text is "Whenever a defeated unit enters your
  discard pile, reveal the top card of your deck. If it is a spell, you may play it. Otherwise, discard it." The engine
  printed "[Chaotic Impulse] Heartstab Blast / Gift of Flesh / Adrenaline Rush (x2) cannot be played (not your unit's
  activation) -- discarded" whenever my kills triggered it during my activations (G2 R4, R5, R6, R7). Is §7.1 (a channel only
  during your own ally's activation) meant to beat §14.3 (card text overrides) here? If so, it is correct.
- Not bugs (checked): (1) In G1 each Runefold cast drew a card. That is Molech's Augury on the Runefold Gauntlet legacy
  (reveal the top card; draw it if it is a spell). (2) Heal 2 healing 2 is correct: SKILL_DB keys the levels [2]/[3].

## Notes on the guide (play_console.md)
- `pick(n)` on a listed move **can cross Hazardous without warning**. My Bahig'udjin took 3 damage in G1 R3. The guide says
  "prefer pick(n) for a listed move"; it should add that only `mv` checks for Hazardous.
- The `sk()` output lists level texts in array order, so a skill keyed [2]/[3] (Heal) reads as if level 2 = "recovers 3".
  Check `SKILL_DB` before judging a level.
- Charges never appeared in `ans()` for my units in G2; `send({action='charge', target_id=...})` is refused ("no branch").
  A raw charge needs a destination; the guide could show the shape.

## Does the block arrive together?
G1: no block ever arrived. Units trickled to the centre one at a time and died before acting. G2: a tight 6-unit block
formed by R4, but it struck as a group only in R5–R6, and only with 2 units at a time.
