# Game g01 — Thundersteps (me, player1) vs Morrida (Hard bot), seed 7101

RESULT: player2 (bot) wins on mastery at the end of round 6, 42 to 35. 152 recorded decisions, 96 equal to the
bot's rank-1 answer (most of them forced or trivial: declines, end activation, single options), 56 my own.
Wall clock 23:42 to 00:11 (about 29 min).

### R6 final round (the winning line for the bot)
The shade (necro-raised in R5) flew next to husk_5, killed my 2-HP Totem (+2) and claimed husk_5 (+10) -> 42.
Correct, decisive play by the bot.

Board: my corner (-15,-15), bot corner (15,15). Husks start at (9,-12) (-14,2) (-9,12) (14,-2).
Terrain: Starcast Halls (Arcane) at (0,0),(-10,-6),(6,12),(12,6); Noxious Fleshgardens (Hazardous 3) at
(10,-6),(-10,6),(0,-12),(-2,10). The Fleshgardens pieces have tall parts much wider than the `#` cells
on map() — several "h" cells are actually obstacle.

## Bot decisions I think were mistakes

### R2 — Deadeye Archer shoots a 10-HP Tarok instead of the 1-HP relic carrier
Board: my Bloodfrenzy Berserker (carrier, Reaper's Edge) at (13.2,-2.7) with 1/16 HP; my Tarok at (3.8,-0.9);
archer at (5.5,4.9). The archer stood and shot the Tarok twice (6 dmg) instead of moving into range/LoS of the
carrier (10.8" away; move 6 + RNG 8). Killing the carrier was worth 7 + my -10 = 17 swing; the Tarok was 2.
(Dead-at-Arms killed the carrier anyway one activation later, so the cost was small this time.)

### R2-R3 — Umberland Shades used as husk contesters by charging Thundersteps alone
R2: shade_7 flew 14" and charged Thundersteps (20 HP) beside husk_4 to deny my claim; R3: Thundersteps killed it
(+3 me). R4: shade_12 did exactly the same; killed again (+3). Each denial cost them a 3-cost unit and gave me 3,
and in R3 the bot did NOT use the shade to claim the free husk_2 (-9,12) it was 13" from (a +10 it gave up).
Contesting is fine in principle, but repeating it into a unit that kills a shade per activation is a poor trade
when an uncontested husk was available to the same shade.

### R4 — Carrier Umberland Shade (4 HP) moved TOWARD my fresh Berserker
Board: shade_2 (carrier, V&R, 4/10) at (6.4,-0.9); my Berserker deployed at (13.9,-1.3). The bot moved the shade
to (11.2,-0.9), 2.7" from the Berserker, and ended. A 4-HP carrier walking into a striker's reach; it died
there (to an Adrenaline Rush extra attack) for -10 to them. Retreat/kiting was correct.

### R5 — Neutralizing Ward correctly used (not a mistake, noted for balance)
The bot countered my Thunderous Devastation on Thundersteps' shot at the carrier shade. Good play.

### R5/R6 — Carriers that stay exhausted next to my units
Dead-at-Arms carrier (Fang of the Damned, 5 HP) "activated and ended" in place in R5 and R6 (exhausting
itself, which turns off its own Persist) next to my Tarok. Harmless for them only because my Tarok was boxed.

## My own mistakes (for the record)
- R2: picked Tarok deploy plan 2 at (10.0,-11.5), a pocket boxed by the Fleshgardens: that Tarok could not reach
  anything all round. R3: placed the Totem at (14.3,-3.5), which boxed the other Tarok in for two rounds.
- R2: charged the carrier shade with the Berserker alone into 4 enemy activations; it died to Writhing Pain +
  a crit and was the main early mastery swing (-10, +7 to them).
- Bids: lost all three initiative bids (Consume Carcass 2 vs Spell Plunder 3, Cabra Mauler 4 vs Duplicate 5);
  each lost bid banished a card for nothing. Forfeit/pass unless I bid high.
- R4: knockback push of Dead-at-Arms was blocked by the husk behind it (0.1"), so it still claimed husk_6.
- R4: two plain attacks at a Phasing carrier without Thunderous Devastation; both grazed (0 damage).
- R6: deployed Tarok at (12.9,-4.15) for a charge on the DaA carrier; it was 0.03" out of melee reach and could
  not charge ("must land adjacent"); validate_charge_destination said valid for the in-place landing.

## Rules I was unsure of
- Whether a unit may be left unactivated (to keep a 2-HP Tarok on Hazardous terrain alive): the engine forces
  every unit to activate; starting on Hazardous then kills it and pays the opponent its cost.
- Whether hazard damage on my own unit pays the opponent mastery (it did: +2 for the Tarok).
- Charge "in place" landing: validate_charge_destination returned valid for the current spot, but the real door
  refused "must land adjacent to an enemy" (rim was just over 1").
- Adrenaline Rush / Unstoppable Rush can target an exhausted ally (extra action): used it from the Totem's
  activation to give the exhausted Berserker a killing attack. I believe this is legal per 6.7 Extra Actions.

## Console notes
- After `pick(1)` on a menu the next menu's order can change (Pray vs Adrenaline Rush swapped places), so chained
  pick(1) calls hit the wrong option twice (cast AR by accident; ended Totem without Pray).
- Unstoppable Rush not shown in ans() at ap=0; `send({action='spell', ...})` then `send({target_id=...})` worked.
