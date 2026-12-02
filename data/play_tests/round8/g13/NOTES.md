# NOTES g13 (morrida vs londriel, Hard bot, seed 7113)

## Bot decisions that looked like mistakes / observations
- R1: bot sent Akhenzan alone to husk_4 at once (claimed Veilpiercer R1 end, +10) while Londriel went to centre: fine for it.
- R2/R3: Artillerist (range 10, Pinpoint) stands still at (-0.1,5.2) and shoots Fleshripper every round; bot never advanced it, never exposed it. Bot Akhenzan with Veilpiercer (Ranged Expert 2: 5/4 per shot) came forward alone to (-3.7,-3.4) and joined the shooting: R3 Fleshripper (7 hp) died to Artillerist+Akhenzan focus. Bot focus fire on one target across two units is good play.
- R3: Londriel moved to (-4.9,-5.0) and Battlecaster to (-9.8,-3.7) without attacking: both heading to husk_2 (-9,-12), going for the last claim.

## My own errors (for the record)
- R1: deployed in the corner box; Archer had no path north because Fleshripper and Morrida blocked it (should have placed in a line, or moved Fleshripper first).
- R3: chained pick(2) pick(1) in one thinking step: wasted Archer's activation (moved it away from the fight).
- R3: left Fleshripper (11 hp) in two shooters' reach; it died (6 mastery). Its Death Throes also hit my own DaA (4 dmg) because it stood within 3".

## Rule doubts
- Does Telekinesis count against the one-channel-per-activation limit together with Writhing Pain? (assumed yes)

## Result
Lost: player2 (Hard bot) won on mastery 40-38 at the end of round 10.

## More bot observations
- Bot kept a counter in hand for my one decisive card: "Runefold Ward" cancelled my Unmake (10 damage) cast on its relic carrier. It also bids initiative with high-cost cards every round (Gateway Guardian 9, Warden's Lancer 5, ...).
- Bot huddles all units in the south-centre from R7, then each round shoots the nearest unit it can reach; it never walked into my range but its Akhenzan with Veilpiercer (5/4 ranged, 11 range) outranged and out-damaged my 8-10 hp units every round.
- Bot Artillerists shift (no retaliation) away from my charging unit.
- Bot Priests are carriers: it keeps them far back (R10 Priest_12 walked west out of reach) - it does protect carriers.

## Console problems
- Units boxed in by their own screens cannot move: "path blocked by <ally>" even for moves away from it (Morrida stuck in the pocket, DaA_7 stuck). The pathfinder does not route around allies.
- chg("unit") says "no charge" for valid charges; raw send({action='charge', destination=..., target_id=...}) works but fires at once (a chained second send in the same call fired too).
- Menu index order of pick(n) changes between prompts (activation list reorders); chaining pick calls cost me two wasted activations.
- Soul Tethering prompt appears before every activation of a Morrida game.
