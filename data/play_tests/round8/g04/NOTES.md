# g04 notes (pilot: opus, player1 = Auric, vs Hard Kar-Mamok/liena), seed 7104

## Bot decisions I think were mistakes

- R1: Arcane Sentinel activated first and ended without action (nothing in range). Harmless in R1 but it
  throws away Overwatch; it repeated this in R2 (activated and ended). A hold unit should be activated last.
- R2: Paxos Gorehorn (Frenzied, nothing in charge reach) moved 2 moves that ended at (0,5.5) via (4.4,7.3), i.e.
  the second move went back west; it ended in no man's land, 17.5" from Rogarth. Not harmful for them, just aimless.
- R3: The bot deployed a second Gorehorn at (2.4,4.4) and charged it through Hazardous terrain (took 3) into my
  Battlemaster: the Battlemaster's Onslaught killed it at once (3 mastery for me). Classic one-at-a-time feeding.
- R3: Gorehorn_8 (Frenzied) then did not charge at all and walked west to (-6,0.9); Uncaged Experiment walked 3
  moves west to (-8.2,0.7) away from the fight. The whole army fell back west after losing one unit.
- R3 (good play by the bot, noted for fairness): it used the Sentinel as a waiting move so its Kar-Mamok acted
  after my Rogarth.

- R4: the whole bot army shifted south-west as soon as I staged north on the Boosting piece, and kept dancing
  just outside my reach; in R4 it put Nariev (7 cost, RNG 10) forward alone at (-2.7,5.3), where Rogarth reached
  it with its last activation (graze), and Nariev never left: killed R5 (+7). It had Swap Spellbound (0 AP) to escape.
- R5: Reckless Researcher moved to (-2.5,-3.8) to plink Auric for 2 and stayed adjacent to an unactivated Auric:
  Auric killed it (crit, +6). Uncaged #2 was deployed next to Auric and walked into contact: killed R6 (+3).
- R5-R7: both Gorehorns (Frenzied) repeatedly failed to charge and walked aimlessly; the second one was deployed at
  (-5.9,-4.7) and walked into my block (TS + Mauler) where it died. Gorehorn_8 finally charged Rogarth in R7 and died.
- R7 (decisive): with a husk at (-2,-6) next to my Truestone, the bot had Kar, two Uncaged (Nimble, 15" of move),
  and Woe-Caster #2 (5" away) all able to contest the husk, and used every one of them as a do-nothing / plink
  activation (Uncaged 11 "end activation", Kar "end activation", Uncaged 19 moved to (-9.9,-3.9) away from the husk,
  Woe #2 shot a Mauler). Any one unit within 1" of the husk would have denied the 10-point claim that won the game.
  The bot never contested a husk all game.
- Good bot play, for fairness: Woe-Caster with Veilpiercer (RNG 10, 6/4) focus-killed my Mauler (R5) and my
  Twinblades relic carrier (R6, 10-point swing) -- that one was MY mistake (carrier moved into Woe reach).

## My own mistakes
- R6: moved my Twinblades carrier to (5.5,-7.2) and then to attack Gorehorn at (-2,-6): inside Woe's 17" move+shot
  reach; it died to two shots (they +4, me -10). Should have kept it > 19" from Woe.
- R6: called fin() on the Battlemaster after a failed charge probe, wasting its activation (it had nothing useful).
- R6: could not get Rogarth to the 4-HP Gorehorn on the husk because my own units (Auric, TS, Mauler) blocked every
  landing; my block was too tight around the husk to let my striker in.

## Rules I was unsure about
- Rebounding Throw: the engine refuses it for RNG-0 throwers ("needs a ranged attack (RNG above 0)"). The card text
  says "an ally equipped with an item performs a ranged attack with +2 POW against an enemy within 6 inches" -- it
  is arguable that the card itself grants the 6" ranged attack. Unchecked against the FAQ; the card stayed in hand.
- Caldera's Fist + Hammerhaft: destroying Ring of Vitality for +2 damage refunded 3 echo, and Reforge later put the
  Ring back from the discard for free. Seemed consistent with the texts.
- Boosting: the console's show() prints the printed SPD, not the boosted one; Terrain.get_terrain_with_skill
  confirmed the unit was on Boosting.
- Pray: second Pray in the same activation gave less (cap 3 per activation); seemed consistent with the text.
