# Play-test S — two games vs the Hard bot (snapshot snap_s11)

Logs of every bot decision: `play6/S/g1_log.txt`, `play6/S/g2_log.txt` (C.log dumps).
Coordinates are (x, z) in inches, board ±15. Distances quoted are centre-to-centre unless marked "rim".
Console limits that applied: my seat's swift reactions (Price of Devotion, Brutal Outburst, Arcane
Mirroring) were chosen by the seat's bot policy, not by me; I cannot see the board beyond `map()`.
I boxed my own units in several times (my errors, not the bot's) — noted where it matters.

## Results

| Game | Me | Bot | Result | Round |
|---|---|---|---|---|
| 1 | player1 Vorendal | player2 Sigrith:hard, seed 6301 | **I win 42–29** (mastery) | 7 |
| 2 | player2 Liena (Kar-Mamok) | player1 Londriel:hard, seed 6302 | **I win 43–34** (mastery) | 8 |

## Bot attackers per round (distinct bot units that attacked one of mine; granted attacks counted)

| Round | G1 (Sigrith) | G1 targets | G2 (Londriel) | G2 targets |
|---|---|---|---|---|
| 1 | 0 | – | 0 | – |
| 2 | **1** (Revenant charge) — first contact | bait DaA_3 | 0 | – |
| 3 | 3 (2 Priests, Crossbow) | all DaA_3 (killed) | **1** (Londriel x2) — first contact | Sentinel (killed) |
| 4 | 3 (Crossbow + Knight8 via Battle Cry, Knight9) | DaA_2 carrier (killed), Vorendal | 1 (Artillerist) | Gorehorn |
| 5 | 3 (Knight9 x2, Crossbow, Knight8) | Vorendal (killed), DaA_1 | 1 (Londriel) | Sentinel |
| 6 | 2 (Knight8 x2, Crossbow + BC grant) | DaA_1 carrier (killed), archer | 2 (Londriel, Lancer5) | Sentinel (killed), Gorehorn |
| 7 | 1 (Knight17 BC grant) | Prowler | 2 (Londriel x2, Guardian) | Kar-Mamok (same target) |
| 8 | – | – | 3 (Guardian, Priest16, Londriel x2) | Kar-Mamok (killed), Uncaged, Shaman (killed) |

First contact: G1 round 2 by ONE unit (lone Revenant at the bait). G2 round 3 by ONE unit (the relic-carrying
Seeker sniping at 11"). The G2 melee units never arrived as a block.

## Bot mistakes (ranked)

### 1. G1 R6 — end phase: two claims handed to me (+20), decided the game  [rule §12, high]
Board end of R6 action: husk_6 (4.1,-3.2), husk_7 (5.3,-4.0, dropped by my dead DaA_1). My claimers:
Deadeye Archer_10 at (4.5,-2.0) with **3/8 HP**, Vorendal at (6.8,-4.8). Bot: Herald (flying, SPD 8) activated,
moved one move (0.0,0.3)->(0.8,-2.4), **ended with 1 AP unused, 3.4" from husk_6 and ~4" from the 3-HP archer**;
Knight17 (fresh deploy at (2.8,-5.3), ~2.8" from husk_7) **ended its activation with no action**.
§12: a claim needs "No enemies are nearby the husk (within 1")". One step by either unit denies a claim (or the
Herald kills the 3-HP archer: 3 mastery + no claim). I claimed both: 19 -> 39, then won R7.
Strong play: Herald moves within 1" of husk_6 or charges the archer; Knight17 steps within 1" of husk_7.

### 2. G2 R8 — 4-HP relic carrier walks through Overwatch (swing 15)  [card text, high]
Warden's Lancer_6 (Vengeance and Retribution, 4/10 HP) at (-6.2,4.2) took a plain **move** to (-8.2,11.6)
while my refreshed Arcane Sentinel (0.7,4.4) had it within RNG 10. Overwatch: "Whenever an enemy resolves a
move nearby or within RNG, you may exhaust this unit. If you do, it performs an attack with +2 POW against that
enemy." Graze 2+2 = 4 killed it: me +5, bot −10 (§11 Losing Relics), at a moment the bot was on 38/40.
The same unit had escaped by **shift** the round before (§6.5 shift is not a move action), or it could have
stayed beside three healing Priests. The hazard pricing apparently does not price Overwatch.

### 3. G1 R1–R6 — a free uncontested husk ignored for six rounds  [rule §12 + play judgement, high]
husk_4 (-13,0). None of my units ever came within 15". Sigrith started R1 at (-13.5,-11.7) (rim ≈10.3, two
moves = 10" + 1" claim range), and sat R3–R5 at (-7.4,-5.6) — the engine's own end-phase check printed
`sigrith -> husk_4 rim=6.51 ... unit too far` in R4. Sigrith spent those activations healing 2–3 HP or walking
to the fight. The husk was finally claimed in R7 by a Priest when the game was already lost. 10 mastery left on
the table for five rounds; with it the bot ends R6 on 39.

### 4. G1 R2 — bait taken by a lone unit, nobody follows  [play judgement, high]
I put Dead-at-Arms_3 (3 echo) at (5,-4), inside my group's reach. The Armored Revenant charged it alone from
(-4.9,-6.1), 10" ahead of its block (graze 2). Knight8 then moved to (0.8,-1.2) without attacking; in R3 it
ended **2.35" from the same DaA_3 at 1 HP, exhausted, Persist already spent** (Persist: "you may exhaust it";
FAQ: cannot exhaust an exhausted unit) and again did not attack. I killed the Revenant in R3 (+5,
Forced March + Dreadful Command + Swarm). The "go" rule (≥2 strikers on one target) was violated by the first
strike; the follow-up unit stopped short in the open.

### 5. G2 R4–R6 — leading, the block dithers: idle activations, out-and-back, stopping in reach  [play judgement, medium-high]
Bot led 24–20 / 28–24. Lancer12 ended activations with **no action** in R4 and R5 at (-3,1.6); Lancer5 idle R5;
Guardian idle R5 and R7(1st). R3 Lancer5 walked (0,-6.2)->(5.7,-9.6)->(3.8,-14.1) to the board edge. R6 Lancer12
went out and back (-3,1.6)->(0.6,5.1)->(2.2,1.8), **ending 5.8" from Kar-Mamok and 6.6" from Gorehorn without
attacking**; I killed it next round (Bombardment + Kar-Mamok charge, +5). Meanwhile the bot floated 15–32 echo
with 8–9 cards (Mind Harvest R5 showed: Rites of Healing, Death Undone, Reversion x2, Rewrite Destiny x2 — two
2-echo dig spells never cast) and forfeited initiative in R5. The lead was protected by Londriel alone.

### Other, lower confidence
- G1 R2–R5: relic carrier Knight9 (Reaper's Edge) left its husk to front-line melee vs Vorendal; died R5
  (−10 bot, +5 me). Play judgement, medium (the bot did save it once with Ward of Valcaris).
- G1 R6: Sigrith 4.9" from DaA_1 (1 HP, exhausted, carrier) healed the Crossbow and moved instead of charging
  (13-point swing). The Crossbow killed DaA_1 later that round, so low impact. Play judgement.
- G1 R2: Andravon's Protection — two Healing Lights discarded to prevent 2 + 2 damage (hand 4 -> 2). Low.
- G2 R1: claimed husk_2 with the Seeker Londriel (Lancer5 was idle beside the same husk) — a Seeker carrier
  is worth 20 if it dies. Low (it never died).
- G2 R5: forfeited the initiative bid holding 8 cards. Low.
- Shared policy (my seat, G2 R6/G1 R6): Brutal Outburst cast on an enemy Knight (2 HP) **at the start of that
  Knight's own activation**; the 2 damage was prevented (Andravon) and the card's "it gets +3 ACC" then buffed the
  Knight's two attacks on my carrier. A kill attempt, but the downside is the card's own text. Low–medium.

## What the bot did well
- G1 R4: Warfront Commander Battle Cry -> Crossbow + Knight8 granted attacks (Inspire +2 ACC) killed my Boots
  carrier (13-point swing) — the cleanest multi-unit commit seen.
- G1: Ward of Valcaris saved Knight9 from Vorendal; Shield of Andravos bid to win R5 initiative and strike first.
- G2: Londriel (Veilpiercer RNG 11) shot and stepped back every round — killed two Sentinels and the Shaman.
- G2 R7: carrier Lancer6 **shifted** out of engagement (no retaliation) when my Uncaged engaged it.
- G2: counters used well — Neutralizing Ward on Choice of Brutality and on Trample Through, Reversion on Mirroring.
- G2 R7–R8: Guardian charged my 4-HP Seeker with the last activation, then attacked and withdrew (+10).

## Roles
- Sigrith (commander/healer) stayed central-back as intended but used RNG-0 Heal at 4–7" (see E1); never
  claimed. Knights' Protection rarely applied (allies seldom within 1"). Herald (Protection 3) wandered and idled.
- Londriel acted as the whole army: shooter in front of its own block. Gateway Guardian (Protection 2) sat next
  to Londriel/Priests early (right), later left them to chase my Seeker (fine, it won 10).
- Priests: correct back-line healing; Pray used.

## ENGINE items
**E1 — Heal on an RNG-0 unit reaches 6" (card says nearby).** Heal: "An ally nearby or within RNG (range stat
of the unit) recovers 3 health". Sigrith RNG 0. G1 R3 she healed Knight9 4.6" away (centre), R4 a Priest 7.4"
away (rim ≈5.9). §20: "Nearby: Within 1"". Code: `lua/effects/skills.lua` ~L790–795
`range = Combat.effective_stat(...); if range <= 0 then range = def.range_fallback or 6 end`.
Repro: any game with Sigrith deployed and an ally 2–6" away (rim); `act_("sigrith") send({action="skill",
skill_name="Heal"})` -> the far ally is a valid target. (Question: Sigrith also healed **herself** — does "an
ally" include the unit itself?)

**E2 (question) — Choice of Brutality countered after its choices were collected.** G2 R5: I was shown my deck's
top two cards, chose keep/banish and the target, and only then was Neutralizing Ward ("As a channel is played,
cancel it before resolving its effects") applied; deck/hand were then untouched. Should the counter window come
before the look? (Information leak only.)

**E3 (question) — Counterattack vs a granted attack.** G1 R3 a Dreadful Command granted attack hit the Armored
Revenant (Counterattack: "Whenever a hit is scored against this unit, it may retaliate") and no counterattack
happened. May be the bot declining; the brief notes granted attacks don't provoke retaliation, but Counterattack
is a hit trigger, not a provocation.

Console note (not a rule): `Movement.validate_charge_destination(u, target, p)` returns the same valid set for
two different targets (it does not check reach) — don't trust it as a landing oracle.

## Does the block arrive together?
No. G1: lone Revenant R2, then 2–3 units per round on one target (best R4); G2: never — one sniper plus
dithering melee units.
