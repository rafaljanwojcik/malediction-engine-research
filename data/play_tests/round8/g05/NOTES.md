# Notes g05
- R2: bot used Cataclysmic Blast (5 dmg, 3in radius) channelled via the Boar on my clumped Artillerist+Priest (both to 3 HP). My fault: clustered after deployment. Londriel immune.
- My own error: pick() menu order changes; a pick(1) chained after another selected 'cast Stride' (cancel worked).
- Console: the map() shows Hazardous 'h' cells narrower than real; move listings may cross hazard (Artillerist lost 3 HP); try() prints haz field - check it.
- R6: my own error: assumed Veilpiercer Range gives +6 (it is +3, range 11); moved Londriel 1AP and then had no target. Wasted the chance to kill In'Gor (6hp).
- R7: bot walked the Berserker alone to husk_2 across 4 rounds (claimed, 28-24 for them). Bot stalls (passes with In'Gor, retreats from Londriel range) - harmless for it. Soulwhisperer x2 (7 echo each) deployed R7.
- R8: I used hold('londriel') without looking: Londriel had a ranged target (Boar next to In'Gor/Fleshripper, death-throes splash) and I wasted it. hold() hides the menu; use act_ instead.
- R11 WARNING: my deck (3) and theirs (2) both fail the R13 refresh draw; unclear who loses first. Need +1 card (Ward return) or win on mastery first.
- Engine rule found (phases.lua 14014): if both decks are short at refresh, initiative holder wins. Keep initiative through R12 refresh.
- R11: wasted Londriel's activation+Stride: my own Lancer/Shieldmage block the pocket exit (hazard N, units S). Avoid blocking lanes.
- R12: both decks 0. R13 refresh -> both short -> initiative holder (me) wins. Priority: no relic carrier / Gateway loss (they need +12).
- R12: Gateway killed by 2 Soulwhisperer crits (6 dmg each on a 3hp unit): they are at 37; ANY further kill ends the game. Defensive retreat.

## Bot mistakes / observations
1. R4 (Entrap the Mind on my freshly deployed unit during their first activation): not a mistake, but their Raptor then ran 12" away and ended exhausted; earlier R3 the Raptor and Raider both deployed/activated with "end activation" doing nothing for rounds (the bot passes activations to regenerate In'Gor and sits behind terrain).
2. R4-R11: bot refuses to engage Londriel's 11" reach and turtles; it walked a single Berserker alone to husk_2 over 4 rounds (28-24 for them), instead of contesting earlier; it left husk_2 unclaimed from R2 to R7.
3. R12: bot did not realise both decks were empty at R13 refresh -> initiative holder wins (engine rule, phases.lua ~14014). It sat on 37 mastery needing one kill and lost on empty_deck.
Rule unsure: initiative holder wins when both decks are short at refresh (found in source, not rulebook). Hazard footprint larger than 'h' cells on map(); Veilpiercer Range is +3, not +6.
Result: player2 (me) wins, round 13, empty_deck, mastery 33 vs 37.
