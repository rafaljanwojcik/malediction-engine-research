# Round 2 play-test, helper E

## Game 1: me Sigrith (p1) vs Thundersteps Hard, seed 111

### Round 1
- Deploy: bot staged Muq'Tovor (9) but "was not placed: returned to hand, 9 echo refunded" -- 4th unit had no room in zone (3 big bases). Refund works (bug fixed), but the bot wasted its best unit for R1 (D: never buy a unit with no legal point; it at least refunded).
- Cabra Mauler activated first and ended at once at home (13.9,13.9): a deliberate low-value first activation (rule 6) -- plausibly the new "end instead of moving" score. Cost: Mauler did not advance at all in R1. Neutral/OK.
- Tarok Beast (Clumsy, cannot claim) ran 23" alone to husk_2 (-10.2,9.1); nearest friend Thundersteps 10" away, my units 17-19" away (outside my reach this round). Discarded Retribution to Relentless Surge for a 3" hop (F19 repeat, rule 25). Contesting a husk alone far from its group: rule 21 (overextend); but no immediate danger, so not a "lone commit" into enemies.
- Thundersteps (Seeker) walked 11.5" toward husk_4 (-2,14) and stopped at (0.2,12.5), centre 2.66" from the husk -- NOT within 1" rim; no claim at round end. Second move was 5.3" of 6. Missed R1 claim by a fraction (short move / claim goal miss). Rule 9.

### Round 2 (score after: me 10, bot 20)
- Reinforced Tarok Beast (Clumsy) next to Thundersteps at husk_4 and Boneclaw Raider next to Tarok/husk_2: claims by reinforcement (good, G). But the Clumsy Beast placement at husk_4 adds nothing (Thundersteps claims it anyway).
- NEW behaviour: Tarok Beast_8 moved 8.2" (of 20 possible) to (-6.8,5.7) and ENDED, 12.3" from my nearest Revenant (charge reach 10 + bases) and 13.7" from Commander (12): stopped just outside my melee reach. Beast_2 likewise one move to (-4.3,2.7), but that is 9.3" from Revenant_6 (inside reach; my charge was blocked only by my own Commander/tall terrain). Rule 3: right in spirit, but for 2-cost Clumsy beasts "waiting" means they are bait; fine.
- Raider held on husk_2 (end at once) -> claimed. Right (rule 9).
- Thundersteps stepped 0.6" to husk_4 and claimed. Right.
- Mauler_3 advanced 2 moves to the centre (10,3), alone, but nothing of mine within 20": no risk.
- Bot passed initiative (R2->R3). Low stakes; OK.

### Round 3 (score after: me 12, bot 20)
- LONE COMMIT (non-Seeker): Cabra Mauler_3 (4 cost) walked 12" from (10,3) to (4.7,-9.5), ending 4.3-4.6" from TWO of my Revenants (1.2,-12.5),(2.9,-13.4) (Counterattack), nearest friend Mauler_11 11.6" away, no attack, no claim, nothing won. My three Revenants then charged it (12 -> 7, healed by Consume Carcass). Rules 1, 3, 4, 21. The "not alone into several enemies" gate missed this: it was a MOVE that ends adjacent-ish (4.5") rather than a charge; perhaps the move goal was husk_1 and the danger read did not count my two exhausted? (they were NOT exhausted; they were deployed this round). A good player keeps the Mauler with Mauler_11 at husk_1.
- Tarok Beast_8 (2 cost) charged my Valcarist Priest (4 cost) inside my group of 4, crit 6, then Adrenaline Rush for a second attack (my Ward prevented). Cheap unit trading up: allowed by the new rule and a reasonable trade (Priest at 2 hp). OK. Spell spent on a 2-cost unit (rule 25), but it nearly killed a 4-cost.
- Mauler_11 cast Consume Carcass (banished the dead Beast) to heal Mauler_3 +4, then walked to husk_1 (11.7,-7.2) to claim. Good, but I contested it with one Revenant (11.2,-10.4) and denied 10 -- the bot moved the claimer BEFORE my last activations (rule 9: claimers move last). It had 2 units left vs my 3.
- NEW behaviour (good): Thundersteps (Seeker + Fang carrier) moved 9.5" to (2.0,3.9) next to the Raider (-1.7,3.5) (grouped), behind tall terrain, and ended OUTSIDE the reach of my unactivated units (Sigrith 14.6", Revenant_10 16.4"). Rule 3 + 17: correct.
- Boneclaw Raider (relic carrier, Umbral Cloak) moved 11" off its husk to (-1.7,3.5) next to the tall terrain, ~6.6" from my Priest, ~8" from my front; it did not use Dash. It ends within my Priest's 6" range only. Acceptable (behind cover).
- Bot passed initiative R3->R4 with Mauler_3 at 7 hp engaged by 2 Revenants and the Priest at 5 hp engaged by its Beast: the first activation decided a kill (rule 10). Initiative unchanged (C).

### Round 4 (score after: 20-20)
- Deploy: Primal Totem (stationary, Clumsy) reinforced next to husk_1 at (10.2,-8.7), ENGAGING my Revenant_13 that was contesting -- blocks my reinforcement anchor (engine correctly refused my Herald there) and contests. Good stationary placement (rule 14) whether or not intended. Beast_15 (Clumsy) also to husk_1.
- Tarok Beast_8 cast Unstoppable Rush (spell) for an extra attack on my 5-hp Priest: 3 attacks, Priest survived thanks to 2 Andravon's Protection discards. A second spell on a 2-cost beast in two rounds (rule 25), but aimed at a kill; acceptable.
- Boneclaw Raider (CARRIER, 9 wounded later) moved 2 moves from (-1.7,3.5) to (4.0,0.9) and ended with no attack, inside the charge reach of my Herald (8.6", charge 16), Commander and Revenant_10. Herald charged it. Carrier walked into reach of 3 enemies for nothing: rules 15, 3. NOT stopped by the new carrier rule (perhaps because Thundersteps was 3.6" away -- counted as support).
- IDLE: Cabra Mauler_11 (11.7,-7.2) and Tarok Beast_15 (13.6,-8.0) both ENDED at once beside husk_1 while my lone Revenant_13 (11.2,-10.4) contested it. The Mauler has Knockback 4: one hit pushes the contester off and the husk is theirs; or two attacks with Beast Swarm support. Neither attacked. Rule 20 (prophylaxis: remove the contester), rule 9. This is the "frozen" failure the change risked: 2 idle activations at the husk.
- Thundersteps (Seeker carrier) moved 2 moves (2,3.9)->(6.0,-1.6), no attack, ended 2.4" from my Revenant_6 move range / in reach of Revenant_10 (9.4") and next to my Herald fight. I engaged it with two Revenants. Rule 15 (Seeker walked into contact range of 3 enemies, exhausted, for nothing).
- Bot passed initiative R4->R5 with its Seeker engaged by 2 Revenants and its carrier at 9 hp engaged: the first activation is decisive (rule 10). Third pass in a row.
- Console: andravons_protection lists only "decline", but send({card_name=X}) discards X and prevents 3 (works).

### Round 5 (score after: me 26, bot 15)
- Deploy: Muq'Tovor (9) + Winged Sandals reinforced onto husk_1, engaging my Revenant_13 contester: reinforcement TO THE FIGHT (D improved here; the husk was the fight).
- I killed the Boneclaw Raider carrier (Herald + Rites of Might): +6, bot -10.
- NEW (Seeker leaves): Thundersteps, engaged by two Revenants at (6.0,-1.6) and 17/20 hp, used Fang of the Damned (free attack, hit, +5 heal), then SHIFTED out to (7.4,1.7) (no retaliation). It left a 2-vs-1 Counterattack fight at near-full health instead of attacking twice; it ended still engaged by one of my Revenants after my move, and 2.8" from husk_5 without contesting it. Right in kind (rule 15: the king does not trade in base contact alone), arguably early at 19/20 hp. 1 retreat/shift seen.
- GOOD: Muq'Tovor attacked my Revenant_13 twice (Rend), killing it off the husk (with my Ward 5 prevented). Cabra Mauler hit my Revenant_6 and used Knockback to push it exactly out of engagement so its units could claim (rule 20 -- excellent). It then ended with 1 AP unused.
- I re-engaged both claimers with a Battle Cry move: no claim for either side at husk_1.
- IDLE: Tarok Beast_15 ended at once for the 2nd round running (13.6,-8.0) beside husk_1 (Clumsy, contests only). It could have gone 20" to contest husk_5 (4,0.9), which I was about to claim (I had my claimer move last). Rule 20.
- Bot passed initiative for the 4th round in a row (R5->R6) with Muq'Tovor at 6 hp engaged by my Revenant: the first activation decides a 12-point kill (rule 10).
- My error (blind): I put my Commander on husk_5 engaged with Thundersteps; undone with Actions.undo_last_action (a player UI action).

### Round 6 and result: I WON 58-20, round 6 (mastery)
- Bot passed initiative a 5th time (R5->R6) with Muq'Tovor at 6 hp engaged; I went first and killed it (+12).
- Thundersteps (Seeker, 11/20 hp, engaged by one Revenant, my Herald 5.9" away and Commander 5.8") this time did NOT leave: Fang of the Damned at 11 hp (self-harm 3, rule 15 / "Fang at low hp" repeat), then two attacks, killed my Revenant_10 (Everlasting Heart returned it to hand: +5 only). Ended at 5/20 hp, exhausted, in reach of Herald and Commander: Herald charged and killed it (+10, -10 relic). The new "Seeker in danger leaves" rule fired at 17/20 in R5 but NOT at 11 -> 5/20 in R6 (it had a kill available, so the trade may have scored higher). Rule 15/7: the wounded Seeker should have killed then left, or not used Fang.
- Boneclaw Raider (new, 6) deployed onto husk_1 unengaged and claimed: good. Tarok Beast_15 ended at once for the 3rd round (idle all game: 3 activations, never moved, Clumsy so it could only contest).
- Consume Carcass was cast by the bot during MY activation (as a swift? card text says channel?) to banish my discarded Crossbowman and heal its Mauler: check whether Consume Carcass is legal outside its own activation (ENGINE?).

### Game 1 tallies (bot)
- Lone commits: 1 clear (Mauler_3 R3 walk into my 2 Revenants; died), 1 carrier (Raider R4 walk into reach of 3; died R5), 1 Seeker exposure (Thundersteps R4 walk into reach, then R6 trade at low hp; died). Down from the earlier catalogue (Tarok Beasts no longer charged alone into Counterattack units; Beast_8 charged my Priest with its group out of reach, as a cheap trade-up).
- Waits outside reach (new): 2 right (Beast_8 R2, Thundersteps R3).
- Shift/leave (new): 1 (Thundersteps R5, at 17/20 hp; arguably early, but it kept the Seeker alive a round).
- Idle activations with no purpose: 5 (Mauler_11 R4 beside the husk with Knockback and a lone contester; Beast_15 R4, R5, R6; Mauler_3 R1 at home). Holds that were right: 3 (Raider on husk_2 R2, Mauler_11 R3 claim attempt, Raider_18 R6 on husk_1).
- Good plays: Knockback push to break my engagement before a claim (R5); Totem/Muq'Tovor reinforcing onto the contested husk engaging my contester (R4/R5); focus on my wounded Priest.
- Initiative: passed 5 of 5 times, including 3 rounds where the first activation decided a kill or a carrier's life (rule 10).

## Game 2: me Auric (p1) vs Liena / Kar-Mamok Hard, seed 112 (same terrain and husks as game 1)

### Round 1
- Deploy: Arcane Sentinel (stationary, RNG 10, Overwatch) placed in the home corner (13.9,13.9)->(11.5,11.5): F28 repeat (rule 14; not in step 2's scope).
- Arcane Sentinel ACTIVATED and ended at once. A stationary Overwatch unit should NOT be activated while enemies may move in range: Overwatch needs to exhaust it, so activating it first throws its reaction away (rule 6/14). (Nothing of mine was in range in R1, so no cost yet.)
- Uncaged Experiment (3) ran 3 moves (Single Minded) to (13.5,-3.1) toward husk_1; alone but nothing of mine near. OK.
- Kar-Mamok (Seeker) made exactly Thundersteps' game-1 move: (11.4,13.3) -> (0.2,12.5), 2.66" from husk_4 centre, not within 1" -- no R1 claim. Same short-of-the-husk miss twice in two games (rule 9; looks like a move goal / stopping-distance bug for big-base Seekers).
- Bot passed initiative R1->R2.

### Round 2 (score after: 10-20)
- Reinforced Uncaged_7 next to Kar-Mamok at husk_4 (claims it, ends at once) and Kar-Mamok walked 11.6" to husk_2 (-9.8,8.8) and claimed (Fang). Good claims by reinforcement (G), but the Seeker went to the far west husk alone (my units 15"+ away, so no risk).
- Arcane Sentinel activated and ended again (Overwatch thrown away; my Mauler later walked 6" within its... no, outside its 10" -- no cost yet).
- Uncaged_2 (13.5,-3.1) ended at once, 6.2" from the open husk_1 and 5.6" from my lone Mauler (8.5,-6.0): neither contested husk_1 nor attacked. A refused lone commit (3-cost vs my 4-cost Mauler, alone) -- defensible -- but it also refused the free husk (rule 9/20). IDLE.

### Round 3 (score after: 26-20)
- Deploy: Reckless Researcher (6) at (12,-1.6) toward my 3 units at husk_1.
- LONE COMMIT (with a spell): the Researcher (RNG 4 shooter/caster, role "support"!) cast Trample Through (3 echo) to shift 7" through my Mauler (3 dmg) INTO Hazardous terrain (3 dmg to itself) to (9.5,-9.3), adjacent to THREE of my units, then two melee attacks on my Battlemaster (14 -> 3). Nearest friend Uncaged_2 at 6+". It did not kill; I killed it at once with Onslaught (+6). Rules 1, 4, 12 (a ranged unit used as a melee diver), 19 (entered Hazardous on purpose). The new "not alone unless it wins something now" gate did not stop a spell-shift + attack.
- Arcane Sentinel: activated and ended for the 3rd round (idle, Overwatch never used).
- Uncaged_2: ended at once at (13.5,-3.1) for the 2nd round; husk_1 was claimed by my Mauler that round with Uncaged_2 6" away (it could have contested). IDLE x2.
- LONE CARRIER: Uncaged_7 (Guardian's Aegis carrier, 3 cost +10) moved 3 moves 13" south from husk_4 to (-4.2,4.1), 9.1" from my Seeker Auric; Kar-Mamok 7" behind it. Exposed carrier with nothing won. Rule 15/21. (My Auric's charge was blocked by terrain, so it survived this round.)
- Kar-Mamok (Seeker carrier, 14 hp) walked 11.6" to (1.7,5.5), ending ~11.5" (centre) from my Auric (charge 10): stopped just OUTSIDE my Seeker's reach -- NEW behaviour, right (rule 3). 
- Bot passed initiative again (R2, R3).

### Round 4 (score after: 29-10)
- Deploy: a SECOND Arcane Sentinel to the home corner (13.2,13.2) with no husk open: home-corner reinforcement (D, F11) of a stationary unit (rule 14). It never had a target all game.
- Both Sentinels were used as first "pass" activations each round, letting Kar-Mamok act last: a real use of activation economy (rule 6) -- RIGHT as tempo, though it means Overwatch is never live.
- Uncaged_2 ran 3 moves from its idle spot to (2.7,7.7) beside Kar-Mamok: joined the Seeker (rule 17). Good.
- Kar-Mamok (Seeker carrier) moved 4.5" to (-2.8,5.2) to contest husk_5 (left by its dead carrier), last, after my claimers were committed (rule 9) -- good; it stood next to my Rogarth/Mauler but out of their reach this round.
- I killed the Aegis carrier (lone, R3 walk) with Rogarth: +3, bot -10.

### Round 5 (score after: 33-14)
- Initiative: bot BID Rippling Potential (5, unique) when its Seeker was threatened (first bid of the game, R5): right stake (rule 10), though a 5-cost unique was thrown (rule 26). I let it go (going second was better for me: Kar's Shielded is off once it activates).
- Deploy: Paxos Gorehorn (Frenzied) + Woe-Caster Shaman + 2 Goredrinker Axes reinforced beside Kar-Mamok: to the fight (good, D).
- Gorehorn (Frenzied: must charge) charged my Mauler (forced by its card). I killed it (+4).
- Woe-Caster Shaman (support/caster, RNG 4) moved to (-1.1,4.3) and shot my Rogarth (graze); then stood exhausted 1.9" from its Seeker in my melee group's reach. Rule 12/13 (support in front), mild.
- Uncaged_2 charged my 5-hp Mauler (cheap trade-up, graze 1). OK.
- Kar-Mamok (refreshed, Shielded) waited until my last units, then Fang (self-harm 3) + 2 attacks killed my Mauler (deployed engaged with it) and healed back to 14. Good use of Fang (hit -> +5). It stayed engaged and exhausted next to my Rogarth; I refreshed Rogarth with Endless Rage and took it to 1/14.
- husk_5 (-4.2,4.1): no claim by either side (both contesters engaged).
- Console/placement ARTEFACT: my reinforced Mauler_14 was placed 1.96" from Rogarth (radii 1.18 + 0.89 = 2.07): an OVERLAPPING placement was accepted; afterwards Rogarth (and later Twinblades/Auric) had "path blocked" on every move until the Mauler died. Same family as H1 (reinforcement placement test uses a smaller base than the unit gets).

### Round 6 and result: I WON 43-18, round 6 (mastery)
- Initiative: I bid Truestone Exemplar (7) to go first with Kar-Mamok at 1/14 hp; the bot (14 echo, 4 cards) FORFEITED -- its Seeker's life (20-point swing) was the stake (rule 10). Earlier rounds it passed 4 times when little hung on it (right) and bid once at R5 (right).
- Kar-Mamok at 1/14, engaged by my Rogarth at round start: it never got to act (I went first). The R5 decision that cost it: after killing my Mauler it ENDED adjacent to Rogarth with 0 AP left; at 14/14 (pre-Endless Rage) that was not unreasonable.
- Paxos Gorehorn deployed ONTO Hazardous ground (-2.4,3.0) next to husk_5, took 3 at activation start, ended at once (Frenzied did not force a charge: none legal), and claimed husk_5 (+10). Claim right (rule 9); standing on Hazardous (F30 repeat).
- Woe-Caster Shaman shot Rogarth twice from 4.5" (Goredrinker recoil 1 per shot to itself).
- Arcane Sentinels: 2 idle "pass" activations again (12 Sentinel activations in the game, zero attacks, zero Overwatch shots).

### Game 2 tallies (bot)
- Lone commits: 2 (Reckless Researcher spell-shift into 3 enemies R3, died; Uncaged_7 CARRIER walked alone to 9" of my Seeker R3, died R4). Seeker: Kar-Mamok exposed itself once (R5, ended engaged after its kill) -> died R6. No Tarok-style cheap-unit feeding.
- Waits outside reach (new): 1 clear (Kar-Mamok R3 stopping ~11.5" from my Seeker). Uncaged_2's two "end at once" R2/R3 were refusals of a lone fight, but also refused a free/contestable husk: 1 right, 1 wrong.
- Shift/leave: 0 seen this game (Kar-Mamok never had to; it was never engaged while low before my kill).
- Idle activations with no purpose: Arcane Sentinel x12 (2 stationary turrets never in range), Uncaged_2 x2.
- Holds that were right: Sentinels as tempo passes so the Seeker acts last (R4, R5), Kar-Mamok activated last both rounds.
- Grouped advances: Uncaged_2 joined Kar R4; Gorehorn + Shaman reinforced beside Kar R5.

## Engine / console issues seen (not bot flaws)
1. Placement overlap (console/harness): a reinforcement placed at centre 1.96" from Rogarth with radii 1.182 + 0.8865 (= 2.07) was ACCEPTED; afterwards every move of Rogarth (and nearby units) failed with "path blocked by <the overlapping unit>". The placement test must use the real base of BOTH units (H1 family). Game 2 R5.
2. andravons_protection prompt: ans() lists only "decline" until the hand holds a particular card; send({card_name=X}) works. Console answer list incomplete.
3. Consume Carcass cast by the bot during MY activation (game 1 R6, "option player1 / Citadel Crossbowman" from my discard, healing its Mauler) -- check whether that card is swift; if it is a channel this is an engine timing bug.
4. Everlasting Heart carrier death: bot +5 only, no -10 for me (known open ruling).
5. Seekers with big bases (Thundersteps, Kar-Mamok, both radius 1.182) twice ended their R1 move 2.66" from the husk centre, i.e. not within 1" -- same position in both games. Possibly a bot goal/stop-distance computed with a smaller base (bot flaw or headless base artefact).
6. Totem/Herald deploy hints offered squares that would overlap; refusals were correct ("Place failed: would overlap").
7. Several "table check ... retry_failed" / "no physical card bound" messages: headless relic cards, harmless.
