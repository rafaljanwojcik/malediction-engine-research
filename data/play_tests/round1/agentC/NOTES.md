# agentC notes: two games vs Hard (play console)

## Game 1: me Morrida (p1) vs Hard In'Gor (p2), seed 61

Setup: terrain: Arcane at (0,0),(-10,-6),(6,12),(12,6); Hazardous at (10,-6),(-10,6),(0,-12),(-2,10).
Husks (14,2), (-14,-2), (9,12), (-9,-12). Bot placed two husks (9,12),(14,2) -- both on MY side of the x-axis? (9,12) is near
its own corner row... (corners: bot (-15,15), me (15,-15)).
- Setup bid: I bid Spell Plunder (3), bot bid Gift of Flesh (1). I took initiative; bot took corner 2.
- R1 bot deploy (16 of 20 echo): In'Gor (-14.1,10.1), Cursehost Boar (-11.5,11.5), Spirit Shaman (-13.9,12.7); kept 4 echo, 4 cards.
- Me: Morrida, 2 Deadeye Archers, Umberland Shade (19). I made the bot deploy first, deferred first activation.

R1:
- Bot activated Spirit Shaman (support, rng6) FIRST and moved it to the front (-7.9,12.5), then Battle Cry-granted a move to
  the Cursehost Boar (-4.2,8.2). Boar (Clumsy) then ran 2 moves to (11,3), next to my Shade at husk_3 but NOT within 1"
  of the husk (did not contest; Clumsy -- cannot claim). In'Gor (Seeker) walked 2 moves alone to husk_4 (-14,-0.2) and
  claimed it (Tempest Scepter). Sensible: an uncontested home husk.
- Me: Shade flew 16" to husk_3, claimed (Vengeance and Retribution). Archers + Morrida walked west round the hazard.
- My-seat Hard advice: Morrida's 2nd move into the Hazardous piece at (11.2,-7.3).
- Initiative bid R2: bot bid Heartstab Blast (2); I contested with Curse of Lethargy (3), kept initiative.
R2:
- GOOD (bot): reinforced Fleshripper (6, 18hp) at (12.8,3.0) ENGAGED with my relic carrier Shade + a 2nd boar (9.3,3.7).
  Targets the carrier with reinforcement -- strong idea. I escaped with Telekinesis + flight (Shade to (4,-11.5)).
  Note: Bot.castable_spells for MY seat lists {} with Telekinesis in hand and 5 echo (does Hard ever cast Telekinesis?).
- Boar_8 charged alone 11" into my 4 units: hit archer for 3. Boar_2 later charged alone 14" into the other archer: hit 3.
  Each boar (2 echo, 6hp, Dire 3 = 3 dmg to an engaged enemy that activates, Death Throes 3) killed / crippled a 3-echo
  archer: Dire 3 + a retaliation hit took archer_5 from 5 to dead when it tried to step away; archer_6 at 1 hp.
  This is LONE-UNIT (A) by the letter, but it WORKED: the boar is a suicide harasser and Ranged-Only archers cannot fight
  it. Count: 2 lone boar charges, 1 boar lost (+2 me), 1 archer killed (+3 bot), 1 archer to 1hp.
- In'Gor (Seeker + relic, effective RNG 12 with Tempest Scepter) moved 2 full moves (-14,-0.2)->(-6.5,-4.3) toward my
  group and did NOT shoot (target archer at ~9" was in RNG 12). Ended exhausted, alone, 9" from my units. (A)+(E).
- Spirit Shaman moved 2 moves to (-6.3,1.3); Fleshripper (Clumsy, 18hp, the bot's best melee) walked AWAY from the fight
  (12.8,3)->(8.6,6.1), toward husk_1 (9,12) which it cannot claim (B: Clumsy to husk, x1).
- My-seat Hard advice: archer engaged with the boar -> shoot point-blank (provokes); Morrida -> shoot the boar from 3.5"
  (she would eat its Death Throes 3). Both ignore Death Throes / retaliation.
- Engine/harness: "[Chaotic Impulse] Adrenaline Rush cannot be played (not your unit's activation) -- discarded" after my
  Morrida kill (bot side). Call the Fallen: I picked Deadeye Archer, log "physical mirror failed ... repairing desync",
  and the card is NOT in my hand next round (lost). Initiative bid as holder: ans() offers only "forfeit"; a card bid
  must be send('Card Name') (a string), send({card_name=..}) is refused.
- R3 bid: bot Gift of Flesh (1), me Stitched Corpse (2). Score 12-13.
R3 (score after: me 14, bot 31):
- GOOD (bot): Bloodfrenzy Berserker reinforced at (8.8,8.5) by husk_1 next to the Fleshripper (Clumsy, standing by the
  husk) -- the catalogue's G "relic claims by reinforcement" pattern; claimed husk_1 in the end phase (+10).
- In'Gor (exhausted? no -- fresh) shot my Shade twice from 12" (both grazes, Phasing); the Tempest Scepter free attacks
  hit Thrice Murdered standing in the line: 15 -> 7.
  ENGINE BUG (suspected, strong): Tempest Scepter path attack grazes are NOT prevented by Phasing. Thrice Murdered
  (Phasing) lost 8 = 5 (hit) + 3 (graze). The path damage goes through Combat.apply_damage with
  source_context {source="relic"} (legacies.lua ~6790) with no attack_result, and Phasing's handler
  (templates.lua:380) only zeroes when sc.attack_result == "graze".
- Cursehost Boar (4.. 6hp) attacked Thrice Murdered (Phasing, def 12) twice with POW 3/1 instead of an archer: grazes
  are prevented, so only an 11+ does anything. Wrong target (the 1-hp archer at 5" was not reachable? it was engaged
  with TM only). Minor.
- Fleshripper DITHERING (E): R2 (12.8,3)->(8.6,6.1) north, R3 (8.6,6.1)->(6.5,-1.9) south again; 2 rounds, 0 attacks.
- GOOD (bot), a real combo: Berserker activated, cast Adrenaline Rush on the EXHAUSTED In'Gor -> granted ranged attack
  (RNG 12) on my 2-hp Thrice Murdered -> killed (+8). Then the Berserker stepped 1.7" to stand on husk_1.
- GOOD (bot): Spirit Shaman ran 12" to (-7.5,-9.5), within reach of husk_2, contesting my Shade's claim (denied 10).
  Note: support unit used as a contester -- right here.
- My play: Morrida Necromancy raised the dead Deadeye Archer for free (good card). Thrice Murdered placed engaged with
  the boar = my mistake (Dire + Death Throes cost it 4).
- Harness: Call the Fallen again "physical mirror failed ... repairing desync" -> Umberland Shade NOT added to hand.
  (2 of 2 Call the Fallen searches lost.)
- Bot PASSED the R4 initiative bid (it leads 31-14).
R4 (after: me 18, bot 31):
- Bot reinforced Bloodfeast Raptor (8 echo, Clumsy, flying, Dire 3) at (-9.2,-10.2) next to husk_2: contester, and it
  pinned my Fleshripper there all game (Dire 3 per activation + 2 attacks a round).
- BOT FLAW, NEW (Tempest Scepter friendly fire): In'Gor shot my Shade at (-7.6,-12.8) from (-6.5,-4.3) with its OWN
  Spirit Shaman standing at (-7.5,-9.5) in the line. The Scepter's free attack on every unit the LoS passes through hit
  the Shaman (roll 20 = crit) and killed it: +4 mastery to ME, and the bot lost the only claimer standing by husk_2.
  The shot choice does not price the scepter's path attacks on its own units. (Rules-correct engine behaviour.)
- GOOD (bot): Chaotic Bargain cast (drew Adrenaline Rush). Entrap the Mind (6 echo) on my Deadeye Archer: made it shoot
  my own Morrida twice (and my seat's auto-retaliation answered by hitting my own archer, 8 -> 2).
  Console/policy note: my-seat retaliation_offer auto-answer RETALIATED against my own controlled unit.
- Fleshripper DITHER again: (6.5,-1.9)->(11.1,0)->(6.1,0.2): 5" out, 5" back, net 0. Same again in R5:
  (6.1,0.2)->(11.0,-0.6)->(6.0,-0.2), and R6 finally walked to (1.9,-7.2). FIVE rounds, zero attacks, 18-hp unit (E).
- Berserker (relic carrier) walked from husk_1 to (7.1,-2.0) toward my group: fine.
- My-seat Hard advice: Morrida (8 hp, bot at 31 needing 9, she is worth 10) -> "move toward the enemy (3.1,-7.7)";
  Shade (5 hp, relic) -> "charge In'Gor". Score-blind (G), lone commits (A).
- Bot bid Ravenous Swarm (3) for R5 initiative -- right moment (it then took the first activation).
R5 (after: me 25, bot 37):
- GOOD (bot), decisive: made me deploy first, reinforced a 2nd Bloodfrenzy Berserker next to In'Gor at (-5.7,-6.3)
  and with the FIRST activation charged it 15" into my Seeker Morrida (8 hp -> 4). Score-aware or not, it went for the
  10-point Seeker at the right time.
- Berserker_10 (carrier) crossed the Hazardous piece (took 3) to reach (6.1,-10.8) next to my group, then a round later
  was focused down to 5 by Morrida + Writhing Pain. It regenerates 3 (Everlasting Heart).
- Bot Raptor (9 hp) attacked my Fleshripper twice (hits 5+5) leaving it at 1; In'Gor then shot it dead (+6). Good focus.
- In'Gor did NOT go for my 4-hp Morrida (hidden behind hazard walls -- my LoS search found no In'Gor spot) -> fine.
R6 (bot wins):
- Bot contested my initiative bid with Heartstab Blast (2) against my 3: lost the card AND the initiative.
- Bot deployed Spirit Shaman + Soulwhisperer next to husk_2 (claimers), and both then ENDED their activations
  without acting to stay on the husk: correct.
- Bloodfeast Raptor (5 hp) charged 20" across the board into my 4-hp Morrida: killed (+10) -> 47. Hit and Run move after.
- Berserker_10 at 5 hp: attack + Wild Strike (8 dmg on hit with Berserk) on my Shade_16 instead of retreating.
- In'Gor crit my 2-hp Shade_16 (+3 -> 50). Shaman claimed husk_2 (Veilpiercer) -> 60.
RESULT game 1: bot won 60-33, round 6 (mastery).
My errors: Thrice Murdered reinforced engaged with a Dire + Death Throes boar (cost 4 hp, then died); Morrida left at 8
then 4 hp in reach of a flying spd-10 charger; lost the husk_2 race to reinforcements.
Bot summary game 1: it played WELL in the fight -- reinforcements next to husks and onto my carriers/Seeker, spell
combos (Adrenaline Rush granting the exhausted Seeker a shot; Entrap the Mind), focus fire on wounded units, claimers
holding still. Its flaws: Tempest friendly fire (1, cost it a claimer + 4), Fleshripper dithering (4 rounds),
In'Gor 2 moves without a shot R2, boar suicides (2, but they traded well), Clumsy Fleshripper sent to a husk (1).

## Game 2: me In'Gor (p1) vs Hard Polinore (p2), seed 62

Setup: bot started with 25 echo (Polinore legacy?). Setup bid: me Heartstab Blast (2) vs bot Liastrum Stride (1) -- the
bot again bid its cheapest card for the setup bid (3 of 3 setup bids across both games: 1-cost cards). I took initiative.
R1 bot deploy (17 of 25): Polinore, Spellbound Gargoyle, Conclave Scholar in its corner; me In'Gor + Berserker (17).
R1:
- GOOD-ish: Gargoyle cast Twin Flames (2+Empower) on my two units across the board; Scholar re-cast it via Runefold.
  Chip damage, 5 on my units round 1 for 2 echo.
- Gargoyle (flying spd 8) went to husk_4 but ENDED 3.9" from it (first move only 5.3" of 8): stopped SHORT of the husk,
  no claim in R1 (the owner's item 1, reproduced: 1x).
- Polinore (Seeker, RNG 12, Pinpoint) DITHER: (-14.1,10.1)->(-10,5.7)->(-13.6,5.1): out 6", back 3.6". No action (E).
- R2 initiative: bot bid DEMANIFEST (6, unique: returns a unit to hand, strips its relic) for a low-stakes round-2
  initiative; I mis-picked and bid Ravenous Swarm (3). The bot burned its best answer to my relic carriers (C).
R2:
- Bot (initiative) made me deploy first, then reinforced ONE Gargoyle next to husk_4. Good (G).
- LONE CHARGE (A): Gargoyle_2 (3 echo, 8 hp) cast Liastrum Discharge on In'Gor, then charged ALONE 16" into my 3 units
  (In'Gor + 2 Berserkers), crit-grazed for 1, died to In'Gor next activation (+3 me, +3 echo Essence Binder).
- Polinore: 2 moves (-13.6,5.1)->(-8.7,-5.4) without a shot or a spell (E; 2nd round with no action).
- Scholar (support, 8 hp, RNG 6) walked 6" TOWARD my Berserker to (2.9,7.6) and shot it for 1 (B: support forward).
  It then stood there for 2 more rounds shooting my Berserker (1+1, 1+3 dmg) until I killed it (R4, +4).
- Gargoyle_7 claimed husk_4 (Guardian's Aegis). Me: Berserker_6 claimed husk_3.
R3:
- Bot reinforced Momentum Weaver (6) next to Polinore by husk_2 (claimer) -- G.
- Polinore shot my fresh Raptor from 14" (7 dmg) -- fine. My Raptor charged the Weaver (Dire 3 on it).
- Weaver (4 hp after Dire) attacked my Raptor melee, Knockback 5 used as "push 1" only, then SHOT while still...
  (legal) -> Raptor to 1 hp. Weaver did not step onto husk_2: no bot claim in R3 (Polinore exhausted 6.6" away).
- TARGET PRIORITY MISS: Gargoyle_7 (relic carrier) flew 16" from husk_4 to (1,7), next to my units, IGNORING my 1-hp
  Raptor (8 mastery, in charge reach). Next round it charged my 4-hp Berserker carrier (to 1 hp) and died to it (-10 bot).
  A relic carrier committed alone into the enemy group (A, carrier): 1x, cost the bot 13 points.
- Bot cast NO spell in R3 and R4 with a 6-card hand (echo 7 then 9 -> spent on Weaver, then Bahig'udjin + Shieldmage).
  Echo went to units; at R4 end it had 0 echo and 4 cards (F).
R4 (end: me 40, bot 10):
- Bot passed the initiative bid while I led 23-10.
- Bot deployed Bahig'udjin + Akhenzan Shieldmage by husk_2 -> Bahig claimed it at the end (+10). G.
- Weaver (4 hp) walked ALONE 5.5" toward my group and shot In'Gor (4). I Entrapped the Shieldmage and shot the Weaver with
  it (Bahig'udjin's Protection absorbed one hit; Shieldmage was free-hit by its own Bahig for shooting while engaged).
- Shieldmage (bot's own activation) then walked 12" toward the dropped husk at (0,0) but stopped 6.3" away (would have
  had to enter the Hazardous piece). Polinore shot instead of contesting. My Boneclaw claimed husk_5 -> 40. I WON 40-10, R4.
- ENGINE BUG (suspected): Entrap the Mind ("choose a NON-SEEKER enemy") listed Polinore (Seeker) among valid_targets
  (the bot's own answers exclude her). Not used.
- Harness artefact: the dropped husk of the Gargoyle carrier appeared at (0,0), the centre of a Hazardous piece (in a
  real game it would be at (6,10.2), next to my Berserker). Claiming it cost my Boneclaw 3; contesting it would have
  cost the bot 3 -- the artefact changed the geometry of the winning claim.
- Boneclaw "Dash": the first move did not spend AP (ap=2 after moving); then no move answers offered in the Hazardous piece.

## Summary counts (both games)
A lone commits: 5 (2 boars G1 -- traded well; Gargoyle_2 G2 died; Gargoyle_7 carrier G2 died with relic; Weaver G2).
  G1 also had the bot's reinforce+charge on my Seeker -- a lone commit that WON the game.
B role: Scholar forward to shoot a Berserker (G2), Clumsy Fleshripper to husk_1 (G1). Shaman/Soulwhisperer/Bahig used
  correctly as claimers/contesters (3x good).
C bids: setup bids always the 1-cost card (2/2); Demanifest (6, unique) for R2 initiative (G2); Heartstab Blast (2)
  contest lost to a 3 (G1 R6); Ravenous Swarm bid at R5 G1 was well timed.
D deployment: NO home-corner reinforcements in 2 games (contradicts F11 here): every bot reinforcement went next to a
  husk, a carrier of mine, or its Seeker (12 of 12 placements).
E dithering: Fleshripper 4 rounds oscillating (5" out, 5" back, twice identical); Polinore 2 rounds; Gargoyle short of
  husk_4 (item 1).
F spells: G1 good (Adrenaline Rush on exhausted Seeker -> kill; Entrap the Mind; Chaotic Bargain). G2 Polinore deck cast
  3 spells in R1-R2 (2x Twin Flames + Liastrum Discharge), then NONE in R3-R4 with 6 cards, ending at 0 echo.
G score: R6 G1 the bot went straight for my 4-hp Seeker (10 pts) with a 20" raptor charge -- right; G2 it never
  reacted to being 10-23, 10-30 down (no contest of husk_5, passed initiative).
NEW: Tempest Scepter friendly fire (killed its own claimer, +4 to me); target priority ignored a 1-hp 8-point Raptor.
