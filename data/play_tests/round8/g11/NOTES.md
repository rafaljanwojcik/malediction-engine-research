# g11 notes (pilot opus, p1 Griza vs Hard Vorendal, seed 7111)

## Bot mistakes

1. R1: Vorendal (14.1,10.5) did not take husk_3 (14,2, 8.5" away) but walked toward the centre (9.8,8.5);
   husk_3 stayed open a round (archer claimed it in R2).
2. R2: Vorendal cast Dark Bindings on my rear carrier Greed_7 (12" behind my line, nothing to do that round) --
   2 echo spent for nothing, then walked alone to (0.5,5.3), 7" ahead of his Corpses.
3. R3 (biggest): Vorendal, refreshed and fully able to wait, made two plain moves to (-8.5,3.0), ending 1.6" rim
   from my Greed_9 / Custodian / Wronged and 8" from Griza, with no ally within 10" (corpses at (-3.2,3) and
   (-2,7.7) only arrived afterwards). Exhausted, so Undying Will's Persist could not fire. Four of my units
   reached him; he died the same round (18 HP -> 0): 10 mastery to me. Better: stay at >11" rim from my
   units, or charge the bait Greed_9 (at least an attack), or move with the corpses.
```
map R3 before my strike: r=Vorendal (-8.5,3.0); C=Greed_9 (-8,0); D=Wronged (-11.3,-1.2); A=Griza (-8.5,-5.5)
```
4. R3: archer (husk_3 carrier) walked from (12.9,3.2) to (4.7,1.6), into the centre, toward my army.

5. R4: redeployed Vorendal at (-0.9,2.5) on Boosting (SPD 7, 15" charge), then with my bait units in reach walked
   AWAY to (6.5,2.6) without attacking: a 10-echo seeker activation spent on nothing. Same in R5 (moved to 11.5,2.6).
6. R4: the archer (husk_3 carrier) shot Greed_9 twice and so exhausted itself (no Persist) in the middle of the
   board; R5 it shot again from (4.7,1.6) instead of retreating; R6 it shifted to (10.3,3.9), still only 7" from my
   Custodian, and died to one hit (4 HP). Carrier never pulled back behind the line: -10 for them = the game.
7. R4: Dead-at-Arms (husk_1 carrier) walked to (-0.9,9.6) and ended exhausted in front; then R5 ran home -- the
   piece oscillated without purpose.
8. R4-R5: Stitched Corpses parked inside 6" of my Revalis Penitent (Noxious Fumes 2): corpse_2 at 1 HP had to
   activate and died to the fumes (+2 for me); corpse_3 walked into fume range and next to my Wronged.
9. R5/R6: the bot held 16-26 echo unspent and deployed only one 3-echo archer in R6 (corner), and bid Death's Call
   (5) for an initiative it did nothing with.
10. Initiative R6: Vorendal Onslaught killed Custodian_13 (5) but left husk_5 (archer's drop) to be blocked by my
    Custodian_10; the game was already over (40 reached when the archer died).

## My own mistakes
- R5: moved Custodian_13 adjacent to the archer BEFORE charging Custodian_10, so Cust_13 blocked Cust_10's
  charge line; the archer survived at 4 HP for a round. Charge first, then fill in with moves.
- R4: Greed_9 used as bait in the archer/Disciple lane and was shot down (+3 to them, Jinx made them discard).

## Rule doubts
- Spirit Master: the two SM attacks rolled as "graze 3" against Vorendal; used Griza's POW 5/3 as expected.
- Spirit Master needs LoE from Griza to the Spirit (tall centre terrain refused it at rim 5.5"); "No valid targets"
  until Griza moved.
- Killing a carrier gave me only the unit cost (+3) and took 10 from the owner (RB p16/p17); I first assumed +10.
- Noxious Fumes on a 1-HP Persist unit: it died at its own activation (it is already exhausted, so Persist cannot
  exhaust it). Engine agrees with my reading.
- Console: attack lines print damage before Resistance (corpse "damage=4" took 3).

Result: player1 (me) wins on mastery 40-18, round 6.
