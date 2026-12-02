# NOTES g08 (londriel vs ingor, seed 7108, pilot sonnet)

## Bot decisions I judged mistakes
- R1-R2: the Spirit Shaman (first relic carrier) ran alone to (-14,0)/(-10,-0.8) far from its army and ended its
  activation exhausted in the open at 12 hp. I shot it to 6 hp in R2 for free, then killed it R3 (Londriel x2). A carrier
  should stay behind the front. Net: bot -10 mastery, me +4 and a husk I claimed (+10).
- R3: Fleshripper cast Adrenaline Rush targeting the exhausted Shaman to shoot my fresh Battlecaster (7 dmg) - good for
  the bot, but afterwards its remaining units (Ingor, Fleshripper) were exhausted in the corner and Boneclaw wandered
  across Hazardous terrain (-3 hp) to the husk 14" away: units spread, no support for the carrier.
- R4-R6: the bot is extremely passive when outnumbered: Raptor (spd 10, flying) retreats every round, Fleshripper /
  Ingor / Shaman / Boars "end activation" without acting. Activations wasted, no pressure on my relic carriers. The last-
  activation advantage then goes to me.
- R5: bot walks Boneclaw 17 next to husk_3 and claims; it is a carrier (3 hp after my shots) that then sits exhausted
  (it ended its activation without moving when first to activate in R6) -> free ranged kill chance for me. Later it
  fled (R7) once it was first.
- R6: deployed Berserker + Boar next to the carrier; I killed the Boar (Death Throes hit the carrier too).

## Rules unsure
- Charge refused "no charge" whenever my own units / Starcast Halls are on the line; raw send({action='charge'}) gives
  the reason (blocked by <unit>/terrain). Charge line is judged with base radius clearance (about 1.5" between centres
  of two 0.75" bases).
- Does Everlasting Heart's "returned to hand" still pay the relic penalty? Not tested.
- Liastrum Stride targets ANY ally (even an exhausted one) for a free move: used it to retreat a carrier.

## Result
player1 (me, Londriel) won R9 on mastery 42 to 10. Finish: Liastrum Stride gave Londriel a free move, 2 shots killed
Boneclaw 17 (carrier, 3 hp) and the Spirit Shaman (2 hp) in one activation (+10).

## More bot mistakes
- Fresh units deployed into reach of my shooters (Boar, Fleshripper 2 at 18 hp, Spirit Shaman 2) with no support: each
  lost 10+ hp for nothing.
- Carriers left at 3 hp in the NE corner two rounds in a row instead of healing / retreating to the Shaman.
- Bot lost initiative bids it forfeited (R6, R9) so I got first activation twice.
