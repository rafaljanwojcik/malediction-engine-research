# play5/N -- two hand-played games vs the Hard bot (snapshot snap_s8)

Limits: headless console, 1" text map; my own swift reactions were answered by my seat's bot policy
(it played Shield of Andravos for me once); no replay. Positions are (x, z), my corner (15,-15).

## Game 1 -- me player1 Sigrith vs Thundersteps:hard, seed 5101. RESULT: WIN 41-20, round 5 (mastery)

Flow: R1 bot claims husk_4 with Thundersteps (TS); R2 Mauler_4 claims husk_1; R3 Mauler_2 claims husk_2
(bot 30-2). R4 I kill Mauler_3 and TS (TS sat in the middle of my army for a whole round), claim husk_3
and the TS husk_5 (39-20). R5 I kill the redeployed Tarok Beast -> 41-20.

### Bot mistakes (game 1)
1. R4, Farsight Ambusher (6.2,8.1), rng 12 + Pinpoint, ENDED ITS ACTIVATION WITH NO ACTION while my
   Armored Revenant sat at 3/12 hp, 9.35" away, LoS clear (checked with Movement.has_los_to_base);
   also clear LoS to Sigrith 7.2" and Commander_11 8.9". A hit (9+ on d20) kills the Revenant (6 mastery).
   R5 the same Ambusher idled again (targets Knight 5", Sigrith). Strong player: shoot. Sure: high.
2. R3, Thundersteps (Seeker + relic carrier, 20 hp) charged Commander_7 and ENDED AT (5.9,-1.4) INSIDE
   my army (C7 adjacent, Sigrith 5", Revenant 5", crossbow/priest 5-8"), with its group 7-10" away.
   I had initiative and went first in R4: 5 of my units hit it, it died (-10 for bot, +13 me) -- the
   swing that decided the game. Strong player: hit-and-stay-out, or don't take a 5-dmg graze charge
   that leaves the seeker exposed. Sure: high.
3. R3, Tarok Beast walked alone into my line (6.2,-2.6) and cast Unstoppable Rush (4 echo, unique) on
   ITSELF for one granted attack on the def-14 Revenant (graze 1), then ENDED WITH 1 AP UNUSED. I
   prevented the 1 dmg (Andravon) -> Divine Retribution -> Beast dead same round. Wasted card + unit
   + idle AP. Sure: high.
4. R5, Cabra Mauler_4 (relic carrier) moved (-0.6,11.5)->(4.8,9.1)->(1.8,9.7): OUT-AND-BACK in one
   activation, no attack, on the round the bot was losing 20-41 and needed to kill a relic carrier.
   Also R2 it went (0.2,6.2)->(5.9,8.1)->(7.8,10.5) fine, R3 (7.8,10.5)->(9.4,7.9)->(5.1,3.7) and ended
   2.9" from Sigrith without attacking. Sure: high (R5 move), medium (R3).
5. R3-R4, Mauler_2 (relic carrier, Helm of Wrath) walked INTO the Hazardous terrain around husk_2
   (-9,-12) to claim it (3 dmg), then STARTED ITS NEXT ACTIVATION ON IT (3 more). Hazard avoidance
   exists but did not stop it ending on the piece. The claim was fine; standing on the hazard was not.
   Sure: high.
6. No block. The bot never arrived together: R1-R2 its 3 Maulers + TS went to 4 different places
   (husk_4, husk_1, husk_2, centre); first contact R3 was the Beast alone, then Mauler_3 alone, then
   TS alone, each on its own activation. Nothing looked like a gather-at-a-staging-point-then-go. In
   the bot's defence, it scored 30 mastery from three uncontested claims while I was slow. Sure: high
   (no simultaneous arrival), the "staging point" itself I cannot see.
7. R5 endgame (bot 20, me 41 = I win at end of round unless I lose a relic carrier): it had TS +
   Mauler_4 left; neither went for my carriers (C7 11 hp / C11 12 hp); TS hit the Knight. A desperate
   all-in on a carrier was the only out. Sure: medium (C7 was guarded by the Knight).
8. Hand management: bot emptied its hand by R3 (hand 0: Retribution x2 discarded to Relentless Surge
   for 3" hops in R1-R2, Hunter's Sense, Unstoppable Rush, Consume Carcass x2), then passed every
   initiative bid and never got initiative. I held initiative all game and went first in the two key
   rounds. Sure: medium (Surge discards for a 3" hop on R1 are low value).

### Bot did well (game 1)
- Fast early claims: husk_4 R1, husk_1 R2, husk_2 R3, all uncontested -> 30-2 lead.
- Consume Carcass used as a quickened heal right after I killed a unit (twice).
- Mauler_4 (relic carrier) retreated out of reach in R4 instead of feeding me a second carrier.
- Mauler_3 engaged my Commander on husk_3, blocking my claim for a round.

### Engine items (game 1)
- KNOWN (already in snap_s8 docs/progress/phase_3l.md:323 and docs/reference/unit_roles.md:602):
  Sigrith's Heal (RNG 0) reaches allies 6" away. lua/effects/skills.lua:793-795 `if range <= 0 then
  range = def.range_fallback or 6`. Card text: "An ally nearby or within RNG (range stat of the unit)".
  Repro: activate Sigrith with an ally 6" away, send({action='skill', skill_name='Heal'}) -> the ally is
  in valid_targets though Movement.is_within(sigrith, ally, 1) is false.
- QUESTION (not a rule bug): my seat's ans() list did not offer a legal charge (Sigrith -> Tarok Beast,
  3.7" away, R5); send({action='charge', destination={6.7,1.1,2.9}}) worked. If Hard's own charge
  generator misses these for its units too, it under-charges.
- Cosmetic: the console's suggested moves for my seat (bot policy) twice routed through Hazardous
  terrain (Sigrith R2, Commander_7 R3, each 3 dmg) -- the ranked list is not hazard-filtered.

## Game 2 -- me player2 In'Gor vs Morrida:hard (player1), seed 5102. RESULT: WIN 41-25, round 6 (mastery)

Board: Hazardous 3 at (0,0),(-4,-12),(8,-10),(-12,-4); Arcane (Starcast Halls, tall footprint) at (10,6),(-10,6),
(0,12),(12,-3). Husks (-2,14),(-12,9),(12,-9),(2,-14). Bot corner (15,15), mine (-15,-15).
Flow: R1 I claim husk_3 (2,-14) with a Boneclaw Raider (10-0). R2 bot claims husk_4 with Dead-at-Arms_2 (10-10).
R3 bot units arrive at my husk_2; R4 I kill both Dead-at-Arms incl. the relic carrier DaA_2 (bot 10->0), the bot
kills my relic Raider_5 (me 13->3, bot +6); I kill Archer_8, Archer_12, claim the DaA_2 husk with In'Gor (32-13).
R6 Morrida's Neutralizing Ward cancels my Cataclysmic Blast, I still kill Shade_3 (+Prayerbook) and Shade_15 -> 41.

### Bot mistakes (game 2)
1. R1, husk_4 (-2,14) uncontested, three bot units ended next to it and NONE in claim range: Shade (1.1,14.3)
   3.1" centre-to-centre (flying, 16" of move available), Dead-at-Arms_1 (1.0,12.2) 3.5", DaA_2 (1.4,9.1).
   Free 10 mastery left on the table for a round. Sure: high.
2. R2, Dead-at-Arms_1 and Deadeye Archer_8 ENDED THEIR ACTIVATIONS WITH NO ACTION while still out of claim range
   of that same uncontested husk (DaA_1 3.5" away: one 2" move claims it). DaA_2 claimed it only at the end of R2.
   Sure: high.
3. Out-and-back in one activation: Morrida R3 (2.0,10.8)->(3.9,5.1)->(6.7,10.1); Shade_3 R2
   (1.1,14.3)->(5.5,12.4)->(3.3,13.5); Shade_3 R3 flew 7" AWAY from the fight to (9.9,10.7) and then spent R4-R5
   Praying for 1-2 echo with the Sacred Prayerbook. Sure: high.
4. The commander (Morrida, rng 8 Curse/Necromancy) and every reinforcement stayed at (4..8, 9..12) from R3 to the
   end while the fight was at x -12..-2: the block "sat at the staging point". R4-R6 Necromancy raised Dead-at-Arms
   at Morrida's feet, 8-10" from any fight; R5 two reinforcements (DaA_14, Shade_15) placed there too. Sure: medium-high.
5. R3 arrival: three units came into my husk_2 area in the same round (DaA_1 to (-5.7,9.2), Fleshripper_9 to
   (-9.7,10.2) ending with 1 AP unused, DaA_2 charging my Raider) -- but Morrida, Archer_8 and the Shade did not, so
   I went first in R4 (won the bid) and picked off both Dead-at-Arms (one the relic carrier). Partial "together".
   Sure: medium.
6. Echo hoarding: R6 the bot deployed nothing with 24 echo and 5 cards (it did keep Neutralizing Ward up, which
   was right, but 20 echo stayed unused). R5 it had 16. Sure: medium.
7. R5, Archer_12 (4 hp, engaged with my Raider, Ranged Only) ended its activation with no action; R4 the same
   archer shot through the free hit. Medium.
8. Bids: the bot challenged initiative three times (Spell Plunder 3, Curse of Lethargy 3, Fleshripper 6) and lost
   each to a higher card; it never bid high enough when it mattered. Low-medium.

### Bot did well (game 2)
- R2 Telekinesis moved my In'Gor 5" off husk_2 to deny the claim; R6 Telekinesis put my Raider_16 INTO its army
  (2.2,12.4) and two Dead-at-Arms killed it. Strong, relic/husk-aware spell use.
- R3 Fleshripper_9 contested husk_2 and held it for three rounds (my claim there never happened).
- R4 focus fire killed my relic Raider (Archer crit + two DaA hits).
- Neutralizing Ward kept for, and spent on, my 4-echo Cataclysmic Blast that would have killed 1 and hurt 4.
- Soul Tethering used (copied Phasing onto a Dead-at-Arms) and Call the Fallen searched every kill.

### Engine items (game 2)
- BUG CANDIDATE: a defeated unit is still a legal target. G2 R5, the bot's Fleshripper_9 killed my Berserker
  (two grazes); my Chaotic Impulse revealed Ravenous Swarm ("Deal 4 damage to an enemy and 2 damage to an ally");
  the ally slot listed deployed_bloodfrenzy_berserker_10 with health 0 (State.units still held it; the bot's 7
  mastery for it was not yet credited). Picking it would dodge the self-damage. Rules (game_rules.md section 11):
  "When a model is removed from the battlefield: It ceases to be a target of any current abilities/effects", and
  Chaotic Impulse fires "Whenever a defeated unit enters your discard pile", i.e. after removal. Repro is
  dice-dependent: get an ally of the In'Gor seat defeated during the opponent's activation with a spell with an
  ally slot on top of the deck; at `action_select_spell_target` for the ally slot, the 0-hp unit is listed. I did
  not pick it (did not test what damage to it does).
- QUESTION (deck fixture, not engine): faction restriction. Morrida's deck plays Telekinesis (Conclave of the
  Spheres); my In'Gor (Primal Blood) deck holds Gift of Flesh, Soulwhisperer, Entrap the Mind, Fleshripper (Legion of
  the Fallen). Rule section 18: "Cards with faction sigils can only be included if your Seeker bears ALL those
  sigils." Unless these seekers have extra sigils the console does not show.
- Fixed since play4: Phasing now prints "prevents the graze damage (2 -> 0)"; dist() on a husk id works.

## Does the block arrive together?
G1: no -- four bot units went to four places; contact was one unit at a time (Beast, Mauler, Thundersteps). G2:
partly -- the block gathered at its husk for two rounds, then three melee units hit my husk area in one round, but
the commander, the shooters and every reinforcement stayed at the staging point for the rest of the game.

## Comparison with play4/K/NOTES.md (previous bot version, same match-ups)
NOTE: the boards are NOT the ones play4 had for these match-ups -- my G1 (Sigrith/Thundersteps) has play4's G2
board and my G2 (In'Gor/Morrida) has play4's G1 board (same terrain/husk coordinates, swapped). Layout is fixed per
seed within a version but changed between versions, so compare with care.
1. Lone Seeker charge through Hazardous terrain -- SEEN AGAIN (lone part): G1 R3 Thundersteps charged into my army
   alone and died next round. The hazard part: not seen.
2. Double move into contact with no attack -- NOT SEEN in that form (no unit ended engaged without attacking);
   near-misses: Mauler_4 G1 R3 ended 2.9" from Sigrith without attacking; Fleshripper_9 G2 R3 ended with 1 AP unused.
3. Wild Strike at the hardest target -- NOT SEEN.
4. Dithers / out-and-back -- SEEN AGAIN: Mauler_4 G1 R5, Morrida G2 R3, Shade G2 R2 (all in one activation).
5. Game-ending claim ignored -- COULD NOT TELL (no game-ending claim of mine arose; the bot DID deny claims well
   with Telekinesis and a contester). The bot did ignore its OWN free claim (G2 R1-R2).
6. Ending moves in Hazardous terrain -- SEEN AGAIN but rarer: once (G1 Mauler_2 claimed standing in the hazard and
   started R4 in it, 6 HP total) vs ~15 HP in play4 G2.
7. Activating a 2-HP carrier into Dire (suicide) -- COULD NOT TELL (no Dire on the board).
8. Idle activations with a kill available -- SEEN AGAIN: Farsight Ambusher G1 R4 and R5 (3-hp Revenant in clear
   LoS), Archer_12 G2 R5, DaA_1/Archer_8 G2 R2.
9. Prayerbook on the wrong carrier -- SEEN AGAIN (on a Shade that then sat out of the fight).
10. Holder bidding a tie and losing -- NOT SEEN (the bot passed as challenger in G1, lost bids as challenger in G2).
Engine list from play4: Entrap the Mind -- could not tell (I bid it away); Chaotic Impulse play -- worked for me
(Ravenous Swarm resolved during the opponent's activation), new oddity above; Counterattack on crit -- not tested;
Phasing print -- fixed; dist on husk -- fixed.
