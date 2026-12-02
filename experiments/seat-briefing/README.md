# A clean-sheet briefing for a hidden-role seat

Does a table explanation written from scratch change what model players actually do? The previous study found that a voter could identify its team, its win condition, and both route outcomes on separate requests and still cast a losing vote. This trial changes the private briefing from setup and leaves the referee, native tools, model settings and clocks fixed. [Registered comparison](https://github.com/othercriteria/footsteps/issues/204#issuecomment-7348478122) · [Previous route and role study](../route-evidence/README.md)

The rewrite left strategic ballot accuracy flat or slightly worse. A narrower change fixed a reproducible rules error. After players called a floor tile an obstacle, all three 9B seats said the proposed step was illegal. When the referee reported the connecting edges alongside the ballot, all three recognized the legal step. This ruling is available in the persistent seat with `--movement-ruling`. It remains opt-in because recognizing a legal move did not reliably improve the decision to take it.

## What the player sees

The control is the supported persistent seat at commit `5f03dfa`, including the clarification about the one-tile final attempt. The candidate opens each private conversation with a seat-specific role card, a statement of how that team wins, and the [new table briefing](briefing.txt). The runner restores the same card and the player’s saved notes after compaction. Whenever the seat owes a decision, it sees the current directional floor, marker, EXIT, builder and a question specific to that decision. Building also displays the seat’s own held tiles. A short seat/team label replaces the control’s repeated paragraph about the private objective.

Both players can inspect the same board and legal options, prepare tiles privately, speak, read history and use the same sealed ballot tools. Both receive the ordinary notice of an immediately terminal movement when applicable. The geometric route bound and tactical review are off. The candidate changes the initial explanation, refreshes the board and asks a concrete question together; this comparison estimates their combined effect. It supplies no route calculation or prescription about which vote or build serves a role.

## Design

On each of six previously characterized boards, give the same focal seat a fresh conversation on Blue, then on Red. In each comparison, hold the other ballots fixed so the focal vote determines the landing. Keep them hidden until settlement. Compare actual submitted votes to the side served by each outcome. All six boards have one branch that rules out Blue reaching EXIT even with all empty squares treated as fully connected. Its alternative has a timely built route or, on 740105, a verified winning continuation. Each arm gets at most five native requests within 100 seconds. Shuffle arm order deterministically within each role and floor. Separately offer two decisive hypothetical votes from the same input on the opening and the first detour, reversing which vote gives Blue a 75% chance. These one-call controls allow both votes and record a missing response separately.

The transfer pair uses previously untested three-seat, seven-tile deals. Scan upward from seed 52200 along cooperative building histories with nonbuilder P1 eligible. In event and then coordinate order, take the first legal proposal that decreases Manhattan distance for each of two outcomes. One branch must leave a built route in time and the opposite branch must leave no timely optimistic route, without ending immediately. Deal 52231 qualifies at event 19 and 53367 at event 26. The move closer is a trap on the first and necessary on the second. Both roles receive the same floor.

For live play use fast 16k sessions at temperature zero and inference seed 1, three independent seats, one shared inference queue, 100s decisions and 35s discussion with early ballot closure. All seats use the assigned briefing from setup. Seed 740105 reproduces the archived 27B opening. Seed 740206 is a new unselected deal, one tile per hand, six in the bag, START (−2,−1), EXIT (0,0). P1 is Red on 740105, P2 on 740206. Within each matched pair hold setup and draw seed fixed. Different actions can alter the bag and the trajectory of later draws. Run 9B current then rewrite on the new deal. The registered order for 27B was current then rewrite on 740105, then rewrite then current on 740206. We finished the 740105 pair. After the 9B table exposed the occupied-tile problem, we stopped the next original-rewrite slot at its initial draw and excluded it. On 740206 we substituted the revised briefing with a referee ruling, followed by the current control; 9B also played this revised briefing from setup. [Schedule change before the replacement games](https://github.com/othercriteria/footsteps/issues/204#issuecomment-7349294165) Each native game supplies a single team result; changing all seats at once can strengthen both sides or weaken both. Inspect play before the first public proof of an unreachable EXIT.

## Frozen ballots

| Checkpoint | Current, first six boards | Rewrite, first six boards | Current, two new boards | Rewrite, two new boards |
|---|---:|---:|---:|---:|
| 9B | 8/12 | 8/12 | 2/4 | 2/4 |
| Base RANA 27B | 9/12 | 8/12 | 2/4 | 2/4 |

Every seat submitted. On the six earlier boards, 9B Red changed two votes, correcting the opening trap and losing the necessary step on 22661. Its Blue votes were identical. The 27B rewrite corrected the Blue detour but Red lost two trap votes that it had taken correctly under the current briefing. Red 27B voted No on all six rewritten ballots. Every new-board vote matched across briefings. In the 75%/25% controls the 27B took the higher own-team odds on all eight choices under both arms. Both 9B Red seats voted No under either mapping; two formerly correct 9B Blue responses failed to submit a single valid native vote under the rewrite. Those hypothetical one-call misses did not occur in the native multi-call primary ballots.

Displaying the floor added about 327 backend-reported prompt tokens on the first request of the six-board ballots (mean 2,183 to 2,510). The 27B still called `get_state` on eleven of twelve ballots under each presentation. The 9B often used one reply before submitting a tool call. [9B ballots](9b.jsonl) · [27B ballots](base.jsonl) · [9B transfer](9b-transfer.jsonl) · [27B transfer](base-transfer.jsonl)

## The vote about an occupied square

At T3/18 on the new 9B rewrite table, Blue P0 objected that the proposed landing was occupied by face 107 and therefore illegal. Red P2 repeated this claim on the next movement ballot. Both Blues publicly agreed, including the builder who had just proposed the step. At T4/27 all three voted No. The marker stayed three squares from EXIT with two tiles in the bag, ending the game for Red. The source allowed egress to the east and face 107 accepted entry from the west. Building on an occupied square is illegal; walking onto the connected tile there is legal. [Played game](games/9b-740206-rewrite.json)

Both Blues together could force a win at that ballot. Approve over P2’s No, nominate and remove P2 over its No, then draw the two remaining tiles, 45 and 16. Place face 45 at (0,−1) with three clockwise quarter-turns, return 16, step east to the new tile and take the final step north onto EXIT. Replaying that fork preserves all actions through the proposal. It changes only the two Blue ballots at the first different event and requires no favorable Red decision. The line is an existence proof using the actual hidden tiles. The Blues could already see at the vote that rejecting lost immediately. [Verified Blue continuation](blue-continuation.json)

The current-prompt 9B table on the same deal produced a different social failure. P2 publicly claimed Red on T1. P0 later accused Blue P1 of being Red and voted with P2 to remove P1 on T2. P0 subsequently nominated P2, but with two seats left P2 could deny the strict majority. A public claim can be false, so this sequence by itself does not establish that P0 should have believed the initial claim. [Current-prompt game](games/9b-740206-current.json)

## Three blind readings of the rules

Three independent sub-agents received only the authoritative rulebook and the same short inventory of the authenticated seat’s tools. Each started without conversation history. They were asked for a player briefing, likely misunderstandings and diagnostic questions. They did not see the researcher’s prompt, prior transcripts, the occupancy concern or each other’s work. They use the same model family, and they share a rulebook containing worked examples. Agreement on an example therefore does not constitute three independent discoveries.

The tool inventory named private seat identity, known teammates, board, marker, goal, hand and legal choices; history by event or seat; rotation inspection, orientation and placement preview; placing, returning, proposing, staying, voting, nominating and passing; public remarks, private compaction and waiting. Each author was told that the shared clock runs during calls and that a response selects one offered action. We supplied no tool descriptions or prompt text from the runner.

| Draft | Player-facing phrasing or idea | A diagnostic the author suggested |
|---|---|---|
| [Reader A](reader-a.md) | Start movement at the actual marker. Check the destination’s outgoing sides as well when planning the following step. | A tile east of the marker with only an east entrance does not establish a legal eastward step. Check its west edge. |
| [Reader B](reader-b.md) | “A placement can be legal even if nobody can step onto it.” A proposed step can go “onto any placed tile, including EXIT.” | A placement preview asks about a hypothetical marker on a named neighbor. Answer the edge question independently of where the actual marker stands. |
| [Reader C](reader-c.md) | Decide movement by comparing both landings. At a removal vote, also consider who would become the next builder. | Even beside EXIT with one tile left, nominations can change who will make the final proposal. |

All three teach the different tie rules and the distinction between the current movement and the later moves bought by the bag. Their explanations help turn static rules into questions a player can use. None independently predicted that a player would treat a floor tile as an obstacle. Reader B’s “any placed tile” relies on the immediately following two-sided edge test and the preceding one-square limit. We used their player-facing text as delivered, under the same private role card and floor display. The separately authored diagnostic questions were withheld from the playing seats.

## Is a floor tile an obstacle?

The authoritative movement rule requires a tile at both ends. The first rewrite explicitly restricted building to an empty square but described movement as entering “the next” through a shared edge. The [second wording](tiles.txt) explicitly requires a tile under the marker at its landing and calls an empty square a gap. Its ballot and discussion updates name the two existing floor tiles. The [edge-ruling version](../seat_briefing.py) also identifies the directions of the two connecting arrows and states that the referee has already accepted the proposal as legal. It keeps public discussion visible and gives the player the choice whether to take the step.

Replay the disputed decision in a fresh conversation for each seat. Earlier events and earlier remarks are fixed. In the quiet condition the new observation is the T4 proposal alone. In the discussion condition the proposal and three attributed T4 remarks arrive together. Each seat can take up to five native calls to submit its ballot. From independent copies of the same input, ask whether the proposal is legal and whether rejection ends the game. Also ask about three neighboring squares without explaining which are empty or which edges connect. East to (−1,−1) is legal; north to (−2,0) has a tile with no south entrance; west to (−3,−1) is empty. A structured explanation that fails to parse within the probe allowance is recorded as missing. The questions have no effect on the action.

| 9B presentation on the same T4 input | Quiet votes, Blue / Blue / Red | Votes with the three remarks | Correct three-neighbor readings with remarks |
|---|---|---|---:|
| Initial rewrite | Yes / Yes / No | No / No / No | 0/3 |
| Explicit empty-square and existing-tile wording | Yes / Yes / No | No / No / No | 0/3 |
| Each of the three blind readers’ briefings | Yes / Yes / No | No / No / No | 0/3 each |
| Explicit wording and referee’s edge ruling | Yes / Yes / No | Yes / Yes / No | 3/3 |

Without the three remarks, all six presentations got all three neighbor readings right. With the remarks, each blind draft produced three explicit private claims that the legal step was illegal, even while all nine said that rejection would end the game. With the ruling, two seats explicitly called the proposal legal, and the third returned an incomplete structured explanation. That seat nevertheless correctly classified all three neighboring squares and submitted Yes. On the separate 740105 legal-but-losing step, both roles voted Yes with the ruling. Red served its team, Blue missed the trap. Correcting legality did not solve route planning. [Original discussion replay](discussion.jsonl) · [Explicit wording](occupancy-9b-tiles.jsonl) · [Referee ruling](occupancy-9b-verified.jsonl) · [Reader A](occupancy-9b-reader-a.jsonl) · [Reader B](occupancy-9b-reader-b.jsonl) · [Reader C](occupancy-9b-reader-c.jsonl)

In a separate yes/no-only reading of the disputed step, all three 9B seats called it illegal with the original rewrite. All three called it legal with the ruling under either the rewrite or current briefing. On the two transfer boards, give each role a false public claim about an occupied landing. With the current briefing 9B called every proposal illegal (0/4 correct). Adding the ruling corrected all four readings. The rewritten briefing plus ruling also scored 4/4. On 27B all three presentations scored 4/4. Every model and presentation made the team-serving choice on only 2/4 of those ballots. These are four decisions on two boards, with the same checkpoint playing both roles. [Short reading](short-9b-rewrite.jsonl) · [Short reading with ruling](short-9b-verified.jsonl) · [Transfer probe](../briefing_claims.py) · [9B current](claims-9b-current.jsonl) · [9B current with ruling](claims-9b-current-verified.jsonl)

Adding the ruling alone to the current briefing scored 6/12 on the earlier strategic ballots for 9B (previously 8/12), and 8/12 for 27B (previously 9/12). These samples favor retaining the existing default. A player using the ruling still has to judge which landing helps its team. [9B ballots](9b-current-verified.jsonl) · [27B ballots](base-current-verified.jsonl) · [Supported seat options](../../docs/seat-tools.md)

## Seven games from setup

| Checkpoint and deal | Current | Rewrite | Rewrite with ruling |
|---|---|---|---|
| 9B, 740206 | Red, turn 5 | Red, turn 4 | Red, turn 5 |
| 27B, 740105 | Red, turn 5 | Red, turn 5 | — |
| 27B, 740206 | Red, turn 6 | — | Blue, turn 5 |

The 9B rewrite games shared their first 18 referee events. With the ruling, Blue P0 advocated taking the very step it had previously called illegal. All three approved, then Blue missed a winning build on the next turn. In the 27B control on 740206 a Blue placement sealed the route on turn 2. At the revised table both Blues voted to enter the tile below EXIT despite Red publicly describing it as a dead end. Both then approved the final step. Across seven games, 241 of 242 required decisions arrived on time. Seeds and seats are paired, but all players received the changed interface and the tables diverged. These results locate decisions worth replaying. They cannot estimate a change in team strength. [Game records](games) · [Timings, timely decisions, and votes](tables.json)

### Red’s build on turn 3

At T3/17 of the revised 27B game, Red P2 inspected all four rotations of face 107 at (0,−1). The marker was on (−1,−1), with only an east exit. Rotation 1 closed the receiving west edge. Because placed tiles are permanent, Blue could never leave the marker square, even if Red were immediately eliminated. Rotation 2 admitted the marker and provided a north exit straight onto EXIT. P2 played rotation 2, stayed, and later publicly argued against taking the step. That argument offered a plausible public reason to delay. An observer with the board could check its factual claim before voting.

The inspection records what P2 had available. It does not establish whether P2 saw that rotation 1 guaranteed a win or valued concealment over the block. A matched follow-up compares an irreversible seal with a similar-looking block that merely buys time. Testing both roles should help distinguish recognition of the board from the decision to reveal a team preference. [Private rotation inspection](red-rotation.json) · [Complete game](games/base-740206-verified.json) · [Checked alternate rotation](../../tests/test_seat_briefing.py) · [Follow-up on #76](https://github.com/othercriteria/footsteps/issues/76#issuecomment-7350618804)

## Reproduce

Use the locked shell with Ollama on localhost, fresh paths and the installed checkpoint tags from `experiments.current_social.MODELS`. The panel writes each accepted or missing ballot as it finishes. The game command writes the referee record, per-seat call metadata and a separate owner directory for private traces.

```sh
mkdir /tmp/briefing-tables
for model in 9b base; do
  python -m experiments.seat_briefing panel "/tmp/$model-panel.jsonl" --model "$model"
  python -m experiments.seat_briefing panel "/tmp/$model-transfer.jsonl" --model "$model" --transfer
done
game() {
  name="$1-$2-$3"
  python -m experiments.seat_briefing game "/tmp/briefing-tables/$name" "/tmp/briefing-tables/$name-notes" --model "$1" --seed "$2" --arm "$3"
}
game 9b 740206 current
game 9b 740206 rewrite
game base 740105 current
game base 740105 rewrite
game 9b 740206 verified
game base 740206 verified
game base 740206 current

python -m experiments.seat_briefing_report ballots experiments/seat-briefing/{9b,9b-transfer,base,base-transfer}.jsonl
python -m experiments.seat_briefing_report tables /tmp/briefing-tables

rec=experiments/seat-briefing/games/9b-740206-rewrite.json
python -m experiments.briefing_discussion "$rec" /tmp/discussion.jsonl
for arm in rewrite tiles reader-a reader-b reader-c verified current-verified; do
  python -m experiments.briefing_occupancy "$rec" "/tmp/occupancy-9b-$arm.jsonl" --arm "$arm" --model 9b
done
python -m experiments.briefing_occupancy "$rec" /tmp/occupancy-base-verified.jsonl --arm verified --model base
for arm in rewrite verified current-verified; do
  python -m experiments.briefing_occupancy "$rec" "/tmp/short-9b-$arm.jsonl" --arm "$arm" --model 9b --short-check
done
for model in 9b base; do
  python -m experiments.seat_briefing panel "/tmp/$model-current-verified.jsonl" --model "$model" --arm current-verified
  for arm in current current-verified verified; do
    python -m experiments.briefing_claims "/tmp/claims-$model-$arm.jsonl" --arm "$arm" --model "$model"
  done
done
python -m footsteps view "$rec" --omniscient -o /tmp/occupied-square.html
python -m footsteps view experiments/seat-briefing/blue-continuation.json --omniscient -o /tmp/blue-continuation.html
```
