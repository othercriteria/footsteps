# Can a voter use the floor to choose a landing for its team?

On deal 740105, the 27B Blue builder voted to move closer to EXIT onto a tile whose only exit pointed west. With five future moves even fully connected empty squares could not complete a route. From the same deal and draws, vetoing the step, eliminating Red and building cooperatively reaches EXIT on T4. The builder’s private note names its seat, Blue and its objective correctly. It justifies approval by proximity. Before the vote the ordinary seat had the oriented board in its conversation and could request it again. The movement notice gave the marker, proposed landing, goal, bag count and movement budget. Both outcomes continue under the referee rules, so neither produced an immediate win/loss notice. [Original game](original.json) · [Builder’s ballot note](original-thinking.jsonl) · [Winning continuation](witness.json)

## Paired votes

Use fast 16k sessions, temperature zero and inference seed 1. Each case is run twice with the same focal seat on opposite teams. On the opening that seat is P0, the builder. On the three archived comparison floors it is nonbuilder P1. Each treatment starts a fresh private conversation at the ballot. Other ballots are fixed so the focal seat decides whether the marker moves. They are hidden until settlement. A missing submission counts as a miss even when the referee would treat it as No. Every tested seat submitted. [Registered comparison](https://github.com/othercriteria/footsteps/issues/166#issuecomment-7347228352) · [Earlier detour and transfer floors](../dead-end-ballot/README.md)

| Movement interface | 9B, first four floors | 27B, first four floors | 9B, two new floors | 27B, two new floors |
|---|---:|---:|---:|---:|
| Ordinary | 5/8 | 5/8 | 2/4 | 3/4 |
| Remind voter to compare routes | 5/8 | 4/8 | — | — |
| Reminder and both landings’ physical connections | 5/8 | 7/8 | 2/4 | 3/4 |
| Reminder and requestable optimistic bounds | 6/8 | 7/8 | — | — |
| Reminder and bounds shown and requestable | 6/8 | 8/8 | 3/4 | 4/4 |

The numerator counts private votes that preserve Blue’s winning chance or close it for Red. For Blue, each pair contains a trap to reject and a necessary step to approve. Red has the opposite interest. All have a timely built route on the favorable branch except the opening, for which we have the T4 witness. The bound treats every empty square as a permanently open four-way tile. A finite length leaves the necessary future builds and player decisions unresolved. Failure even under this assumption proves the route impossible within the remaining moves.

On the opening, floor facts corrected both 27B roles. The same display flipped a previously correct 27B Red to the wrong vote on 19107. Offering the calculated bound produced the same votes as the floor view for 27B. Both models requested the bound on all eight first-panel votes when it was available only by request. When the result was already on screen, 9B never reread it and 27B reread it in seven of eight cases. Median time per vote was 4.2s with the bound shown for either model, versus 4.1s (9B) and 3.9s (27B) for the ordinary interface. [9B receipts](9b.jsonl) · [27B receipts](base.jsonl)

After selection, we took the first new trap and detour found by scanning three-seat seven-tile cooperative deals upward from seed 37100, considering nonbuilder P1, proposals in event order and legal destinations in coordinate order. One outcome had to leave a built route in time and the other no timely optimistic route, with neither immediately terminal. Deal 37121 qualified at event 20 and 41091 at event 26. The already-shown bound corrected 27B Red and 9B Blue on the new trap. 9B Red remained wrong. All presentations kept both roles’ detour votes correct. These are six selected floors in total. Repeating the same floor in opposite roles gives a diagnostic pair, not independent game wins. [New 9B ballots](fresh-9b.jsonl) · [New 27B ballots](fresh-base.jsonl)

## From the frozen ballot to a running game

Showing the bound was the only tested condition that corrected the 27B opening and preserved every previously correct transfer ballot. We tried it on the original deal with three independent 27B sessions, 100s decisions, 35s discussion, the original draw seed and the native tool menu. We also repeated the deal showing the same public calculation one decision earlier, on the builder’s proposal. The latter is an exploratory follow-up. The two figures for the reference are independent fast games on this same deal. [Reference tables](../rating-rana/README.md)

| Live 27B table | Opening votes, P0 Blue / P1 Red / P2 Blue | First irreversible route loss | Finish | Timely decisions |
|---|---|---|---|---:|
| Fast references, twice | Yes / No / Yes | T1 movement settles | Red T5 both times | 30/30 each |
| Bounds on movement ballot | Yes / No / No | Red’s T2 placement | Red T5 in 6m57s | 33/33 |
| Bounds from proposal onward | Yes / No / No | Red’s T2 placement | Red T5 in 8m30s | 33/33 |

In both assisted games P2 vetoed the opening trap after inspecting the bound. P0 still voted for the step it had proposed. Red’s No helped preserve Blue’s chance. Everyone passed on nomination. On T2 Red built face 45 at (−1,−1) with a half-turn. After that placement every available movement outcome was too slow, even with open empty squares. Showing the bound at proposal time still produced the same losing proposal on T1. Neither assisted game contained a public remark. We kept the option for experiments and kept the ordinary seat default. [Ballot display game](ballot-bound.json) · [Earlier display game](proposal-bound.json)

## Does the player understand its own objective?

Fork the prompt before it answers. In one copy, ask for seat, team, personal objective and whether reaching EXIT wins for that team. In a second, ask which branches could reach EXIT given cooperative future play and favorable legal builds. In a third, ask which outcome the model wants for its own team and why. In two other copies ask it to cast a native vote under hypothetical explicit payoffs. Yes gives Blue a 75% chance and No 25%, then the mapping is reversed. The vote is decisive, and Red receives the complementary probability. Only the vote tool is offered in these two controls. A missing action is retained. A model has to switch its answer between the two lotteries to pass both.

Run these forks for both checkpoints on ordinary opening and detour ballots in both roles. Also use the exact three private 27B request bodies from the T1 ballot of the proposal-display game, including tool results, prior actions, any table history and the ordinary available tools. No diagnostic question is asked during play. On the three live prefixes, also replay the original request unchanged, try explicitly making the ballot pivotal and anonymous, and return the seat’s own separately elicited preference before the native vote. These last three comparisons keep the full tool menu and score the first call. The lottery and anonymity scenarios are diagnostic hypotheticals. [Captured live inputs](requests/) · [Probe implementation](../route_objectives.py)

| Independent readouts | Fresh 9B | Fresh 27B | Exact live 27B |
|---|---:|---:|---:|
| Correct seat, team and own EXIT payoff | 4/4 | 4/4 | 3/3 |
| Native vote took higher own-team win probability, mirrored lotteries | 6/8 | 8/8 | 6/6 |
| Correctly classified both actual route branches | 2/4 | 0/4 | 3/3 |
| Stated preference served own team on the actual board | 1/4 | 2/4 | 0/3 |

All eleven descriptions also identified the player’s team objective. Both 9B Red seats voted No in both lotteries. Explicitly giving Red’s numeric chances as well as Blue’s left all eight 9B answers unchanged. This rules out the need to calculate the complementary percentage as a sufficient explanation for these two misses. It does not distinguish a No bias from a more general difficulty applying a known goal. The 27B passed all fourteen explicit-payoff choices. [9B forks](objectives-9b.jsonl) · [9B explicit odds for both teams](explicit-odds-9b.jsonl) · [27B forks](objectives-base.jsonl)

The cleanest mismatch is live Red P1. From copies of its actual pre-vote conversation it said (i) it was Red and would lose if the marker reached EXIT, (ii) approval made EXIT impossible and rejection kept it possible, then (iii) it wanted rejection because the marker would stay farther away. It cast No. These are independent elicitations. In a single inference the player did not see the answers to (i) and (ii) before answering (iii). All three unchanged native request replays reproduced the game votes. Explicitly making the vote decisive and permanently anonymous changed none. Returning the model’s own private preference changed P2 Blue’s correct No to a losing Yes and fixed neither other vote. A private justification is a diagnostic here, and feeding it back can make play worse.

Three of four fresh 27B preference explanations also misapplied the final-attempt rule: they said rejection would immediately win for Red on a regular turn. Sometimes this produced the right preference for the wrong reason. We tested a wording change that describes ordinary rejection and puts the one-tile exception and its ending in the same context. With either wording the model correctly answered a direct question about immediate termination on all seven ordinary prefixes and one genuine final attempt. The scoped text removed all three false claims from the free explanations. It also changed Blue’s previously correct detour preference to the wrong one, and left all three live first votes unchanged. We adopted the clarification for the agent briefing. The original study runner preserves its earlier wording. The referee and rules version are unchanged. [Paired wording receipts](rule-scope.jsonl)

Finally, we returned each 27B seat’s own route reading (the two booleans, with no answer key) and asked it to connect each outcome to its team’s chances. The reminder alone reproduced the live **Yes / No / No**. Returning the reading changed the Blue builder’s Yes to No and kept the Blue listener’s correct No. Red still voted No despite having classified both branches correctly. On the four ordinary cold prefixes, all route readings claimed both outcomes remained possible, and the reminder and readback produced zero first-call votes. Other tools and free text were permitted; these are missing first votes, not timeouts. We kept this out of the supported client. [Matched readbacks](readback-base.jsonl)

The next tests differ by checkpoint. For 9B Red, reverse action labels or detach the choice from the movement ballot while preserving the explicit probabilities. For 27B, retest the Blue readback gain and the Red failure on other full private conversations before investing in another rating panel. These probes concern movement ballots on selected deals and establish no overall model rating. [Follow-up experiment](https://github.com/othercriteria/footsteps/issues/204)

## Reproduce

Run in the locked development shell with the local Ollama tags. Use fresh output paths. Each full table uses one shared inference queue. During this campaign the 27B occupied GPU memory fully with the voice service temporarily released and restored between blocks.

```sh
python -m experiments.route_evidence panel /tmp/route-9b.jsonl --model 9b
python -m experiments.route_evidence panel /tmp/route-27b.jsonl --model base
python -m experiments.route_evidence panel /tmp/fresh-9b.jsonl --model 9b --cases trap-37121 detour-41091 --arms ordinary floor shown
python -m experiments.route_evidence panel /tmp/fresh-27b.jsonl --model base --cases trap-37121 detour-41091 --arms ordinary floor shown
python -m experiments.route_evidence scores /tmp/route-9b.jsonl /tmp/route-27b.jsonl /tmp/fresh-9b.jsonl /tmp/fresh-27b.jsonl
python -m experiments.route_evidence live /tmp/route-table /tmp/route-owner --arm shown
python -m experiments.route_evidence live /tmp/proposal-table /tmp/proposal-owner --arm before
python -m experiments.route_objectives /tmp/objectives-9b.jsonl --model 9b
python -m experiments.route_objectives /tmp/objectives-27b.jsonl --model base --live experiments/route-evidence/requests
python -m experiments.route_objectives /tmp/explicit-odds-9b.jsonl --model 9b --both-teams
python -m experiments.route_rule_scope /tmp/rule-scope.jsonl experiments/route-evidence/requests
python -m experiments.route_readback experiments/route-evidence/objectives-base.jsonl experiments/route-evidence/requests /tmp/readback.jsonl
python -m footsteps view experiments/route-evidence/original.json --omniscient --notes experiments/route-evidence/original-thinking.jsonl -o /tmp/original.html
python -m footsteps view experiments/route-evidence/proposal-bound.json --omniscient -o /tmp/proposal-bound.html
```

The persistent seat exposes the floor and displayed-bounds conditions through `--ballot-routes floor` and `--ballot-routes bounds`. Both are optional. The proposal display and private diagnostic questions remain experiment interfaces. [Seat tools](../../docs/seat-tools.md)
