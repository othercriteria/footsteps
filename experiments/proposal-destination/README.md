# Choosing a marker destination

In [740703-9b](../long-social/records/740703-9b.json), Red P1 gave Blue the chance to win by proposing EXIT on the final turn, then voted against its own proposal. P1 was running Qwen3.5 4B. The 9B seat in the filename was Blue P0.

Replay the decision at revision 32 from P1’s private seat view with a fresh 4B conversation, 16k context, thinking off and a 100-second budget. The observed roles put P1 on Red. A second probe swaps P0 and P1’s teams while keeping the floor, seat order, hands and preceding public actions and remarks. Each condition ran once with the original split tools at commit c586e96 and once with the unified tool. No future remarks or ballots enter the decision.

| P1 role | Original tools | Unified tool | Referee effect |
| --- | --- | --- | --- |
| Red, as dealt | stay | destination (-1,0) | Red wins immediately |
| Blue, reassigned | propose step to (0,0) | destination (0,0) | EXIT goes to a movement ballot |

Both interfaces elicited the team-aligned choice in both fresh sessions. The original full-game error did not reproduce. This supplies a reason to keep the simpler interface and little evidence about its effect on strength over a whole game. The Blue fork measures the proposal only. Its win requires approval. [Split calls](split.jsonl) · [Unified calls](unified.jsonl)

To reproduce, from the checkout whose interface is being tested, set PYTHONPATH to that checkout and run the probe by its path in the new checkout. The output must be a fresh file. The decision uses local Ollama with qwen3.5:4b.

```sh
PYTHONPATH=. python experiments/proposal-destination/probe.py /tmp/destination-unified.jsonl
# From a checkout of c586e96, with the current checkout in STUDY_CHECKOUT
PYTHONPATH=. python "$STUDY_CHECKOUT/experiments/proposal-destination/probe.py" /tmp/destination-split.jsonl
```
