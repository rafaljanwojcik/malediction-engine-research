# Pilot handbook (lessons from earlier pilots; read before your first command)

## Console traps that cost earlier pilots games
- NEVER chain answers in one call (`pick(1) pick(1)`, `mv(...) fin()`). The menu order changes between prompts and a
  refused `mv` followed by `fin()` ends the activation unmoved. One answer per c.py call, then read the reply.
- Never filter the console output (no grep on it). Hidden option lists lost a card for one pilot.
- `ans()` is the bot's shortlist, not the legal set. Charges, Battle Cry, many spells and skills are missing from it
  and work through `send({action='charge', destination={x,1.1,z}, target_id=...})`,
  `send({action='skill', skill_name=...})`, `send({action='spell', card_name=...})`. If `chg()` says "no charge",
  try the raw charge with a destination touching the target.
- `dist(a,b)` is centre to centre. Reach and claims are rim to rim: use `Movement.rim_distance_position` /
  `try({{x,z}})`; pre-measuring is allowed. Reading the opponent's hand or deck is not.
- The `map()` grid hides how wide tall terrain is. Before deploying and before committing a move, test the route with
  `try` and `reachable("unit")`; do not deploy a unit behind terrain it cannot get around.
- "path blocked" near your own units: step the blocking unit first, or move the far unit before the near one.
- Every unit must activate each round. A unit standing in Hazardous terrain takes the damage at its activation start.
- Your seat's swift reactions are answered by the bot policy during the enemy's activations; you cannot time them.
- `pl('done staging')` ends deploy staging; `send('done')` is refused there.

## Play lessons
- Fliers with speed 8 reach a husk 16" away in one activation: measure TWO moves of every enemy unit before you leave
  a husk or a wounded relic carrier in the open.
- Never charge alone into a unit that survives it. Count the retaliation and what can reach your unit afterwards. A
  lone charge that lost a relic carrier decided one game (10 to them, 7 lost by you).
- A relic carrier is worth 10 to the enemy when it dies. Keep it behind your line and out of two-move reach, most of
  all when wounded.
- Arrive together: move the group so that two or three units can strike in the same round; hold back a unit that
  would arrive a round early.
- The bot feeds units one at a time and blocks husk claims with cheap units: kill what it sends, do not chase.
- Initiative bids: losing a bid loses the card. Bid only when going first this round wins something concrete.
- Mastery wins the game. Each round ask: which husk can I claim or deny, which kill is worth the most, what do I risk.
