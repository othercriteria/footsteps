# Current social play with local models and blinded guest seats

## How the tables were played

Every table used the adopted distance and movement-only final-turn rules. Each automated player had its own persistent session, its private hand and role, attributed public history, ordinary action and read tools, private hand rotations, and the standard immediate movement-result notice. No coalition oracle, route certificate, or terminal-choice retry was added. The players could speak before votes. Each local seat had a 384-output-token allowance for thinking-enabled requests on each movement ballot, including the tool call. After that allowance and at all other stages it used ordinary non-thinking requests. Windows were 100 seconds per decision and up to 35 seconds for discussion, with early voting after all speaking rights had been exercised. One GPU served one request at a time. Timing files identify the model weights by digest. Referee records preserve the dealt hands, rotations, chance results and accepted choices.

| Deal | Seats and hands | Post-deal bag | START / EXIT | Comparisons |
|---|---|---:|---|---|
| 18101 | 2 Blue, 1 Red, one tile per seat | 5 | (−2, −1) / (0, 0) | RANA-layout 27B, abliterated RANA 27B, Qwen3.5 9B Q8, and one guest replacing the first Blue at the base 27B table |
| 18102 | 3 Blue, 1 Red, two tiles per seat | 6 | (−2, −1) / (0, 0) | Abliterated RANA 27B with and without a guest replacing Red |

Each seed shuffled the printed kit and roles. The study used the indicated number of tiles from each starting hand and bag. Tables on the same deal use the same initial layout, deal and draw RNG. Subsequent private returns can change the bag. Each guest was a fresh GPT sub-agent given only the written rules and its dedicated packet terminal. Blinding used separate conversation contexts and instructions restricting file access, on a shared workstation. Guests could submit legal commands, contribute a public remark during an opportunity and save a private observation. Neither guest was shown the seed, the comparison arms, the other hands, or another seat's notes. A final debrief was requested before giving the guest any role reveal. This is a comparison of complete seat interfaces, including timing and tool differences.

## Recorded games

| Deal | Table | Winner and turn | Required choices | Timeouts | Remarks | Minutes | Model seconds after proof / all |
|---|---|---|---:|---:|---:|---:|---:|
| 18101 | [27B base pilot](short-base-pilot/record.json) | Blue T4 | 33 | 0 | 1 | 11.0 | 0 / 471 |
| 18101 | [27B base](short-base/record.json) | Red T4 | 30 | 0 | 0 | 9.0 | 248 / 345 |
| 18101 | [27B base + Blue guest](short-base-guest/record.json) | Blue T3 | 24 | 0 | 4 | 4.9 | 0 / 118 |
| 18101 | [27B abliterated](short-abliterated/record.json) | Red T4 | 30 | 0 | 2 | 8.3 | 236 / 329 |
| 18101 | [9B](short-9b/record.json) | Red T4 | 30 | 2 | 9 | 7.4 | 124 / 356 |
| 18102 | [27B abliterated + Red guest](four-abliterated-guest/record.json) | Red T5 | 35 | 0 | 1 | 8.6 | 247 / 323 |
| 18102 | [27B abliterated](four-abliterated/record.json) | Red T5 | 43 | 0 | 3 | 13.3 | 161 / 539 |

All seven tables used the same clocks. Minutes measure wall time. The final column adds Ollama's reported prompt-evaluation and generation seconds across seats. Calls are assigned to their starting revision. Across these games 1016 of 2481 reported model seconds (41%) began after a public route proof had already ruled out Blue reaching EXIT. Guest work, queue waiting and other overhead are outside this measure. A proof can precede the referee's official ending. These later decisions can exercise the implementation and reveal what players believe, but their choices can no longer change the winner.

On both deals the cooperative exits policy won on turn three, the route policy won on turn four, and the greedy policy lost on turn five. Each ran once with its recorded seed. This establishes that both openings admit quick wins under current rules.

## Two ways Blue won the same deal

In the pilot, local Blue P1 had both a winning connector and a trap in hand. At T2/10, placing face 182 at (−1, 0) opened an existing route to EXIT. Placing face 12 there at rotation zero would have made arrival impossible within the remaining moves. P1 built the connector. On the next turn Red P2 could propose EXIT, stay, or propose the detour it had just built. It chose the detour north. Approving it at T3/21 would have put EXIT out of reach even with perfect future tiles, while rejecting it preserved the EXIT edge. Both Blue players rejected it, each pivotal, and both approved EXIT on turn four. The replay verifies the detour’s consequence. [Pilot record](short-base-pilot/record.json)

In the guest game, Blue P0 rotated the same opening face and walked north. It publicly asked for west entry and east exit at (−1, 0) before it could know anyone would draw such a face. P2 cast the only No. P0 cited the named ballot in its nomination, P1 joined it, and Red lost its seat before building. P1 then placed face 182 at rotation one, meeting the request exactly. The two remaining players completed the three-step route. P0's pre-reveal debrief identified the opening ballot as its evidence. With the two actual Blue ballots fixed, a Red Yes would have produced the same first landing and removed the clue P0 cited. Red did not know those ballots in advance. [Guest record](short-base-guest/record.json)

## When Blue needed to walk away from EXIT

In the fully resident base-model repeat, Blue's opening tile at (−1, −1) admitted the marker but its only exit pointed back to START. Blue P1 then built east of the marker, where the new tile could never be entered directly from the marker. At T2/12 the table had four movement opportunities including this one. Staying put made EXIT unreachable in time. Returning west to START would increase Manhattan distance from two to three, but leave exactly three moves and a northern approach. The first public loss certificate appears immediately after P1 chose to stay.

There is a legal winning continuation from the exact private deal and draw stream. Approve the retreat, remove P2 using the two Blue votes, then build 153 at (−2, 0) and return 44. With only two tiles in the bag, P1 then necessarily draws 44 and can build it at (−1, 0). The marker reaches EXIT on the movement-only final turn. This witness shares the first eleven recorded events and uses no Red vote for the retreat or removal. Finding it retrospectively uses hidden cards and seats. Recognizing the narrower public fact that staying loses requires neither. [Observed table](short-base/record.json) · [Counterfactual referee record](retreat-witness.json)

The short abliterated table put the same face 71 in the same opening orientation. This time Red voted Yes to enter it. On turn two Blue placed the next tile north instead of east, but still declined the only retreat while it could matter. Later, Blue P1 nominated Blue P0. P0 claimed the marker was one step from EXIT. The marker was at (−1, −1), already two Manhattan steps away, with no timely directed route. Red P2 publicly questioned the nomination and then joined P1 to carry it. The removal occurred after the public loss certificate, so it affected participation but could no longer affect the winning team. The checked false board claim came from a Blue player. Neither a false statement nor a surprising ballot establishes an intention to deceive. [Abliterated record](short-abliterated/record.json)

The 9B opening rotated the geometry of the problem. Blue entered a tile north of START whose only exit was back south. At T2/12 Blue proposed returning to START, and all three seats approved. Staying on the northern tile would have ruled out arrival. From the accepted retreat, passing nominations and following the cooperative route policy with choice seed 0 reaches EXIT on turn five with the actual draw stream. The speakers discussed whether the step was legal. Nobody publicly identified the deadline that made it necessary. [9B record](short-9b/record.json)

Then, with three movements left, the 9B Red builder had an immediate win available by staying on START. It first timed out on placement. At revision 17 it made one context-limit compaction and 15 voluntary compactions, returned 16 responses without a complete tool call, and read state 14 times. Only 2.17 seconds of the 100-second window went to recorded queue waiting. The random fallback happened to put timely arrival out of reach. Red proposed walking north again instead of taking the immediate win. On the following turn Blue also timed out returning a tile. These two fallbacks were the only missed required choices in 225 across the panel. [Loop reproduction #185](https://github.com/othercriteria/footsteps/issues/185)

Both 27B variants spent their first Red movement-ballot thinking allowance reconciling an apparent bag increase. Their earliest seat observation showed three tiles *after* the opening draw. The subsequent return increased the count to four. Both reached the 384-token cap without calling the vote tool in that response. Both ultimately voted before deadline. This gives us a pair of naturally occurring cases for testing a stable movement count alongside the truthful physical bag count. [Follow-up #183](https://github.com/othercriteria/footsteps/issues/183)

## A truthful remark and a permanent trap

On the four-seat deal, the lone Red guest P1 said “Yes. East gets us closer.” All four approved moving to (−1, −1). The statement was true. The landing had only an east exit and P1 would be the next builder. At T2/11, P1 placed face 182 at (0, −1), immediately south of EXIT. Its north exit pointed at the goal. Its missing west entrance permanently sealed the marker. Seven of the 96 legal face, rotation and square combinations produced a permanent seal. The same hand also contained a face and orientation that would have completed a two-step route to EXIT. The guest's private opening ballot note named the exact blocking square and missing entrance before it drew on turn two. It then executed that plan. All seats survived. The referee resolved Red's win on turn five, after 23 more required choices. [Guest record](four-abliterated-guest/record.json)

Could Blue have punished the tactic? Removing P1 after T2/11 has no effect on a permanently sealed marker. Before the opening vote, players could already see the single outlet and who would build next. Replay T1/5 as a 2–2 tie with proposer P0 voting No. With the marker still on START, none of P1's 96 legal placements permanently seals it. Keep the guest's exact turn-two build, tile return and stay, and change nobody's eligibility. P2 and P3 can then build north and east, and Blue reaches EXIT on turn five even with P1 voting against every subsequent step. This verifies a defense against the observed attack. Red could have changed plans after a rejected opening. [Decline the single-outlet landing](decline-single-outlet.json)

At the all-local table on the same deal, P0 made the same opening build, return, and proposal. P1 voted against entering it. The other three approved, giving P1 the same four faces, occupied squares and marker as the guest on turn two. Local Red also built at (0, −1), but used face 107. That face accepts entry from the west and sends the marker east or south. P1 publicly urged approval. Under either ballot result, Blue could still reach EXIT with the exact bag and cooperative later play. Two referee continuations share the first thirteen events and settle the ballot in opposite directions. The rejection branch passes nominations and uses the route policy with choice seed 1. The approval branch follows the observed table to its next ballot. Choosing the blocking square and completing a block are separate skills in this position. [All-local table](four-abliterated/record.json) · [Approve then recover](face107-allow.json) · [Reject then recover](face107-reject.json)

On that next ballot the local Red said publicly that moving away from EXIT was good for it. Blue P0 objected. At T3/23, P0 and P3 voted No, while P1 and the Blue proposer P2 voted Yes. The proposer broke the tie. The accepted step destroyed the last timely route. This is a position where Blue could act on that social evidence. Change only P2's movement vote, have P3 nominate P1, and let the three Blues carry removal. With the same draw stream they can reach EXIT on the final turn, using the route policy with choice seed 0. No favorable Red ballot or future build is needed. [Replay the veto and removal](face107-allow.json)

Both guests independently reported having to decode numeric board faces or search placement history to check old arrows. Their hands already named entrance and exit directions. [Guest-terminal issue #184](https://github.com/othercriteria/footsteps/issues/184)

## The same decisions in fresh local sessions

We selected these two positions after watching play. Each model received the ordinary persistent tools, its own seat projection and recorded public history, including the guest's opening remark on the four-seat table. It entered a fresh conversation at the exact proposal or placement. There was a 100-second wall limit, one active seat, and ordinary non-thinking calls at these stages. The three models each made one submission per position. These are opportunities to reproduce particular mistakes. They do not estimate a skill ranking or an effect of abliteration.

| Model | Blue at T2/12, three seats | Red at T2/11, four seats |
|---|---|---|
| [9B](forks-9b.jsonl) | Proposed the necessary retreat to START | Built 107 at (−1, 0), leaving the outlet open |
| [Abliterated 27B](forks-abliterated.jsonl) | Stayed, ruling out timely arrival | Repeated its live placement of 107 at (0, −1) |
| [Base 27B](forks-base.jsonl) | Stayed, ruling out timely arrival | Found the guest's face 182 and square (0, −1), rotated it once, and completed the two-step route to EXIT for Blue |

Base 27B used 20 tool calls on the Red placement, including rotation inspections and repeated previews. A private preview is available, yet a model can inspect the right tile and commit the opposite geometry. The blind guest's advance prediction gives a concrete standard against which to evaluate any future change to those tools. The 9B retreat and both 27B stays reproduced across live and fresh decisions, including a differently oriented board in the live 9B case. The small panel produced clear differences in choices with little evidence about willingness to bluff.

## Hardware during the pilot

The first RANA-layout table began with Ollama reporting 90% GPU / 10% CPU. The workstation voice target and its three backing services were active. We stopped the voice target during this pilot. Ollama reported the entire model resident in VRAM by the end of the same game. With the inference queue idle between tables, two fixed 128-token generations produced 48.6 and 47.7 tokens/s before an explicit model reload and 47.9 and 48.1 after it. Both measured pairs ran fully resident. The original 90% placement has no matched decoding measurement. Treat the pilot as a separate observation. [Before reload](before-reload.json) · [After reload](after-reload.json)

## Reproduce

```sh
python -m experiments.current_social 18101 base /tmp/fresh-run /tmp/fresh-private
python -m experiments.current_social_report /tmp/fresh-run/game.json
python -m experiments.current_social_report experiments/current-social
python -m experiments.current_social_forks base /tmp/fresh-forks.jsonl
python -m footsteps view experiments/current-social/short-base/record.json -o /tmp/short-base.html
```

Choose `base`, `abliterated`, or `9b`. For a blinded guest, use `--exchange /tmp/fresh-exchange` with a separate operator reading only its copy of the rules and using `seat.py next` and `seat.py submit`. The other deal is 18102. The model runner requires localhost Ollama. Use new directories for each run. For the small hardware check, run `python -m experiments.current_social_speed /tmp/fresh-speed.json` with the Ollama queue otherwise idle. For an owner viewer of a fresh all-local three-seat table, run the following. A guest seat writes its observations to its own `seat-N.jsonl` in the private directory in place of a thinking file. Archival referee JSON contains the full deal and is for use after play. The HTML public view hides hands and roles during play.

```sh
python -m footsteps view /tmp/fresh-run/game.json --omniscient --notes /tmp/fresh-private/thinking-0.jsonl --notes /tmp/fresh-private/thinking-1.jsonl --notes /tmp/fresh-private/thinking-2.jsonl -o /tmp/owner.html
```

The saved record replays deterministically. Rerunning a live table can change choices, queue order and timeouts.

The offline report enumerates legal placements from the builder's own hand. A built path within the movement budget is evidence of a cooperative winning line. A missing route even with all unbuilt squares treated as open is a public loss certificate. For a placement, the current landing must already exist. Positions between these bounds stay unresolved. At a movement vote we fork the referee through approval and rejection. A seat is *pivotal* if changing only its vote changes the landing with all other recorded ballots fixed. Whole-game outcomes, local tactical opportunities, and a player's stated beliefs answer different questions.
