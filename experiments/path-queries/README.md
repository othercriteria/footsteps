# Does a private pathfinder change placement?

Each seat can ask for one shortest directed path on the occupied floor, or the floor with one immutable placement preview added. The default endpoints are the actual marker and EXIT. Optional endpoints can be any occupied squares on the chosen floor. The answer uses public board geometry plus the acting player’s own preview. The tool cannot rotate, place, move or vote. It has no access to bags or other hands. [Usage](../../docs/seat-tools.md#private-path-queries)

The [larger-checkpoint study](checkpoints.md) repeats these panels with 9B and the base RANA 27B.

## Results

On eight matched free decisions, **4B made zero path calls**. It made 191 placement-preview attempts in the tool arm and received 181 valid preview IDs. Blue completed a timely bridge on 1/5 floors with the tool and 2/5 on the ordinary interface. Red denied a timely route on 1/3 and 2/3 respectively. The Red tool arm on 762018 reached its 100-second deadline; that decision included 50 compactions. The eight tool decisions used 283 seconds in total, the references 224. The altered tool schema and receipts can change the conversation even when the new function is never used. The primary comparison gives no estimate of the effect of *reading* a path. [Calls and submissions](results.jsonl)

On the held-out floor, supplying the path receipts changed subsequent tool use. Each of the four demonstrated sessions (two roles × two presentation orders) independently previewed another placement and queried that new ID. All four saw a valid two-step route to EXIT. The four sessions shown only the previews made no path calls. All eight sessions nevertheless committed the same face in rotation zero. It completes the bridge for Blue and gives up the immediate route-denying build for Red. In this position even a subsequent Red stay leaves the built route available. These are repeated presentations of one hand, with the held piece restored to rotation zero throughout this comparison. [Supplied and subsequent calls](evidence.jsonl)

The offline audit enumerated all 456 legal placements on the five distinct study floors. The path tool agreed with the existing solitaire search on the shortest distance or absence of a path in all 456. Nine placements gave a built path to EXIT; every returned step was also legal under the common directed move generator. Separate regression tests cover the start already at the target, alternate endpoints, two equal shortest paths, a detour, a missing edge, a gap, and stopping at EXIT.

## Comparison

Use the current persistent Qwen3.5 4B with 16k context, no thinking, temperature zero, seed one and a 100-second placement deadline. Start both arms from the same acting seat view with every legal placement available. Use Blue on two previous bridge floors, both roles on two previous obstruction floors, and both roles on one new obstruction floor. Alternate arm order within pairs. All prefixes use the three-seat cooperative route policy. The new floor is the first turn-three build from seed 763001 with an immediately built timely route, 1–25% route-denying placements, and a bridge that remains usable after the builder stays. The seed is 763004. Count timeouts as missing authored decisions, assess the actual committed placement with the referee and the existing geometry classifier, and distinguish current-floor queries from hypothetical queries by preview ID. Team victory still requires the relevant later choices. [Registered before play](https://github.com/othercriteria/footsteps/issues/218)

On 760806 the marker is at (-1,-1), with EXIT at (0,0). Privately preview face 188 on (-1,0) at rotation zero. The returned path is (-1,-1), (-1,0), (0,0). Turn it to rotation three and preview again. The marker can still step north, but the route to EXIT has disappeared. Both IDs can be queried before committing the build.

The follow-up uses two rotations of face 44 at (-1,0) on the new floor. Rotation zero builds a two-step path; rotation one rules out a timely route. Each role sees the ordinary previews in each order. In one arm each preview is followed by its genuine path receipt. The comparison arm sees the same previews alone. Both arms have the path tool for their subsequent free decision. Restore the held orientation to zero before starting each decision clock. This is a supplied demonstration of two candidate builds; an unaided model would first have to find the piece, square and rotations. [Follow-up design](https://github.com/othercriteria/footsteps/issues/218#issuecomment-7357179666)

## Discoverability and the held orientation

A separate receipt-cue arm adds a literal optional `find_path` call, with the correct ID, next to each successful ordinary preview. It repeats Blue on 760801 and 760806 and both roles on the transfer floor. All candidates still come from the model. The held-orientation sensitivity repeats each role and presentation order on the transfer floor, supplies both path receipts, and returns face 44 to rotation one (the route-denying orientation) before the clock starts. [Receipt-cue design](https://github.com/othercriteria/footsteps/issues/218#issuecomment-7357367944) · [Held-orientation check](https://github.com/othercriteria/footsteps/issues/218#issuecomment-7357393947)

On 760801, Blue made 59 successful path queries, all returning no path, without turning a tile or submitting a build in 100 seconds. On 760806, call 98 of 157 returned the exact two-step path from the marker through the preview to EXIT. The player made 59 further calls and timed out without placing anything. This second case separates finding and verifying a route from deciding to act on it. The optional example lived only in the experiment session. [Cued calls and path receipts](cue.jsonl)

Across the four cued decisions the model made **162 successful path queries**. All used a preview ID with the default marker and EXIT endpoints. Both Blue bridge-floor searches timed out. On 763004 Red and Blue each found a two-step path and placed the bridge in 59 and 36 seconds respectively. Being able to invoke the tool was enough to change search behavior; it supplied little evidence that the player could stop profitably or exploit an absent path for Red.

With **rotation one already held**, the four demonstrated role/order cases all reoriented the piece to zero and placed the Blue bridge. This rules out simply leaving the piece untouched as the explanation on this hand. The repeated queries after a demonstration show uptake. The role swaps show the limit of interpreting that behavior as strategic play. [Changed-orientation receipts](turned.jsonl)

Keep the exact-floor tool opt-in. Before broadening the search to unbuilt squares, a more discriminating question is whether a player can remember a verified candidate and decide when to commit it while the clock is running. The comparisons use one fast 4B checkpoint and selected placement decisions. They do not measure strength across full games, the value of arbitrary endpoints on movement ballots, or why Red preferred a bridge.

## Reproduction

Run inside the locked shell with local Ollama and qwen3.5:4b for inference. Supply fresh output paths. Verification runs offline, checks successful path receipts against the floor at that revision, and replays the submitted builds. Add `--export /tmp/path-prefixes` to a verification command to write a referee-validated transcript prefix for every submitted placement.

```sh
python -m experiments.path_queries /tmp/path-decisions.jsonl
python -m experiments.path_queries --evidence /tmp/path-evidence.jsonl
python -m experiments.path_queries --verify experiments/path-queries/results.jsonl
python -m experiments.path_queries --evidence --verify experiments/path-queries/evidence.jsonl
python -m experiments.path_queries --cue /tmp/path-cue.jsonl
python -m experiments.path_queries --cue --verify experiments/path-queries/cue.jsonl
python -m experiments.path_queries --turned /tmp/path-turned.jsonl
python -m experiments.path_queries --turned --verify experiments/path-queries/turned.jsonl
```
