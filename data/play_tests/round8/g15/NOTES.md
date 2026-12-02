# g15 notes (pilot: opus, me = player2 Vorendal, opp = player1 liena/Kar-Mamok Hard, seed 7115)

Result: player2 wins on mastery, round 5, 51-19.

## Bot mistakes
1. R1-R2, Kar-Mamok (carrier, seeker) parked on the Hazardous piece at husk_4 (-13.8,-3.8): took 3 on entering
   (R1) and 3 more at the start of its R2 activation (14 -> 8). That is 6 free damage on its own seeker/carrier. Better:
   claim from a husk side that is off the hazard, or step off before the end of R1.
2. R2-R5 Arcane Sentinel (-10.8,-12) activated early every round and ended without acting (R2, R4) -> its Overwatch
   (its whole job, "hold") was off for the rest of the round. In R4 this opened the window in which my Prowlers and
   Deadeyes killed Sek'Takar 8" from it. In R5 it was refreshed, my Prowler Dashed within 10", and the overwatch prompt
   was answered `overwatch=false` (declined a free +2 POW shot on a relic carrier).
3. R3 Paxos Gorehorn deployed as a lone R2 unit, ran forward alone (R2), then in R4 frenzy-charged Vorendal through
   Hazardous (took 3) and died to Onslaught. Uncaged Experiment (R3) was reinforced next to Vorendal alone and died to
   one charge. Classic one-at-a-time feeding: 3 + 3 mastery given away.
4. R4 Sek'Takar (9 echo, 16 HP) moved forward to (-5.4,-6.2) to graze Vorendal, ending exhausted inside reach of
   two Deadeyes and a Prowler with Dash; nothing could cover it. Lost for 3 damage dealt.
5. R4-R5 Woe-Caster (relic carrier) walked to (-9.1,-6.9), 5.8" from my Prowler carrier and ended there exhausted;
   it was killed in one activation (Ambush + Corpse Explosion + Dreadful Command free attack) -> +6 for me, -10 for
   them, and a husk I claimed.
6. Kar-Mamok spent R3-R5 retreating with 8 HP and never fought; the bot bid a 5-cost card for R5 initiative and then
   used its first activation to walk Kar-Mamok away.

## My own mistakes
- R1: deployed Vorendal + Disciple + husk_1 so that the zone Prowler was boxed in (Vorendal + husk + Disciple wall);
  it could not reach husk_3 in R1. Should have activated Vorendal first or placed him elsewhere.
- R5: Prowler_7 (relic carrier) ended adjacent to Woe-Caster in Sentinel/Nariev range; died to Sentinel + Nariev
  graze-graze (-10). Paid back by claiming both husks, but it was a real risk.

## Rule / console uncertainties
- Concealing terrain ("c" cells, Deathshroud Mire) is walkable; `try` "path blocked by Mire" meant my own units boxed
  the route, not the terrain.
- Dreadful Command: the active unit itself and exhausted units are eligible; each ally once per activation, so a
  channel + a swift in one activation gave two free actions. Assumed legal per card text.
- Charge `validate_charge` said valid but `charge_landing_point` found no straight-line landing (blocked by
  Noxious Fleshgardens) -- the Prowler had already activated and wasted the activation.
- `try`/`mv` refuse spots within ~1.9" of an enemy with "path blocked by <some ally>" (misleading reason).
- Corpse Explosion printed no damage lines; the effect only showed in later HP.
- Price of Devotion in hand was never used by the seat's swift policy when my carrier took lethal damage.
