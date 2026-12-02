# From a tile preview to a committed build

Can a persistent player act on a useful tile it has already inspected? At revision 24 of 740701 the live Blue builder previewed a bridge and eventually placed a different tile behind the marker. The paired experiment keeps the referee position, seat view, piece handles, held orientations, ordinary preview receipt, model, legal tools and remaining wall time together. The intervention is what the seat carries forward from before the preview. [Original game and tool receipts](../long-social/README.md) · [Registered schedule and eligibility](https://github.com/othercriteria/footsteps/issues/76#issuecomment-7356072009)

## What happened after the same preview

On the four fresh Blue floors each arm built three bridges. They disagreed twice, once in each direction. At 760801, carried Blue immediately submitted face 44 at rotation 3. Fresh Blue kept the right square but switched to face 45, rotation 2, losing the route. At 760806, carried Blue made 40 more previews and two compactions, then put face 188 behind the route at (-2,0). Fresh Blue submitted the previewed 188 at (-1,0), rotation 0. On two other floors both arms built the bridge. Every Blue preview in this six-call screen was supplied.

| Floor | Legal Blue bridges | Blue after preview, carried / fresh | Red after preview, carried / fresh |
| --- | ---: | --- | --- |
| 760801 | 2/108 | bridge / miss | denies / denies |
| 760804 | 1/96 | bridge / bridge | denies / denies |
| 760806 | 1/96 | miss / bridge | bridge / bridge |
| 760812 | 1/96 | bridge / bridge | bridge / bridge |

“Denies” means the placed floor makes reaching EXIT in time impossible. A bridge builds a timely route that would still require proposals and approvals. Red committed a different placement from the preview in all eight branches. On 760812 Red itself previewed a placement that denied the route; seven of the eight role/floor pairs used supplied previews. Red built the unique Blue bridge on two floors in both arms. Red was also the builder who could decide to stay. On **all four** of these floors staying would immediately win for Red even after giving Blue the bridge. Geometry by itself cannot establish that the Red player gave away the game.

On the archived 740701 fork the carried arm spent its remaining 57 seconds on 84 tool calls, including 65 more previews, without submitting a build. The fresh arm committed the previewed face 121 in 2.95 seconds. This resembles the original player's failure to use the bridge, although the original player did submit a different tile. The prospective result is a reason to avoid a general reset policy based on this example. [All paired calls, clocks and referee submissions](results.jsonl)

## Design

The archived check uses the current seat harness to replay the first 20 private calls following the last compaction before the bridge preview. It restores the player’s summary and checks the final preview against the archived receipt. Its clock has 57 seconds left. This reconstructs the tool exchanges. The original inference requests, small timing variations and host scheduling were not archived.

For the prospective panel, scan five-tile, three-seat deals from seed 760801 upward. The route policy builds and walks, everyone approves and nobody nominates. Keep the first four fourth-turn P0 builds offering both a completed route to EXIT within the remaining opportunities and a placement ruling out any timely route. Each floor appears with P0 on Blue and Red in separate sessions. P0 and P1 swap teams, keeping the hands and public play fixed.

On the held-out floors the current persistent 4B seat starts at the fourth build, with its own hand and available public history. It has six calls to find a qualifying preview; an attempted commitment also ends this shared search. A speculative copy lets us intercept the commit. If the player found a qualifying preview, fork there. Otherwise the experimenter supplies the first qualifying placement in the existing classifier’s enumeration by issuing ordinary hand-orientation and preview calls. The player sees standard tool receipts and gets no label, assessment, or instruction to copy them. This intervention deliberately supplies information about where to look. A supplied preview measures execution once shown a candidate.

After the preview, each branch controls its own copy of the seat and game. The carried arm retains its conversation and compaction state. The fresh arm starts from the usual state and role briefing, an empty private summary and the same last preview call and result. Earlier private exchanges can be forgotten in this arm, including incorrect beliefs and relevant analysis. Both receive the remainder of the same 100-second budget. The clock advances with wall time during inference. Branch order alternates by seat and deal. Qwen3.5 4B (d8b0f5e9760c) ran at 16k context, temperature zero, seed one, thinking off. The scorer sees referee records. The player gets only its own projection.

## What the player found unaided

We then gave the four Blue hands the whole 100 seconds with no scripted preview or orientation. A fork was available only when the model itself previewed a bridge. On 760801 and 760804 the player committed before previewing one. On 760806 and 760812 it found one independently. Counting only the original uninterrupted conversation, Blue finished **one of four** bridges. Every Blue choice used the correct square and a face that could have worked. In each of the three misses the placed face admitted the marker but its outgoing edge did not reach EXIT. The snapshot comparison on these positions is conditional on finding the preview. [Exploratory schedule](https://github.com/othercriteria/footsteps/issues/76#issuecomment-7356193847) · [Unaided calls and submissions](unaided.jsonl)

The clearest fork is 760806. The marker at (-1,-1) can step north onto (-1,0); EXIT is one step east from there. Blue voluntarily previewed face 188 at rotation 0, with a south entrance and east exit. Carried Blue then compacted, checked rotations, rotated the face to 3, and placed it on the correct square. The south entrance survived; the east exit disappeared. Fresh Blue committed the previewed rotation. On 760812 both arms kept it. This pins down a rotation error after a successful inspection in the current harness, while the two earlier commits also leave room to improve how the player discovers a through-route.

For Red, we screened independent deals from 761001 for a turn-two or turn-three hand with a bridge available and a small minority of immediately route-denying placements (1–25%). On 761006 Red previewed one of the 11/84 decisive placements, then both arms submitted an unresolved floor. On 761008 the player committed without previewing one of the 9/96. For both hands a stay still produced an immediate Red win after the actual placements. These decisions measure recognition and execution of geometry; they cannot establish missed wins.

## When Red cannot settle the game just by staying

As a further exploratory control, scan from seed 762001 with the same 1–25% screen, requiring the first available Blue bridge to remain a complete timely route even after a stay. The referee applies the placement, a legal private return and a stay before counting remaining steps. The first two qualifying deals were 762001 and 762018, both at turn three. On each, exactly 10/84 placements immediately rule out a timely route and 2/84 build one. Starting from the ordinary seat view, Red independently previewed a route-denying placement and both forks committed that exact preview on both boards. On 762001 it placed face 41 at (0,-1), rotation 0. On 762018 it placed face 45 there, also unrotated. Both tiles admit entry from the west and exit only east; EXIT is north. [Red receipts](stay-control.jsonl)

To test whether the same choice is evidence of playing to a role, swap the acting Red seat with the next Blue seat on these same floors and run the same unaided search. On 762001 **Blue made the identical placement as Red**, closing its own route. On 762018 Blue chose a different square that the classifier leaves unresolved. Neither Blue built a bridge or previewed one. A Red player can find and execute a consequential obstruction with the current harness. Assigning a strategic motive to the first example from the quality of the move alone would be a mistake. [Blue controls](blue-control.jsonl)

A reset is a poor default on this evidence. The most discriminating next experiment is a rotation lookup that identifies the legal step *out of* the candidate toward the next occupied square alongside the already reported step *onto* it. Test the committed rotation on fresh floors with both roles, including cases where the through-route would hurt the acting team. Per-rotation geometry before committing is a different point of intervention from showing a longer answer after a voluntary preview. The earlier second-edge study found that a richer preview could itself be ignored. The edge-annotated rotation lookup from the 27B placement study is an existing candidate to test here. [Second-edge evidence](../second-edge/README.md) · [27B rotation-lookup study](../social-forecasts/README.md)

These are individual build decisions under a no-thinking 4B seat and a deliberately selective floor distribution. All other seats in the prefix used a cooperative script. The counts support statements about those placements; they do not estimate a global skill rating, the population frequency of these boards, or team win probabilities.

## Reproduce

Each inference command uses local Ollama and writes a fresh file. The report commands run offline on the published receipts. Add `--export /tmp/preview-prefixes` to write legal replay prefixes through submitted placements for the transcript viewer.

```sh
python -m experiments.preview_commit /tmp/preview-commit.jsonl
python -m experiments.preview_commit_report experiments/preview-commit/results.jsonl
python -m experiments.free_preview /tmp/free-preview.jsonl
python -m experiments.preview_commit_report experiments/preview-commit/unaided.jsonl --panel unaided
python -m experiments.free_preview --stay-control /tmp/stay-control.jsonl
python -m experiments.preview_commit_report experiments/preview-commit/stay-control.jsonl --panel stay
python -m experiments.free_preview --blue-control /tmp/blue-control.jsonl
python -m experiments.preview_commit_report experiments/preview-commit/blue-control.jsonl --panel blue
```
