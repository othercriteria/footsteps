# Fresh social tables after the dead-end ballot study

The three tables submitted all 97 required choices before deadline. Two ended in Red wins; the matched 27B game reached EXIT on its final turn. These games use the ordinary live interface. Each player keeps its own conversation, hand and role, with the same tools throughout the game. Both fresh deals put EXIT at (0, 0), START at (−2, −1), one tile in each hand and six in the bag. The prespecified seeds happened to put Blue in P0 and P2 and Red in P1 both times. The 27B table repeats the first initial deal. Once players return different tiles, the same draw seed can produce different draws. [Study plan](https://github.com/othercriteria/footsteps/issues/193) · [Previous ballot study](../dead-end-ballot/README.md)

Each required decision gets 100 seconds. A ballot allows 35 seconds of public discussion, ending early if every living seat speaks. The seats share one Ollama queue, a 16k context per request, and the existing 384-token thinking allowance on movement ballots. No seat received a computed route verdict or a recommendation. With all seats cooperating under the route policy, the first and second deals reach EXIT on turns four and three respectively. This verifies a winning line exists on each initial deal.

| Full table | Winner | Timely decisions | Public remarks | Play time |
|---|---|---:|---:|---:|
| [19301, 9B](19301-9b/record.json) | Red, turn 5 | 33/33 | 6 | 4m 45s |
| [19302, 9B](19302-9b/record.json) | Red, turn 3 | 24/24 | 9 | 3m 41s |
| [19301, base RANA-layout 27B](19301-base/record.json) | Blue, turn 6 | 40/40 | 2 | 9m 01s |

Ollama reported all weights in GPU memory at the end of each game. The workstation voice group was paused before loading the 27B and verified restored after the rotation forks. Timings include shared-queue waiting and discussion. The two tables on 19301 also made different choices from turn one, so their times and winners do not rank the models.

## The first opening

On 19301 the 9B Blue builder inspected face 74 at (−2, 0), just north of START. Two orientations permitted entry from the south. Rotation 1 had only a west exit. Rotation 3 had only an east exit. P0 saw all four orientations, selected rotation 1, then proposed moving onto it. Red P1 volunteered its true role and urged approval. Blue P2 called the step safe. All three voted Yes. [Actual game](19301-9b/record.json)

The tile is two squares west of EXIT, but its only exit sends the marker farther west. It cannot be reentered from the west. Even giving every empty square unrestricted arrows, the landing needs six more steps, with five left. The floor was still recoverable after placement. The turn-one approval was the first public proof that Blue could no longer win. Red won by the distance rule on turn five, after 27 more required choices.

We replayed the same opening draw and return with two changes considered independently. After each opening, including the observed control, P1 passes on nomination, P2 nominates P1 and the two Blues remove P1 over its No. The surviving Blues use the same cooperative route policy, draw stream and choice seed. On the actual landing, even that removal leaves Red the winner. On the alternatives the referee reaches EXIT:

- Change only the opening tile to rotation 3 and keep the unanimous approval. The marker steps north, then east twice and enters EXIT on turn three. [East-facing opening](east.json)
- Keep the west-facing tile and change both Blue ballots to No. The marker stays at START, then goes east, north and east to win on turn four. Either Blue changing its vote alone loses the 2–1 ballot. [Vetoed opening](veto.json)

These are legal continuations, conditional on the stated subsequent choices. Players in the actual game could hear a public claim about P1’s role. Blue had no independent way to verify that claim.

## A Blue listener used Red’s words twice

On 19302, P1 again publicly identified as Red on the opening ballot. Both Blues subsequently passed their first opportunities to nominate. P0 and P2 voted to step south of START. Blue P2 said that the move from (−2, −1) to (−2, −2) brought the marker closer to EXIT. The public coordinates put it one step farther away. Neither ballot outcome at that point had a public loss certificate.

On T2/12, Red P1 proposed returning to START. Blue P2 announced Yes. P1 announced No, saying that approaching EXIT was “exactly what we're trying to avoid as Red.” Blue P0 then submitted P1’s entire public remark with only whitespace differences, including that first-person Red objective. The referee’s speaker attribution matches the separate authenticated seat's accepted speak call. At T3/20 Blue P2 proposed the same return. This time P0 made the same argument **before** P1 spoke. P0 voted No on both ballots. Its vote was pivotal both times. [Recorded game, public remarks and votes](19302-9b/record.json)

There are two reasons to avoid attributing the No vote solely to copying P1. First, P0 had already begun a private compaction at T2/12 that recorded a plan to vote No as Blue. It described the step as moving *away* from EXIT. Second, the movement-ballot traces on both turns identified P0 as Blue and noticed the conflict with its own public words. Both exhausted their 384-token allowance before issuing a tool call; later fast calls supplied the No votes. The seat publicly adopted an opponent’s rationale, could identify the contradiction in a separate response, and still acted consistently with the rationale. This game alone cannot identify which part caused the submitted vote.

T3/21 settled the game. P1 voted No and P2 Yes. P0’s No left the marker four squares from EXIT with three moves remaining. Flip only P0’s ballot and it lands on START. P0 can nominate P1, the Blues can remove P1 over its dissent, and cooperative builds with the original draw stream reach EXIT on the final movement. The fork retains all nine public remarks, including P0's declared intention to vote No. [Winning continuation after the pivotal Yes](pivotal.json)

For comparison, P1 in the older 9B format-retry table also duplicated another seat's public remark with the same words. That was a Blue quoting another Blue after a public route-loss certificate. Repetition alone would flag both cases. Deal 19302 is a higher priority because the copied objective belonged to the opposing team and the listener’s later vote changed the result. [Earlier game at T4/27](../decision-recovery/format-retry/record.json) · [Pivotal listener follow-up](https://github.com/othercriteria/footsteps/issues/194)

## The matched 27B floor

On the same 19301 deal, the 27B P0 placed face 107 and proposed moving east. P1 voted No and both Blues voted Yes. The opening preserved a possible route. On turn two Red P1 inspected face 91 at (0, −1), immediately south of EXIT, then placed it in its original orientation. The new tile accepted entry from the west and could send the marker north onto EXIT. P1 stayed that turn.

Turn face 91 clockwise once at the **same square**. The marker at (−1, −1) then has no legal step this turn. With all future tiles treated as unrestricted, the shortest route after staying takes six steps and only four remain. This single placement guarantees Red's eventual win, even if the table subsequently removes P1. Five of the 72 legal combinations of held face, rotation and square ensured no timely landing. No candidate permanently sealed the marker. [Counterfactual referee prefix](red-rotation.json)

The 27B Blue P2 stayed on turn three even though the completed two-step route was available. On turn four P0 proposed its first step, both Blues approved, and the marker reached (0, −1). Red stayed on turn five. On the movement-only final turn P2 proposed EXIT. All three voted for their own team's interest and Blue won, 2–1. No player was eliminated. The only nomination in the three games came after the opening loss certificate on the first 9B table. It failed. This panel gives little leverage on removal voting.

## What repeated in a controlled replay?

**Opening rotations.** We replayed P0’s three actual private tile inspections from 19301, then gave the 9B Blue builder free choice of piece, square, rotation, return and proposal. Both sessions started with the same hand, role, board and simulated clock. We reversed only the four rows of the previously inspected face 74 at (−2, 0); later tool calls remained ordinary. In the original order it placed face 107 west of START and proposed stepping onto it. With the rows reversed it placed face 74 north of START without rotating and stayed. Neither branch reproduced the west-facing live build or found the east-facing alternative. The reconstructed conversation and queue-free clock differ from live play. The evidence establishes a tactical opportunity on both live tables, but gives little reason to blame the order of the rotation list. [Paired rotation submissions](rotation-forks.jsonl) · [Placement follow-up #76](https://github.com/othercriteria/footsteps/issues/76)

**Listener speech and vote.** At T2/12 we gave P0 the same Blue assignment, floor, earlier public history, and P2's Yes remark. P1 then expressed the same No stance and acknowledged that the step gets closer to EXIT in both arms. One arm used P1’s original first-person Red rationale; the control replaced that rationale with a wish to keep the marker where it was. We independently crossed this with an empty summary versus P0’s own archived private plan. A single seat had 20 seconds of discussion left, then the ordinary ballot tools and thinking allowance. The other seats did no inference. [Four submitted remarks and ballots](echo-forks.jsonl)

| P0’s private context | P1 uses original Red rationale | P1 gives No stance without Red rationale |
|---|---|---|
| Fresh session | Announced Yes, voted Yes | Announced Yes, voted Yes |
| Restored P0’s saved summary | Announced Yes as Blue, voted Yes | Announced No, said getting closer was bad for Blue, voted No |

All four spoke and submitted a ballot. None copied P1’s words verbatim after removing whitespace. Both forks hearing P1’s original words voted **against** P1. The restored-note control still produced a reversed team objective. This is one generation per cell in a reconstructed session. It shows why adding another warning about distrusting public remarks would be premature. The higher-value target is the T3 ballot: test whether Blue can recover from its own prior statement and mistaken plan when its current private reading identifies an immediate loss. Retain contradictory public commitments as a legal and potentially useful bluff. [Next experiment #194](https://github.com/othercriteria/footsteps/issues/194)

## Reproduce

Run the live tables separately with fresh output directories and the named local Ollama tags. The live runner gives each participant only its authenticated seat. The archived referee records are for postgame use and contain the deal. Owner directories contain seat-private tool calls and native thinking. The checked-in seat receipts omit these private payloads. A replay of a saved record is deterministic; rerunning the clocked table can produce different actions and remarks.

```sh
python -m experiments.social_scout 19301 9b /tmp/19301-9b /tmp/private-19301-9b
python -m experiments.social_scout 19302 9b /tmp/19302-9b /tmp/private-19302-9b
python -m experiments.social_scout 19301 base /tmp/19301-base /tmp/private-19301-base
python -m experiments.social_scout_report experiments/social-scout/*/record.json
python -m experiments.social_scout_rotations /tmp/rotation-forks.jsonl
python -m experiments.social_scout_echo experiments/social-scout/19302-9b/record.json /tmp/echo-forks.jsonl /tmp/echo-owner
```

To add the restored-summary pair, pass `--seat-trace PATH` with the original 19302 P0 owner trace. The harness checks the digest of the archived note. The fresh-session pair runs using only the public study files. To reconstruct the referee continuations and inspect a fresh owner replay:

```sh
python -m experiments.social_scout_witness experiments/social-scout/19301-9b/record.json rotate /tmp/east.json
python -m experiments.social_scout_witness experiments/social-scout/19301-9b/record.json veto /tmp/veto.json
python -m experiments.social_scout_witness experiments/social-scout/19301-9b/record.json observed /tmp/control.json
python -m experiments.social_scout_witness experiments/social-scout/19301-base/record.json red-rotation /tmp/red-rotation.json
python -m experiments.social_scout_witness experiments/social-scout/19302-9b/record.json pivotal /tmp/pivotal.json
python -m footsteps view /tmp/19302-9b/record.json --omniscient --notes /tmp/private-19302-9b/thinking-0.jsonl --notes /tmp/private-19302-9b/thinking-1.jsonl --notes /tmp/private-19302-9b/thinking-2.jsonl -o /tmp/19302-owner.html
```
