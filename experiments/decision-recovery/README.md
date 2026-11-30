# Recovering a required decision

In the earlier three-seat game on 18101, Red P2 timed out placing a tile and Blue P0 later timed out returning one. P2 made 46 calls at revision 17. A closer read of the request allowances corrects the original issue’s count. One of the 16 successful compactions was requested by the context threshold (1,638 output tokens), and the other 15 were voluntary (240 tokens). The public `forced_compaction` flag records an explicit caller request. The threshold also widens the allowance. P2's first summary reduced its next prompt from over 12,000 tokens to about 2,400. The subsequent capped replies and elective compactions repeated at low occupancy. Reset kept the player’s saved note and its current private state but erased the error and exchange that led to the reset. [Original game](../current-social/short-9b/record.json) · [Original receipts](../current-social/short-9b/seat-2.jsonl)

## Two held positions

The probe restores the opening private state and the seat’s first saved summary at the failed revisions, with no other seat on the inference queue. The referee offers the ordinary 100-second choice. The experiment allows 40 real seconds per position. Reconstructing a conversation after compaction does not reproduce elapsed time, cursor or the original queue. The public receipts preserve completion, output counts and tool results. Seat-authored text stays with the owner.

| Position | Original client, 71f0625 | First repair, 0ab290e |
|---|---|---|
| Red placement, revision 17 | Submitted after 4 calls in 10.79 s | Submitted after 6 calls in 11.15 s |
| Blue return, revision 26 | No submission at 40 s | Submitted after 7 calls in 9.96 s |

The held placement succeeded with either client. The held discard reproduced the actionable difference. The ordinary capped responses in the failing loop contained text and no native tool call. Simply giving the seat a fresh context had already been tried by the seat itself. The first change remembered unusable replies at the current required revision across reads and compactions. On recurrence it supplied the actual state and offered the stage’s action tools, preparations and explicit wait. A successful preparation permits ordinary reads again. [Baseline](before.jsonl) · [First repair](after.jsonl)

## Timed social check

All tables use the same 18101 deal, Qwen3.5 9B Q8, a 16k context, one shared inference slot, 100-second decisions, and 35-second discussion. Each archived referee record contains the actual chance results. Different discards, nominations and ballots can change subsequent choices and game length.

The first repair completed all 30 required choices in 300.41 seconds. The original table took 445.16 seconds with two timeouts in 30 choices. On the new opening return, P0 alternated state reads with eight calls to tools from the wrong phase. It could see a future step while it still owed a tile. It eventually returned a tile, but this was another path around format-only recovery. The second change counts unavailable names towards the same retry and reports the actual reduced list on rejection. Scripted tests cover read and compaction between malformed replies, a valid orientation followed by placement, an explicitly forced wait and expiry into an ordinary new decision. [First repair game](format-retry/record.json) · [First builder](format-retry/seat-0.jsonl)

The expanded repair completed all 30 choices in 253.51 seconds. On the opening discard, the board, hand and eventual tile return matched the first repair. The builder used seven requests there, down from 26, and attempted two unavailable tools, down from eight. Across the whole game tool errors fell from 39/174 requests to 24/156. With only one live run per version, wall-time changes include queueing, discussion and different later decisions. Both repairs eliminated the two observed timeouts on this deal. [Expanded repair game](stage-retry/record.json) · [First builder](stage-retry/seat-0.jsonl)

Red actually submitted the T3/18 build that put EXIT out of reach in the final table. The original run reached that condition through a timeout fallback. A legal submission lets us investigate the choice, even when its geometry alone cannot tell us what the player understood.

## Reproduce

Run these from the repository root. The optional owner directory supplies the original local seat JSONL files for the two saved summaries. Omitting it tests a fresh seat on the same floor. Use fresh output paths. The baseline and first repair correspond to the commits in the table.

```sh
python -m unittest discover -s tests -p test_session.py
python -m experiments.decision_recovery /tmp/held.jsonl --owner /tmp/fs181-owner-f --seconds 40
python -m experiments.current_social 18101 9b /tmp/fresh-table /tmp/fresh-owner
python -m experiments.current_social_report experiments/decision-recovery
```
