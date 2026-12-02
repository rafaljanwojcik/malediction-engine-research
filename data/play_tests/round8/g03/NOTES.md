# g03 notes: player1 (Vorendal, me) vs player2 Hard (Polinore), seed 7103

Result: player2 (bot) won by mastery in round 5, 40 to 0 (me). Carrier death + husk claim decided it.

## Decisions I judged mistakes (mine or the bot's)

1. **Round 1, Archer (my error, console).** I sent `mv(12,-7.5)` (AP 2 to 1) and then `pick(1)` on the refreshed list. That listed move was (7.8,-4.4), so the Archer ended somewhere I had not chosen. Lesson: never `pick(n)` after an `mv`; use `fin()` or an explicit `mv`.
2. **Round 1, end of round, bot's Gargoyle took husk_3.** I checked only one move for the flier. It has SPD 8 and two moves = 16", and the husk was 12" from its start. It claimed husk_3 at end of round (+10 for the bot). Lesson: count 2 AP of movement for every fast unit, fliers included, before saying a husk is safe.
3. **Round 2, Devourer cast Twin Flames** on my Archer and Dead-at-Arms (2 dmg each) from range. Not a mistake of mine, but it chipped both units before my first activation.
4. **Round 3, Archer blocked the Devourer's husk claim by standing next to it.** The block worked only while the Archer lived to end phase. It was 6/8 HP, and once it activated it was EXHAUSTED, so Persist could not be used (rules: cannot exhaust an exhausted unit). Polinore (still unactivated, in range 18") shot it twice for 4+4 and killed it. The Devourer then claimed husk_1 at end of round (+10 for the bot). Lesson: a block that needs a unit to survive the rest of the round is not a block; check every enemy still to activate.
5. **Round 5, final mistake (mine).** My carrier Prowler (Reaper's Edge) was at 1 HP and exhausted, and I left it inside the reach of the bot's Spellbound Gargoyle (charge 17, rim distance about 10"). I had Price of Devotion in hand. The Gargoyle charged, the carrier died (my mastery 10 to 0), and the bot then claimed the carrier's husk (+10, 40). I could not cast Price in time: `go()` ran through the whole bot activation, and the console does not stop for the piloted seat's swift reactions (docs: "Swift reactions of the piloted seat are answered by the bot policy"). So the protection was not usable through the console. Lesson for me: keep a 1-HP carrier out of every enemy's M/R reach, not just the ones that already acted.
6. **Round 4, I forfeited the initiative bid** (bid Deadeye Archer was the only card offered). The bot then took initiative, and in round 5 its Polinore shot my first unit before I could move. Keeping initiative would not have helped much; the bot had 6 units against my 5.

Bot decisions I judged good:
- Gargoyle double-move to husk_3 in round 1 (see 2).
- Devourer and Polinore walked forward into my reach without support, but my Vorendal could not get a charge landing: the Starcast Halls (Arcane) and Deathshroud Mire cut my zone off from the centre (validate_charge said "valid" with no landing point; charge needs send({action='charge', destination=...})).
- Liastrum Discharge and Twin Flames on my carriers and archers (chip damage that set up the kills).
- Polinore stepped out to (-7.6,5.1) in round 1 and later to the centre; the bot kept its seeker exposed but my units could never reach it (no legal charge line through the terrain).

## Rule unsure
- Exhausted + Persist: I read "cannot exhaust an already exhausted unit" as blocking Persist. The Archer died; the console did not offer persist then. Not verified.
- Price of Devotion's "choose another ally within 6" is a reactive swift; I could not verify its timing in the console.
- Relic claim: a unit engaged with an enemy cannot claim; I used that to test the Devourer claim (engagement stopped it while the Archer lived).
- Dreadful Command (Vorendal's legacy) gave my Prowler a free move after Forced March. Worked as described.

## Console observations
- `dist()` returns centre distance (1.55 for a husk 1.55 away). Use `Movement.rim_distance_position(unit, pos, 0)` for rim distances, and `Endgame.can_claim_relic(unit, husk)` to test claim eligibility directly.
- `chg()` says "no charge on X" when the charge is legal only through `send({action='charge', destination=...})` with a landing point; use `Movement.validate_charge` and `Movement.validate_charge_destination` to test.
- `show(true)` after `go()` prints the pre-`fin()` activatable list in some chunks; read state with a separate `show(false)` call.
- "Obscured by terrain" (Concealing / Obscuring) blocks charges onto units standing in it; the Scholar at (-0.8,-2.8) and the Polinore at (-3.3,2.6) were unreachable for this reason.
