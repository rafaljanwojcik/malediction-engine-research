# g09 notes: Liena (me, player1) vs Polinore (Hard), seed 7109

Result: player1 wins on mastery in round 5, 48 to 37.

## Bot mistakes (as I judged them)

1. **R1: Polinore moved alone to the middle.** The other units stayed 6" or more behind it (Polinore ended at (1.7,5.2), the Weaver near (7.6,5.7), the Scholar at (4.4,9.2)). For two rounds the Seeker stood unscreened inside my Sentinel's range, with no Bahig within 1". R2: Sentinel (Pinpoint) 1+4 and Nariev 2 brought it to 7. R3: one Sentinel activation with Rippling Potential cast first (+1 POW from Fevered Surge) did 5+5 and killed it (+10). Polinore never moved back in R2: it stood at (1.7,5.2) and shot the Sentinel. With 7 HP it should have retreated or gone next to the Bahig for Protection.
2. **R3: The Weaver walked to (5.1,-4.3) next to my exhausted Kar-Mamok without shooting.** It spent both AP on moves (11.9,-2.6 -> 5.1,-4.3), did not contest husk_1 (Nariev claimed it), and ended inside Kar's charge reach. Kar charged it. Then the relic-carrying Gargoyle_1 (Everlasting Heart) charged Kar for 3 damage and stayed engaged next to Kar. R4: Kar killed it with 6+6 and a Trial of Stone attack (+3 to me, -10 to them). A carrier should not charge into a 6/4 melee unit.
3. **R5: The Gargoyle_9 carrier (8 HP) parked next to husk_5 at the end of R4, inside the cluster of Scholar and Weaver.** That bunched them for Sek'Takar's Bombardment: two shots killed it (+3 to me, -10 to them). Also in R5, the Shieldmage and the Bahig claimed husks 5 and 7 but nobody contested husk_6, which lay next to my Sek'Takar (rim 0.4). Sek'Takar's claim took me from 38 to 48. One body within 1" of husk_6 would have kept the game going (38 vs 27).
- Smaller: R2, the Scholar used 1 AP (one move) and ended its activation. R3, the Shieldmage moved away from the fight (4.3,7.5 -> -1.0,6.6).

## What the bot did well (cost me)
- R4: The Weaver spent its activation killing my 4-HP Sentinel (2 melee attacks plus Twin Flames on Sentinel and Kar), right after my Kar activated. My mistake: I activated Kar first instead of the dying Sentinel.
- R5: The initiative bid tied 6-6 (Demanifest vs my Reckless Researcher), so the opponent won it. The Weaver then went first and killed my Uncaged carrier (4+4; Guardian's Aegis Resistance did not seem to reduce it): -10 for me. Polinore then killed Kar (2 HP) with 2 grazes through Shielded.

## My own errors
- R2: I activated Kar-Mamok before checking whether its charge could land. All charge landings on Polinore were blocked by the Starcast Halls walls. The activation exhausted Kar (no Shielded) for nothing. Always run `Movement.validate_charge_destination` first.
- R3: Kar's charge rolled a natural 1. That is not an error, but the lone charge left Kar exposed. It went from 14 to 2 HP over two rounds.
- R5: Nariev's Tempest Scepter free attack hit MY Sentinel, because the line of sight was traced through it (graze 2, leaving it at 1 HP). The relic hits friendly units in the line.

## Rule / engine uncertainties
- Arcane terrain: map `a` cells are flat and walkable. The Starcast Halls obstacle parts are larger than the `#` cells show.
- Liastrum Transmuter did not prompt when Trial of Stone (the spell itself) did the killing, nor after the Sentinel's Bahig kill. It did prompt after the Sentinel killed Polinore. I am not sure why.
- Mystic Reverberation (Kar exhausted) offered to repeat Trample Through on Nariev. That gave a free 6" shift. I used it to reposition Nariev.
- Call Spellbound placed the called Sentinel automatically at (4.4,-6.6); I was not asked for a position.
- Guardian's Aegis "Resistance 1": the Weaver's two hits on the Uncaged carrier read damage=4 each (POW 4), with no visible reduction.
- Swap Spellbound is listed as 1 AP, but the card says ap_cost 0.
