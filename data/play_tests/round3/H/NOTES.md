# Round 3 play-test notes, helper H (Hard bot)

Board: round, radius 15. Coordinates (x,z).

## Game 1: me Sigrith (p1, corner -15,-15) vs Auric Hard (p2, corner 15,15), seed 211

Setup: I mulliganed once. Setup bid: me Great Shield (1) vs bot Barter (1), tie, I won roll; took initiative. Bot took corner (15,15).
Bot deploy R1: Auric 10, Primal Totem 2, Twinblades 4; kept 4 echo. Totem in HOME corner (14.3,11.1) (deployment not yet changed; rule 14).

### Round 1
- I deferred first activation.
- GOOD: Totem activated FIRST and prayed (rule 8/13).
- Auric cast Endless Rage on the Totem (refresh) -> Totem prayed a second time later (echo 2->4 at that time, only Twinblades within 6"). A spell card spent for ~1-2 echo: rule 25 questionable (net card loss for tiny echo).
- Auric walked 9.3" alone to (3.6,8.6), toward husk_2 (-9,12). No enemy within 20", so not dangerous; OK.
- GOOD: Twinblades held to the last activation (rule 9). BUT: its first move was only 4" (11.5,11.5)->(13.2,7.9), then 7.2" to (10.1,1.4): ended 5.2" from husk_3 (14,-2), unclaimed. Uncontested husk 13.7" away with 16" of moves: MISSED FREE CLAIM, caused by the short first move (rule 21 not relevant; this is the short-move / claim bug). Possibly terrain (12,4) forced a detour; still a 4" first move.
- Bot passed initiative bid R2 (nothing at stake: OK, rule 10).
- Me: Commander stuck in terrain pocket (my blind error). No claims either side.

### Round 2
- Bot deploy: Astaris Battlemaster (6) reinforced next to Twinblades at (11.5,0.3), 3.3" from husk_3: GOOD (claim set-up).
- Auric (Seeker, alone, nearest ally 20" away) moved 9.4" to (-4.75,14.06), 4.4" short of husk_2 (-9,12) -- it stopped ~15.2" from my Commander_9 (threat 13"): "stops just outside reach" WORKS. But it is a king 20" from its whole group in my half (rule 15/17/21). Not punished only because my units were far.
- Totem activated with no ally within 6" and ended: a waiting move (rule 6), fine.
- DENIAL MADE: I put Commander_9 on husk_2 at (-9,10.2). Twinblades (held last-but-one) charged it from (10.1,1.4) to (-7.9,9.7) to contest. Right idea (rule 20) BUT it was a lone 10-hp unit charging into my Seeker + 2 Commanders 20" from any ally; graze 2 dmg, fully prevented by Andravon's Protection -> Divine Retribution 4 dmg, then Sigrith charged it to 1 hp. Lone commit costing a 4-cost unit next round for one round of denial (rule 1/4). Arguably acceptable as a cheap deny (it did deny a 10-point claim), but it is now dead next round and Auric is left alone.
- POSSIBLE ENGINE ISSUE: that charge moved 19.8" centre-to-centre (10.1,1.4)->(-7.9,9.7); Twinblades SPD 8 -> 2xSPD 16 (+ Boosting 1 = 18?). Exceeds 2xSPD by ~2-4". Check charge length measure.
- GOOD: Battlemaster held to the last activation and stepped 1.7" onto husk_3 -> claimed Fang of the Damned (free claim taken, rule 9).
- Claims: me Knight husk_4 (Reaper's Edge) +10; bot Battlemaster husk_3 (Fang) +10. 10-10.
- R3 initiative: bot PASSED although the first activation decides its 1-hp Twinblades (engaged with my Seeker and a Commander) -- rule 10 miss (mild; it may lack a cheap card? hand 6).

### Round 3
- Bot deploy: Cabra Mauler (4) reinforced next to Auric at (-6.7,13.2), 2.3" from husk_2 that my Commander_9 holds. Good intent (deny).
- I went first and killed Twinblades (1 hp) with Commander_9: 14-10.
- DENIAL MADE (stand on husk): Mauler moved 0.9" to (-7.5,12.9) (on Boosting terrain, 1.6" from husk_2 centre) and cast Call to Arms (Feral Gauntlets onto Auric), 1 AP unused. Contesting husk_2 from a pocket my Seeker could not reach (terrain). GOOD (rule 20). It did not try Knockback on my claimer (fine, the stand already denies).
- Auric (Seeker, 20 hp, full) then RETREATED 11" from (-4.75,14.06) to (0.8,3.4), away from the Mauler it had just been reinforced beside. Leaves the 4-cost Mauler alone next to my Seeker + Commander + Knight (rule 1/17). Not endangered (full HP, my Sigrith exhausted) -- over-timid king? Ended 7-10" from my C7/Priest instead.
- Totem activated with nothing to do (again; it sits in the home corner 20" from every ally -- deployment rule 14, unchanged area).
- Battlemaster (relic carrier, Fang) walked 9" from husk_3 to (6.6,9.2) toward the Mauler, still 14" away: arrives a round late, alone (rule 1, 15 -- a carrier walking toward the enemy).
- No claims (husk_2 contested). Bot passed initiative for R4 again (stake: Mauler on the husk next to my 3 units; whoever acts first... I have initiative anyway). 

### Round 4
- Bot deploy: 2nd Battlemaster reinforced beside Auric at (2.4,1.9). Kept echo.
- PASSIVITY: Mauler (on husk_2), Totem, Auric all activated and ENDED with no action, one after another. Auric (full HP, Feral Gauntlets) sat at (0.8,3.4). Mauler's hold is right (it denies the husk). Auric's is a pure idle activation (rule 6 only if it is a real waiting move; here it never acted later either).
- GOOD: Battlemaster_8 (carrier) moved 9" to (5.0,1.4) next to Auric/BM11: the group is now together (rule 17).
- MISSED FREE CLAIM / DITHER: Battlemaster_11 at (8.0,-4.1), 8" from the open husk_1 (9,-12), moved 3.8" east to (11.8,-4.6) then 4.6" back to (7.8,-2.3): net 1.9", away from the husk (rule 9/21; known short-move/dither). Nothing of mine within 20" of husk_1.
- My hand's Hard advice placed my reinforcement Knight in my HOME corner (-10.1,-14.1) with a husk contest 25" away (deployment, unchanged area).

### Round 5
- Bot deploy: Primal Totem + Truestone reinforced next to BM11 at (8.3,-6.3)/(10.0,-5.0), toward husk_1: GOOD (Totem forward as anchor, rule 14).
- I deferred. Auric moved 7" AWAY from my advancing 10-unit block to (7.6,5.3) and ended (retreat of a full-HP king facing a much bigger force: defensible, rule 15/22).
- GOOD: wounded carrier BM8 (11/14 after my Crossbowman shot) retreated 9.6" to (12.2,-6.6) behind its front (rule 15).
- GOOD: Truestone (bodyguard, Protection 2) walked onto husk_1 (9.3,-9.9) and claimed it at round end (free claim taken; bot 20-14).
- Mauler held on husk_2 again (deny, correct).
- Bot PASSED initiative bid for R6 (5th pass in a row).

### Round 6
- Bot deploy: 2 Twinblades reinforced beside the Mauler at (-9.4,13.7)/(-5.3,12.9) (contest/claim husk_2, threaten my carrier Knight_6) and Rogarth (9) beside Auric at (5.6,6.1). Spent echo to 1.
- Valorous Command from the Totem gave Twinblades_20 a free attack on my Herald: graze 2, prevented by Andravon -> Divine Retribution. Cheap spell into my prevention deck (rule 24: plays into the open hand -- Sigrith's legacy is public).
- Twinblades_20 (4 hp, engaged with Herald) did not act before my Priest shot it dead: the urgent unit not activated first (rule 7).
- Twinblades_19 on husk_2, Mauler on husk_2, Totem_2: idle ends (holding the husk: OK for the two on the husk).
- IDLE STRIKER: Rogarth (11/16 after my shot, Dash, Devastate, 24" threat) activated and ENDED with no move or attack at (5.4,6.2), with my 8-hp Crossbowman 9.3" away and my Revenant 7" away (rules 5/6; passivity worry confirmed). Next activation my Revenant charged it and a Battle Cry'd Crossbowman shot it: 4/16.
- Auric moved 4" toward my Herald and ended (short move, no purpose).
- GOOD: BM11 and BM8 (carrier) and Truestone (carrier) all joined the Auric group at x 5-8: a formed group (rule 17). It never attacked with it.
- GOOD BID: for R7 the bot bid Ring of Vitality (3) for initiative when Rogarth (4 hp, engaged) and Twinblades_19 (4 hp, engaged) depend on it (rule 10). I outbid with Shield of Andravos (4).

### Round 7 (last)
- Bot deploy: Feral Gauntlets + Horned Helmet onto BM11 (item engine, plan-correct) -- but on a unit that then never attacked.
- I went first (won bid) and killed Rogarth (4 hp) with my Revenant: 9 pts.
- GOOD: Auric, engaged with my Revenant, used SHIFT to leave (4.8,8.3)->(8.3,4.8) without retaliation (step-2 feature works). Before it, it cast Barter giving Horned Helmet to Twinblades_19 -- a 4-hp unit engaged with my Knight and about to die (rule 25: cards spent on a doomed unit). It died to my next activation; the Helmet went to discard.
- Valorous Command on the Mauler (1 attack on my Knight_12): pushed it 1" with Knockback; it then Wild Struck twice at 1 hp instead of leaving / being saved; the second was fully prevented -> Divine Retribution killed it. The bot kept feeding attacks into the open Andravon/Ward hand (rule 24).
- URGENT NOT FIRST: the Mauler at 4 hp, 1 hp (the only thing keeping my claim off husk_2) was activated after the Totem prayed (rule 7).
- No DENY of a winning claim: at 37 my Commander + Knight stood on husk_2; BM11 and Truestone (16" away) only walked toward it 5" each and ended (could not reach; the denial was lost earlier by not protecting the Mauler). BM11 (with 2 items) walked past my Revenant at 3.4" without attacking (avoiding Counterattack: acceptable) .
- Result: I claimed husk_2 -> 47-20, WIN round 7.

### Game 1 summary (bot Auric Hard)
Counts: lone commits 2 (Twinblades R2 deny charge; Auric R2 walking alone to the far husk, unpunished). Denials made 2 (Twinblades engage R2, Mauler stand-on-husk R3-R7: held 4 rounds -- best bot play of the game), denials missed 1 (lost the Mauler late). Free claims taken 2 (husk_3 R2, husk_1 R5), missed 2 (Twinblades R1 short move, BM11 R4 dither). Idle activations without purpose ~6 (Auric R4, Rogarth R6, BM11 R7, Totem_2 every round in the home corner x6 -- the Totem is a deployment issue). Short/pointless moves 3 (Twinblades R1 4", BM11 R4 dither, Auric R6 4"). Good plays: Totem pray first, carriers retreat behind front (BM8 R5), Truestone claimer, group formed by R6, Shift out of engagement, the R7 initiative bid. Role misuse: Rogarth (24" striker) never attacked in 2 rounds; Auric's Feral Gauntlets / BM11's 2 items never swung once.
Overall: the bot was PASSIVE. It formed a group and then never used it; it only attacked with granted attacks (Valorous Command) and with its doomed units. My Throne block won by walking forward and finishing exhausted units.

## Game 2: me In'Gor (p1, corner 15,-15) vs Thundersteps Hard (p2, corner -15,15), seed 212
Hazardous 3 terrain board. Bot won setup bid (Consume Carcass 2 vs my Gift 1), took deployment zone; I got initiative R1.
Bot R1 deploy: Thundersteps, Primal Totem, Tarok Beast, Boneclaw; Totem in the home corner again. (My own error: forgot to stage my Boar.)

### Round 1
- Totem prayed first (good).
- WASTED CARD: Boneclaw_4 used Relentless Surge, DISCARDING Thunderous Devastation for a 3" hop (-13.2,13.2)->(-11.0,14.4), then moved 1.6" back to (-12.3,12.8): net ~1" for a card (rule 25; finding F19 again).
- Tarok Beast (Clumsy) ran 20" alone to (5.4,2.6) in the centre -- turned out to be a forward reinforcement ANCHOR (next round a Totem + Boneclaw were reinforced beside it). Clever, cheap (rule 14 done by a moving unit) -- GOOD.
- MISSED FREE CLAIM: Thundersteps (Seeker) moved 3.5" (one move) to (-13.5,7.9) and ended, 9.9" from the open husk_4 (-14,-2) with nothing of mine within 25". 2 moves = 12" would have claimed it R1 (rule 9/23). Repeated R2 and R3 (see below).
- Bot passed initiative R2 (OK).

### Round 2
- GOOD: Totem_7 + Boneclaw_8 reinforced beside the Beast at (7.2,2.5)/(6.6,1.3): forward anchor, 7" from husk_3.
- I put my Berserker on husk_3 (12.4,1.6). DENIAL MADE: Tarok Beast (Clumsy) moved 4.8" to engage it and attacked (contest -- role-correct for Clumsy, rule 16/20). Swarm ignored (attacked first, alone), but OK as a deny.
- Boneclaw_8 (charged by my Fleshripper, 5/12) stayed engaged and attacked twice instead of using Nimble to leave: a wounded 6-cost unit left next to my Fleshripper + In'Gor (rule 7/15) -- it died first thing next round.
- Boneclaw_4: 3 moves (incl. Dash) toward husk_1 -- fine.
- IDLE KING: Thundersteps activated and ENDED in place (-13.5,7.9) -- the deck's best striker and the free husk_4 9.9" away (rules 6/9; unit_roles: Thundersteps must not be passive).
- GOOD BID: for R3 the bot bid Cabra Mauler (4) for initiative with Boneclaw_8 at 5 hp engaged (rule 10). I could not beat 4.

### Round 3
- Bot made me deploy first (it had initiative): GOOD use of the order.
- Bot deploy: Farsight Ambusher + its Berserker beside Totem_7 (forward anchor used again, GOOD). But the Ambusher (RNG 12 shooter) was reinforced 2" from my Fleshripper (rule 12: shooter deployed into melee).
- INCOHERENT INITIATIVE USE: having bid a 4-cost unit for initiative to save Boneclaw_8 (5 hp), the bot's first activation was Totem_7 Pray; Boneclaw_8 never acted -- I killed it with In'Gor's first shot (rule 7, rule 10).
- Tarok Beast stayed on my claimer, attacking (good) -- my Berserker + Fleshripper killed it.
- Ambusher (engaged with Fleshripper) SHIFTED out 3.5" and ended without shooting (rule 12 says leave; fine but spent the whole activation).
- MISSED DENIAL (10 pts): after the Beast died, the bot's Berserker_12 (unactivated, 5.2" from my Berserker on husk_3) attacked my Cursehost Boar (2-cost bomb) twice instead of engaging my claimer. The Boar's Death Throes 3 then hit its own Berserker, Ambusher and killed Totem_7 (rule 20; unit_roles "kill bombs away from your own units"). I claimed husk_3 (+10).
- GOOD: Boneclaw_4 crossed Hazardous (took 3) to claim the free husk_1.
- IDLE KING again: Thundersteps ended in place, 3rd round in a row.
- R4: I bid Gift of Flesh (1); the bot (initiative holder, 3 cards, wounded Ambusher 7/10 and Berserker 12/16 beside my units) FORFEITED (rule 10 miss; compare its 4-cost bid one round earlier).
- Score after R3: me 20, bot 12.

### Round 4 (game 2)
- Bot deploy: Muq'Tovor (9 echo, the deck's brawler) reinforced beside Thundersteps in its HOME corner (-14.1,10.1), 20" from any fight (deployment, unchanged).
- I went first: Fleshripper + Adrenaline Rush killed the Ambusher. Bot answered with Consume Carcass (swift) on its Berserker: fine.
- Totem_2 cast Hunter's Sense (Adrenaline Rush tutor) and prayed: good economy.
- GOOD FOCUS: the bot's Berserker_12 (adrenaline'd Wild Strike earlier) killed my relic carrier Berserker (Boots) with hit + Wild Strike: carrier focus, +7 and -10 to me (rule 4/15 from its side). (My blunder: I walked my carrier into contact.)
- Boneclaw_4 (carrier, 9 hp) only cast Adrenaline Rush for the Berserker and stayed back: carrier safety OK.
- Muq'Tovor walked 9" east toward its carrier: arrives a round late but OK.
- IDLE KING 4th round: Thundersteps ended in place with husk_4 (9.9") free.
- My Boneclaw took husk_2 uncontested (bot had no unit within reach: fine). 33-19.

### Round 5 (last)
- Bot deploy: Cabra Mauler + Berserker reinforced next to its carrier Boneclaw_4 (bodyguards / contest husk_5 next to my units): GOOD (rule 13/15).
- I shot Boneclaw_4 to 3 hp, then Entrap the Mind walked it through Hazardous terrain and parked it beside my units.
- GOOD: as soon as it returned, the wounded carrier activated FIRST and Shifted 5.6" back behind its Mauler (rules 7 and 15 -- step 4 "retreat endangered kings" works).
- Fleshripper charge + Gift of Flesh on my own Fleshripper: Death Throes killed the carrier (bot -10). 39-12.
- Mauler (8 hp) stood on the new husk_6 and ended (hold for the claim: OK).
- At 39 I needed 1 point; I put In'Gor on husk_5 and my Boneclaw on husk_4. Remaining bot units: Thundersteps (9.9" from husk_4), its Berserker (10.7" from husk_5), Muq'Tovor.
  - Muq'Tovor walked 10" to my Soulwhisperer and ended without attacking (could not reach).
  - MISSED DENIAL x2 (game-deciding, rule 20/22/23): Thundersteps activated and ENDED in place (5th idle round in 5) instead of charging my Boneclaw on husk_4; the Berserker charged my Fleshripper on husk_6 (its own claim) instead of my Seeker on husk_5. (I had already reached 43 by killing the Mauler with Heartstab Blast, so it was lost anyway, but the bot did not know the order.)
- Result: WIN 53-22, round 5 (claims: me husk_5; bot Berserker claimed husk_6).

### Game 2 summary (bot Thundersteps Hard)
Counts: lone commits 1 (Tarok Beast R1 -- but used as an anchor, good). Denials made 1 (Beast engaging my husk_3 claimer R2-R3), missed 3 (R3 Berserker hit the Boar instead of my claimer; R5 Thundersteps + Berserker). Free claims taken 1 (Boneclaw husk_1 R3), missed 4 (Thundersteps on husk_4 R1-R4, 9.9" away, every round). Idle activations: Thundersteps 5/5 rounds (the Seeker and best striker never moved after R1's 3.5"). Short/pointless moves: Boneclaw R1 (card discarded for a 1" net move). Good plays: forward anchors via Beast + Totem reinforcements (3 times), carrier focus kill on my Berserker, wounded carrier Shift-retreat, two initiative bids at real stakes, bodyguards around the carrier. Role misuse: Ambusher reinforced 2" from my Fleshripper; Muq'Tovor deployed in the home corner; Berserker killed a Death Throes bomb inside its own cluster (killed its own Totem).

## Engine / console issues seen
- G1 R2: Twinblades charge moved ~19.8" centre-to-centre with SPD 8 (2xSPD 16; Boosting +1 -> 18?). Check the charge-length measure (maybe rim-based plus base sizes, but looks long).
- G2 R5: Chaotic Impulse revealed Cataclysmic Blast after my ACTIVE unit died to Gift of Flesh; engine said "cannot be played (the activation ended) -- discarded". When the dying unit is the active one, the legacy's free spell is always lost. Possibly a rules question (the activation ends on the active unit's death) -- flag for ruling.
- G2 R5: my Boneclaw at (-12.4,-2.0), 1.6" centre-to-centre from husk_4 (-14,-2), was not offered a claim (only husk_5 was). Either its base + husk radius put it >1" rim (try() gave no warning), or a claim-eligibility issue. Worth a check.
- Console: relic claims print "no physical card is bound ... Move it under the unit by hand" and "table check ... desync" every claim/death (headless artefact). Granted attacks (Battle Cry / Adrenaline / Divine Retribution) print the die roll but not the hit/graze/damage line. ser() is not defined in the console (play_console.md names it). card() prints and returns nil.
- Helm of Wrath Resistance 2 applies to Hazardous damage (3 -> 1): looked surprising but is consistent with the card.
