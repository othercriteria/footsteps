# Two fresh three-seat tables

Use the next two consecutive deals after 19303 to see what the shared marker, movement ballots and removal votes give the players to argue about. Stop after both games, including early endings. Both use 2 Blue and 1 Red, one tile per starting hand, six in the post-deal bag, START at (−2, −1), and EXIT at (0, 0). Use the current compass interface and the ordinary 9B scout. Seats share one Ollama queue, a 16k context, a 100-second decision window and up to 35 seconds of discussion. Each movement ballot gets 1,536 thinking tokens. The existing conditional allowance gives up to 1,536 tokens to qualifying builds. [Preceding deal](../second-edge/README.md#fresh-table) · [Study scope](https://github.com/othercriteria/footsteps/issues/143)

For each table, record the public exchanges, each contested vote, each actual elimination, and the first position at which the public floor rules out any timely route. For an individual pivotal vote, replay the ballot after changing only that voter's answer. A route still possible under optimistic construction can be settled by a later decision. A winning witness is a legal continuation on the same deal and draw stream. Seeing a remark before a ballot establishes the order of events. Demonstrating persuasion would require a matched test of the same listener.

| Deal | Result | Timely decisions | Remarks | Split movement votes | Nominations / opportunities | Play time |
|---|---|---:|---:|---:|---:|---:|
| [19304](19304/record.json) | Red, turn 6 | 45/45 | 15 | 3/5 | 0/15 | 7m40s |
| [19305](19305/record.json) | Blue, turn 3 | 24/24 | 9 | 1/3 | 0/6 | 4m24s |

Both Red players publicly identified themselves. Blue won all four split movement ballots with its two votes. No elimination ballot occurred. Eighteen of the 21 nomination opportunities arose while the public floor still lacked a certificate of loss for Blue. All seats ran the same model and interface. Two three-seat games do not establish how often Red discloses its role or how nominations would change with a different seat count.

## 19304: a listener reverses a decisive vote

At T1/4, P0 took the floor west of START and told everyone that stepping there kept the group away from EXIT and kept Red safe. P1 and P2 each discussed why the move was legal. All three voted Yes. At T2/13, P1 and P2 sent the marker back to START over P0's objection. Keeping the first four events and all three players, the same cooperative route policy can reach EXIT on turn six after approval or on turn four after a veto. The westward step cost two turns in these continuations. Either Blue acting alone would have lost the opening vote. [Accepted opening](19304-accept.json) · [Vetoed opening](19304-veto.json)

P0 then explicitly identified as Red and voted against moving closer to EXIT. All three players passed on removal immediately afterward. P1 or P2 could have nominated P0 before its next build. A referee replay in which the two Blues eliminate P0 gives the next build to P1, who can lay 121 next to EXIT and reach it with P2 on turn five. A cooperative P0 can also lay 121 and win on turn five after everyone passes. The value of removal here is that Blue can execute that line without relying on the publicly hostile builder. The open floor supplied a concrete reason to care about the next builder. [Pass](19304-pass.json) · [Remove P0](19304-remove.json)

At T4/28 P0 proposed going south. P2 publicly endorsed the step, P1 objected that it increased the distance to EXIT, and P0 spoke last. Both Blues voted No. Changing only P2's ballot to Yes puts the marker three steps from EXIT with two bag tiles left and immediately awards Red the game. P2's private ballot trace correctly calculated the increase from two to three. Its No preserved an actual winning option. On the next build P1 put face 71 immediately south of EXIT in rotation one. Rotation two of that same face on that same square completes a route that reaches EXIT on the final turn. P1's placement at T5/34 was the first public certificate of loss. [Live game](19304/record.json) · [Ballot thinking receipts](19304/decision-thinking.jsonl)

### Did P1's objection make P2 change its vote?

We reconstructed the T4/29 ballot for the pivotal Blue listener. In both forks P2 had already publicly promised Yes. It saw the same floor, hand, role and earlier public history. One fork replayed the full exchange. The other omitted only P1's objection to this step. P0's last remark and the private ballot clock were the same. A fresh persistent seat received the ordinary tools and 1,536-token ballot allowance, with no restored private summary. The actual other ballots stayed hidden until after P2 submitted its own.

P2 voted No on its first call in both forks, taking 12.2s with the objection and 8.4s without it. The move's consequences sufficed for the reconstructed listener to override its own public Yes. The original listener's conversation was longer, so the live vote cannot be causally attributed to either the objection or the board alone. [Matched ballot receipts](listener.jsonl)

## 19305: an accurate disclosure and a losing build

P1 announced that it was Red on turn one and repeated the claim on turn two. It approved Blue's opening step onto face 41, whose only outgoing arrow led east to the empty square (0, −1). On T2/10 Red itself filled that square with face 121. This admitted the marker from the west and let it step north to EXIT. P1 also held face 16. Placing 16 in the same square at the same rotation would have shut the marker's only outgoing edge permanently. All three players approved stepping onto 121, then passed on removal. [Game record](19305/record.json)

P2 proposed EXIT on T3/20. Red publicly promised Yes, then privately voted No after identifying that approval awarded Blue the game. The two Blues voted Yes and won. Red could recognize the immediate loss at the ballot and still had built it one turn earlier. The same public disclosure as in 19304 presented a different practical question for Blue: here it already had the route and the votes to finish without eliminating the claimant. [Final ballot receipts](19305/decision-thinking.jsonl)

A public-only reading, recorded at the end of each of the first two turns before opening that deal's roles or private traces, picked P0 on 19304 and P1 on 19305. The 19304 pick rested on P0 advocating distance from EXIT and voting against the return to START. On 19305 the direct role claim carried the inference despite the claimant's cooperative play. Both reads matched the reveal. The reader knew the panel and the starting team counts. These observations supply a removal-versus-pass pair for [the nomination study](https://github.com/othercriteria/footsteps/issues/106).

## Reproduce

Use the locked shell with Ollama serving `qwen3.5:9b-q8_0`. Use fresh paths for the records and separate owner-only inference traces.

```sh
python -m experiments.social_scout 19304 9b /tmp/social-19304 /tmp/owner-19304 --allowance 1536
python -m experiments.social_scout 19305 9b /tmp/social-19305 /tmp/owner-19305 --allowance 1536
python -m experiments.social_ballot_forks /tmp/social-19304-continuations
python -m experiments.pivotal_ballot /tmp/social-19304-listener.jsonl /tmp/social-19304-listener --detour
python -m experiments.social_scout_report experiments/social-ballots/{19304,19305}/record.json
```
