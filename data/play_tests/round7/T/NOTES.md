# Play-test T: two hand-played games vs the Hard bot (July 2026 rules engine)

Snapshot: `scratchpad/snap_final`. Console: `scripts/play_console` (server.py + c.py). Rules read: `docs/reference/game_rules.md` (full), FAQ skimmed.

## Game 1 -- me = player1 Sigrith (Throne), bot = player2 Thundersteps:hard, seed 7101

**Result: WIN 42-20 (mastery), end of round 7.** decisions.jsonl: 237 lines.

Board: hazards (Noxious Fleshgardens, Hazardous 3) at (0,0), (-4,-12), (8,-10), (-12,-6); Boosting (Astarian Pathways, with tall blocks) at (10,6), (-12,4), (-4,12), (13,-4). Husks: h1 (12,-9), h2 (-12,9), h3 (2,-14), h4 (-2,14). My corner (-15,-15), bot corner (+15,+15).

Flow: R1 bot TS claims h4. R2 I claim h3 (Knight), bot Mauler claims h2. R3 I kill Boneclaw_3 (crossbow crit), claim h1 with Knight2 (Battle Cry move + 2 moves). R4 kill Boneclaw_11. R5 Totem dies to its own Pray-provoked retaliation. R6 Tarok killed. R7 (won the initiative bid) Herald kills the 3-hp Ambusher first activation -> 42; I pull both relic carriers out of every threat range; bot never touched them.

### Bot attackers per round (units that made an attack, incl. granted attacks; retaliations excluded)

| Round | Attackers | Notes |
|---|---|---|
| 1 | 0 | all four units walk; no contact possible |
| 2 | 1 (Boneclaw_3) | lone charge through Hazardous into my Knight; flees after |
| 3 | 0 | Boneclaw_11 walks into my 5-unit block and does not attack |
| 4 | 1 (Boneclaw_11, via 2 granted attacks: Adrenaline Rush from TS, Unstoppable Rush from Mauler) | the casters themselves do nothing else |
| 5 | 1 (Ambusher_14, one shot) | Totem Prays while engaged -> dies to retaliation |
| 6 | 2 (Ambusher_15 x2 shots, Mauler_16 charge on Herald) | first real multi-unit round |
| 7 | 1 (Ambusher_15) | TS, both Maulers retreat to the corner at 20-42 |

Thundersteps (Seeker, Reaper's Edge relic, +2 POW, Brutal Charge) **never attacked in 7 rounds**.

### Bot mistakes, game 1

| # | Rnd | Board | What it did | Strong play | Rule / judgement | Sure |
|---|---|---|---|---|---|---|
| G1-1 | 2 | Boneclaw_3 at (9.5,-4.5), 5" from husk_1 (12,-9), uncontested; my Knight at (1.1,-12.7) at husk_3 | Charged my Knight across Noxious Fleshgardens (took 3, rule 9.2 / Hazardous card "entering ... suffer 3 damage"), grazed twice (one via Adrenaline Rush), then Dash-fled to (7.6,-14.4): did not claim husk_1, did not keep contesting husk_3 | Walk to husk_1 and claim it at end phase (rules 12: claim is mandatory and worth 10) | rule-cited (12, claim conditions) + play | high |
| G1-2 | 1 | Boneclaw_3 from (12.6,10.2) to husk_1 (12,-9): 3 moves (6+6+Dash 6) = 18" | Moves 2.9 + 5.3 + 8.0 = 16.2", stopped 4.5" short of claim range | Full first move; it would have claimed husk_1 in R1 | play judgement (route may have been detouring terrain; not verified) | medium |
| G1-3 | 3 | Boneclaw_11 fresh at (9.3,-13.3), 5" from the open husk_1; my 6 units at (-4..3, -7..-13) | Moved 5.8" into my group, engaged my Crossbowman, ended with 1 AP + Dash unused, no attack; abandoned husk_1 which I then claimed with my last activation | Claim husk_1 (I could not have contested it: my last activation got there only because Boneclaw left) or at least attack | rule-cited (12) + play | high |
| G1-4 | 2-7 | TS (Seeker + relic, 20 hp, 11 dmg charge) | 7 rounds of moving (center -> east -> back -> corner), shifting away from engagement; never attacked; in R7 at 20-42 it walked to the corner while my relic carriers (12 hp, the only way to drop me below 40: rule 11 "owner loses 10") were reachable | Commit TS + Maulers at a carrier or the Seeker; at 20-42 with the game ending at end phase (rule 10) passivity is a guaranteed loss | rule-cited (10, 11 Losing Relics) + play | high |
| G1-5 | 5 | Primal Totem 4/8 hp engaged with my Armored Revenant | Activated and used Pray ("Provokes retaliation", SKILL_DB Pray) -> Revenant free hit killed it (+2 to me) for ~2 echo | Hold the totem (no action) | rule-cited (Pray card text; 6.6 retaliation) | high |
| G1-6 | 1 | Cabra Mauler, R1, nothing in reach | Discarded Retribution (3-echo elite swift) to Relentless Surge 3" | Keep the card | play judgement | medium |
| G1-7 | 3,6 | Tarok Beast (spd 10) | R3 moved once to (13,-1.6) and ended with 1 AP, 7.5" from husk_1 (not contesting); R5 activated and ended (no action); R6 sat 2 hp | Use spd 10 to contest husk_1 (Clumsy still contests, rules 12 FAQ) | rule-cited (12 FAQ Clumsy contests) | medium |
| G1-8 | 6 | Mauler_4 (relic carrier) | moved 3.6" then ended with 1 AP; R7 retreated to corner | play judgement (safe for a carrier, but idle) | low |

### What the bot did well, game 1
- R1 Thundersteps claimed husk_4 at once; R2 the Mauler claimed husk_2.
- R4 used Adrenaline Rush / Unstoppable Rush to give the engaged Boneclaw extra attacks rather than wasting casters' moves.
- R6 Ambusher_14 at 3 hp shifted out of engagement (shift does not provoke, 6.5) -- correct escape. TS also shifted out of my Revenant's engagement.
- Consume Carcass timed with Quicken after a unit entered the discard (card text).
- Kept both relic carriers (TS, Mauler) out of my reach all game.

### Cards / echo / bids, game 1
- Setup bid: Hunter's Sense (2) beat my Great Shield; it took the deployment zone. R2 deploy nothing with 5 echo. R3 bid Winged Sandals (3) for initiative, I forfeited. R6 contested my Commander (6) with Primal Totem (2) and lost; R7 bid Tarok Beast (2) vs my Crossbowman (3) and lost: two cheap losing bids that banished cards for nothing. (play judgement)

### Engine items, game 1
- E1 (question): a granted ranged attack (Battle Cry -> Citadel Crossbowman) against an ADJACENT enemy is refused: `action_granted_choose` lists only `attack_type=melee` and `send({attack_type='ranged', target_id=...})` is "not a valid target". In the unit's own activation `send({action='attack', attack_type='ranged', target_id=...})` against the adjacent target IS accepted (it provoked retaliation). RB 6.3 "Declare attack type (melee or ranged)"; FAQ "Ranged attacks CAN be performed while engaged". Repro (g1, R3): Commander activation, Battle Cry, target the Crossbowman while it is engaged with Boneclaw_11 -> only melee. (`Phases._prompt_granted_choice` builds targets from `_get_valid_attack_targets`, one entry per target.) Question: should a granted attack offer both types?
- E2 (console, not engine): ans() for my own activation also lists only the melee attack against an adjacent enemy -- the ranged one exists (send accepts it). Documented as "ans() is not the legal set", but easy to miss.
- E3 (harness noise): "[Endgame] ... no physical card is bound ... Move it under the unit by hand" and "[Bot] table check ... retry_failed" print at every relic claim and Consume Carcass; harmless headless artefacts.
- Checked and correct: Hazardous on entering (Boneclaw -3 crossing); Divine Retribution after full prevention; Ward of Valcaris auto-played by my seat's bot policy (documented limit) and then Divine Retribution; Battle Cry granted move/attack; Answer the Call deploys a refreshed unit that activated the same round (RB p10); TS 8" shift = SPD 6 + Boosting 2 (its base overlapped the Boosting piece, rule 9.2).
- My own errors (so the referee can discount them): R2 I lost the Crossbowman deploy (the "done staging" label matched before I staged it); R4 I meant to probe and sent a real ranged attack (it was correct play anyway, it killed via retribution).

## Game 2 -- me = player2 Polinore (Conclave), bot = player1 Countess Morrida:hard, seed 7102

**Result: WIN 44-25 (mastery), end of round 5.** decisions.jsonl: 171 lines.

Board: eight Arcane pieces (Starcast Halls, channels cost 1 less for an ally on them; tall blocks inside) at (0,0), (+-10,-6), (-10,6), (6,12), (0,-12), (12,6), (-2,10). Husks h1 (9,12), h2 (-9,-12), h3 (14,2), h4 (-14,-2). Bot corner (-15,15), mine (15,-15).

Flow: R1 Gargoyle claims h3 (flying 16"). R2 Gargoyle2 claims h2; Polinore Dual Spell + Empower Twin Flames x2 (no measurement -> no range/LoE, rule 7.3) Morrida 14->8, Runefold Twin Flames -> 6; bot Morrida claims h4. R3 Runefold Twin Flames kills the Archer (exhausted, no Persist); Morrida 3 hp; Thrice Murdered charges my carrier. R4 Weaver knockback + pull + Persist-forcing second shot on DaA_1 (exhausted, then killed by Gargoyle); bot Telekinesis pulls my Scholar off h1; bot Archer + Bahig absorb kill Bahig. R5 bot Unmake (10 dmg) kills my Everkeep Gargoyle carrier (me -10); I swap Ring of Time off the 2-hp Gargoyle onto a fresh Shieldmage at deploy, Discharge (Empower) kills Morrida (+10 / -10), Weaver hit + Runefold Discharge (4 after a hit) kills Thrice Murdered (+8), Spell Recall (Ring of Time) casts the bot's own discarded Telekinesis to lift the Fleshripper off husk_5, Scholar claims h1 -> 44.

### Bot attackers per round (attacks incl. charges; spells listed separately)

| Round | Attackers | Notes |
|---|---|---|
| 1 | 0 | Archer, both DaA, Morrida walk |
| 2 | 0 | Morrida + DaA_2 both walk onto husk_4; DaA_1 to husk_1 |
| 3 | 2 (Thrice Murdered charge, DaA_1 x2 on Scholar) | TM alone, deep in my half |
| 4 | 3 (TM charge, Archer_n x2, Archer_14 x1) | + Telekinesis on my claimer |
| 5 | 1 (TM charge on Polinore) | + Unmake (spell) kills my carrier |

### Bot mistakes, game 2

| # | Rnd | Board | What it did | Strong play | Rule / judgement | Sure |
|---|---|---|---|---|---|---|
| G2-1 | 3-5 | Thrice Murdered (8 cost, 15 hp, Phasing) vs my 4 shooters + 2 protectors in the (8..13, -7..-13) corner | Charged alone three rounds running (R3 Gargoyle, R4 Gargoyle into Bahig's Protection, R5 Polinore), each time ending exhausted next to my block with no follow-up; shot 15 -> 11 -> 8 -> 3 -> dead (+8 to me) | Charge with support, or charge a target outside Protection range and fly off (Flying + spd 9), or hold it back as the h1/h5 contester | play judgement (Protection card text: "absorb damage that would be dealt to a nearby ally" -- R4 hit was absorbed) | high |
| G2-2 | 2 | Morrida (-12.4,-2.1) and DaA_2 (-14.1,-0.4) both next to husk_4 | Two activations spent on one husk (only one claim possible, rule 12), while husk_1 had a single DaA | Send DaA_2 toward the centre / h1 | rule-cited (12: one claim per husk) + play | medium |
| G2-3 | 1 | DaA_2 (-14.4,5.3), husk_4 (-14,-2) 7.3" away | Moved 5.2" and ended with 1 AP unused, no R1 claim | Second move to h4 (Morrida stood on the direct line, so a detour may not fit -- not verified) | play judgement | low |
| G2-4 | 4 | Morrida 3/14 hp carrier at (-12.4,-2.1), no enemy within 14" | One move toward my side, ended with 1 AP, no action | Stay out of reach / Pray-equivalent / Curse (no target) -- idle | play judgement | low |
| G2-5 | 3-4 | Deadeye Archers (Persist) | R3 1-hp Archer used its activation to step back, so it was exhausted when Twin Flames hit it -> Persist unusable (card: "you may exhaust it") -> dead | Keep the wounded Persist unit refreshed out of activation order (activate others first) | rule-cited (Persist text) | medium |

### What the bot did well, game 2
- R4 Telekinesis (card: "Place a unit anywhere within 5 inches ... ignoring obstacles") lifted my Scholar off husk_1 at the end of the round -- a real claim denial.
- R5 Unmake on my 7-hp relic Gargoyle (rule 11 Losing Relics: owner -10) -- the best target on the table.
- Thrice Murdered picked my weakest carrier twice; Archers focused the same carrier.
- Necromancy raised an Archer that acted the same round (refreshed, RB p10 -- correct).
- R5 claimed husk_6 (Morrida's drop) with the Archer and husk_5 with DaA_2.

### Cards / echo / bids, game 2
- Setup bid Writhing Pain (2) beat my Stride; R3 Curse of Lethargy (3) beat my Bahig (2) for initiative. R4 it deferred the first activation with equal units -- I took the first strike (low).
- Neutralizing Ward was in its deck and it had 3 echo when I cast the Morrida-killing Discharge; no counter came (hand unknown).

### Engine items, game 2
- E4 (question): Morrida's deck (`scripts/bot_match/seeker_decks.lua` morrida card_ids -> Telekinesis x2, Neutralizing Ward x2, Duplicate) holds Conclave-faction cards while CARD_DB gives Countess Morrida faction "Legion of the Fallen". Rule 18: "Cards with faction sigils can only be included if your Seeker bears ALL those sigils." If the real Morrida box bears both sigils, CARD_DB's single faction is the thing to fix; otherwise the deck is illegal. Repro: `for _,id in ipairs({17713,17714,17715,17700,17705}) do p(Config.map_card_id(id), CARD_DB[Config.map_card_id(id)].faction) end`.
- E5 (console, not engine): the bot's placements are re-planned silently (G2 Fleshripper listed (4.05,4.95), placed (7.6,2.8) engaged with my Weaver -- legal: within 1" of DaA_2, "A unit CAN be deployed engaged"; G1 Boneclaw, Totem the same). The console notes re-plans only for the piloted seat.
- Checked and correct: Twin Flames / Discharge with no range targeted anything (7.3); Empower +1; Arcane -1 echo; Runefold +1 and banish; Molech's Augury; Dual Spell; Persist; Knockback then Pull on one ranged hit (both card texts trigger on the hit); Nimble move no retaliation but a Nimble CHARGE would provoke (engagement.lua only exempts "move" -- matches the card "can move without provoking"); deploy-phase attachment swap (rule 4.2) between an on-board Gargoyle and a just-deployed Shieldmage; Spell Recall from the opponent's discard; Phasing; Protection absorbs, Bahig dies when absorbing its full health.

## Top 5 bot mistakes (both games, ranked)
1. G1-4 Thundersteps (Seeker + Reaper's Edge) never attacked in 7 rounds; at 20-42 with the game ending at the end phase it walked to the corner instead of hunting a relic carrier (rules 10 + 11). rule-cited + play. high.
2. G1-1 / G1-3 Boneclaw Raiders twice abandoned the uncontested husk_1 (R2, R3) to make lone incursions (one through Hazardous, one with no attack); I claimed husk_1 instead. rule-cited (12). high.
3. G2-1 Thrice Murdered lone charges R3-R5 into a ranged block, ending exhausted each time; died for +8. play judgement. high.
4. G1-5 Primal Totem used Pray (provokes retaliation) while engaged at 4 hp and died. rule-cited (Pray text, 6.6). high.
5. G1-6 / bids: discarded Retribution for a 3" Relentless Surge in R1; two cheap initiative bids (Totem 2 vs Commander 6, Tarok 2 vs Crossbowman 3) banished cards for nothing. play judgement. medium.

## Does the block arrive together?
No. Both games the bot came one unit per round (G1: Boneclaw, Boneclaw, then nothing from Thundersteps; G2: Thrice Murdered alone three rounds). Its only 2-3 attacker rounds (G1 R6, G2 R4) were mostly shooting, from units spread across the board.

## Limits
Swift reactions of my seat were answered by the bot policy (Ward of Valcaris was auto-played in G1 R4). I could not see the board; positions come from `show()` / `map()`.
