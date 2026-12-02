# Play-test notes — Hard bot, snapshot snap_s6

Tester: human seat via `scripts/play_console` (helper agent M). Coordinates are (x, z); my side is the +z
half in game 1. Limits as the guide says: no board view, the map is a 1" grid, my swift reactions were
answered by the seat's bot policy.

## Game 1 — me = player1 Vorendal, bot = player2 Liena (Hard), seed 4301

**Result: WIN 45–40, round 6 (mastery).**

Setup: bot placed terrain first; husks at (12,-9), (-12,9), (2,-14), (-2,14). I won the setup bid
(Shadow Shroud 2 vs Goredrinker Axe 1) and took corner 2 (-15,15). Bot deployed Kar-Mamok (Seeker),
Nariev, Paxos Gorehorn in corner 3 (15,-15) with 0 echo left; I deployed Vorendal, Prowler, Dead-at-Arms,
Disciple, Stitched Corpse.

Passive phase (R1–R2): I claimed husk (-12,9) R1 and husk (-2,14) R2, nothing else. Score after R2: 20–20.

### What the bot did during my passive rounds

- R1 it claimed husk_1 (12,-9) with Paxos (already in place) — fine. **Kar-Mamok (Seeker) activated and
  ended without moving** with husk_3 (2,-14) 8.8" away and free (my nearest unit ~28" away): a 2-move walk
  claims it R1. It was claimed only in R2 by a fresh deploy. *Mistake, fairly sure* (tempo: one round of
  +10 delayed; Kar then idles more, see below).
- R2 (my side fully passive, nothing within 20" of its units): it **did use the time** — deployed Uncaged
  Experiment and walked it to claim husk_3; Nariev advanced to (5.9,0.6), Kar to (5.8,-6.5). Not a stall.
  But Paxos (Reaper's Edge carrier) sat in its corner for R1+R2, and Nariev (a 12-hp shooter) went
  forward ALONE to the centre in R2 with Kar 7" behind and nothing else up. *Minor.*
- R2 **Uncaged Experiment walked through Noxious Fleshgardens (Hazardous 3)** on its first move
  (11.5,-7.3)->(6.5,-7.8), dropping 8->5 hp, when it had three moves (Single Minded) and a hazard-free route
  around the north side of the (8,-10) piece. That unit then spent the rest of the game at 5 then 2 hp
  as a relic carrier. *Mistake, sure* (damage taken voluntarily; avoidable route existed).

### Fight (R3–R6)

- **R3** Bot advanced as a loose group: Paxos to (8.9,1.2), Woe-Caster deployed and walked up to (6.5,1.5),
  Nariev shot my Disciple from max range and stayed forward at (4.3,3.9). Reasonable.
- **R4 (I had initiative; bid Forced March 2, bot forfeited).** I cast Death's Call (3 to every non-Fallen
  unit) and charged Nariev with a Prowler (rolled a 1). Then:
  - **Paxos cast Trample Through on Nariev** — shifted its own 9-hp ranged unit from (4.3,3.9) north
    THROUGH my Prowler to (3.2,7.3), i.e. deeper into my army (Vorendal 6" away, Disciple, corpses),
    for 3 damage on the Prowler. Nariev then shot while engaged (ate a 4-dmg free hit, 8->4) and died to
    Vorendal's charge that turn. *Mistake, sure*: a range-10 shooter was moved into melee with my Seeker's
    group for 3 damage; a strong player keeps Nariev at range and charges with Paxos.
  - **Paxos (Frenzied) then moved (8.9,1.2)->(8.9,6.0)->(8.9,-2.0)** — 4.8" north and 8" back south, ending
    2" BEHIND where it started, no attack. **The identical move pair repeated in R5**:
    (8.9,-2.0)->(8.9,6.0)->(8.9,-2.0). Two whole activations of a relic carrier wasted on a there-and-back.
    *Mistake, sure (dither); looks systematic.* Board R4/R5: my Prowler/Sestinar/DAA/Vorendal at
    (2.5..4,4..7.8), Paxos at (8.9,-2). `Movement.validate_charge(paxos, prowler_11)` returned "no line
    of sight", so it had no charge; the move pair looks like an advance-then-"retreat to safety" pair
    inside one activation.
  - Woe-Caster #1 crit my Prowler (killed it), then stepped forward to (3.2,2.6) — inside my reach. Next
    turn DAA+Sestinar killed it. Woe-Caster #2 walked two moves to (4.5,3.1) next to the fight and did
    **not attack** (both AP on moves; one move would have put it in range 4 of my DAA). *Minor.*
  - **Uncaged Experiment (2 hp, relic) moved (9.1,-4.8)->(5.3,-1.8)->(4.2,-4.6)->(4.9,-2.6)**: three
    moves zig-zagging to end 4.5" from the start, closer to my army. **R5 again:**
    (4.9,-2.6)->(4.9,-6.4)->(7.6,-3.9)->(4.8,-2.7) — a closed loop, ending where it began. **R6 it ended
    without moving.** *Mistake, sure: dither; it never retreated the 2-hp relic carrier to safety nor
    used it.* (Single Minded's free third move seems to feed the repositioning loop.)
  - **Kar-Mamok (Seeker, 13–14 hp)**: R4 moved 2.3" and stopped; **R5 ended without moving; R6 ended
    without moving**, while its Woe-Casters were engaged by my DAA + Sestinar 7" away and a husk/relic
    fight was happening 5" away. *Mistake, sure: idle Seeker for three rounds in the middle of the fight.*
- **R5 initiative: the bot paid Reckless Researcher (6-cost unit card, banished) to take initiative from me,
  then chose "defer" and let me activate first.** *Mistake, sure: the bid bought nothing.* I used the
  first activation to charge a Woe-Caster with Sestinar.
- **R6 initiative**: I challenged with Dreadheart's Presence (4); bot contested with Arcane Sentinel (4) —
  a tie, which the challenger wins by rule. A 4-cost card banished for nothing (it could not know my bid,
  so this is a weak but not crazy guess). *Minor.*
- R5 Paxos-style retreat again in R6: **Paxos (9 hp, relic) fled (8.9,-2.0)->(8.9,-8.0)->(10.8,-12.5)
  through Noxious Fleshgardens, taking 3 (9->6)**. Retreating a carrier is defensible (it had
  "lead protection" vibes, though it was behind 27–39 at the time, so lead protection should not apply);
  doing it through Hazardous terrain is not. *Mistake, sure about the hazard.*
- R6 the bot did play well with Sek'Takar: shot my 4-hp Guardian's Aegis carrier dead (+3, me −10, husk
  dropped) and then shot Sestinar. That swung me from 39 to 29.
- **R6 end:** the bot had spent all its activations (U16 shuffled 1", Kar idle) before my last three, so
  nothing contested my two Corpse Explosions: CE #1 (Dead-at-Arms walked next to its 2-hp relic Uncaged +
  the other Uncaged) killed the 2-hp carrier (bot −10, me +3); CE #2 (Prowler) killed the second Uncaged
  that was contesting the new husk next to Vorendal; Vorendal claimed (+10). Kar claimed the other husk
  (+10) — 45–40. A strong player would not leave a 2-hp relic carrier standing next to the enemy army for
  three rounds, and would keep one activation in hand rather than burn U16/Kar on near-nothing when the
  opponent still has three units to go.

### Bot did well (game 1)
- Took relics early with the units that were already there; R2 claimed a husk with a fresh deploy.
- Sek'Takar picked the right target (my 4-hp relic carrier) — clean +13 swing.
- Reinforced the second Woe-Caster next to its Seeker; equipped Seal of the Nexi on two units.
- Did NOT stall in the passive rounds; it moved forward (if a bit piecemeal).

### Engine / harness observations (game 1)
- Not an engine bug, but a bot-planning limitation that matters: `Movement.charge_door_landing` returns
  "destination overlaps obstacle Noxious Fleshgardens" for Dead-at-Arms -> Woe-Caster (R4), and
  `ans()` offered no charge, but `Movement.validate_charge_destination(dead-at-arms_1, woe-caster_12,
  {2.5,1.1,4.0})` is valid and `send({action='charge', destination={2.5,1.1,4.0}})` worked. The bot only
  tries the one door landing, so it misses charges around obstacles (could explain Paxos never charging).
  Repro (from R4 state): `p(Movement.charge_door_landing('deployed_dead-at-arms_1','deployed_woe-caster_shaman_12'))`
  vs the validate call above.
- Same for my own Prowler (R4): `validate_charge` = valid, door landing "blocked by Vorendal" — charge not
  offered. Fine as a rule (path blocked), just noting `validate_charge` alone is not the whole answer.
- Spell Immunity policy: for a spell cast by the seat's own owner the policy always answers
  `{ignore=false}` (bot.lua M5.spell_immunity: "never the bot's OWN spell"), even when that spell is
  harmful to the unit (my own Corpse Explosion hit my Sestinar for 3). If the bot casts Death's Call /
  Corpse Explosion / Bombardment near its own Spell-Immunity unit, it will refuse to protect it. *Bot
  policy flaw, minor.* (I took the only offered answer; `send({ignore=true})` would have worked.)
- My own charge via `send({action='charge', destination=...})` crossed Hazardous terrain without a
  warning (DAA took 3); the bot's door landing had the same path. Not a bug, a console trap: `mv` checks
  hazard, a raw charge does not.
- Lots of "[Endgame] relic equipped but no physical card is bound" / "table check" chatter — headless
  harness noise, not gameplay.
- Guide says a dropped husk appears at (0,0) headless; **in this snapshot it appeared at the carrier's
  real position** ((5.3,0.6) and (4.8,-2.7)). The guide line is stale.

## Game 2 — me = player2 Thundersteps, bot = player1 Sigrith (Hard), seed 4302

**Result: LOSS 38–44, round 6 (mastery).** The bot earned it at the end: it killed my Seeker, my
Muq'Tovor and a 2-hp relic carrier in round 6 to jump from 25 to 44. I also played badly: I split my army,
my units took Hazardous damage more than once, and I deployed two units in the bot's back corner.

Setup: bot placed terrain first. Husks at (9,12), (-9,-12) (inside the Noxious Fleshgardens hazard),
(-14,-2), (14,2). I won the setup bid and took initiative. The bot chose corner 2 (-15,15), so I had corner 3.

### Bot mistakes (game 2)

- **R2: the Knight of Astaris went there and back.** It moved (0.8,10.8)->(3.1,14.3)->(1.2,9.7), net 1.2",
  when 7" away my Boneclaw was standing on husk_1 (9,12) to claim it. The Armored Revenant charged my
  Seeker instead of contesting. **Result: I claimed husk_1 free (+10).** A strong player puts the Knight
  (spd 5, 8" from the husk) within 1" of the husk, or charges the claimer. *Mistake, sure.* Board:
  Boneclaw (8.4,10.4) on the husk, Thundersteps (7,5.5), my bait Tarok (5.5,3.25), Knight (0.8,10.8),
  Revenant (3.1,10.4).
- **R2: the Armored Revenant bit alone. This is the bait test.** It skipped the cheap bait Tarok and
  charged Thundersteps (4 dmg), ending at (5.7,7.1) in the middle of my group: Thundersteps, the Tarok
  3.9" away, and the Berserker within 8". Its only support was the Knight, 5" back, and it was dithering.
  R3: Thundersteps took it to 1 hp and a Tarok finished it (+5). *Mistake, sure: it went in alone and
  nobody followed up.* It was not the "cheap unit in the open" bait; it took the Seeker instead, which
  is a better target, but it had no support.
- **R5: the Knight went alone again.** It walked (-10.9,8.4)->(-5.96,8.9)->(-2.4,5.4), about 10" from its
  army (all at x≈-12, z≈-8) and right next to my Boneclaw. Boneclaw charge + Adrenaline Rush took it to
  2 hp; it died in R6 (+5). *Mistake, sure.*
- **R3: the Knight retreated west through Hazardous terrain (12->9 hp)**, from (1.2,9.7) to (-7.4,13.2),
  away from both the fight and the husks. *Mistake, sure (hazard; pointless retreat).*
- **R3: the Warfront Commander ended an activation without moving** at (-11.3,0.2). husk_2 was unclaimed
  12" away and its Revenant was dying. *Mistake, likely.*
- **R4: Herald of Salvation ended without acting.** It sat next to my 7-hp Tarok, which was contesting
  husk_2. *Mistake, likely.* It did fly in and hit a Tarok the round before, which was good.
- **R4: Valcarist Priest #2 walked into the hazard (8->5)** to stand next to the husk while my two units
  contested it, so it could not claim. It then healed itself. Net −1 hp and it ended engaged and in reach;
  it died next round. *Mistake, likely.*
- **Andravon's Protection used to block chip damage.** It discarded cards (Ward of Valcaris, Rites of
  Might, Answer the Call x2, Shield of Andravos) to stop 1-3 damage on units that were not about to die,
  e.g. a 1-dmg Tarok graze on an 8-hp Priest. By R5 its hand was empty, and it played the rest of the game
  on top-decks. *Mistake, likely (card economy).* It declined correctly when the prevention could not save
  the unit.
- **R5 deploy: banked echo.** The bot had 20 echo and deployed one 6-cost Commander. It sat on 12-18 echo
  for the rest of the game with an empty hand, so the echo had no use. *Minor, uncertain* (it may have had
  nothing left to buy).
- **The bot let me claim husk_2 in R5 for free.** After its Priest died, no bot unit was within 1" of
  husk_2 at the end phase. My Mauler claimed it (+10), taking me to 39. *Mistake, likely.*
- **Sigrith (relic carrier) spent R4 walking into the corner** at (-13.2,-13.5). It came back in R5 to
  heal, and in R6 it killed my Berserker with Fang + Smite. *Mixed.*

### Bot did well (game 2)
- Battle Cry chains were used every round (Commanders granting Priest and Crossbowman attacks) and were
  effective.
- Healing Light and Heal kept the Priests alive. Sigrith healed a 1-hp Priest.
- Target selection in R6 was excellent. It went for a 2-hp relic carrier with the Crossbowman (me −10).
  It killed my 5-hp Seeker with the Herald (+10). It used a Battle Cry-granted Crossbowman shot to kill a
  1-hp Muq'Tovor (+9). That took it from 25 to 44 in one round. It also contested initiative when that
  mattered (R4, Healing Light).
- It did not stall. Its army stayed grouped around its husk.

### Engine / harness observations (game 2)
1. **A deploy placement can overlap a tall obstacle (likely engine bug).** In the R4 reinforcement
   step, `send({position={-5.0,1.1,-11.0},staged_idx=1})` (Bloodfrenzy Berserker next to my Tarok at
   (-7,-11.7)) and `send({position={-6.6,1.1,-13.6},staged_idx=1})` (Cabra Mauler) were both accepted.
   Then `Movement.validate_move(unit, its own position)` answers "destination overlaps obstacle Noxious
   Fleshgardens". The place door (`Bridge.place_unit`) checks overlap with units, the zone and reinforce
   distance, but not obstacle polygons. The two units then had almost no legal moves.
2. **A granted ranged attack by an engaged unit does not provoke retaliation (rule deviation).** Repro,
   R5/R6: the Warfront Commander uses Battle Cry on Valcarist Priest_15. Priest_15 was engaged with my
   Cabra Mauler_17 and made a granted ranged attack on Muq'Tovor. No free hit was offered. Same with the
   Crossbowman while it was engaged with Muq. The *same* Crossbowman's normal ranged attack a moment later
   did provoke ("Muq'Tovor free-hits Citadel Crossbowman"). The cause is in
   `Actions._resolve_free_attack` (actions.lua ~1987): "does NOT provoke ... unless opts.provokes".
   game_rules §6.3 says a ranged attack while engaged provokes retaliation, and §6.7 extra actions do not
   exempt it.
3. **The bot's move generator misses legal moves** (this is a bot weakness, and it explains several idle
   activations).
   - Muq'Tovor at (-5.4,-4.2), next to the hazard polygon: `ans()` offered only "end activation".
     `Movement.validate_move` gave many legal moves (e.g. (-8.75,-5.0)), and
     `validate_charge_destination` gave 133 legal charge landings on the Priest.
   - Cabra Mauler (-1.5,-7.5): `ans()` offered 1 move, but validate_move accepts 97 grid points.
   - Mauler_17 standing in the hazard: `ans()` offered zero moves, validate_move accepts 132.
   - The charge door gives one landing per target (`Movement.charge_door_landing`). It says "overlaps
     obstacle" or "blocked by" even when other landings are legal (game 1 had the same thing).

   This is likely why Kar-Mamok (game 1) and the Commander/Herald (game 2) sometimes just end their
   activation.
4. Two husk radii disagree. The claim check logs `husk_r=0.40`, but `SpellsSwift.husk_radius(husk)`
   returns 0.55. *Minor, consistency only.*
5. A husk dropped by a dead relic carrier appeared at the carrier's position (husk_5 at (-10.2,-13.5)).
   That contradicts the guide's "(0,0) headless" line.

### Console traps I hit (the guide does not mention them)
- **`mv()` failures are silent if you clear `C.buf` before printing.** In R1 three of my moves silently
  failed. Wrap them as `p(mv(...))`.
- **Tarok Beasts and Primal Totems have Clumsy, so they cannot claim.** They can still contest. Use
  `Endgame.can_claim_relic(uid, husk)` with a temporary position before you commit.
- **Units standing in Hazardous terrain take 3 damage at the start of their activation.** A 2-hp Tarok
  died that way.
- **Seat placement plans can leave no room for a big Seeker base.** I placed Berserker + 3 Taroks first,
  and Thundersteps (r=1.18) no longer fitted in the 6" zone. It was refunded to the Seeker zone. The bot
  plans each staged unit on its own and does not reserve room. The bot itself places its Seeker first,
  so it is mostly safe.
- `Bot.hazard_cost(...)` returns `h, stay`. A raw `send({action='charge', destination=...})` does not
  check hazards; `mv()` does.

## Summary

| Game | Me | Bot | Result |
|---|---|---|---|
| 1 | Vorendal, passive R1–R2 | Liena Hard | WIN 45–40, R6 |
| 2 | Thundersteps, bait | Sigrith Hard | LOSS 38–44, R6 |

Overall feel: **about right on aggression, with a dither and pathing problem.** It is no longer too
passive. It advanced in my passive rounds, took relics, and fought. It is not reckless as a group, but
single melee units still go in alone: the Revenant, the Knight twice, and Nariev (shifted into my army).

Its worst habits:
- **Dither.** Three moves that end where they started (Uncaged Experiment), there-and-back pairs (Paxos
  twice, the Knight), and idle Seekers. Most of this looks rooted in a thin move/charge generator.
- **Hazard.** Four bot units walked through Hazardous terrain voluntarily.
- **Husks.** It handed me husk claims twice.

Its kill and relic-carrier targeting is genuinely strong.
