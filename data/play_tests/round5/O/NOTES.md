# Play-test notes: me vs Hard bot (snapshot snap_s8, "block plan" version)

## Results

| Game | Me | Bot | Result | Score |
|---|---|---|---|---|
| 1 (seed 5201) | Polinore (p1) | Auric:hard (p2) | win, mastery, end of R4 | 54-12 |
| 2 (seed 5202) | Londriel (p2) | Griza:hard (p1) | win, mastery, end of R6 | 40-24 |

## Brief / guide discrepancies (said loudly)

- **The console's OPP log shows the bot's hidden bid card BEFORE I answer.** G2 setup bid: `[OPP] setup_bid -> bid
  Tear of Gold` was printed with my own bid prompt; G2 R6 initiative: `initiative_bid_challenger -> initiative bid
  Brighthold Custodian` was printed before my contest/forfeit choice. Rules §3.7/§4.1 are face-down simultaneous
  bids. Harness/console leak, not an engine bug, but it lets the tester cheat (I tried not to use it; in R6 nothing
  I held beat 5 anyway).
- "The terrain and husk layout is the same for every seed" is true per match-up, but G1 (Polinore/Auric) and G2
  (Londriel/Griza) had different terrain (the layout comes from the seekers' terrain fixtures). Husks were in the
  same four spots both games.
- `equip("Hunter's Bow", "polinore")` fails ("no unit polinore"): `U()` needs the exact short id
  (`polinore,_prime_archivist_3`); the full id works.
- `ans()` sometimes omits legal options: after Discharge with Dual Spell, Twin Flames was not listed but
  `send({action="spell", card_name="Twin Flames"})` worked; charges for my units were never listed (use
  `send({action="charge", destination=...})`).

---

## Game 1 - me Polinore (p1) vs Auric:hard (p2), seed 5201

Course: R1 Weaver claimed husk_3 (12,1) (Trapjaw Chain); bot Auric walked toward husk_1 (9,12) and Cabra toward
husk_4 (-12,-1) - **two units, two directions, no group**. R2 I went first: Polinore on the centre Arcane shot
Cabra (-9.6,2.7) + Discharge + Twin Flames = dead before it acted (14-0, husk_4 denied). Weaver hit Auric. R3 bot
reinforced Truestone Exemplar beside Auric at husk_1; I shot Auric to 2 hp (bot saved him with Caldera's Fist), my
Scholar and Shieldmage claimed husk_2 and husk_4 (36-10, bot claimed husk_1 with the Exemplar). R4 I went first,
Runefold Twin Flames killed Auric (48), Polinore killed the freshly deployed Twinblades (52). Game over 54-12.

### Bot mistakes (game 1)

1. **R1-R2 - split army, Cabra alone in my reach, died without acting (Sure).** R1 end: Auric (-3.9,12.9),
   Cabra (-9.6,2.7) - 13" apart, each heading to its own husk. My Polinore (7,-3) / Scholar (5,-4) / Weaver
   (12,-0.3). Bot passed the initiative bid every round so I always went first; Cabra sat 11.9" from the Arcane
   centre (Polinore range 15 with Hunter's Bow) and died to shot + 2 spells before activating (4 mastery, husk_4
   lost). A strong player keeps the two units together or out of a known 15" ranged threat, or bids for initiative.
2. **R3 - Seeker left exposed at 6 hp... then at 2 hp, no protector adjacent (Sure).** R3 Auric moved
   (5.6,14.1) -> (9.8,14.1), 3.5" from the Exemplar (rim gap 1.7", so neither Protection 2 nor Shield Wall
   applied) and inside Polinore's 15" / Weaver's 16" range. He was shot 16 -> 2. R4 deploy: nothing placed next to
   him and he was still in range; Runefold Twin Flames (no roll) killed him (12 mastery). Strong play: Exemplar
   base-to-base with Auric (Protection 2 absorbs), or move Auric behind husk_1/terrain out of LoS, or bid for
   initiative to move him first.
3. **R3 - Barter swapped Ring of Vitality (Regeneration 3) off Auric for Feral Gauntlets (Likely).** Auric was the
   unit being shot every round; regen 3/activation was his best defence. He never made a melee attack afterwards.
4. **R4 - Twinblades Skirmisher reinforced at (5.7,10.1), 12" from Polinore, when I held initiative (Sure).**
   It died to Polinore's first activation before acting (4 mastery). Deploy it behind the Exemplar / out of range.
5. **R4 - Cabra_9 out-and-back (Sure, minor).** (-11.1,14.1) -> (-12.3,8.8) -> (-6.9,11.2): 10.6" of movement
   for 5.1" of net progress; a single straight move reached the same point.
6. **R3 - Exemplar's first activation was Barter only, no move (Unsure).** It was already within 1" of husk_1 so
   idling for the claim is fine; listed only because it left Auric uncovered (see 2).

### Bot did well (game 1)

- Caldera's Fist: destroyed its own Horned Helmet for -2 damage to keep Auric alive at 2 hp from a crit (R3).
- Claimed husk_1 with the healthy Exemplar, not the 2 hp Auric (relic would have been lost next round).
- R4 Exemplar charged and killed my fresh Bahig'udjin (Caldera +2 to secure the kill).
- Hammerhaft's Heritage draws taken every time.

---

## Game 2 - me Londriel (p2) vs Griza:hard (p1), seed 5202

Course: I won the setup bid, took initiative; bot NE corner. R1 Battlecaster claimed husk_2 (Reaper's Edge); Epher
claimed husk_1. R2 Londriel claimed husk_4 (Tempest Scepter), Griza husk_3 (Everlasting Heart) - 20-20. R2-R4 the
bot built a 5-unit block at (9..13, 2..8) and stayed there. R4 Kinship then (R4 end) Tragedy of Greed walked into my
army alone and did not attack; I killed both in R5 (32-20). R5 my Guardian charged Epher (relic), Lancer joined.
R6 the bot bid for initiative, Epher Swept my Guardian dead and Griza's Spirit Master made Epher kill a Lancer
(34-32 for the bot!), then my Artillerists + Shieldmage finished Epher (40-24; bot loses its relic). Game over 40-24.

### Bot mistakes (game 2)

1. **Out-and-back moves everywhere - the "no out-and-back" fix does not hold (Sure).** Each line is one activation:
   - R2 Epher (11.4,12.0) -> (12.4,8.1) -> (10.6,7.7); R3 Epher (10.6,7.7) -> (5.5,7.5) -> (8.7,9.7) (5.1" out,
     3.8" back - the relic carrier).
   - R2 Tragedy of Greed (10.2,7.8) -> (10.0,2.3) -> (11.0,3.8).
   - R3 Disgraced Kinship (9.7,5.5) -> (2.5,9.0) -> (7.9,6.3): 8" out, 6" back, net 2.6".
   - R2/R3 Griza (10.9,6.1) -> (10.5,1.3) -> (12.1,1.6); (12.1,1.6) -> (12.6,3.5) -> (8.7,2.7).
   - R6 Custodian_9 (12.1,3.5) -> (14.2,1.5) -> (12.9,3.0): net 0.9".
2. **The block never arrived together; it fed units one at a time (Sure).** The block staged at (9..13, 2..8) from
   R2 to R4 (fine), then: R4 Kinship walked alone (7.9,6.3) -> (-0.3,2.1), 3.8" from my Guardian and 4" from my
   Battlecaster, 8-10" from every ally, **and ended without attacking**. R4 last activation Greed did the same to
   (2.3,3.2). My R5 (with initiative): Londriel killed Kinship and Battlecaster killed Greed before either acted
   (7 mastery). The rest of the block (Epher, Griza, 2 Custodians, Penitent) never advanced; first contact by the
   bot was R5 when Epher answered my Guardian's charge. Strong play: move the block together to 13-14" from my
   front, then go in on one round with 3+ units, or stay put - never send singles that cannot attack.
3. **Seeker and units parked at the east edge while the score was close (Sure, medium).** From R4 Griza sat at
   (14.0,3.3)/(12.6,0.0), out of Londriel's range, acting only via Spirit Master and spells; R3 Greed went to the
   corner (13.9,1.6) for no reason; Custodian_9/19 sat at (12.1,2-3.5) idle (R4 and R5 `end activation`, R5
   Custodian activated and did nothing while Epher, 4" away, was being ganged). Score at the time 20-20 / 25-20.
4. **R6 - husk_5 (8.9,4.1) left to me: Custodian_9 out-and-back 3.2" from it (Likely).** After Epher died the
   bot's Custodian_9 (fresh, 10 hp) could step within 1" of husk_5 to claim (+10) and block my claim; it moved away
   and back. Only the Penitent's accidental proximity blocked my Lancer's claim. Not decisive (I was at 40).
5. **R1 - Griza stopped 5" short of husk_3 (Likely).** (14.1,11.1) -> (14.1,7.6) -> (10.9,6.1); husk_3 (14,2) is
   9.1" away, claimed only in R2. Same pattern as play4's Kinship.
6. **R4 - Revalis Penitent at 1 hp (Decaying 2) activated and killed itself (Could not tell).** It gave me 5
   mastery. Every unit must activate, so it was doomed unless healed first; with 1 echo and no heal it may have been
   unavoidable. R5 the bot banished its own doomed Penitent_13 with Deadly Bargain instead (no mastery to me) - a
   good correction.

### Bot did well (game 2)

- Coped with being shot by hiding the Seeker out of range (Griza never got shot after R3).
- R6: bid a 5-cost card for initiative and used it: Epher Sweep killed my 2 hp Guardian (9 mastery) and Griza's
  Spirit Master let Epher crit-kill my Trapjaw-less Lancer; Somber Surrender twice (paid with Soul Sacrifice) to heal
  Epher - countered by my Reversion / Runefold Ward.
- Last Wail granted attack from the dying Tragedy of Greed; declined it for Epher when nothing was in reach.
- Distract used only on the hit that would have killed the Penitent, not on the non-lethal crit before it.
- Deadly Bargain on its own doomed Penitent (no mastery for me, card back to hand).
- Made me deploy first when it had initiative.

---

## Engine items (questions unless quoted)

1. **QUESTION - placement silently relocated ~9.4".** G2 R3, `p1=griza:hard p2=londriel:hard me=player2 seed=5202`,
   deploy_place for Gateway Guardian: `pick(1)` = "place Gateway Guardian (plan 1) {position={-2.412,1.100,-3.194},
   staged_idx=1}" (my C.history confirms that value was sent). The unit appeared at (-9.887,1.660) - beside Londriel,
   not beside the Battlecaster anchor (-4.6,-4.1) the point was 0.3" from. No refusal, no message. Explicit
   `send({position=...})` placements in the same game landed exactly. If (-2.41,-3.19) was illegal it should be
   refused; if legal it should be honoured.
2. **QUESTION - Tempest Scepter hits your own units silently.** G2 R4, Londriel (-5.5,2.5) shot the Penitent
   (5.5,4.8) with my Gateway Guardian (-3.6,4.0) on the line; the log shows only "rolls a virtual d20
   (tempest_scepter): 6" and "...: 17", and the Guardian went 16 -> 10. Card: "Whenever this unit performs a ranged
   attack, it resolves a free ranged attack against each unit through which line of sight was traced." "each unit"
   literally includes allies, so this may be correct, but (a) the attack result line is never printed, and (b)
   please confirm allies are meant to be included.
3. Harness noise (not rules): "[Endgame] ... no physical card is bound", "Warding Insight ... deck could not be
   physically reordered (deck not found) -- keeping it on top" (my choice "bottom" was ignored in the harness).
4. No illegal moves, wrong damage or stuck prompts seen. Noxious Fumes and Bestow Regeneration measured rim-to-rim
   (my Lancer at 7.2" centre-to-centre took fumes) - consistent with the rim convention.

---

## play4 comparison (scratchpad/play4/L/NOTES.md)

play4 G1 had the roles swapped (bot = Polinore); my G1 bot was Auric, so G1 items 1, 2, 5, 6 (shooting while
engaged, charge not contesting a husk, Discharge order, Seeker standing in charge range) **could not tell** - the
Auric bot has no shooters and no such charge came up. G1-4 (R1 missed claim in the (-14,0) pocket): my terrain
differed; **not seen**. G1-7 (carrier to the corner): **not seen** in G1, similar in G2 (Greed to (13.9,1.6)).

play4 G2 (same match-up):
1. Seeker split off alone into my half - **not seen**; the opposite: Griza parked at its own edge all game.
2. Units dithering, out-and-back, idle - **seen again, worse** (5 out-and-back activations listed above, idle
   Custodians).
3. Lone Custodian charge into my army - **seen in a new shape**: no lone charges, but lone walk-ins that end 4" from
   my units without attacking (Kinship, Greed R4); both died before acting.
4. Deadly Bargain feed - **not seen**; Deadly Bargain was used well (banish a doomed Penitent).
5. R1 missed husk_3 claim - **seen again** (Griza 5" short in R1).
6. Reinforcements far from an endangered Seeker - **could not tell** in G2 (Griza never in danger); in G1 Auric
   at 2 hp got no protector (similar).
7. Initiative bid with an item - **not seen**; the R6 bid (a unit card) won initiative and was used well.

## Answers to the brief's checklist

- Does the group arrive together? **No.** G1: no group at all (Auric and Cabra split R1). G2: it gathered at a
  staging point for three rounds, then sent two singles that did not attack; the rest never went in.
- Shot from range: G1 stood in the open in my range two rounds; G2 Seeker hid, the rest stayed at ~14" (in
  Londriel's Scepter range) and took it.
- Rushed: responded well in G2 R5-R6 (initiative bid, Sweep, Spirit Master, heals), too late.
- Shooting while engaged / Deadly Bargain into my army: not seen.
- Husks: never contested any of my claims; missed husk_5 claim in G2 R6; one round late on husk_3 in G2 R1.
