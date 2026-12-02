# Play-test notes: two hand-played games vs the Hard bot (July 2026 rules)

Played only from `snap_final`, consoles in `play7/U/g1` and `play7/U/g2`. Both servers are stopped (`dead` written).
Limits that apply to everything below: I cannot see the board (I used `map()` plus my own 0.5" probes in `my.lua`).
My seat's swift reactions and optional legacy prompts were answered by the bot policy, not by me (see play_console.md).

## Results

| Game | Me | Bot | Result | Final mastery | decisions.jsonl lines |
|---|---|---|---|---|---|
| 1 (seed 7201) | player1 Londriel, aggressive | player2 Auric:hard | **I won by empty deck** at the round 9 refresh (41-41 after round 8) | 41 - 41 | 191 (190 decisions + result) |
| 2 (seed 7202) | player2 In'Gor, passive R1-R3 | player1 Griza:hard | **I won on mastery**, end of round 6 | 41 - 20 | 164 (163 decisions + result) |

## Bot attackers per round (units of the bot that made an attack, granted attacks included)

| Round | G1 (I rush) | G2 (I sit back R1-R3) |
|---|---|---|
| 1 | 0 | 0 |
| 2 | 0 | 0 |
| 3 | 4 (Mauler, Skirmisher_4, Exemplar, Auric) | 0 |
| 4 | 3 (Auric x2 incl. Valorous Command, Skirmisher_4, Exemplar) | 0 (only Dilemma of Fate spell damage) |
| 5 | 3 (Skirmisher_4 via Valorous Command, Mauler_2, Battlemaster) | 1 (Last Wail attack of a dying Tragedy of the Wronged) |
| 6 | 2 (Mauler_2, Auric) | 0 |
| 7 | 1 (Auric) | - |
| 8 | 0 | - |

First contact: G1 round 3 (I shot first in R2; the bot answered with 4 units in R3). G2: the bot never made contact on
its own in 6 rounds; every fight was started by me from round 4.

## Game 1 - Londriel (me, corner 3 at (15,-15)) vs Auric:hard (corner 2 at (-15,15))

Board: Starcast Halls (Arcane) around (10,-6) and (-6,10); Astarian Pathways (Boosting) at (0,0), (-12,-4), (6,12), (12,6).
Husks (-14,2), (14,-2), (9,-12), (-9,12). R1 both sides claim two husks (20-20). I rushed from R2 with 2 Lancers, an
Artillerist, a Battlecaster, then Gateway Guardian and later Londriel, at the bot group around husk_4/the Boosting piece at (-12,-4).

Timeline: R3 I win initiative (bid a Lancer, the bot forfeits), charge the carrier Skirmisher_5, which shifts away 8".
R4 the bot kills my Artillerist with Valorous Command + Auric. R5 I kill the Exemplar and Skirmisher_4; the bot kills
Battlecaster and a Lancer. R6 I kill Mauler_2 (39-35). R7 the bot kills my second Battlecaster with Caldera's Fist
(41-39); I kill a Totem (41-41). R8 the bot has an empty deck, attacks nothing, and loses at the R9 draw.

### Bot mistakes, game 1

| # | Rnd | Board | What it did | Strong play | Rule / basis | Sure |
|---|---|---|---|---|---|---|
| G1-1 | 7 | 41-41 after my Totem kill; Rogarth fresh at (-8.7,4.6); my Priest 8hp at (-7.5,-5.5), not near Gateway's Protection | Rogarth made two moves to (-3.1,2.2) and attacked nothing | Dash (free 8") to the Priest, then two attacks at 6/2 (ACC4 vs DEF11). Hit+graze = 8 kills, so about 90% for +4 = 45, a win | Dash: "During this unit's activation, it may perform a free move"; §10 victory at 40+ | high |
| G1-2 | 8 | 41-41, **bot deck 0**; all bot units fresh, mine in reach of several | No attack all round: Rogarth Dash plus two moves *north, away*; Skirmisher_5 activated and ended at once; Battlemaster and Exemplar walked; Auric used Reforge | It must score this round. At the R9 refresh it has to draw, so it loses | §4.1 step 3.1 "If no cards to draw → that player loses"; §10 Immediate loss | high |
| G1-3 | 3, 4 | Skirmisher_4 engaged with my Battlecaster at (-10.7,1.0) | Two separate 1-AP melee attacks, two rounds running | Onslaught (2 AP, "performs up to three separate melee attacks") is strictly better. In R3 the third attack was likely the BC kill (+6) | Onslaught card text (`APSkills.DEFINITIONS.Onslaught` ap_cost 2) | high |
| G1-4 | 5 | Auric 20hp with Feral Gauntlets, adjacent to my Lancer_3 at 4hp | Barter churn (moved the Gauntlets from Battlemaster to Auric), then **shifted away** | Two attacks at ACC~7 vs DEF13 (6 dmg on a hit) give about 90% to kill for +5 | play judgement | high |
| G1-5 | 6 | Battlemaster already activated (it had walked) | Totem cast **Endless Rage** (5 echo, unique) to refresh Battlemaster, which then walked 2 moves *back west* with no attack | Refresh a unit that can attack, or keep the 5 echo | Endless Rage text; play judgement | high |
| G1-6 | 4 | Carrier Skirmisher_5 at (-12.2,9.5) | Valorous Command (good), then an out-and-back: moved to (-14.0,5.0) and back to (-12.2,9.5) | Stay, or reposition once | play judgement | high |
| G1-7 | 3 | Exemplar (Protection 2, Shield Wall) next to Auric (seeker, carrier) | Left Auric to charge my 10hp relic Lancer for 4 | Stay nearby as the protector. Auric was later unshielded all game | Protection is "nearby"; play judgement | medium |
| G1-8 | 6 | 35-35 at the initiative bid; bot 11 echo, 5 cards | Forfeited initiative to my 4-cost bid | Contest: initiative decided who struck first at match point | play judgement | medium |
| G1-9 | 2 | Mauler at (-12.1,10.1) | Moved 2.4" and ended with 1 AP unused, still inside my charge reach | Full advance, or hold out of reach | play judgement | low |

Done well in game 1: claimed both near husks in R1. In R3 it reinforced the Exemplar next to Auric and shifted the
wounded carrier away. In R4 it used Valorous Command on Auric to kill a 3hp Artillerist. In R5 it focused wounded units
(Mauler_2 and Battlemaster finished two of mine). In R7 it used Caldera's Fist +2 to kill the Battlecaster. Bidding a
6-cost unit for initiative in R4 paid off.

## Game 2 - In'Gor (me, corner 4 at (-15,-15)) vs Griza:hard (corner 1 at (15,15))

Board: Hazardous 3 pieces (Noxious Fleshgardens) at (0,0), (-4,-12), (8,-10), (-12,-6); Boosting at (10,6), (-12,4),
(-4,12), (13,-4). Husks (12,-9), (2,-14), (-12,9), (-2,14). R1-R3 I stayed out of reach and took only husk_3 (2,-14).
From R4 I fought: Ravenous Swarm + Soulwhisperer killed the carrier Greed_3 (-10 to the bot). R5: Cataclysmic Blast at
(-5.4,7.2) hit **six** bot units for 5 each (the bot had bunched them), then I took 3 kills. R6: Swarm killed Greed_8 and
In'Gor claimed husk_1 (12,-9) for 41.

### Bot mistakes, game 2

| # | Rnd | Board | What it did | Strong play | Rule / basis | Sure |
|---|---|---|---|---|---|---|
| G2-1 | 1-6 | husk_1 (12,-9) was 24" from its corner, 28" from mine; none of my units within 13" until R6 | Never sent a unit. I claimed it in R6 for the win (+10) | It was a free claim from R2 on (Tragedies/Kinship SPD 6) | Claim conditions §12; play judgement | high |
| G2-2 | 1-6 | I sat out of reach R1-R3, then attacked | It never closed in or committed as a group: **one attack in six rounds** (a Last Wail). From R4 every carrier and the seeker retreated into the NE corner. It parked | Advance as a block while I was passive, contest my husk_3 carrier, trade | play judgement | high |
| G2-3 | 5 | Six bot units within a 3" radius around (-5.4,7.2) | Left them clumped, in reach of a known Primal Blood deck (Cataclysmic Blast: 5 dmg to all units within 3" of a point) | Spread out | card text; play judgement | medium |
| G2-4 | 1 | - | Griza (seeker) went alone to the centre (6.0,1.1), 10"+ from any ally, then in R2 walked back via (10.3,5.3) | Lone seeker forward, then out-and-back | play judgement | medium |
| G2-5 | 4, 5 | Wounded Greed_3 (1hp) and Greed_8 | Out-and-back moves: Greed_3 (-10.4,8.6)→(-6.2,12.9)→(-4.3,8.4); Greed_8 (-2.2,8.2)→(2.4,4.3)→(4.6,9.9); Barrow Defiler R6 (-1.3,9.8)→(2.4,6.4)→(-0.7,4.9) after spending Necrophage on Onslaught it never used | One purposeful move or a retreat out of reach | play judgement | high |
| G2-6 | 6 | Griza 9/14, Kinship 10/10 | Somber Surrender: 5 dmg to its own Kinship to heal Griza 5, paid with Soul Sacrifice (3 dmg to Griza). Net Griza +2, Kinship -5; then Griza fled | Keep the card | card text (Somber Surrender, Soul Sacrifice) | high |
| G2-7 | 4 | Greed_3 (Spirit) dying at (-4.3,8.4) | Declined Last Wail. In R5 it did use it well | Low value here (nothing in reach), so a minor point | Last Wail text | low |

Done well in game 2: it bid Rush of Salvation and chose the zone in setup. It claimed husk_4 (R1), husk_2 (R3) and the
dropped husk_5 (R4) with escorts. Dilemma of Fate was a fair play. The Last Wail attack in R5 dealt 4. Carriers did
retreat when threatened, so I never killed Wronged_1 or the Custodian.

## Engine items (repro commands from the console)

1. **Rewrite Destiny does not trigger Ark's Vision.** Ark's Vision: "Whenever you look at one or more cards from the top
   of your deck, you may reveal one of them. If it is a spell, draw that card." Repro (G1 R4): Londriel seat,
   `act_("warden's_lancer_2") send({action='spell', card_name='Rewrite Destiny'}) go()`. The prompt showed the top two
   (Neutralizing Ward, Valcarist Priest). After `pick(1)` nothing was revealed or drawn: hand and deck size were
   unchanged and there was no +2 echo. Code: `lua/effects/spells.lua` ~5203 (Rewrite Destiny resolver) fires no
   `on_cards_peeked`. `lua/phases.lua` ~8669 says walk peeks deliberately do not fire it ("filed in the register").
2. **Question: Ark's Vision gives no choice.** `legacies.lua` ~4213: "Choose one card to reveal (auto: first card)", and
   it is not optional, although the card says "you **may** reveal **one of them**".
3. **Question: a resolving spell is offered as a discard.** G2 R6: Ravenous Swarm cast during In'Gor's activation killed
   Greed_8 (Jinx). The `jinx_discard` ctx hand was `{Heartstab Blast, Entrap the Mind, Ravenous Swarm, Spirit Shaman}`,
   which still lists the Swarm being resolved (RB §7.3 puts it in discard only at the end of resolution).
   Repro: `act_("in'gor") send({action='spell', card_name='Ravenous Swarm'}) go() send({target_id='<1hp Greed>'}) go()
   send({target_id='<ally>'}) go()`, then read the jinx_discard ctx.
4. **Bot policy (shows from my seat; check the bot's own seat):** (a) the Hard ranked moves include Hazardous-crossing
   moves with no gain. G2 R4 Raider answer [3] "(-0.798,-8.353)" crossed Noxious Fleshgardens for 3 dmg. (b)
   `damage_absorb` is answered `{absorb=false}` for a 2-dmg graze on a relic-carrying Lancer next to a Resistance
   Gateway (G1 R4). (c) Death Undone was never played for my seat when my Artillerist died (R4) — this is the documented
   "swifts answered by the policy" limit, not an engine bug.
5. Harness-only and ignorable: "no physical card is bound" relic messages and the Necrophage/Reaper's Edge "move it by
   hand" desync beacons.

Correct as of the July 2026 rulebook (checked): granted attacks did not provoke. Phasing prevented graze damage. A charge
was refused when its line was blocked ("blocked by Soulwhisperer", "blocked by Noxious Fleshgardens"). A shift
squeezed through gaps. A Stride move did not provoke. Mastery on kills was the unit cost only. Carrier deaths cost
10 and left a husk at the death spot. Empty deck lost at the refresh draw.

## Brief / guide notes
- `p2=ingor:me` is not a valid seat argument; use `p2=ingor:hard` with `me=player2`. The guide is right, I misread it.
- `U("skirmisher_4")` does not match; U needs the short-id prefix (`twinblades_skirmisher_4`) or a unique card-name fragment.
- `mv` refuses Hazardous moves, but `pick(n)` on a listed move does not: one of the bot's own listed moves cost me 3.

## Does the block arrive together?
G1: yes, once. Four units hit in R3, then the commitment fell off 3-3-2-1-0. G2: no. The bot never arrived; it parked
in its corner for six rounds.
