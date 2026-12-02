# Agent B notes: two games vs Hard (play console)

## Game 1: me Griza (p1) vs Hard Londriel (p2), seed 51
Setup: terrain + husks auto-placed (bot policy for my seat too). Husks (14,2), (-14,0), (9,12), (-9,-12).
Relic display: Umbral Cloak, Veilpiercer, Everlasting Heart, Vengeance and Retribution.
Opp deck (Londriel Spellwarden RNG 8, Ark of Lamentation): Lancer, Gateway Guardian, Artillerist, Shieldmage,
Battlecaster, Valcarist Priest + Neutralizing Ward, Reversion, Resonant Guard, Death Undone, Rites of Healing,
Rewrite Destiny, Liastrum Stride, Runefold Ward.
HARNESS NOTE: State.players.player1.deck is readable in order from the console (hidden info leak; I did not use it).

R1: I won setup bid (Deadly Bargain 2 vs Liastrum Stride 1), took initiative; bot took corner (15,15), I am (-15,-15).
- Bot deployed Londriel + Artillerist + Priest (18 of 20 echo). Londriel deployed adjacent to husk_1 (9,12) and ENDED
  without moving -> claim. Artillerist walked (14.1,10.1)->(10.3,5.5)->(12.9,3.0) to husk_3 -> claim (zigzag, but ok).
  GOOD: two R1 claims (20 mastery) by deploying/walking next to husks. Bot chose Veilpiercer for Londriel (good fit:
  range 11) and drew from the deck for the Artillerist (got Everkeep Reliquary).
- Priest 3 moved (12.2,12.2)->(8.7,7.3) AWAY from both allies (5.9 and 6.1" now) and THEN prayed: Pray counts
  allies within 6" -- before the move it had 2 in range. Order of move/pray wrong (1-2 echo lost). (F, new)
- I: Griza deployed by husk_2, Tragedy walked; Griza claimed Everlasting Heart (19 hp, regen 3).
R2: bot reinforced Artillerist 6 + Priest 7 at (7.0,6.7)/(8.0,5.6) (centre-ish, next to Priest 3: fine).
- (A/B) Artillerist 6 (RNG 10, 8 hp) activated first and WALKED 12" alone to (-4.4,5.3) without shooting, ending
  10.7" from my Tragedy (charge 12). Nearest ally 7". I charged it.
- (B) Priest 7 (healer, RNG 6) then CHARGED my Tragedy instead of healing the Artillerist / staying back.
  (lucky hit 3.) Count B-charge: 1.
- (A) Artillerist 2 = the relic carrier (Everkeep) walked 12" from husk_3 to (0.9,2.3), no shot, ends 6" from
  my Tragedy, 8" from Griza. Carrier forward with no support.
- Londriel moved (10.5,12.9)->(7.1,7.9) and shot Tragedy (graze prevented by Phasing). Fine.
- Dilemma of Fate (my cast, Soul Sacrifice paid 3 hp): bot (choosing as opponent) picked "heal", which feeds my
  Essence Burst legacy (3 dmg to an engaged enemy). Arguably still right for it.
- I claimed husk_4 with Tragedy 5 (Reaper's Edge). Score 20-20.
- Initiative bid R3: bot BID Rewrite Destiny (2); I won with Rush (3). Reasonable bid.
R3: bot deployed Virtahn Battlecaster (6) in the HOME CORNER (13.2,13.2) (D: no husk open). Then used Liastrum
  Stride to pull it forward 2.5" -- spell partly compensates.
- I went first: Griza Spirit Master x2 through Tragedy 8: killed Artillerist 6, Priest 7 to 3.
- Londriel crit Tragedy 8 (10). My Last Wail killed Priest 7.
- (B/E) Londriel after shooting moved FORWARD (7.1,7.9)->(4.8,2.4), now 10" from Penitent, 11.7 from Griza. Seeker
  steps toward the enemy melee group after its shot.
- Artillerist 2 (carrier) shot my Penitent twice (1+3) -- sensible (Penitent's fumes hurt them).
- (B/target) Priest 3 (acc 1) shot my Phasing Tragedy twice: both grazes, both prevented -- ~65% of its shots are
  wasted by Phasing. It did not heal the wounded carrier (6/8) in range. Target selection ignores Phasing. NEW.
- (E) Battlecaster (8.5,9.5)->(6.0,4.1)->(8.7,-1.3): bends away from the fight, ends 9.7" from my nearest unit.
- (C) Initiative R4: bot PASSED, while its relic carrier (Art 2, 6 hp) is engaged by my Reaper's Edge Tragedy.
R4: bot deployed Warden's Lancer (5) in the HOME CORNER (13.2,13.2) again (D count 2 this game: Battlecaster, Lancer).
  It had 8 echo, spent 5, kept 3 (for a swift? it never cast one this round).
- I deployed Custodian + Kinship by my Penitent. Went first: Tragedy 5 2 attacks on the carrier Art 2 (graze 4,
  crit graze 1) -> 1 hp.
- GOOD: Londriel focused my relic carrier Tragedy 5 (crit 10 -- I cancelled with Custodian Distract -- then hit 7).
  Priest 3 then also shot Tragedy 5 twice (hit 3, hit 3): focus fire on my carrier, 9 -> 3 hp. Good target choice.
- Griza: Somber Surrender (Soul Sacrifice, 3 hp) Griza 7 -> Tragedy +7; Essence Burst 3 killed the carrier Art 2
  (opp -10). (Hard's advice for my seat ranked Somber Surrender first: it knows the combo.)
- MY-SEAT advice: Griza's suggested moves after that were 0.2" shuffles (E, from my seat).
- MY-SEAT advice: R3 deploy_place for my Penitent offered ONLY home-corner points (D, from my seat).
- (A) Battlecaster (12 hp, 8.7,-1.3) charged ALONE into my 4-unit group, onto Custodian (Riposte): graze 2,
  ate a 4 retaliation. Lancer then charged 16" from the home corner onto Kinship (joined it, ok).
- (G, score) end of R4: me 32 vs bot 17, an open husk (husk_5) 1.5" from my units. Neither the Lancer nor the
  Priest went to contest it (a unit within 1" of the husk blocks my claim). My 1-hp Penitent claimed -> 42 -> game over.
  Bot never read that my claim ends the game.
- (C) bot passed the R4 initiative bid with its carrier engaged at 6 hp; the first activation killed it.
GAME 1 RESULT: I won 42-17 at the end of round 4 (mastery). Kills: me 3 (Art 6, Priest 7, carrier Art 2), bot 1
  (Tragedy 8). Relics: me 3 claims, bot 2 claims, bot lost 1 carrier.
ENGINE/HARNESS (G1): dead carrier's husk appears at (0,0) (known); Somber Surrender's number picker lists options
  in string order 1,10,11,..,19,2,3 (cosmetic, UI?); bot deploy_place answers for my seat sometimes "exceeds speed"
  when sent (suggested move (-1.2,2.1) was refused by validate_move -- answer list not re-validated?).

## Game 2: me Londriel (p1) vs Hard Griza (p2), seed 52
Husks (9,12), (12,1), (-12,-1), (-9,-12). Bot corner (-15,15), me (15,-15). I won setup bid (Rewrite Destiny 2 vs
Tear of Gold 1), took initiative, deferred every round.
R1: bot mulliganed ("too few early units"), deployed Griza + Custodian + Penitent, 20/20 echo -> 0 echo spare.
- (missed claim) Griza at (-14.1,10.1) was 11.2" from husk_4 (-12,-1) = two moves -> an R1 claim. Instead it moved
  (-8.4,8.3) then only 3.9" more to (-8.5,4.4): not adjacent to anything. 0 bot claims R1 (I claimed husk_3 with
  Londriel: Guardian's Aegis). Contrast game 1, where the Londriel bot claimed 2 in R1.
- (E) Griza's second move 3.9" (short move).
- Custodian walked the top edge toward husk_1 (fine); Penitent walked forward alone.
R2: bot reinforced Tragedy of Greed next to Griza (not the corner), kept 1 echo. GOOD.
- (A) Penitent (5 hp, decaying) walked alone into the centre (-1.2,6.0).
- (A/E) Tragedy of Greed (8 hp) walked (-9.7,2.6)->(-9.4,-3.4)->(-3.4,-3.1): passed by husk_4 and went toward my
  shooters alone, 10" from my Artillerist.
- Griza moved to husk_4 and claimed (Everkeep). GOOD.
- GOOD: Custodian ended adjacent to husk_1 (7.5,12.2) where my Lancer stood -> my claim denied this round.
- Initiative R3: bot BID Rush of Salvation (3). From MY seat Hard's answer list offered ONLY "forfeit" although my
  hand had a Priest (4) that wins the bid (I sent it by hand and won). (C, my-seat advice.)
R3: bot reinforced Disgraced Kinship next to Greed at (-4.4,-4.7) (forward anchor, fine).
- I shot the Custodian (on husk_1): bot DECLINED Distract on the 5 hit (would have been 1) -- the Custodian then sat
  at 1 hp and did nothing; same activation cost. (F, new: Distract never used on itself?)
- GOOD/odd: Echo of Sarstan (3 echo) on my graze fetched Somber Surrender: Penitent -2, Custodian +2. Net: 3 echo
  + 2 Penitent hp + a card to keep a 1-hp Custodian 1 more activation. Combo use, poor value.
- Custodian at 1 hp activated and ended in place (holding the husk: ok, but it died next activation anyway).
- (E/A) Greed walked (-3.4,-3.1)->(2.3,-1.2)->(2.1,4.8): 12" walked, a 90-degree turn, ended 6.5" from Londriel, alone.
  I shot it dead (Jinx: I discarded). 
- (F, NEW) Greed's Last Wail (Ihreniv: free 2-AP action on a dying Spirit) DECLINED although Londriel was 6.5" away
  in charge range. Later Tragedy of the Wronged and Griza both USED Last Wail (attacking the adjacent unit).
- Kinship went to husk_2 and claimed (Fang of the Damned). GOOD.
- (G, GOOD, NEW) Griza cast Deadly Bargain via Soul Sacrifice (2 hp): banished the 1-hp Penitent (denies me its
  mastery), returned Custodian to hand, and put a free Tragedy of the Wronged in the Penitent's place at (6.2,8.0),
  in the middle of my units. Strong card play.
- (A) then Griza (Seeker + relic carrier, 12 hp) walked 12" alone to the centre (0,5.3).
R4: (D) bot redeployed the returned Custodian in the HOME CORNER (-13.2,13.2) while Griza (0,5.3) and the new
  Tragedy were valid forward anchors. Custodian walked the top edge and never reached anything.
- (C) bot passed the R4 initiative bid with Griza and the Tragedy inside my group.
- I killed the Tragedy (Londriel 5+5). Its Last Wail attacked my Gateway Guardian (the 16-hp Resistance tank) --
  weakest-value target available.
- (A, score) bot at 20 vs my 35: Griza (Seeker, relic carrier, 12 hp) CHARGED ALONE into my 6 units, onto my Lancer
  (Gateway absorbed). Exhausted with 5 of my activations to come -> dead (me +10, bot -10). Same as catalogue A.
- GOOD: Kinship cast Dilemma of Fate (I chose damage: 4 on both Artillerists), then charged 14" onto the wounded
  Artillerist and used Fang of the Damned's free attack -> killed it. Real focus fire + relic verb used.
GAME 2 RESULT: I won 45-14 at the end of round 4 (mastery).

## Cross-game counts
- A (lone commits): G1 Art6, Art2 carrier, Battlecaster, Londriel step-up; G2 Penitent x2, Greed x2, Griza carrier
  walk + Griza carrier charge, Kinship carrier charge deep. ~11. Two Seeker/carrier losses in G2 (Griza),
  1 carrier in G1 (Art2).
- B (role): healer Priest charged (1); Priest wasted 2 shots into Phasing (G1); Priest never healed in 4 rounds
  (2 priests); shooters walked 12" without shooting (2, G1).
- C: initiative passed 3 times when a carrier/Seeker was engaged or exposed (G1 R4, G2 R3? no: G2 R4; G1 R3 bid ok);
  bid 2 times (G1 R3, G2 R3). From my seat Hard offered only "forfeit" when a winning bid existed (G2 R3).
- D: home-corner reinforcements 3 (G1 Battlecaster, Lancer; G2 Custodian with forward anchors available);
  forward reinforcements 3 (G1 R2 Art+Priest next to Priest, G2 Greed, Kinship). My-seat advice: home corner (G1 R3,
  G2 R4: Hard offered only corner points for a reinforcement).
- E: short moves: G2 Griza 3.9"; detours: G1 Battlecaster, G2 Greed x2.
- F: spells: G1 Liastrum Stride (pull corner unit forward), G2 Echo of Sarstan->Somber Surrender, Deadly Bargain,
  Dilemma of Fate. Spell use is much better than catalogue F29 says for these decks. Missed: Last Wail declined once,
  Distract declined, Priest Heal never, Pray after moving away.
- G: no read of "my claim/kill ends the game" (G1 R4 open husk not contested at 17-32; G2 R4 Griza charge at 20-35).
ENGINE/HARNESS (G2): Hard answer lists include moves that validate_move refuses ("exceeds speed", seen 3 times:
  G1 Tragedy (-1.2,2.1), G2 Art5 (6.5,-1.6)); the initiative_bid_holder answer for a human must be sent as the
  bare card name string (a {card_name=} table is refused "not a card in hand"); dead-carrier husk at (0,0) again.
