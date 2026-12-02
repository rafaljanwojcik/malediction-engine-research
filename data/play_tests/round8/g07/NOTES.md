# NOTES g07 (polinore vs auric hard, seed 7107)
- R1-R3: bot Hard plays very cautiously: stays out of my threat range, only deploys/moves, never charged. It split its units (Skirm to right, Battlemaster top, etc.).
- R3: Bot Mauler (2hp) walked to (-4.8,2.5) in front of my line, exhausted: free kill target; bot throws wounded units forward.
- Console: my own units block paths (try() path-finder conservative); activate order matters; moving a unit before checking LoS wasted Weaver AP (my error).
- Rule uncertainty: none yet.

## Bot mistakes
1. R3-R6: Hard bot flees my range instead of fighting; its Mauler (2hp) and Rogarth were left in front of my line; it split into 3 groups (right edge trio) and cornered itself.
2. R5: Deployed Rogarth (9 cost, 16hp) at (-1.8,2.9) 2.8" from my Weavers, within range of 7 of my units: died same round (+9 for me). Better: deploy out of my reach or wait.
3. R5/R6: Auric (relic carrier, Everkeep) stood at (1.7,12.6) within Polinore range 15 with 15hp; Liastrum Discharge (any-range 2/4 dmg, Dual Spell) killed him: bot did not respect unlimited-range spells.
4. R4: Auric stepped onto husk_2 with no escort, then a lone relic carrier far from allies.

## Rule uncertainties
- Liastrum Discharge range: no range on card; engine allowed any target at any distance (treated as correct).
- "hit scored against it this activation": graze did not count (rules text says hit), engine agreed.
- Everkeep Reliquary: bot declined to use it when asked.
