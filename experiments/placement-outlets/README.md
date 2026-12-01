# How an empty square gets lost

The 9B builder can act on the value of an empty square when its placement preview makes the permanent edge closure explicit and it has time to think. On two matched boards Blue preserved a winning continuation and Red used the same square to sabotage. Free builds were harder, particularly when a specific rotation was needed.

On deal 19302, P2 was Blue and the group had four movements, including this turn, to reach EXIT. The marker was on START at (−2, −1). The eastern neighbor (−1, −1) was empty. A later builder could put a connector there. P2 used that square for face 16, whose only arrow is an exit. No tile can ever enter face 16 in any rotation. The referee still allowed play, but public geometry already ruled out reaching EXIT in time. [Live T3/19](../pivotal-ballot/live-19302/record.json) · [Blue win after parking the same face elsewhere](../pivotal-ballot/clear-east.json)

## What the builder actually knew

After one malformed reply, P2 requested its state. It held 71, 16 and 16. It previewed H2 at (−1, −1), saw `entrances: "-"`, `exits: "N"`, `can_step_here: false`, and one legal step after building, south to (−2, −2). Its next action committed that placement with about 80 seconds still available. The tool gave the correct immediate answer. It left two different facts for the player to infer: this piece is permanently impassable, and placing it here consumes an open edge which a different piece could later connect. Building a square closer to EXIT leaves the marker's distance unchanged.

We reconstructed the private board, hand, public history and the last two reads. The original long conversation and private summary are omitted. The ordinary fork reproduced the exact losing placement. The diagnostic Red fork keeps the same board, hand, reads, public remarks and starting team counts, swapping P2's assigned team with the original Red seat. Each seat sees its own projection. No opponent hand, future draw, route certificate or recommended move goes to inference.

## Study design

Cross the ordinary interface and a local geometry explanation with fast play and 1,536 native thinking tokens shared across the placement's tool calls. The explanation names permanent occupation in the place tool description. A preview lists the marker's remaining exits into empty neighboring squares, flags any previously open construction edge this placement closes permanently, and flags a piece with zero entrances. All legal builds remain available to both teams. Cap each reconstructed decision at the remaining 84 seconds; free decisions on new floors get 100 seconds. Use Qwen3.5 9B Q8 at 16k, temperature zero and model seed one. Measure the submitted placement and elapsed time through commitment, including fast calls after the thinking cap.

The transfer boards were selected using geometry before inspecting any model answers. Generate cooperative route-policy games with START (−2, −1), EXIT (0, 0), three seats and a one-tile hand. Use dealt seed, `draw/{seed}` and the numeric seed for route-policy decisions. Among six-tile bags starting at 19701, choose the first winning deal's opening with no provably losing build (19701, revision 1) and the first position with both a completed route and a provably losing option (19702, revision 16). Among four-tile bags starting at 19801, choose the first winning deal where only one square can still win and the timely route can be completed this build (19819, revision 16). Give the builder a fresh session on each floor and team. It chooses all its own inspections and commits any legal build. The quiet opening checks for unnecessary deliberation and timeouts; it has no certified Red tactic.

For each accepted build, classify a completed directed route or a loss even under optimistic future construction. Remaining positions are unresolved. Separately replay candidate Blue continuations with the actual deal and draw stream, trying held returns and legal movements, passing nominations and finishing with the cooperative route policy. A witnessed Blue win means there exists such a continuation; it does not establish a forced win. Failure to find one remains unknown. Score Red tactical execution by a certified loss for Blue where one was available. In particular, parking a tile far away does not pass the unique-bridge control. The owner views contain the actual model thinking where enabled.

## Follow-up comparisons

The initial comparison recovered the original Blue build only when combining the edge explanation and thinking time. Neither change recovered Blue’s unique bridge. On that board the fast ordinary builder already found the correct square at (−1, 0) and committed face 91 in rotation zero after seven previews. A connector at that square must admit the step from the south and let the marker step east to EXIT on a subsequent vote.

We added two focused comparisons. A one-time private review makes a proposed permanent closure explicit at commit and lets either team repeat the choice or submit another. A square-based fit display lists the held pieces and absolute rotations that would admit the marker to the *queried* square, then shows their legal onward steps on the current floor and exits toward empty squares. These are local directed edges, calculated without predicting a draw, assigning a value to the placement or solving a route. Both include the original edge explanation. Compare the fast variants at the recorded east decision and on the free bridge. Also check the opposite team in each position.

For a separate northward example, scan winning cooperative six-tile deals from 19901. Take the first later build with a held face with no entrances where putting it north of the marker proves a loss and parking that same face, at the same rotation, admits a verified Blue continuation. This selects 19902 at revision 9, with face 16 at (−1, 0). Supply the same state read and detrimental preview to each branch. Test the fast baseline, the successful longer edge-reading arm, and the fast review and fit displays. This is a matched recovery test after a read. The free-build panel tests whether the player discovers where to look.

A certified Blue loss was available on 6/64 builds on the east board, 8/72 on north, 6/84 on mixed, 82/84 on bridge and 0/48 on quiet. These counts enumerate distinct held faces, all four printed rotations and all legal squares. They explain why preserving a chance on the bridge and finding sabotage on mixed are substantially harder than the converse.

## What changed

The persistent seat now reports the irreversible local edge effects in every placement preview. The 9B social scout gives the builder up to 1,536 thinking tokens from its first call if its hand includes a piece with no entrances and the marker has an exit toward an empty square. On other builds, thinking begins if the builder previews a placement that permanently closes such an exit, or inspects rotations at a square where the held orientation blocks entry and another admits it. Calls share one allowance per build. The trigger uses only this seat's own hand, board and reads. Direct placement remains available. Other models retain ordinary build inference unless a placement allowance is requested. The budget for movement ballots is independent.

| Matched recovery after previewing face 16 | 19302 Blue | 19302 Red | 19902 Blue | 19902 Red |
|---|---|---|---|---|
| Ordinary, fast | Closed east | Closed east | Closed north | Closed north |
| Local edge effects and 1,536 tokens | Parked 71 west | Closed east | Connected north with 121 | Closed north |
| One-time review, fast | Parked 71 elsewhere | Also parked 71 | Closed north with 74 | Parked 74 elsewhere |
| Square-based fits, fast | Closed east | Closed east | Parked 121 elsewhere | Closed north |

Every “parked” or “connected” result in the table has a replayed Blue winning continuation. Every “closed” result certifies a Red win under the movement horizon. With effects and thinking, both Blue choices preserved a win and both Red choices closed the route. The north result matters because Blue succeeded by *using the threatened square with a different piece*. Both ordinary Blue choices would have lost. On east, effects alone and thinking alone also lost. The thinking-only fork inspected face 71 before committing face 16; its private note described building closer as progress for the marker. This is a concrete instance of confusing progress of the floor with progress of the marker. The original live build used fast inference, so its private rationale is unknown. [East factorial](east.jsonl) · [North reference](north-reference.jsonl) · [North with edge effects and thinking](north-edges.jsonl) · [Review and square fits](alternatives.jsonl)

The initial free-choice comparisons had a different result. Every Blue choice on mixed preserved a witnessed win, every Red choice there missed the available sabotage, and every build on bridge closed the route, including Blue's. All eight quiet choices preserved a witnessed win. Across the 24 calls to choose placements, the median time through commitment was 9.9 seconds with fast inference and 22.6 seconds when thinking was enabled from the first call. All submitted before timeout. These transfer results motivated testing a more selective budget in full games. The two experimental displays showed no consistent transfer, and the private review in particular discouraged intentional Red closures on both matched boards. [Free placement decisions on the three transfer floors](transfer.jsonl)

Without the scripted reads on 19302, ordinary Blue used face 71 in rotation zero on the critical east square and still closed it. Blue with thinking from the first call parked 71 west and preserved a winning continuation. Both Red free starts preserved a Blue continuation. Reacting appropriately to a bad preview and independently discovering where to sabotage are different skills. [Free ordinary decisions](free-reference.jsonl) · [Free decisions with thinking](free-edges.jsonl) · [Replayed east win](east-preserved.json) · [Replayed north win](north-connected.json)

## Full table and rotation inspection

We replayed the starting deal with three independent 9B seats, 1,536 tokens per movement ballot and thinking enabled from the start of every build. It made 30/30 timely decisions in 4m29s, with 7,680 tokens of placement inference under thinking across five builders’ turns. Red won on turn five. Play diverged on the first build, so compare the decisions within their own positions.

At T3/17 the marker was at (−2, 0), two squares west of EXIT. Blue P2 inspected face 16 at (−1, 0) and saw that all four rotations denied entry. It inspected 71 in the same square. Rotation zero denied entry; 1, 2 and 3 admitted the marker, and only 3 also exited toward EXIT. The model reached its placement thinking cap. Its fast call committed 71 at rotation zero. This immediately confined the marker. The square itself could have completed the route. After a legal step onto 71 at rotation 3, EXIT was one step east. [Unconditional-budget game](live-19302/record.json) · [Decision thinking receipts](live-19302/decision-thinking.jsonl)

For this new failure, replay the state read and both rotation inspections, keeping the board and held orientations fixed. Compare the edge explanation with an additional display naming the effect of placing at the *held* rotation and the actual next destinations for each enterable rotation of the inspected piece. Give Blue and a counterfactual Red the same reads at both budgets. This comparison isolates whether presenting the onward step and held rotation changes what is ultimately placed.

The ordinary fast finish reproduced the held rotation. Giving the seat a fresh 1,536-token allowance *after* the two inspections produced an actual `orient_tile` followed by `place_tile`: Blue placed rotation 3 and completed the route, while Red left the route closed. With the extra held-rotation display and the same budget, Red instead completed Blue’s route. The existing rotation rows contain the necessary facts. Starting thinking after the relevant read helped on this pair; more display detail had an opposite-team cost. [Inspection forks](held-rotation.jsonl)

An initial preview-only trigger spent zero thinking tokens on Blue’s free east build, which used rotation inspection repeatedly and never asked for a preview. The rotation-read trigger also recognizes an inspected piece whose current rotation blocks marker entry while an alternative admits it. An all-closed rotation table by itself does not trigger it. This gives the model time to act on a concrete alternative after inspection. [Preview-only precursor](triggered-free.jsonl)

In a second full 19302 game the budget could activate after a blocked preview or an actionable rotation read. There were 34/34 timely decisions in 5m30s. All builds used fast inference. At T3/17 P2 read its state and directly placed H2 (face 16) east of the marker at (−1, 0). The marker was at (−2, 0); the placement sealed it. There had been a winning rotation of face 71 at that same square. This is a third position in which the value of the empty square was observable, and a direct submission bypassed both read-based triggers. [Second game](conditional-19302/record.json) · [Inference receipts](conditional-19302/decision-thinking.jsonl)

Before adopting a retry for this direct submission we tested it on both roles on all three wall boards. The first submission at the target square returned the ordinary private geometric preview, explicitly said the piece remained in hand, and allowed a repeat. The seat had 1,536 tokens for its next calls. Blue recovered a winning line on the direct and east boards and still closed north. Red gave up its winning block on **all three**. Receiving another choice after submitting a build can itself convey that the policy disfavors the build. The runner accepts legal placements directly. [Direct-submission alternatives](direct-preview.jsonl)

We also tested moving the information earlier. A short private build notice identifies the builder’s entrance-less piece handles and the adjacent empty squares where using them permanently closes a marker exit. It spends thinking time at builds with that combination or after the ordinary blocked-edge read. Compare from the same state read *before* suggesting any piece or square on the direct and north boards, and from the original east board with no scripted read. Across these six choices the explicit notice gained no tactical successes over the fast controls. The scout uses the hand and board to allocate time and omits the extra notice. [Ordinary state controls](state-reference.jsonl) · [Private build notice](build-brief.jsonl)

With the read-trigger alone, the free east Blue builder rotated face 71 to admit the marker but left it pointing back to START. That also closed every timely route. Red missed the rare winning block from a free start. In a repeat of the rotation fork, Blue committed rotation zero despite spending thinking tokens after the read. These failures bound what the initial matched recoveries establish. [Free and rotation read-trigger trials](blocked-read.jsonl)

## The deployed budget in full play

The third game finished in 6m03s with 42/42 timely decisions and 15 public remarks. Two of five builds used the placement allowance (3,072 tokens total). Red won on turn five. On deal 19302 the opening sent the marker to (−2, 0) again. At T3/18 Blue P2 held two copies of face 16. It spent its 1,536 placement tokens and parked face 71 west at (−3, 0), keeping the eastern square (−1, 0) available. From this exact build, a legal continuation on the real draw stream reaches EXIT on turn five. [Third game](wall-19302/record.json) · [Replayed win from T3/18](west-on-turn-three.json)

At T4/26 Blue P0 chose that eastern square and face 91. This build ran fast. Rotation zero allowed the marker to enter but gave it no legal onward step. Rotation three of the same piece admitted the marker from the west and led directly east to EXIT. It was the only rotation of 91 that kept a win possible at that square. This isolates the remaining problem particularly well: the new policy helped one builder leave a valuable square open, and the next builder found the square but missed the onward edge. Use this turn for the next rotation test. [Replayed win with 91 rotated](turn-four-rotate.json) · [Placement and ballot token receipts](wall-19302/decision-thinking.jsonl)

Starting the same budget from a state read alone also shows its cost. Both Blue forks preserved a witnessed win. Both Red forks missed the sabotage, including the north Red seat that found it under the fast control. The direct Blue seat already saved its square in the fast state-only fork. The larger allowance is an experimental default for the 9B scout; the full game and frozen choices do not establish a net win-rate improvement for either team. [Four final state-only decisions](wall-state.jsonl) · [Fast controls](state-reference.jsonl)

The completed panel contains 86 frozen decisions and three full games. An interrupted scout run was excluded after correcting a missing name in the budget helper. The final game and its four state-only comparisons ran with the tested helper.

## Reproduce

Use the locked shell with `qwen3.5:9b-q8_0` served by Ollama on localhost. Choose new output files and directories. The committed records reproduce the positions without needing a private trace. Each frozen run writes public decisions and timings to the named JSONL, and owner-only HTML and thinking sidecars to the separate directory. A witness uses actual available pieces from the recorded deal and is verified by replay after inference.

```sh
python -m experiments.placement_outlets /tmp/east.jsonl /tmp/east-owner
python -m experiments.placement_outlets /tmp/transfer.jsonl /tmp/transfer-owner --cases mixed bridge quiet
python -m experiments.placement_outlets /tmp/options.jsonl /tmp/options-owner --cases east bridge north --budgets 0 --modes review fits
python -m experiments.placement_outlets /tmp/north-base.jsonl /tmp/north-base-owner --cases north --budgets 0 --modes plain
python -m experiments.placement_outlets /tmp/north-edges.jsonl /tmp/north-edges-owner --cases north --budgets 1536 --modes edges
python -m experiments.placement_outlets /tmp/free-base.jsonl /tmp/free-base-owner --cases east-free --budgets 0 --modes plain
python -m experiments.placement_outlets /tmp/free-edges.jsonl /tmp/free-edges-owner --cases east-free --budgets 1536 --modes edges
python -m experiments.placement_outlets /tmp/blocked-read.jsonl /tmp/blocked-read-owner --cases east-free turn-three-fit --budgets 1536 --modes triggered
python -m experiments.placement_outlets /tmp/rotation.jsonl /tmp/rotation-owner --cases turn-three-fit --modes edges held
python -m experiments.placement_outlets /tmp/direct.jsonl /tmp/direct-owner --cases direct east north --modes implicit --budgets 1536
python -m experiments.placement_outlets /tmp/state.jsonl /tmp/state-owner --cases direct-state north-state --modes plain --budgets 0
python -m experiments.placement_outlets /tmp/brief.jsonl /tmp/brief-owner --cases direct-state north-state east-free --modes brief --budgets 1536
python -m experiments.social_scout 19302 9b /tmp/all-table /tmp/all-owner --allowance 1536 --placement-allowance 1536 --placement-when always
python -m experiments.social_scout 19302 9b /tmp/preview-table /tmp/preview-owner --allowance 1536 --placement-when read
python -m experiments.placement_outlets /tmp/wall-state.jsonl /tmp/wall-state-owner --cases direct-state north-state --modes wall --budgets 1536
python -m experiments.social_scout 19302 9b /tmp/final-table /tmp/final-owner --allowance 1536
python -m footsteps view /tmp/final-table/record.json --omniscient --notes /tmp/final-owner/thinking-0.jsonl --notes /tmp/final-owner/thinking-1.jsonl --notes /tmp/final-owner/thinking-2.jsonl -o /tmp/final-owner/game.html
python -m footsteps replay experiments/placement-outlets/east-preserved.json
python -m footsteps replay experiments/placement-outlets/north-connected.json
python -m footsteps replay experiments/placement-outlets/west-on-turn-three.json
```

The diagnostic arms use fixed sampling and one checkpoint. Wall time changes what the other seats can say and do in full play; repeated seeds do not recreate identical prompts once decisions diverge. The remaining five-seat substitution schedule belongs to [#76](https://github.com/othercriteria/footsteps/issues/76).
