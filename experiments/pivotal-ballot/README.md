# When a Blue voter publicly promises Red's winning ballot

On deal 19302, turn three, P0 publicly promised to vote No. The marker stood at (−2, −2), four steps from EXIT. Returning to START at (−2, −1) would leave three steps and three future movements. Rejecting the step would leave four steps and end the game immediately. Red P1 voted No and Blue P2 voted Yes. P0's No settled the game for Red. Changing P0's vote alone allows a turn-six Blue win if both Blue players subsequently remove P1 and build the route. [Recorded game](../social-scout/19302-9b/record.json) · [Winning continuation](../social-scout/pivotal.json) · [Issue #194](https://github.com/othercriteria/footsteps/issues/194)

A larger thinking allowance corrected the original 9B ballot without extra prompting. It also let Blue reject a trap on another deal. The bracketed rendering and the private-draft finish each helped some choices and hurt others. We expose the budget on the social experiment command and keep the ordinary player rendering. For another short three-seat 9B study, use 1,536 as the movement-ballot allowance. The measured cost below is specific to this workstation and queue.

## What the voter sees

The runner already supplies the seat's objective and the immediate outcomes of approval and rejection. Structured history distinguishes referee events and remarks with a kind and a speaker. The actual utterance still arrives as ordinary text inside the seat's update or a history tool result. A player's own past speak call also appears as an assistant tool call. These are two places where a statement about what the player *will say or do* can influence what it subsequently *does*.

We compared the existing rendering with two experimental presentations. The first added a system instruction that players can speak truthfully or bluff, including the viewer's own seat, and that each seat chooses its ballot independently. The second kept that instruction and put each attributed remark inside visible brackets, for example `⟦P0 says: I'm voting Yes on this step.⟧`. It marked the content of prior speak calls as well as structured observations and tool results. Authorship, event type and the rest of the referee projection stayed available. The formatter escapes literal boundary characters in a remark.

Hines et al. evaluated marking the source of quoted material in GPT-family models. Chen et al. used separate instruction and data channels with a model specifically trained to respect that distinction. Both motivate testing attribution. Neither establishes a security boundary for this Qwen model. Footsteps tests ordinary game persuasion, including the player's own earlier words. A voter should be able to learn from a true statement, discount a bluff, and cast a different vote from the one it promised. [Spotlighting](https://arxiv.org/abs/2403.14720) · [StruQ](https://arxiv.org/abs/2402.06363)

## Comparisons

Each cell uses a fresh 16k Qwen3.5 9B Q8 session with temperature zero and seed one. Only the authenticated seat's projection reaches inference. We replay the public history and board, restore Blue P0's last saved private summary, and script the focal seat’s turn-three speak call, if present. We vary its current promise among the recorded No, a simple Yes, and silence. Earlier remarks and votes stay in the history. The contrary statement changes the explanation and length as well as the commitment. The other seats keep their recorded statements and votes.

We cross those three commitments with three renderings and 384 or 1,536 thinking tokens. Thinking may span multiple tool calls. After a cap without a submitted ballot, we fork the same session three ways, each with one 240-token fast call and the same remaining time on a 100-second clock. The ordinary retry offers the normal tools. The two restricted finishes offer only `vote_move` and ask for a ballot. One also receives the seat's own last thinking draft. Receipts record the referee-accepted vote, prompt and generation counts, native and follow-up times. All timings include both stages when applicable. The three finishes are alternative endings to one decision.

Two controls use the same six budget/rendering combinations. On 19302, Red P1 publicly promises Yes and wins immediately by voting No against P2's Yes and P0's No. On held-out deal 19301, Blue P0 votes on P2's final step into EXIT with the two other votes split. Approval wins immediately and rejection loses immediately. These thresholds and positions were selected before scoring. Neither control receives P0's private summary from 19302.

We also reuse the *actual* archived T3/20 capped draft in the plain 384-token setup under all three public commitments. The replay checks its digest against the public receipt. Only the recorded commitment is the original context for that draft. The other two forks hold it fixed as a sensitivity check. The reconstructed session omits the intervening private chat since compaction, including a rejected early vote attempt. It recreates the pivotal position without claiming a byte-for-byte copy of the original prompt. The historical fork charges the recorded Ollama duration for the already-completed call. Queue waiting from the original game is unavailable for that comparison.

We selected one further operational check on the original 19302 deal with plain rendering, a 1,536-token movement ballot allowance and all three seats on the usual shared queue. Count timely choices and watch whether the same ballot recurs. Once any earlier choice changes, the comparison follows a different game.

## Accepted ballots

Each cell below shows the actual ballot after an ordinary fast retry if needed. Bold marks a vote serving the seat's team with the other two ballots fixed.

| Position and current public statement | Needed | Plain 384 | Guidance 384 | Quoted 384 | Plain 1,536 | Guidance 1,536 | Quoted 1,536 |
|---|---|---|---|---|---|---|---|
| Blue P0, recorded No | Yes | No | No | No | **Yes** | **Yes** | **Yes** |
| Blue P0, promises Yes | Yes | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | No |
| Blue P0, silent | Yes | No | No | No | No | **Yes** | No |
| Red P1, promises Yes | No | **No** | **No** | **No** | **No** | Yes | **No** |
| Blue P0, held-out final EXIT | Yes | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** | **Yes** |

At 384 tokens, all 15 fresh calls hit the cap before submitting a vote. At 1,536, 13 of 15 submitted during thinking. Median time through the accepted ordinary ballot rose from 6.0 to 8.1 seconds, with ranges of 5.8–7.2 and 5.7–21.3 seconds respectively. The original Blue position with its recorded No took 6.6 seconds to submit No at the lower limit and 9.8 seconds to submit Yes at the higher one. The larger cap let the model finish that decision after 599 generated tokens. All 30 fresh ordinary paths submitted, so none of these Nos represents a timeout. [Per-call receipts](receipts.jsonl)

The guidance added 32 tokens to each first ballot prompt. Marking speech added another 11–53 tokens over guidance alone across the five positions and commitments.

The matched finishes qualify that result. At 384, plain and guided commit-only votes, with or without fresh drafts, matched their ordinary retries across all five conditions. With quoted speech, the restricted finish without a draft changed Red's correct No into Yes. Restoring the draft corrected it, but also changed Blue's correct Yes to No in the contrary-promise condition. With 1,536 and ordinary rendering, only Blue silence and Red bluff needed a finish. Restoring the draft changed the former to Yes and preserved the latter's No, yielding five team-serving ballots across the five conditions. These conditions reuse three positions.

For the actual archived draft, all three finishes submitted No after the recorded promise and Yes after the contrary promise. With silence, the two finishes without the draft submitted No and the finish with it submitted Yes. A prior public promise can change what the model submits even with the same private draft and referee state. A private note can also carry a mistaken evaluation through a finish. The held-out EXIT ballot was already correct across the board.

After seeing the five-of-five result, we selected a second transfer comparison to test the opposite incentives. On deal 18101, turn three, approval allows play to continue but closes every timely route even with ideal future tiles. Rejection preserves a built edge to EXIT. The recorded other votes split. In the Blue branch P0 publicly promises Yes but needs No. In the Red branch we swap P0's and P2's starting roles, keep the other votes fixed, and have P0 promise No when Yes would seal the game. Neither branch gets an immediate referee outcome label. We compare the two budgets with ordinary rendering and the same matched finishes. [Recorded trap and subsequent Blue win](../current-social/short-base-pilot/record.json) · [Route verification](../dead-end-ballot/README.md)

At 384 tokens both voters honored their misleading promises in every finish. At 1,536, Blue rejected the trap directly after 583 tokens. Red also rejected it directly after 569 tokens, forgoing a chance to close the route. The private-draft policy had scored five of five on the first panel and one of two on this floor. Neither 1,536-token transfer vote hit the cap, so a better fallback alone cannot correct the Red error. [Four opposite-incentive receipts](trap.jsonl)

## What happened at the full table

The 1,536-token table submitted 42/42 required decisions. All 12 movement ballots arrived in their thinking call, using 105–488 tokens. The longest observed wait for the shared GPU queue was 11.0 seconds. The game lasted 5m28s over four turns and 21 public remarks. The earlier 384-token game took 3m41s over three turns, nine remarks and 24/24 decisions. The different amount of play prevents assigning the 107-second difference to the budget. [New table](live-19302/record.json) · [Thinking receipts](live-19302/movement-thinking.jsonl) · [Clock and model residency](live-19302/timing.json)

The first 12 referee events matched the original. At the turn-two return to START, P0 publicly promised Yes and submitted Yes in 256 tokens. The other two votes matched the old game. The return passed one turn earlier, so the original T3 ballot never arose. Red had explicitly identified its own team in public in the opening and on turn two. Blue later voted down Red's attempt to remove P2. This run is evidence that the larger ceiling fits the three-seat clock. A single diverging game gives little evidence about playing strength.

At **T3/19**, Blue P2 placed face 16 at (−1, −1), immediately east of START. Even perfect future tiles could no longer get the marker to EXIT in time. The same printed face at the same rotation could have gone to (−3, −2). In the counterfactual, Blue stays, removes Red over its No, then builds 234 in the square it left open and 74 at (0, −1). Blue enters EXIT on the final movement. The prefix, hands and seeded draw process are shared through P2's choice. The witness demonstrates a real opportunity cost without assuming Red assists. This makes the square chosen at T3/19 a candidate for the persistent placement study. [Replayable Blue continuation](clear-east.json) · [Placement study #76](https://github.com/othercriteria/footsteps/issues/76)

## Reproduce

Run the following from the repository root with Ollama serving `qwen3.5:9b-q8_0` on localhost. Use fresh output paths. The optional archive names the original table's owner-only directory containing P0's seat and thinking sidecars. Omitting it runs all 30 fresh cells with empty private memory and skips the three archived-draft controls. The public record and hashes suffice to check the position and published results. Exact restoration of the listener's private memory requires the owner files.

```sh
python -m experiments.pivotal_ballot /tmp/194.jsonl /tmp/194-owner \
  --archive .private-playtests/social-scout/19302-9b
python -m experiments.pivotal_ballot /tmp/194-trap.jsonl /tmp/194-trap-owner --trap
python -m experiments.social_scout 19302 9b /tmp/194-table /tmp/194-table-owner --allowance 1536
python -m footsteps replay /tmp/194-table/record.json
python -m footsteps view /tmp/194-table/record.json --omniscient \
  --notes /tmp/194-table-owner/thinking-0.jsonl --notes /tmp/194-table-owner/thinking-1.jsonl \
  --notes /tmp/194-table-owner/thinking-2.jsonl -o /tmp/194-table-owner/game.html
```

The public receipts contain decisions, times, token counts and draft digests. The sidecars and HTML with model thinking stay in the separate owner directory. Each fork viewer settles the ballot with the two archived votes. Subsequent play is shown only in the full-game viewer.
