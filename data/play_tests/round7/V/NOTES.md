# play7 / V -- two hand-played games vs the Hard bot (July 2026 rules)

Limits: headless console, 1" text map only; my seat's swift reactions are chosen by the bot policy
(one of them, Brutal Outburst in G1 R3, then asked ME for the target); not replayable.

## Game 1 -- me player1 Vorendal (Heartlock) vs bot player2 Liena (Kar-Mamok), seed 7301

Result: **I won 52-10, end of round 5** (mastery). decisions.jsonl: 137 lines (136 decisions + result).

Board: bot NE corner (deploy zone corner 1,1), me SW. Husks h1 (12,9), h3 (2,14) on its side; h2 (-11,-9),
h4 (-1,-14, inside a Hazardous Noxious Fleshgardens pocket) on mine. Big tall/concealing block at the centre
(x -4..4, z -3..3).

Timeline (short)
- R1: both sides claim their two home husks (20-20). I take initiative from the setup bid (Shadow Shroud 2 vs
  Goredrinker Axe 1). Bot: Gorehorn_2 idles 1 AP next to h1 (it was already within 1"), Gorehorn_3 walks to h3,
  Uncaged Experiment walks alone to (4.1,5.5) in the centre.
- R2: bot deploys Kar-Mamok (Seeker) next to the lone Uncaged. I put a 2-echo Stitched Corpse in the open at
  (-5.1,-3.8) as BAIT. Nothing bites (no LoS for the Frenzied Gorehorns through the centre block; Kar walks
  to (6,0.1)).
- R3: bot passes on the initiative bid. I defer; Gorehorn_3 (Frenzied) only walks 1 move to (1.7,3.7) (engine
  says no legal charge). My Prowler kills nothing: Forced March 2 on Uncaged + Dreadful Command free move +
  graze; my seat's policy then cast Brutal Outburst on the 2-hp Uncaged during the bot's turn = kill (23-20).
  Woe-Caster Shaman walks 2 moves to (-1.5,10.3), 5" from my Prowler, and does not attack. Kar walks 2 moves
  to (1.8,6.5) and does not attack. Prowler_11 sat ALONE at (-3.6,5.6) inside Kar's, the Shaman's and both
  Gorehorns' reach for the rest of R3 and was never attacked.
- R4: bot bids Rippling Potential (5) for initiative, I forfeit. Gorehorn_3 (Frenzied, forced) charges my
  fresh Dead-at-Arms: crit, 6 dmg. I Onslaught the exhausted Gorehorn_3 (Guardian's Aegis carrier) dead
  (26-10, husk_5 dropped at (0.2,4.4)); Prowler_11 charge + Forced March + Dreadful Command free attack kills
  the Shaman (32-10). Gorehorn_2 (Vexillum carrier) walks AWAY to (6.6,-3.2); Researcher walks away to
  (6.5,-0.6). Kar keeps the last activation and spends it doing nothing -- but it already stood 0.91" from
  the dropped husk (husk radius 0.55), so it was contesting my 42-point claim. Correct.
- R5: bot bids Sek'Takar (9!) to keep initiative. Gorehorn_2 runs to the corner (10.8,-13.4) THROUGH Hazardous
  terrain (3 dmg to itself). I deploy Sestinar engaged with Kar; two hits = Kar dead (42-10). Both new Uncaged
  Experiments and the Researcher walk away; Researcher grazes Sestinar. End phase: my Dead-at-Arms claims
  husk_5 (52-10).

### Bot attackers per round (G1)
| Round | Bot units that attacked | Notes |
|---|---|---|
| 1 | 0 | no contact possible |
| 2 | 0 | |
| 3 | 0 | Kar, Shaman, Gorehorn_3 all in reach of my lone Prowler, none attacks |
| 4 | 1 | Gorehorn_3, a Frenzied forced charge (not a choice) |
| 5 | 1 | Researcher grazes Sestinar after Kar died (game already lost) |

First contact: R4, one unit, and that one was forced by Frenzied. The block never arrived together; it never
arrived at all.

### Bot mistakes (G1)
1. **R3 -- no punish of an isolated unit (play judgement, sure).** My Prowler_11 (7 echo, 12 hp, DEF 12) ended R3
   at (-3.6,5.6), out of my group's support (Vorendal 3", the rest 9"+). Bot activations after that: Gorehorn_2
   (moved AWAY to (10.4,3.8)), Shaman (walked 2 moves to (-1.5,10.3), 5" from it, no attack), Kar (walked 2 moves
   to (1.8,6.5), 5.5" away, no attack). A strong player charges it with Kar (SPD 6, charge rim reach 13) and walks
   the Shaman to 4" and shoots. Instead the Shaman parked in the open inside my Prowler's charge and died next
   activation (6 echo, R4). Engine refused some of these charges (no LoS through the centre block / units), so
   "charge" may not have been legal for every unit, but walk-and-shoot for the Shaman (RNG 4) and walk-and-hit
   for Kar (1 move + 1 attack) do not need a charge.
2. **R3/R4 -- Shaman stops short in the open without attacking (play judgement, sure).** 14-hp Woe-Caster walked
   two full moves forward to (-1.5,10.3) where it could not attack anything and was in charge reach of two of
   my units; it died the next round to one unit + a 2-echo spell.
3. **R4 -- carriers flee instead of fighting / contesting (play judgement, fairly sure).** After Gorehorn_3 died,
   Gorehorn_2 (Martyr's Vexillum) and the Researcher walked away from the fight; Kar was left alone holding the
   dropped husk against 7 of my units and died in R5. In R5 Gorehorn_2 then walked through Hazardous 3 (Noxious
   Fleshgardens: "Hazardous hurts on ENTERING", game_rules 9.2 / brief) to a corner -- self-damage for no gain.
4. **R4-R5 -- initiative bids at 5 and 9 echo (play judgement, medium).** It banished Rippling Potential (5) and
   Sek'Takar, Scarred Arsonist (9) for initiative. The R5 one bought nothing: Kar (8 hp, refreshed) was not
   activated first -- the bot opened with the Frenzied Gorehorn_2 running away (Frenzied must activate first,
   "This unit must be activated before allies you own without Frenzied" -- so with a Frenzied unit alive,
   initiative could not let Kar act first anyway). A 9-cost Unique for nothing.
5. **R1 -- Uncaged Experiment walks alone to the centre (play judgement, minor).** It sat 8" from any ally for two
   rounds and died to Forced March + Prowler + Brutal Outburst in R3 (first blood, 3 mastery).

### What it did well (G1)
- Claimed both home husks R1; picked Guardian's Aegis / Martyr's Vexillum sensibly.
- R4 Kar held the last activation and stood still because it was ALREADY contesting the dropped husk
  (0.91" rim) -- it denied my winning claim that round. Good, and correct by RB p16 (claim needs no enemy
  within 1" of the husk).
- Passed the R3 initiative bid when it had little to gain; did not throw units into my block piecemeal
  (except the forced Frenzied charge).

### Engine items (G1)
- None blocking. Observations only:
  - E1 (question): Frenzied Gorehorns (R2/R3/R4) repeatedly only walked; the engine's own backstop
    (actions.lua "Frenzied: must charge an enemy") accepted the moves, so it judged no charge legal. I could not
    verify LoS myself from the text map. Not claimed as a bug.
  - E2: dropped husks have radius 0.55 vs 0.4 for placed ones (`Endgame.husk_radius`). Probably the model;
    worth one line in the docs since it changes who contests (Kar at 2.65" centre distance contested).
  - E3 (console): my seat's policy auto-started a swift (Brutal Outburst) on the bot's turn and handed ME the
    target prompt -- the guide says swift reactions are answered by the policy; here only the choice to cast was.
  - Many "[Endgame] ... no physical card is bound" / "table check ... desync" lines on every claim and carrier
    death: harness noise (no physical relic cards), not a rules issue.

## Game 2 -- me player2 Thundersteps (Storm's Eye) vs bot player1 Sigrith (Andravon), seed 7302

Result: **I won 57-6 at the end of round 4 (relic dominance; also over 40 mastery).** decisions.jsonl: 127 lines
(126 decisions + result). I never deployed Thundersteps (Muq'Tovor, Berserker, 2 Ambushers, 2 Cabra did it).

Board: bot NE (corner 1,1), me SW. Husks h4 (-2,14) N, h3 (2,-14) S, h2 (-12,9) NW, h1 (12,-9) SE; Hazardous
Fleshgardens at the centre, (-4,-12), (8,-10), (-12,-6); Boosting Astarian Pathways at (-12,4), (-4,12),
(10,6), (13,-4).

Timeline (short)
- R1: setup bid tie (Healing Light 2 vs my Consume Carcass 2); I win the roll and take initiative. Bot spends
  all 25 on Sigrith, 2 Warfront Commanders, Citadel Crossbowman. Crossbowman claims h4 (Tempest Scepter); my
  Muq'Tovor walks through Hazardous to h3 and claims Fang of the Damned. 10-10.
- R2: my Cabra reinforces next to Muq and claims h1 (Helm of Wrath), 20-10. Bot: Commander_2 Battle Cry gives
  the Crossbowman a granted ranged shot at my Berserker (graze 3); then the Crossbowman (relic carrier, 8 hp)
  walks 2 moves to engage my Berserker at h2 and denies that claim. Sigrith walks forward and back again.
  Commander_3 walks alone to (12.8,-1.0) (8" from h1, contests nothing).
- R3: bot bids Enforce Balance (3), I win initiative with Boneclaw Raider (6). My Ambusher shoots the carrier
  twice: the bot declines Andravon's Protection on the first (4 dmg, not lethal) and prevents 3 of the second
  (correct). The 3-hp carrier then melees my Berserker; my seat's policy plays Retribution (3 back); the bot
  DECLINES Andravon's Protection with 3 cards in hand; the carrier dies (23-0, husk_5 dropped next to h2).
  Commander_2 walks back to its corner; both Priests Pray; Sigrith walks to its corner (13.2,9.6). Herald of
  Salvation charges my Ambusher_11 next to husk_5 (denies that claim). My Berserker claims husk_5 (33-0).
- R4: bot wins initiative on a tie (Valcarist Priest 4 vs my Thunderous Devastation 4). Muq kills Commander_3
  (39). Ambusher_11 + Adrenaline Rush (granted attack, crit) take the Herald to 5; the Herald kills Ambusher_11
  (39-6); my Berserker charges (Brutal Charge +2 POW) and kills the Herald (47-6). Revenant walks to
  (-0.5,7.1), Sigrith back to (4.9,11.9); nobody contests h2; Cabra_12 claims it: 57-6, relic dominance.

### Bot attackers per round (G2)
| Round | Bot units that attacked | Notes |
|---|---|---|
| 1 | 0 | |
| 2 | 1 | Crossbowman (a Battle Cry granted shot) |
| 3 | 3 | Crossbowman (melee at 3 hp), Commander_3 (x2 on Muq), Herald (charge on Ambusher_11): three separate fights on two fronts |
| 4 | 2 | Commander_3 (x2 on Muq; it dies next activation), Herald (kills Ambusher_11) |

Sigrith, Commander_2 and both Priests never attacked in the whole game.

### Bot mistakes (G2)
1. **R3 -- declined a free save of its relic carrier (rule-cited, very sure).** Citadel Crossbowman (Tempest
   Scepter, 3 hp) took 3 from my Retribution ("As a unit suffers damage from an attack, deal that same amount
   of damage back to the attacker"). Andravon (legacy): "Whenever a source would deal damage to an ally you own,
   you may discard a card to prevent up to 3 damage from that source." The engine offered it
   (`[OPP] andravons_protection -> generic decline`) with 3 cards in hand. Result: 3 mastery to me and -10 to it
   (RB p17 losing relics, game_rules 11). A 13-point swing for one card; it had used the same legacy correctly
   one shot earlier.
2. **R2-R4 -- Seeker and support idle in the corner while 0-23 / 0-33 behind (play judgement, sure).** Sigrith
   (18 hp, DEF 15, Heal 3 reaching 1", Aura of Fortitude 6" for other allies, Smite): R1 to (6.6,9), R2 to
   (4.7,13.1), R3 to (13.2,9.6), R4 back to (4.9,11.9) -- out-and-back every round, never attacked, never healed
   (R4 she ended nearby the 5/8-hp Priest and did not heal it), her aura never covered the units that fought
   (Herald, Crossbowman, Commander_3 were all over 6" away). Commander_2 walked to its corner in R3 and back in
   R4. Both Priests spent every activation on Pray. When behind on mastery the bot did not race back (no claim
   attempts, no carrier hunting): it turtled.
3. **R2 -- lone relic carrier sent to block (play judgement, fairly sure).** The 8-hp Tempest carrier spent its
   activation walking into engagement with my Berserker to deny h2. That denied 10 but parked 13 points (3 + 10)
   inside my Berserker's and my Ambusher's (RNG 12) reach with no support; it died next round. A non-carrier
   should have blocked, or the carrier should have stayed back and shot (RNG 8 + Scepter's Range 6).
4. **R2-R4 -- Commander_3 lone commit (play judgement, sure).** Walked alone to (12.8,-1.0): not within 1" of h1
   (did not contest my claim), not within 6" of any ally (Battle Cry / Inspire 2 wasted); Muq engaged it and it
   died in R4 (6).
5. **R3 -- Herald charges alone into my group (play judgement, medium).** It did deny my husk_5 claim (worth 10),
   but alone against Berserker, Cabra and two Ambushers it died next round after killing one Ambusher (8 for 6).

### What it did well (G2)
- Battle Cry used to give the Crossbowman a granted shot (R2).
- Andravon's Protection used exactly on the lethal Ambusher hit (R3), declined on the non-lethal one.
- Contested my claims by engagement twice (R2 Crossbowman, R3 Herald): denied 20 mastery.
- Commander_3 and the Herald finished damaged targets (Muq 18 -> 4, Ambusher_11 killed).

## Engine items (both games) -- none blocking; no illegal move accepted that I could see
- E1 (question, G1): Frenzied Gorehorns only walked in R2-R4 with my units 11-16" away; the engine's own Frenzied
  backstop ("Frenzied: must charge an enemy", actions.lua) accepted the walks, so it judged no charge legal (LoS
  through the centre block / units). Not verified from the text map. Repro: seed 7301 p1=vorendal:hard
  p2=liena:hard me=player1, R3 after my defer.
- E2 (doc, G1): a dropped husk has radius 0.55 (`Endgame.husk_radius`) vs 0.4 for a placed one, so Kar at 2.65"
  centre distance contested it (rim 0.91"). Correct by the rule, surprising to a player.
- E3 (console, G1 R3 and G2 R3): my seat's policy auto-casts swifts (Brutal Outburst, Retribution) during the
  bot's turn; in G1 it then handed ME the target prompt. Both casts were good, but they are not my decisions and
  they decided G2 R3.
- E4 (console, G2 R4): `ans()` offered no charge for my Berserker next to the 5-hp Herald, yet
  `send({action="charge", destination={x,1.1,z}})` was accepted ("Charge nudged to avoid base overlap"); a charge
  answer with only target_id is re-prompted ("no branch handles this answer"). Known S117 limit, worth repeating.
- Checked and correct: kill = unit cost only; carrier loss -10 (Gorehorn_3, Crossbowman, Kar's side none);
  dropped husk at the carrier's spot; mandatory end-phase claims; Shield Wall +1 DEF on the Priest from Great
  Shield on the nearby Revenant; Muq Regeneration 3 at activation start; Fang of the Damned 3 self-damage then +5
  on hit; Adrenaline Rush may target an ally that is not active (card: "An ally performs an action"); relic
  dominance when I held all 4 relics in play (Tempest Scepter had gone back to the deck).

## Summary
- G1: won 52-10 (R5). G2: won 57-6 (R4, relic dominance). decisions.jsonl: g1 137 lines, g2 127 lines.
- Does the block arrive together? **No.** In both games first contact was a single unit (G1 R4 a forced
  Frenzied charge; G2 R2 one granted shot); never more than 3 attackers in a round, in separate fights. The
  Seekers (Kar-Mamok, Sigrith) never led or supported an attack (Kar's correct passive husk contest aside); when
  behind, the bot pulled units back to its corner instead of racing back.
