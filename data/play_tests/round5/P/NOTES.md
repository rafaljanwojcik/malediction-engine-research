# Play-test 5 (snap_s8) -- two games vs Hard

Tester: piloted seat by hand through scripts/play_console (snap_s8). Board is the fixed layout (husks at
(-12,9) (-2,14) (12,-9) (2,-14); Hazardous Noxious Fleshgardens at (0,0) (-4,-12) (8,-10) (-12,-6);
Concealing/Obscuring Deathshroud Mire at (-12,4) (-4,12) (10,6) (13,-4)). Console limits apply: I cannot
see the board; my own swift reactions are answered by my seat's bot policy.

## Game 1 -- me player1 Vorendal (Heartlock) vs Liena:hard (seeker Kar-Mamok), seed 5301

**Result: I won 55-51 at the end of round 8 (mastery).** Bot was ahead 48-44 going into the last
activations of R8 and threw it (G1-1 below).

Flow: I took the deployment zone (corner 2, (-15,15)); bot kept initiative. I was passive R1-R2 (no
moves, only the free husk_2 claim next to my zone, Martyr's Vexillum). Bot: R1 Nariev claims husk_1
(Tempest Scepter), R2 Paxos claims husk_3 (Fang of the Damned). Fight from R3.

### Bot mistakes (game 1)

G1-1 **R8, last bot activation: Seeker charges a relic carrier while winning, hands me the game.**
Score bot 48 / me 44 (bot wins at end phase if nothing changes). Kar-Mamok (Seeker, 10+1 Axe =
11 mastery, 12/14 hp) at (1.9,5.3) charged my Disciple_5 (Trapjaw Chain carrier, 8 hp) at (-3.4,8.3)
and killed it: +3 bot, -10 me, but the carrier's husk dropped at (-3.4,8.3) in the middle of my
units with no bot unit able to contest. Kar ended at (-1.8,7.4), exhausted (Shielded off), 11 hp after
Recoil, within reach of three of my refreshed units. My DaA charged + archer shot twice: Kar dead
(+11), DaA claimed the dropped husk (+10). Final 55-51 for me. A strong player at 48 vs 44 does
nothing risky with the last activation: keep Kar out of reach (or attack a non-carrier). The bot did
not weigh (a) the claimable husk it creates by killing a carrier next to my army, (b) its exhausted,
unshielded Seeker left adjacent to 3 activations, (c) that it was already winning. Sure: high.

G1-2 **Out-and-back moves (the fix did not hold).** Observed repeatedly:
 - R4 Paxos_11 (Frenzied) (-2.8,-5.1) -> (-5.9,-5.1) -> (-2.8,-5.1): exactly back to the start.
 - R5 Paxos_11 (-2.8,-5.1) -> (-6.1,-5.0) -> (-2.6,-6.9).
 - R4 Paxos_13 (-12.5,-0.9) -> (-5.4,-4.6) -> (-8.6,-4.2) (end point reachable with one move).
 - R4 Uncaged Experiment (Single Minded, 3 moves) (2.0,-5.4) -> (-0.4,-5.0) -> (2.9,-5.3) -> (-0.6,-5.1).
 - R5 Uncaged (-0.6,-5.1) -> (-5.4,-5.4) -> (-3.2,-5.0).
 Net zero-ish displacement for a full activation. Sure: high (log lines quoted).
 (Checked: from the staging spots the Frenzied Paxos had no legal charge -- validate_charge said valid
 but every landing was blocked by the hazard / my own units -- so not a Frenzied violation.)

G1-3 **Seeker Kar-Mamok idle / crawling for 5 rounds.** R1 one move (4"), R2 idle (6 legal moves
probed, `reachable` 6/26), R3 two moves, R4 one move, R5 idle, R6 two moves. The strongest melee piece
(with Goredrinker Axe from R2) never joined the fight until R7. R1 it could also have walked onto
husk_3 (11" away, 12" of move) for a free relic in its own corner; Paxos took it in R2 instead (one
round of tempo / 10 mastery later). Sure: medium-high.

G1-4 **Walked through Hazardous terrain for nothing.** R2 Uncaged Experiment move 2 (10.7,-9.8) ->
(6.8,-6.7) crossed Noxious Fleshgardens (Hazardous 3): "Uncaged Experiment crosses Noxious
Fleshgardens -- Hazardous 3", 8 -> 5 hp, no enemy within 25". A path around existed (it is a
2"-wide strip). Sure: high.

G1-5 **Idle activations R1-R3.** R1 Uncaged Experiment activated and ended (0 moves); R2 Kar idle;
R3 Uncaged idle (2.0,-5.4). Not a stall overall (see "block" below) but whole activations wasted.

G1-6 **R6 Uncaged Experiment (5 hp, 3 mastery) walked into my reach and stopped without
attacking** at (-8.4,2.0) while I was at 32 and it at 36 -- exactly the kind of cheap kill I needed. It
was dead next round. Sure: medium.

G1-7 **R5 no reinforcements with echo 12 / hand 7.** The bot deployed nothing in R5 (it later used
the echo on Trial of Stone, Choice of Brutality, Trample Through, so arguably deliberate). Low.

### Things the bot did well (game 1)
 - Nariev sniped from 13-16" all game (Tempest Scepter range), focused the relic carrier DaA_1, and
   the Tempest chain hit Vorendal behind it. Very good target choice.
 - **R5 Trample Through x2**: Nariev cast it on Paxos_13 to shift over my 1-hp Vexillum carrier (kill,
   relic swing 13) into my army, then Uncaged cast it again to shift Paxos_13 back out over Vorendal
   (3 more damage). Strong, coordinated play.
 - Trial of Stone / Choice of Brutality on my 1-hp DaA (kept the 3-cost card, banished the 1-cost
   one, exactly enough damage).
 - R8 two Arcane Mirrorings off my archer's shots: Shaman free ranged attacks killed Vorendal through
   Persist. Excellent swift use.
 - Initiative bids at the right moments (R6 Mind Harvest, R7 Arcane Sentinel, R8 Researcher).
 - Kept the Fang relic carrier Paxos_11 out of my reach from R6.

### Block / staging (game 1)
Bot gathered at a staging area around (-6..-2, 0..-7) in R3-R4 (Nariev (3.6,-3.6), Uncaged,
three Paxos), i.e. just outside my threat range -- good. But first contact was ONE unit at a time:
R4 Paxos_14 attacked alone (DaA_2 had walked into it), R4 Reckless Researcher charged alone, R5 Paxos_13
charged alone, Kar-Mamok arrived three rounds later. The block did not arrive together; it hovered (the
out-and-back moves) and trickled in. Stall? No -- it advanced while I was passive (Nariev and
Uncaged to centre in R2, reinforcements forward in R3), so the passive test was "advances slowly, does
not stall, but leaves the Seeker behind".

### Engine items (game 1)
E1 (bug, medium): **Dreadful Command does not trigger on Corpse Explosion.** Heartlock legacy
"Dreadful Command": "During an ally's activation, whenever you play a damage-dealing spell, a non-Seeker,
Fallen ally you own may perform an attack or a move after that spell resolves". Corpse Explosion: "Deal 3
damage to all other units within 3 inches. That ally is defeated." legacies.lua
`_register_dreadful_command` gates on `_DAMAGE_EFFECTS[def.effect]` and Corpse Explosion's effect is
`corpse_explosion`, not in the list. Repro (g1, R7): during Deadeye Archer's activation
`send({action='spell', card_name='Corpse Explosion'})` `send({target_id=<own Stitched Corpse>})` -> no
`dreadful_command` prompt (Forced March / Brutal Outburst do raise it). Caveat: no enemy was inside the
blast; if the intended reading is "a spell that dealt damage", it is a question, but the gate is on the
spell type, not the damage dealt, so it would not fire with enemies inside either.
E2 (question): Martyr's Vexillum absorb prompt offered `{absorb=false}` only in `ans()`; `send({absorb=true})`
worked. Fine, just noting the console shape.

## Game 2 -- me player2 Thundersteps (Storm's Eye) vs Sigrith:hard (Andravon), seed 5302

**Result: I won 41-20 at the end of round 6 (mastery).** Board for this seeker pair: husks (9,12)
(14,2) (-9,-12) (-14,-2); Boosting at (0,0) (-12,4) (6,12) (6,-12); Hazardous at (-6,-10) (12,-4)
(-4,12) (12,6). (The brief's "same layout for every seed" is right; the layout differs per seeker pair,
as the guide says.) I won the setup bid and took corner 1 (15,15); bot corner 4.

Flow: R1 bot claims husk_2 (Sigrith, Helm of Wrath) and husk_4 (Crossbowman, Guardian's Aegis); I claim
husk_1 (Everkeep). R2 I claim husk_3 (Muq'Tovor, Trapjaw). R3 I kill a lone Crossbowman, R4 the Herald
charges in alone, R5 the Herald dies, R6 the Revenant and the Knight die -> 41.

### Bait results
 - **Cheap bait (Tarok Beast, 2 echo) in the open at (2.7,2.1), inside my group's reach, R3-R5: NOT
   bitten.** The Herald (spd 8, Flying, 16" charge) was in range and stepped BACK (-7.3,-1.5) ->
   (-8.1,-4.1) in R3. Good.
 - **Real opening R4: my forward pair Muq'Tovor (relic) + Boneclaw at (-0.5,-7), ~10" ahead of my main
   group.** The bot punished it, but one unit per round: R4 the Herald of Salvation (8 echo, Unique)
   charged Muq ALONE (5 dmg) while the Knight ended idle, Sigrith retreated and the Revenant only walked;
   R5 the Revenant (through hazard), the Knight and Battle-Cry shots followed, after the Herald was
   already dead. Muq went 18 -> 6 but survived. Verdict: punishes, piecemeal.

### Bot mistakes (game 2)
G2-1 **R4 lone Herald charge, dead next round.** Herald (-8.1,-4.1) charged Muq'Tovor at (-0.4,-8.0);
support: Revenant (-5.4,-3.7) only moved, Knight (-8.7,-2.2) ended without moving, Sigrith (-9.9,-4.1)
moved 1". It was in reach of 5 of my units; R5 it died (Muq x2, Boneclaw, Ambusher, Tarok charge): +8
for me. "A lone charge that dies next round is refused" did not hold. Sure: high.

G2-2 **R2 Crossbowman_9 ran 14" ahead of its army** ((-8.4,-4.5) -> (-2.7,-2.8) -> (5.3,-2.7) with the
Boosting centre) to 8" from Muq, 10" from Thundersteps, 14" from its nearest ally. Dead R4 (+3). Sure: high.

G2-3 **Out-and-back / pointless moves again.** R4 Warfront Commander (-10.3,-6.9) -> (-11.7,-10.3) ->
(-10.8,-6.7) (net 0.5"); R5 Sigrith (-13.3,-7.1) -> (-10.9,-11.5) -> (-11.0,-6.5); R2 Sigrith dogleg
(-10.5,-10.2) -> (-13.2,-7.3) -> (-9.9,-5.2). Sure: high for the Commander.

G2-4 **Seeker / buffer far from the army.** Sigrith (Aura of Fortitude +1 DEF within 6", Heal 3,
Smite, two relics + Great Shield) never came within 8" of a fight. R4-R6 it walked back and finally
north-west to (-13.7,1.1), 12"+ from its engaged units, while the Revenant and Knight died without the
aura. Sure: high.

G2-5 **Hazardous terrain.** R5 the Armored Revenant's charge path "crosses Noxious Fleshgardens --
Hazardous 3" (12 -> 9; it died next round). R6 the Guardian's Aegis carrier Crossbowman_8 *shifted into*
Noxious Fleshgardens ("enters ... Hazardous 3", 6 -> 4) to escape. The policy's own answer list for MY
seat also ranked hazard-crossing moves first (R2 Muq option 1 (12.377,3.057) = haz 3; a Tarok option
(6.95,2.97) = haz 3). Sure: high.

G2-6 **Card economy / echo flood.** Hand 0 by R4: Andravon's Protection discards (Enforce Balance on a
2-dmg graze, Rites of Might on a 5-dmg graze), Shield of Andravos, and two lost initiative bids with
Answer the Call (R4, R5), both beaten by my higher card. From R5 the bot sat on 19 -> 28 -> 32 echo with
nothing to deploy; R5 and R6 it deployed nothing (only Great Shield). Sure: medium-high (the second lost
bid is the avoidable part).

G2-7 **Idle activations.** R4 Knight of Astaris ended without moving, my forward pair 9" away, while
the Herald fought alone. (R1 the Revenant also ended without moving.) Sure: medium.

G2-8 R5 Valcarist Priest_15 Prayed then moved next to the dying Herald (2 hp) instead of move + Heal.
Small. Sure: low-medium.

### Bot did well (game 2)
 - Shield of Andravos (prevent 10) on my Thunderous-Devastation crit (10 dmg) against its relic carrier,
   then a Divine Retribution free attack. Excellent.
 - Andravon's Protection on my Ambusher's 2-dmg graze turned into a 5-dmg Divine Retribution shot.
 - Commander's double Battle Cry (Priest + Crossbowman granted shots), Priests healing from range,
   Healing Light on the relic carrier, damaged Crossbows shifted out of melee.
 - Did not bite the cheap bait.
 - Charge search is better than in play4: R5 my Tarok_19 had `charge_door_landing` "blocked by
   Boneclaw" yet `ans()` offered a charge at another landing (-1.496,-4.519) -- the flank search works.

### Move-generator check (the "0-1 moves offered" question)
Still happens, at least through the seat policy (same generator). R5 my Thundersteps at (5,4): `ans()`
offered ONE move ((2.72,6.59)), while hand probes (6.5,1.5), (8,1), (7,2) and then (7,-4) were legal and
hazard-free. R4 my Tarok_3 at (6.8,-0.1): `ans()` 1 move. (R1 Thundersteps really had 0/18 legal -- boxed
by my own units; genuine.) Bot side: G1 R2 Kar-Mamok idle with `reachable` 6/26 legal. I could not probe
the idle Knight (G2 R4) at the time. Verdict: better than "0-1 of ~100" (the bot's own logs usually
showed 3-5 options), not gone.

### Engine items (game 2)
None new. Divine Retribution after a Shield of Andravos full prevention is rules-correct. A dropped husk
lands at the carrier's position (the guide is already right).

## Comparison with play4 (snap_s6 notes)

| play4 mistake | play5 |
|---|---|
| G1 Kar-Mamok idle R1 with free husk_3 | **SEEN AGAIN**, identical (G1-3) |
| G1 Uncaged walks through Hazardous R2 | **SEEN AGAIN**, identical (G1-4) |
| G1 Nariev alone forward R2 | not seen as a mistake (forward, but sniped safely from 13-16") |
| G1 Trample Through shifts Nariev into my army | **not seen**: Trample Through used well (in over the carrier, then out) |
| G1 Paxos there-and-back R4/R5 | **SEEN AGAIN** (Paxos_11 R4 exactly back, R5 again) |
| G1 Woe-Caster next to the fight, no attack | no Woe-Caster in G1; similar: Uncaged R6 walked into reach, no attack (G1-6) |
| G1 Uncaged zig-zag loops | **SEEN AGAIN** (R4, R5) |
| G1 Kar-Mamok idle mid-fight | **SEEN AGAIN** (R2, R5 idle; R8 its one aggressive charge threw the game) |
| G1 bid then defer | not seen (every won bid -> "I go first") |
| G1 4-cost bid tie | similar: two lost Answer-the-Call bids in G2 (G2-6) |
| G1 Paxos fled through hazard | similar: G2 relic Crossbowman shifted INTO hazard (G2-5) |
| G1 all activations spent before my last three | could not tell |
| G2 Knight there-and-back | **SEEN AGAIN** as Commander / Sigrith (G2-3) |
| G2 Revenant bit alone | **SEEN AGAIN** as the Herald (G2-1) |
| G2 Knight alone again R5 | partly: Knight + Revenant came R5, one round after the Herald |
| G2 Knight retreat through hazard | not seen (other hazard cases instead) |
| G2 Commander idle R3 | similar: Knight idle R4 (G2-7) |
| G2 Herald ended without acting | not seen |
| G2 Priest into hazard | not seen |
| G2 Andravon's Protection on chip damage, hand empty | **SEEN AGAIN**, milder (G2-6) |
| G2 banked echo | **SEEN AGAIN** (28-32 echo, hand 0) |
| G2 free husk claim | different form: G1-1 (carrier kill drops a claimable husk in my army) |
| G2 Sigrith walks into the corner | **SEEN AGAIN** (G2-4) |
| Engine: deploy overlapping an obstacle | could not tell (not tested) |
| Engine: granted ranged attack while engaged does not provoke | could not tell (no engaged granted shooter) |
| Engine: move generator misses moves / single charge landing | moves: still seen; charges: improved |

## Summary

| Game | Me | Bot | Result |
|---|---|---|---|
| 1 | Vorendal, passive R1-R2 | Liena Hard (Kar-Mamok) | WIN 55-51, R8 (bot led 48-44 before its last activation) |
| 2 | Thundersteps, bait | Sigrith Hard | WIN 41-20, R6 |

Does the block arrive together? **No.** In both games the bot gathered at a sensible staging area outside
my reach (G1 around (-6..-2, 0..-7), G2 around (-10,-4)), then went in one unit per round (G1: Paxos,
Researcher, Paxos, Kar three rounds later; G2: Crossbowman R2, Herald R4, Revenant + Knight R5, Sigrith
never). It did not stall during my passive rounds (G1), but the Seeker stayed behind in both games.
