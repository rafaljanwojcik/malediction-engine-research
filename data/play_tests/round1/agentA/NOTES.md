# Agent A play notes (2026-11-14)

## Game 1: me Auric (p1) vs Hard Vorendal (p2), seed 41

Setup: terrain 4 Concealing/Obscuring walls (0,0) (-12,-4) (-10,8) (-6,-12) + 4 Boosting. Husks (-14,2) (14,-2) (9,-12) (-9,12).
- Setup bid: bot bid Shadow Shroud (2) vs my Barter (1), won, chose DEPLOYMENT ZONE (corner (+14,+14)) rather than initiative. I got initiative.
- I deferred deploy order; bot deployed first: Vorendal (14.1,10.1), Dead-at-Arms (11.5,11.5), Disciple (13.9,12.7), Prowler (10.5,12.9) = 23 echo, all in the corner (normal for R1).
- Me: Auric (-11.7,-11.9) + Feral Gauntlets, Exemplar (-13.9,-10.4). 1 echo left.
- CONSOLE: deploy_equip_select offered only "done" for my seat (no equip answers); had to drop the card via Bot.find_card_object + onObjectDrop, then send({target_id=..., confirmed=true}). Harness/console limitation, not bot.

R1: I deferred. Bot: Prowler (10.5,12.9)->(5.8,6.4)->(-1.7,9.2) (16" walked, ends 7.8" from husk_2, heading round to husk_4); Dead-at-Arms to (0.2,7.3); Disciple to (6.7,3.2); Vorendal to (7.7,5.8). No claims R1 (nothing could reach). Bot BID for initiative (Brutal Outburst, a 2-cost damage swift) at end of R1; I forfeited.
R2: bot won init, made me deploy first, went first.
- (A, carrier alone) Prowler ran ALONE 13" to husk_4 (-12.5,2.9), my side of the board, 15" from its nearest ally, 6-9" from my 3 units. Claimed Reaper's Edge (+10). A good player claims too, but not with a lone 12-hp unit sitting next to 3 enemies with no follow-up.
- Archer (deployed (-3.7,8.4) as reinforcement) shot my Mauler twice from 8" and stayed at range: GOOD (role respected).
- (A) Dead-at-Arms (10hp, Swarm wants an ally on target) charged my Mauler from (0.2,7.3); alone with no ally engaged (Swarm unused). Hit 3.
- Vorendal (Seeker) + Disciple walked to husk_3/husk_1 on the far side (good for score).
- Me: my own Mauler blocked Exemplar's lane (my blind-play error); charges unavailable (LoS through own units/wall).
- Initiative bid end R2: I bid Feral Gauntlets(2), bot contested with Price of Devotion(2): tie -> I won. Bot spent a card to contest and lost on the tie rule (challenger wins ties): a wasted card.
R3: bot reinforced Stitched Corpse (CLUMSY, cannot claim) at (11.3,-3.1) next to husk_3 and an Archer (8.5,-8.5) by husk_1 (F25 Clumsy-to-husk again, although Vorendal did the claiming there).
- (A, carrier) Prowler WITH RELIC (12hp) charged my 8-hp... no, my 2-hp... Mauler (it had 8 then) inside my group of 3 (Auric 20hp 2.6" away, Exemplar). Dealt 6. Then exhausted, adjacent to Auric. I killed it the same round (Valorous Command x2 on Auric: crit 9, then nat-1 +2 via Caldera's Fist). Bot -10, me +7.
- Dead-at-Arms attacked the 2-hp Mauler twice (absorbed by my Exemplar Protection) - fine.
- (B) Archer_10 walked (8.5,-8.5)->(-0.3,-3.4): 2 moves toward my group, no shot, ends 5.9" from my Exemplar and alone. Archer_8 shot the Mauler (killed it, +4) then moved to husk_2 and claimed. Good.
- GOOD: three claims in one end phase (Archer_8 husk_2, Disciple husk_1, Vorendal husk_3): +30 -> bot 36, me 7. The spread-to-husks plan scores hugely when I have no unit near those husks.
- HARNESS: Prowler's husk appeared at (0,0) (inside the central wall piece) instead of (-9.1,0.9) - known headless artefact; it removes my chance to claim a husk next to my own group.
- R4 init: bot bid Dreadheart's Presence (4, unique swift); I outbid with Astaris Battlemaster (6).
R4: bot (first to deploy) reinforced Stitched Corpse (-0.1,-1.6) + a 2nd Prowler (-1.6,-2.1) next to Archer_10, i.e. next to the (0,0) husk and 4.5" from my 7-hp Exemplar. Bot at 36: needs 4.
- I killed Dead-at-Arms (Persist, then crit) first activation; deployed Exemplar#2 next to the wounded one (Protection absorbs kept it alive vs Archer_10 two shots).
- **(G, MISSED WIN)** Prowler_12 at (-1.6,-2.1), ~2.6" from husk_5 (0,0), engaged only by my Exemplar13 (I moved in + grazed it). Bot answered with two melee attacks (2 grazes) and stayed engaged. With Nimble it could have stepped 2" east, unengaged, next to the husk and claimed at end phase: +10 -> 46 -> WIN in R4. Bot never treated husk_5 as a target all R4-R5 (no unit moved to it, although Archer_10, Dead-at-Arms_14, Corpse_11 stood 1.6-3.4" from it). Possibly because of the harness artefact (husk at (0,0) inside the wall piece) - flag as maybe-harness.
- (B) Archer_8 (relic carrier, Veilpiercer, range 11) left its safe husk corner (-7.8,11.2) and walked to (-5.3,5.7) to shoot (1 shot, graze); then next round it was exhausted, in my Seeker's charge range. Carrier advancing for one graze.
- (A) Disciple (relic carrier, Everlasting Heart) walked (8.8,-10.5)->(-3.6,-6.4), ending in base reach of my Exemplar and 5" from my Seeker; it never used Curse (Curse 3: 1 echo per enemy within 6") - it walked into 6" of 3 of my units and ended without cursing (F: skill unused). I killed it next round with Auric charge + Valorous Command (Rend).
- (A) Vorendal (Seeker, relic) walked (12.3,-2.7)->(3.3,-5.3) toward the fight.
R5: bot bid Price of Devotion (2; a swift that saves a unit from lethal damage) for initiative - it threw away its carrier-protection card to win the bid; I forfeited. Bot deployed Dead-at-Arms + Sestinar the Silent (9) next to the fight.
- GOOD: Archer_8 shot my 4-hp Exemplar twice (I absorbed both onto Exemplar13 -> 2 hp); Prowler then killed Exemplar13 (+7 -> 43). Target choice good (weakest, 7-pt units).
- After that the bot was at 43: everything else was surplus, but it kept attacking - irrelevant.
- (E/C) Vorendal: two moves (5.0" + 2.2") to end next to my Seeker without attacking, though it could have charged (10" range, 8" away; LoS unclear). Stitched Corpse_11 and Dead-at-Arms_14 activated and ended with no action at all (idle), 6" from my 4-hp Seeker.
- Sestinar (Hit and Run) moved 0.9" and attacked Auric (hit 7) and ate Auric's Counterattack (6); stayed adjacent and died to my next activation (2 grazes). Hit and Run not used to step out. 9 echo lost.
RESULT game 1: bot won 43-22 at end of R5 (mastery). Main reason: three uncontested claims in R3 (+30) by spreading Seeker/Disciple/Archer to the three far husks while I fought the lone Prowler on my side. That is a GOOD bot pattern: it traded a lone 7-echo carrier for 30 points.
ENGINE (suspect): Disciple with Everlasting Heart (relic) was defeated by my Auric -> "card returns to hand", a husk_6 appeared, BUT player2 mastery stayed 36 (no -10 for losing a relic). Rules s11: owner loses 10 when a relic-equipped unit is defeated. Check the Everlasting Heart defeat path. (Also husk at (0,0): known headless artefact.)
ENGINE/console: my Rebounding Throw was never offered for Auric (RNG 0); fine by rules (RNG 0 can only range with a bonus). Endless Rage worked.
MY-SEAT HARD ADVICE (bad): R5 deploy: "equip Horned Helmet on Exemplar_6" (a 4-hp unit about to die: adds 2 mastery to the bot's kill). R2: Mauler reinforcement placed IN FRONT of the Exemplar toward the enemy. Caldera's Fist +2 ranked first on a hit that Rend would finish anyway (would give the opponent +2).
  -> CHECKED in lua/effects/legacies.lua ~2099: the Heart handler's SCOPE FENCE says "Still OPEN, deliberately not decided: (2) whether s11 Losing Relics -10 carrier penalty applies". So a known open ruling, not a new bug - but it DECIDED this game: with the -10 the bot ends R5 on 33, not 43, and the game goes on.


## Game 2: me Polinore (p1) vs Hard Auric (p2), seed 42
Setup: bot mulliganed ("too few early units"), bid Call to Arms (2) vs my Stride (1), took DEPLOYMENT ZONE (corner (-15,+15)) again over initiative. Husks (-12,-1) (12,1) (-9,-12) (9,12).
R1: bot deployed Auric + Mauler + Twinblades Skirmisher (18 of 20 echo). I deployed Polinore, Devourer, Gargoyle, deferred.
- Mauler (-11.5,11.5)->(-7.9,6.6)->(-8.3,0.6): ends 4.0" from husk_4 (detour round the Arcane piece at (-12,6)); Auric walked to (-9.3,3.6); Skirmisher 16" to (2,12.2) toward husk_1. Nobody could claim R1. Bot passed the init bid.
- Me: Gargoyle flew to husk_3, claimed Guardian's Aegis (+10).
R2: bot deployed NOTHING with 6 echo and 5 cards (saving).
- Auric cast Call to Arms (got Horned Helmet, Hammerhaft draw), walked to husk_4. GOOD use of the Auric legacy combo.
- Skirmisher walked to husk_1 (7.5,12.0) ALONE, 20" from its allies; Mauler left husk_4 for husk_2 (ends (-5.1,-10.7), 4.1" short again).
- End R2: Skirmisher claimed Fang of the Damned, Auric claimed Reaper's Edge (+20). 10-20.
- (my error) My Polinore got boxed in by my own Gargoyle + the Astarian Pathways piece: only one legal move (south).
R3: bot reinforced a 2nd Mauler next to husk_2 (the reinforce-and-claim routine, GOOD); bot passed the init bid while its 7-hp Mauler... (n/a yet).
- I cast Liastrum Discharge + (Dual Spell) Twin Flames on the Skirmisher carrier and Auric: Skirmisher 10->4.
- (A) Mauler_2 LEFT its husk-anchor job and charged ALONE ~15" into my 4 units (onto a Gargoyle), then cast Valorous Command for a 2nd attack (nat 1). Graze 2 total. It died next round (+4 me).
- **(NEW, carrier suicide)** Skirmisher (relic carrier, 4 hp) charged into my group onto Gargoyle8 (hit 3), then used FANG OF THE DAMNED ("suffer 3 damage to make a free attack") at 4 hp -> 1 hp, crit-grazed. My Gargoyle then killed it with a 1-dmg crit graze. Bot -10, me +4. The relic's self-damage cost is not checked against the carrier's health.
- Auric (Seeker, carrier) walked to (-2.5,-1.9) ahead of everything.
- End R3: Mauler_7 claimed husk_2 (Everlasting Heart). 14-20.
R4: bot passed init bid again (its 7-hp Mauler sat engaged in my group: first activation would have let it act/escape).
- GOOD: bot reinforced Skirmisher + Truestone Exemplar next to Auric by the (0,0) husk: three units together, contesting/claiming.
- Bot Exemplar_10 activated and ended without acting, standing 1.9" from the husk: correct (holding to claim).
- (E, detour) Auric (carrier, 14hp) (-2.5,-1.9)->(-3.7,-6.7)->(1.2,-5.8): 9.8" walked for 4.7" net, ended alone 5" from my Weaver, no attack.
- (A) Mauler_7 (carrier, Everlasting Heart) walked from its safe husk (-7.1,-11.4) to (4.3,-9.5), toward my group.
- My Polinore killed Mauler_2 (2 shots); Weaver shot + Discharge killed Skirmisher_9 (+4 each). My Gargoyle8 contest of husk_5 failed by 0.0" (my geometry error: Gargoyle base 0.591, husk 0.4).
- End R4: Exemplar claimed from deck (Veilpiercer) +10. 22-30.
- R5 init: bot bid Rebounding Throw (2); I won with Neutralizing Ward (3).
- MY-SEAT HARD ADVICE: R3 Gargoyle reinforcement placed in the HOME CORNER (10.1,-14.1) (pattern D from my seat); R4 Weaver at (10.5,-0.5), between my Seeker and the terrain = would box Polinore in again. Dual Spell's second channel is NEVER in the answer list (engine accepts it via send) -> the bot cannot use Polinore's Dual Spell (NEW).
- CONSOLE: mv() refuses Flying moves ("exceeds speed") that validate_move/try accept; send({action="move"}) works.
R5: bot deployed a Truestone Exemplar (7) in its HOME CORNER (-13.2,13.2) (pattern D: no husk open).
- My Polinore: shot Auric (hit 4) + Discharge (4+1) + Runefold Discharge from discard (Dual Spell): bot Exemplar_10 ABSORBED the last one with Protection (GOOD: saved its Seeker carrier at 5 hp).
- Bot Exemplar_10 (carrier) shot my 1-hp Gargoyle on the husk (kill, +3) then moved 3" toward my group.
- My Weaver: 2 shots (crit graze 1, hit 4); bot answered Caldera's Fist -2 (destroyed its own Horned Helmet, +2 me) to keep Auric at 2 hp (GOOD defensive card use) - then my Runefold Twin Flames killed Auric anyway (+10+... -10 them). 34-23.
- (F) Bot cast ENDLESS RAGE (5 echo) on its exhausted Exemplar_10 just to shoot my Weaver twice (2 grazes, 4 dmg). Then Mauler_7 (carrier, 5 hp after my Devourer crit) walked into contact with my Devourer and did not attack.
- (F) Exemplar_10, refreshed, did not step 1" to contest the (0,0) husk I could have claimed.
- Exemplar_12 walked from the corner to the (0,0) husk area (good, claim prep).
- (C) END R5: bot PASSED the initiative bid while I was on 34 needing 6, its 5-hp carrier engaged with my Devourer and its 9-hp carrier in my Weaver's range. With the first activation it could at least have moved them.
R6: bot redeployed Auric from the Seeker zone right next to the (0,0) husk (GOOD).
- **(NEW, absorb kills the carrier)** My Polinore graze 3 on the 1-hp Mauler: bot's Exemplar_10 (6 hp, carrying Veilpiercer) absorbed it (Protection) -> 3 hp. Then my Twin Flames (3 to Mauler, 3 to Exemplar): bot absorbed AGAIN -> Exemplar_10 died (its own 3 + absorbed 3). It traded a 7-echo relic carrier (+7 me, -10 it) for a 1-hp 4-echo Mauler that survived only until my next activation. The absorb decision does not weigh the absorber's own health/cost/relic.
- Auric: Valorous Command for the 1-hp Mauler to attack (1 dmg), Reforge Horned Helmet back onto itself, stayed by the husk. Exemplar_12 + Auric claimed BOTH husks at (0,0) (+20) - but I was already on 45.
RESULT game 2: I won 45-33 at end of R6 (mastery). Kills: Skirmisher x2, Mauler x2, Auric, Exemplar_10 (3 of them relic carriers).
HARNESS: husks of dead carriers all appear at (0,0); two husks stacked there were claimed by two units in the same end phase.
ENGINE (again): Mauler_7 with Everlasting Heart defeated -> "Red gains 4; returns to hand", no -10 for its owner (same open ruling as game 1).

## Summary counts (both games)
- A lone/forward commits: 11 (G1: Prowler to husk_4, Prowler-carrier charge, Dead-at-Arms charge, Archer_8 carrier advance, Disciple carrier advance, Vorendal advance; G2: Skirmisher to husk_1, Mauler_2 15" lone charge, Skirmisher-carrier charge, Auric carrier advance, Mauler_7 carrier advance). 5 relic carriers killed by me (Prowler, Disciple, Skirmisher, Auric, Exemplar_10); 4 of them had walked/charged into my reach.
- B role: archers mostly kept range and shot (good, 4 activations); 1 archer walked 2 moves up without shooting; Disciple never used Curse; Sestinar never used Hit and Run; Clumsy Stitched Corpse reinforced by a husk once.
- C initiative: G1 bot bid 4 times (2 lost, burning Price of Devotion / Dreadheart's Presence / Brutal Outburst - its best swifts - as bid fodder); G2 bot passed 4 of 5 bids, incl. R5 when the game hung on it.
- D corner deploys: 1 bot (G2 R5 Exemplar), 1 my-seat advice (G2 R3 Gargoyle).
- E: Mauler ends 4.0"/4.1" short of a husk twice; Auric 9.8" walked for 4.7" net; Vorendal 2.2" second move without attack; 2 bot units activated and did nothing (G1 R5).
- F: Vorendal deck cast ZERO spells in the action phase in 5 rounds (only as bids); Auric deck used Call to Arms, Valorous x2, Endless Rage, Caldera -2, Reforge (much better).
- G: G1 R4 missed a game-winning claim (Prowler 2" from husk_5, engaged by one of my units, Nimble); bot ignored (0,0) husks in G1 entirely (maybe harness).
