# Play-test notes: me vs Hard bot (snapshot snap_s6)

## Brief / guide discrepancies (said loudly)

- **Game 1 brief asked for "ranged / kiting" play with Auric. Auric's deck has NO ranged units** (Truestone
  Exemplar, Astaris Battlemaster x2, Cabra Mauler x2, Primal Totem x2, Rogarth, Twinblades...). The only range in the
  deck is the Trapjaw Chain relic (Range 6) I happened to claim. I played it as "use cover/distance, race the claims,
  then engage on my terms" instead.
- **play_console.md "A relic carrier's dropped husk appears at (0, 0)" is wrong now**: husk_5/6/7 all appeared at
  the carrier's real position (e.g. weaver_7 died at (-4.9,0.9) -> husk_5 (-4.9,0.9)).
- Setup bid is mandatory (a card must be bid; `send('pass')` is refused "not a card in player1's hand"). The guide
  only covers initiative bids. Not a bug (rules 3.7), just undocumented.
- Starting echo differs by legacy (Will of the Forge 20, Runefold Gauntlet 25) - correct, not a bug.

---

## Game 1 - me player1 Auric (Will of the Forge) vs Polinore:hard (Runefold Gauntlet), seed 4201

**Result: I won 45-41 on mastery, end of round 5.** Very close; the bot was one positional detail from winning.

Course: R1 I took husk_1 + husk_3 (Truestone, Battlemaster) = 20; bot took husk_2 with the Gargoyle = 10.
R2 bot took husk_4 with Weaver_7 (20-20). R3 I pushed a Battlemaster + Cabras into its shooters through the central
Boosting piece; it killed a Cabra and a Battlemaster with focused fire + spells (24). R4 Cabra killed the Aegis
Weaver (relic carrier, husk_5 at (-4.9,0.9)), Rogarth (Dash) killed the new Gargoyle and engaged Polinore.
R5 Polinore shot twice while engaged with Rogarth and died to retaliation; Rogarth killed Weaver_8, Cabra killed the
Devourer (me 55). Then the bot's last unit (Gargoyle, Reaper's Edge) charged and killed a 2hp Cabra, gained 3 echo
from Essence Binder and Runefolded Twin Flames from the discard onto my two 2hp relic carriers (me 35, bot 41).
My last Cabra claimed husk_5 in the end phase for 45-41.

### Bot mistakes (game 1)

1. **R5 - Seeker shot twice while engaged with a heavy melee unit and died to retaliation. (Sure; game-losing
   blunder, 10 mastery + its main damage dealer.)**
   Board at start of R5: Polinore (-8.1,4.7) 14/14 hp, ENGAGED with Rogarth (-6.0,5.0) 16/16 (acc 4, 6 dmg hits);
   other bot units Weaver_8 (-11.1,2.0), new Devourer (-8.9,2.4), Gargoyle (-6.1,-14).
   Bot: `attack deployed_truestone_exemplar_1 ranged` twice. Each provoked Rogarth's free hit: 6 (hit) then 8 (crit)
   = 14 -> "Attack ended: attacker defeated by retaliation". The target (Truestone) was DEF 16 vs ranged
   (Ironclad) - the bot rolled into a low-value shot at the price of two retaliations.
   Strong play: Shift away (2 AP, no retaliation), or cast its spells only (no retaliation), or melee Rogarth, or
   at least shoot once. With an 8-echo / 3-card hand and Dual Spell it had safe options.
2. **R5 - same pattern with the Devourer (Sure, medium).** Devourer (-8.9,2.4) engaged with Rogarth shot
   Cabra_14 at range ("attack ... ranged") and ate a retaliation graze, then melee'd. It has Melee Expert 2 (+2 POW
   melee) and Pull 4 - pulling the Cabra was the reason, but it shows the bot does not price retaliation from an
   engaged heavy hitter.
3. **R5 end - the deciding mistake: the Gargoyle's charge did not end contesting husk_5. (Sure; cost the bot the
   game 41-45.)**
   Before its activation: me 55, bot 22; my claimer Cabra_3 (-2.6,2.5) unexhausted 2.8" from husk_5 (-4.9,0.9);
   Cabra_14 (-6.5,0.8) 2 hp next to the husk; my relic carriers BM_2 and Truestone at 2 hp.
   Bot: charge Cabra_14 (kill, +3 echo), Runefold Twin Flames on the two carriers (me 35, bot 41). Excellent so far.
   But the charge destination was (-6.46,-0.69): 2.2" centre-to-centre from the husk, i.e. NOT within 1", so Cabra_3
   walked up and claimed for +10 -> I won. Ending the charge on the husk side (anywhere within 1" of husk_5 while
   touching Cabra_14) would have denied every claim and won the game for the bot at 41-35.
   The bot either does not see the end-phase claim swing when its own mastery is >= 40, or the charge-destination
   chooser ignores contest value.
4. **R1 - missed free claim on husk_4 (Likely).** Polinore walked 2 moves toward husk_4 (-14,0) and stopped at
   (-12.0,-2.5), 3.2" away; Weaver_7 went to (-8.5,-4.2) instead. Neither claimed in R1 (the Weaver took it in R2).
   Unsure whether husk_4 was reachable that round around the (-12,-4) piece; if it was, that is a free 10 lost
   for a round.
5. **R3 - Liastrum Discharge cast before the attack (Sure, minor).** "Deal 2 damage; if a hit was scored against
   it during this activation, deal 4". Polinore cast it on BM_2 first and attacked after. Attacking first (it
   attacked the same target anyway) could make it 4. In R4 it got the order right (attack hit, then Discharge).
6. **R4 - Polinore stood still 6" from my freshly deployed Rogarth (spd 8, Dash) to shoot (Likely, medium).**
   It spent all its AP on attacks/spells (good damage: 20 into BM_2/Truestone) but left itself in charge range of a
   reinforcement it could see; Rogarth then Dashed in, killed the screening Gargoyle and engaged it, which set up
   mistake 1. A step back first (one attack + one move) keeps the seeker safe.
7. **R4 - Reaper's Edge Gargoyle ran to the far corner (-6.1,-14.0) (Unsure, maybe fine).** Classic carrier
   protection, but it abandoned the fresh husk_5 two inches away and left the front to the Weaver/Polinore. It came
   back in R5 (charge), so this is arguably "lead protection working".

### Bot did well (game 1)

- Focus fire on the relic carrier (BM_2 with Trapjaw): Polinore spent two attacks + Discharge on it in R4.
- R5 Gargoyle sequence: charge kill -> Essence Binder echo -> Runefold Twin Flames from the discard on my two 2 hp
  relic carriers = a 35-point swing in one activation. Very strong.
- Grouping: after R1 the Weavers fell back onto Polinore instead of drifting alone; Liastrum Stride used to
  reposition. Not passive: it shot every round it had LoS.
- Contesting the initiative bid with a higher card when I bid (R5).

### Engine notes (game 1)

- No illegal moves or stuck prompts seen.
- Wild Strike hits (skill attacks) never offered the Cabra's Knockback prompt; normal/granted attacks did
  (Valorous Command attack offered "push"). Knockback 4 reads "Whenever this unit scores a hit" - a Wild Strike hit
  is a hit. Repro: game 1 R4, `act_('cabra_mauler_3') pl('Wild Strike') pick(1)` on Weaver_7 -> hit 5, no
  knockback_decision. (Likely bug; could be an intentional skill-attack exclusion - please check.)
- Harness noise every claim: "[Endgame] X was equipped ... but no physical card is bound" / "[Bot] table check ...
  desync" - harness-only (no physical relic cards), not a rules bug.

---

## Game 2 - me player2 Londriel (Ark of Lamentation) vs Griza:hard (Ihreniv), seed 4202

**Result: I won 42-25 on mastery, end of round 5.**

Note: terrain and husk layout were identical to game 1 (same 7 pieces, husks at (9,12) (14,2) (-14,0) (-9,-12)),
even with a different seed and the bot placing. Worth a look if variety was intended.

Course: I won the setup bid, took initiative; bot took corner (15,15). R1 I claimed husk_2 (Lancer, Boots of
Celerity), bot claimed husk_1 (Tragedy, Helm of Wrath) - 10-10. R2 I claimed husk_4 (Lancer, Trapjaw), bot husk_3
(Kinship, Fang) - 20-20. Bot's Seeker Griza then walked ALONE to (-2.8,12.8) in my half while its other three units
sat in its corner. R3 I engaged Griza with a Lancer + Battlecaster and shot her (Griza killed the Boots Lancer:
25-10). R4 I kept initiative, Battlecaster + Londriel killed Griza (20-25), and my group killed the Custodian that
had charged in alone (25-25). R5 the bot re-deployed Griza next to my group, cast Deadly Bargain to turn its 2 hp
Penitent into a fresh Tragedy on husk_5, then Griza walked back to its corner. I killed that Tragedy (32) and my
1 hp Battlecaster claimed husk_5 (42). Its three corner units spent R5 idle.

### Bot mistakes (game 2)

1. **R2-R3 - Seeker split off alone into the enemy half. (Sure; cost 10 mastery and the tempo of the game.)**
   R2 Griza moved (9.2,13.8) -> (3.2,13.7) -> (-2.8,12.8); end of R2 its allies were Tragedy (9.1,9.4), Kinship
   (12.0,2.6), Custodian (9.5,2.1) - 12-15" away. My group was at (-7..-4, 0..4). Griza (def 16) survived R3
   (killed my Lancer) but nothing ever came to support her; she died in R4. A strong player keeps the seeker
   with the group, or brings the group to the seeker.
2. **R2-R5 - three units, two of them relic carriers, never joined the fight; repeated dithering. (Sure.)**
   - Tragedy (Helm of Wrath): R2 (10.8,6.3); R3 (10.8,6.3) -> (3.4,9.4) -> (9.1,9.4) (7.9" out, 5.7" back);
     R4 (9.1,9.4) -> (13.4,13.6) -> (11.9,8.1) (out to the corner and back); R5 `end activation` idle.
   - Kinship (Fang): R3 idle (`end activation` at (12.0,2.6)); R4 -> (13.8,-0.5) -> (12.4,-3.8) (away from
     everything); R5 -> (12.6,2.2) -> (12.5,3.1) (back, the second move is 1").
   - Custodian_11: R4 -> (10.0,7.9); R5 idle.
   This is "lead protection" / carrier safety with no lead to protect (the score was 20-20 / 25-25), and the
   manoeuvre logic produced back-and-forth moves that end where they started. Meanwhile the fight at husk_5 was
   decided 4v1. This is the "too passive" failure in a new shape: not idle on the spot, but walking in circles.
3. **R3 - lone Custodian charge into my whole army (Likely).** Brighthold Custodian (fresh, 10 hp) charged
   Londriel from (9.5,2.1) to (-1.2,4.0) - 11" away from every ally, next to 4 of my units. It hit for 4, then died
   next round to Artillerist + Shieldmage (5 mastery). Feeding units one at a time (the old flaw) is still there
   for single long charges.
4. **R5 - Deadly Bargain feed (Likely).** Griza reinforced at (2.0,9.3) beside my group, sacrificed the 2 hp
   Penitent (via Soul Sacrifice: 2 hp instead of echo) to put a new Tragedy on the husk, then retreated 11" to its
   corner. The lone Tragedy was killed by my Londriel + Gateway Guardian before it acted (7 mastery) and the husk
   went to me (+10). Contesting the husk was the right idea, but with no support it was a 17-point gift; the
   corner units should have come (they idled the same round).
5. **R1 - Kinship missed the free husk_3 claim (Likely).** From (13.2,10.8) it moved only 2.5" to (13.4,8.3)
   (the (12,6) obstacle) then to (11.0,2.9), 3.1" from husk_3 (14,2) - not claimable. It claimed a round late.
   In game 1 my spd-5 Battlemaster reached husk_3 from a similar spot in two moves, so a spd-6 unit should have.
6. **R4 - reinforcements placed far from the endangered Seeker (Likely).** Griza was at 7/14 hp engaged with my
   Battlecaster; the bot deployed Custodian_11 at (11.5,0.1) and the Penitent at (6.6,8.9), both 10-14" away.
   Nothing could reach Griza that round; she died.
7. **R4/R5 - initiative bids with Umberland Lantern (3) (Unsure).** It bid an item card twice; the second time
   won it initiative for a round where nothing was in contact and it then used Griza to run away - the card was
   wasted. Minor.

### Bot did well (game 2)

- Focus on my relic carriers: Griza killed the Boots Lancer with two hits (R3), the Custodian charged the
  Trapjaw Lancer (R4).
- Last Wail used every time a Spirit died (free attacks).
- Deadly Bargain + Soul Sacrifice paying in health instead of echo is a clever line, even if it fed.
- Griza at 1 hp attacked instead of running into a certain retaliation kill - correct.

### Engine notes (game 2)

- No illegal moves, wrong damage or stuck prompts.
- Phasing correctly prevented graze damage (Londriel graze vs Tragedy -> 0).
- Husk-4 at (-14,0) is enclosed: from the south side (inside the (-12,-4) Boosting/Astarian piece) the pathfinder
  finds no route ("path blocked -- no path within 10""); it is reachable only from the north edge. The bot's
  suggested first move for my Lancer ((-11.96,-2.80)) led into that dead-end pocket, and in game 1 Polinore
  stalled there in R1. Not a rules bug, but a bot path-planning blind spot.
- Ranged attack refused "no line of sight" because my own Seeker stood in the line - correct (units block LoS);
  the action list simply omitted the target, which is fine.

---

## Summary

| Game | Me | Bot | Result | Score |
|---|---|---|---|---|
| 1 | Auric (p1) | Polinore:hard (p2) | win, mastery, R5 | 45-41 |
| 2 | Londriel (p2) | Griza:hard (p1) | win, mastery, R5 | 42-25 |

Top bot mistakes, ranked:
1. G1 R5: Seeker made two ranged attacks while engaged with Rogarth and died to retaliation (10 mastery + its
   best unit). Retaliation from an engaged heavy hitter is not priced. The Devourer repeated it the same round.
2. G1 R5: with the game won at 41-35, the Gargoyle's charge ended 2.2" from husk_5 instead of within 1"; my
   last Cabra claimed and won 45-41. End-phase claim denial is not part of the charge-destination choice.
3. G2 R2-R5: Seeker walked alone into my half; it died in R4 with no support.
4. G2 R3-R5: three units (two relic carriers) dithered in their corner (out-and-back moves, idle activations)
   while the fight and the husk were lost 4v1.
5. G2 R3/R5: single units fed into my army (Custodian charge; Deadly-Bargain Tragedy) - 12 mastery + a husk.

Feel: **mixed rather than "about right".** Its fighting is sharp (focus on relic carriers, Essence Binder ->
Runefold Twin Flames, Last Wail, Deadly Bargain). Its positioning swings both ways: the Seeker and single
chargers are reckless, and the rest of the army is passive and dithers. The group attack plan never brought the
group: in both games it attacked with one or two units at a time while the others stayed back.
