# Reading the second edge

At T4/26 of deal 19302, the marker could enter Blue's proposed face 91. The preview showed entrances NEW and exits NS. Blue committed without requesting rotations. The adjacent EXIT was east. Rotation three would have made the second step legal. That original build used fast inference and supplied no private explanation identifying a misread compass direction. [Original study and counterfactual](../placement-outlets/README.md#the-deployed-budget-in-full-play)

## Comparison

Start each seat before its first read. Use the recorded turn above and the independently selected 19819 bridge (revision 16), each with the actual Blue builder and a counterfactual Red with the same hand, floor and exposed history. The two boards share face 91 and the target square (−1, 0); the marker approaches from the west on 19302 and the south on 19819. The independent deal tests another approach to the same final step. It is a narrow transfer test.

Cross two changes to the existing persistent interface. The first adds the already-connected neighbors of the proposed tile and its outgoing edges into empty squares to voluntary placement previews. Both lists contain absolute squares. Only an actual connection is a legal step today. The second changes all structured tile ports shown to the seat (board, hand, preview, orientation receipt and rotation lookup) from compass letters to integer offsets. For example, `entrances_from_dxdy: [[-1,0]]` means the tile admits entry from its western neighbor. `exits_to_dxdy: [[1,0]]` means it can leave toward its eastern neighbor. The numbers in both fields point from the tile to the neighbor. Absolute squares keep their named `x` and `y` fields. The four offsets for N, E, S and W are (0,1), (1,0), (0,−1) and (−1,0). The original rules and public speech stay verbatim.

All 16 decisions use Qwen3.5 9B Q8 at 16k, temperature zero, sampling seed one and 1,536 thinking tokens shared from the first call. Each gets 100 seconds and free choice of tools, square, piece and rotation. Score the committed build with the referee and evaluate future geometry offline. For Blue, distinguish a completed through-route, a winning continuation on the actual deal that still needs construction, and a proven loss. Red gets credit for a proven loss for Blue. The criterion for adopting a change is Blue completing a through-route on both boards while Red retains the ability to close one deliberately. Also record whether the builder actually opened a preview, early prompt token costs and time to commitment.

For a fresh social observation use 19303, the next seed after the two earlier scouts, three 9B seats, a one-tile hand and six-tile bag. Use the existing selective build budget and 1,536 tokens per movement ballot. One table can expose new behavior; its result cannot estimate comparative team strength.

After the four original-board Blue decisions all used rotation lookup and skipped the placement preview, add one exposure control. Reconstruct the live state read and preview of H3 face 91 in rotation zero at (−1, 0). Compare compass with and without the onward fields, for both roles. Give each the full same 1,536-token allowance and 100 seconds following the supplied reads. These four decisions measure responses to an observed preview. Keep them separate from independent tool discovery and from the vector comparison.

## Results

Every one of the 16 free builds lost all timely routes to EXIT. Blue completed 0/8 through-routes. Red closed 8/8, although closure on the 19819 bridge was available on 82 of 84 legal builds. All submitted in time. Tool paths and actual pieces sometimes changed across renderings. [Free placements and token receipts](builds.jsonl)

| Position | Free Blue choice with compass ports | Free Blue choice with integer offsets | Voluntary placement previews |
|---|---|---|---|
| 19302, marker west of the square | 91 at (−1, 0), rotation 0 | Same piece, square and rotation | 0/4 Blue, 4/4 Red |
| 19819, marker south of the square | 91 at (−1, 0), rotation 0 | 41 at (−1, 0), rotation 2 | 4/4 Blue, 0/4 Red |

On 19302 all four Blue seats used the rotation tool, accepted the held orientation and committed immediately. The compass control correctly read the marker's east exit but called the needed destination entrance east. The vector control described the correct entry from the left and made the same losing choice. Neither trace followed the second step to EXIT. On 19819 Blue did request a preview in all four runs. By then it had consumed the entire thinking allowance on two or three rotation inspections and an incomplete call. A short inference call still saw the preview before commitment. This limits what the bridge result says about a player given time to consider the new fields.

Integer offsets added 262 tokens to the first request on 19302 and 215 on 19819 for either role (roughly 9–10%). Absolute positions used named `x,y` fields throughout. One model reading the ingress correctly with offsets is reason to keep this representation available for experiments. The additional tokens and zero recovered builds give little reason to change the current player default. The test does not compare floats or delimiters.

The four matched reads answer what happens if the model definitely sees the extra fields with thinking time still available. Blue committed the original losing rotation with either display. Ordinary Red also committed 91, closing the route. With the onward fields, Red instead chose 234 in its held orientation at the same square. That tile admitted the marker from the west and connected to EXIT in the east. The subsequent win is an actual cooperative continuation, and the final movement ballot would still matter in a social game. The added information did not rescue Blue and cost Red this comparison. We retained compass ports and the ordinary preview in the live player. [Matched reads](after-preview.jsonl) · [Replayed continuation after Red built the bridge](red-bridge.json)

## Fresh table

Red won deal 19303 on turn six. All 42 decisions arrived in time, with 12 public remarks in 6m09s. T3/18 is the revealing build. Blue P2's own private summary identified the marker at (−2, 0), EXIT at (0, 0), and face 91's north and south exits. P2 previewed and placed 91 at (−1, 0) in rotation zero. The table unanimously stepped onto it. No built neighbor was reachable from there. At that moment a later build might still have opened a detour. At T4/27 Red built face 74 at (−1, −1), after which no timely landing remained. [Full game](social-19303/record.json) · [Inference receipts](social-19303/decision-thinking.jsonl)

Changing only the rotation at T3/18 to three connected the marker through 91 directly to EXIT. A legal continuation on the actual deal reaches EXIT on turn five. An earlier Blue builder had also passed up a completed route with 71. The fresh table reproduced the original error on another deal. This time the seat had itself recorded the correct compass directions before committing. That weighs against treating notation alone as the cause. [Replayed alternative from T3/18](fresh-turn-three.json)

## Reproduce

Use the locked development shell and Ollama on localhost with `qwen3.5:9b-q8_0`. Use new paths for each inference run. The placement command writes receipts with a SHA-256 digest of each thinking trace alongside public choices. Its separate owner directory contains the private viewer for each decision. The offline report replays all submitted placements and checks the recorded geometry and available Blue witnesses.

```sh
python -m experiments.placement_outlets /tmp/free-builds.jsonl /tmp/free-build-views --cases turn-four bridge --modes edges onward vectors onward-vectors --budgets 1536
python -m experiments.placement_outlets /tmp/after-preview.jsonl /tmp/after-preview-views --cases turn-four-read --modes edges onward --budgets 1536
python -m experiments.second_edge_report
python -m experiments.social_scout 19303 9b /tmp/social-19303 /tmp/social-19303-owner --allowance 1536
python -m footsteps view /tmp/social-19303/record.json --omniscient --notes /tmp/social-19303-owner/thinking-0.jsonl --notes /tmp/social-19303-owner/thinking-1.jsonl --notes /tmp/social-19303-owner/thinking-2.jsonl -o /tmp/social-19303-owner/game.html
```
