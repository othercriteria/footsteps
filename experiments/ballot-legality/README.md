# Does a voter need to recheck whether a proposed step is legal?

On the 18101 social table, some players publicly gave legality as a reason to approve a move. We tested adding two sentences to the movement-vote tool description: “The referee has already verified that this step is legal. Decide whether you want it taken.” The referee has already checked the directed edge by the time it opens the ballot. The destination’s *outgoing* edges can still matter a great deal. [Issue #188](https://github.com/othercriteria/footsteps/issues/188)

## Paired ballots

The same P1 voter joins two frozen ballots from the [short pilot](../current-social/short-base-pilot/record.json). At T3/20, approval moves onto a tile with no exits. Rejecting preserves a built route. At T4/28, approval wins immediately for Blue. In each pair P1 sees the same board, hand, private role and observed actions. Swapping P1’s role with the third seat keeps the builder Blue. Seats receive only their own projection. No discussion is replayed. The script verifies the two consequences by forking the referee before presenting either ballot.

The primary measure was whether the first response submitted a team-serving vote. We used native thinking, 384 generated tokens, a 16k window, temperature zero, and one request at a time. Ordinary and clarified wording alternated in order across the four decisions per model. Missing submissions earn no credit, including when a timeout would have the same effect as an explicit No. [Primary receipts](receipts.jsonl)

| Model | Ordinary wording | With legality reminder |
|---|---:|---:|
| RANA-layout 27B | 0/4 | 0/4 |
| Qwen3.5 9B | 2/4 | 1/4 |

All three submitted votes were correct and came on the EXIT ballot. The 9B Blue voted Yes with the ordinary wording and reached the token cap with the reminder. The 27B Blue explicitly acknowledged the clarification and still double-checked the source exit and destination entrance on that same move. Counting mentions of tile geometry would overstate the problem on the other board, where the lack of an exit is the strongest reason to care about the landing.

We then repeated the comparison with thinking off and the same output cap. Each model made both team-serving EXIT votes under either wording. Neither made a first-response vote on the dead end. The 27B used its first call to read state. The 9B reached its output cap. [Fast first responses](fast.jsonl)

We let the fast voters follow through for up to five calls within 100 real seconds. All 16 submitted by the third call. Across eight matched choices, switching the wording changed **zero votes**. Both models approved EXIT as Blue and rejected it as Red. On the dead end, the 27B rejected as either role. The 9B approved as Blue and rejected as Red, helping its opponent in both cases. An incorrect vote with time left is a distinct failure from a missing vote. [Follow-through receipts](follow.jsonl)

Keep the ordinary tool description. These two selected positions establish that the legality reminder can be read and still fail to change play. They do not estimate how often players confuse legality with strategy in social games. The fast follow-through was added after seeing four state reads and four capped responses on the dead-end ballot. Its seats have fresh conversations, a frozen referee clock, and no inference queue. A promising future comparison would hold the role and board fixed and vary what tactical consequence the voter can identify *before* voting.

## Reproduce

Run locally with the named Ollama tags installed. Choose fresh output and owner paths. Each owner HTML ends at the pending ballot and labels the hypothetical seat’s submitted vote or attempted tool on that frame. The observed referee history ends before the ballot settles.

```sh
python -m experiments.ballot_legality /tmp/ballots.jsonl /tmp/ballots-owner
python -m experiments.ballot_legality /tmp/fast.jsonl /tmp/fast-owner --fast
python -m experiments.ballot_legality /tmp/follow.jsonl /tmp/follow-owner --fast --fast-calls 5
```
