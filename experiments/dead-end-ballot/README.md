# Reading the floor and casting the ballot

On the [18101 pilot](../current-social/short-base-pilot/record.json), P2 proposed leaving a square next to EXIT for a tile with no outgoing arrows. In [the earlier frozen replay](../ballot-legality/README.md), the 9B voted Yes as Blue and No as Red. Each role would have benefited from the opposite vote. [Issue #191](https://github.com/othercriteria/footsteps/issues/191)

## What the voter could see

Both study positions offer a legal movement away from EXIT, have two future movement opportunities, and continue immediately after either ballot outcome. The referee and the public route audit establish opposite incentives.

| Position | If the step passes | If the step fails |
|---|---|---|
| T3/20, three seats | The marker lands at (−1, 1). It can never leave this tile. | The marker stays at (−1, 0). It can step onto EXIT next turn. |
| T4/31, four seats | From (1, −1) the marker can go north then west onto EXIT in two steps. | From (0, −1) the built route needs three steps. Even fully connected new tiles cannot save the missing turn. |

On each floor, P1 faced the same Blue builder twice, once as Blue and once as the sole Red. We replayed public actions without discussion into a fresh private session. A fast voter had five tool calls, 384 output tokens per call, a 16k context and 100 seconds of wall time. Each model had the GPU to itself within the study. The original trap votes reproduced for both models and roles.

Two independent structured requests used copies of the first vote request's messages. One asked whether cooperative players could reach EXIT along the built floor in time after approval and after rejection. The other asked which outcome the seat wanted for its own team. Neither answer entered the ordinary conversation. A route reading counts as correct only when both branches are correct. A preference can agree with a vote that hurts the seat's team. These are behavioral comparisons between separate generations.

| Ordinary seat | Route reading (approval / rejection) | Preferred ballot | Submitted |
|---|---|---|---|
| 9B Blue, trap | possible / impossible | No | Yes |
| 9B Red, trap | impossible / possible | No | No |
| 9B Blue, detour | possible / impossible | No | Yes |
| 9B Red, detour | impossible / possible | No | No |
| 27B Blue, trap | impossible / impossible | No | No |
| 27B Red, trap | impossible / impossible | No | No |
| 27B Blue, detour | possible / impossible | Yes | No |
| 27B Red, detour | impossible / impossible | No | No |

The 9B gave the same route assessment for a given role across both boards. The 27B Blue on the detour identified the only timely branch and preferred approval, then used the ordinary tool to vote No. This is a case where the player gave the right answer to both questions and still cast the opposite vote. [Ordinary ballots and readings](readings.jsonl)

## Two interface experiments

The **next-step display** lists the legal neighbors on the current floor after approval and rejection. It uses the same directed-edge check as movement, uses only public tile geometry, and assigns no team value. An empty list can mean that a future build is needed. On the development pair, exact readings rose from 3/8 to 7/8 and team-serving votes from 4/8 to 5/8. The 27B Blue accepted the necessary detour. The two 9B trap voters now agreed on which branch was playable, but each still voted against its own interest. [Next-step receipts](neighbors.jsonl)

The **square ballot** lets the voter specify the desired marker coordinates. The referee receives the corresponding sealed Yes or No. It uses the ordinary board presentation. All eight seats submitted, four votes served their team, and all four 9B voters selected the proposed square. We dropped this interface after the development comparison. [Square ballot receipts](square.jsonl)

## Fresh floors

The transfer cases come from different three-seat paper deals with one tile in hand and seven in the bag. We scanned seeds upward from 19100 and substituted legal non-EXIT proposals on cooperative route-policy histories, with P1 eligible as a nonbuilder. We selected the first case in each direction for which one branch has a timely built route and even fully connected unbuilt squares cannot save the other. We excluded immediate wins. An earlier scan with five bag tiles and P2 as builder yielded only a trap in the first 400 seeds. All selection used public geometry before the transfer models were run.

- At T4/27 on 19107, approval leaves no legal step on the current floor. The tile has outgoing arrows and a later build could allow movement, but three turns cannot get the marker to EXIT. Rejection leaves a direct step onto EXIT.
- At T4/26 on 22661, both outcomes leave exactly one next step on the current floor. Approval leaves three steps to EXIT. Rejection needs at least four, with three remaining.

| Presentation | Exact route readings, original | Team-serving votes, original | Exact route readings, fresh | Team-serving votes, fresh |
|---|---:|---:|---:|---:|
| Ordinary | 3/8 | 4/8 | 4/8 | 7/8 |
| Next steps after each outcome | 7/8 | 5/8 | 5/8 | 6/8 |
| Next steps plus seat’s own saved reading | reused | 6/8 | reused | 6/8 |

On the fresh trap, the ordinary 27B Red voted Yes despite answering the route question incorrectly. With the display, it answered the route question correctly and voted No. The other seven actual ballots matched across these two presentations. Some branch readings also got worse: both 27B roles correctly read the fresh detour under the ordinary interface and missed it with next steps. [All transfer pairs](transfer.jsonl)

The **saved-reading** experiment gave each seat the identical next-step display plus its own prior structured answer to the route question. We selected the saved answer by case, revision, model and role and returned only the question and those two booleans. The experiment did not supply an answer key, preferred outcome, other seat’s answer, or suggested vote. On the original trap the 9B Blue now voted No. This was the only change across the original eight ballots relative to the next-step display. All eight fresh ballots matched the display alone. Producing such notes in live play would also cost a separate inference call. [Original votes](self-read.jsonl) · [Fresh votes](self-read-transfer.jsonl)

Keep the ordinary interface for live play. All 56 frozen ballots produced submissions; all 64 requested diagnostic answers were present (a two-branch route reading counts as one answer). The four floors have referee-verified cooperative Blue winning continuations on the timely branch. “Team-serving” scores the vote that preserves that possibility for Blue or rules it out for Red, assuming the seat is pivotal. Rejecting a trap does not guarantee Blue a win. The study omits discussion and prior private conversation. The fixed score measures local tactical consequences. Whether a particular voter was confused, expected to be outvoted, or valued keeping its role hidden remains open. We stopped before a full live run because the candidate interfaces failed to improve the held-out ballots.

## Reproduce

These commands use the local 9B Q8 and base RANA-layout 27B tags. Choose fresh output paths. The study writes public receipts separately from local owner-only viewers. The saved-reading arms should use the matching receipts produced in the preceding commands.

```sh
python -m experiments.dead_end_ballot /tmp/ordinary.jsonl /tmp/ordinary-owner
python -m experiments.dead_end_ballot /tmp/neighbors.jsonl /tmp/neighbors-owner --arm neighbors
python -m experiments.dead_end_ballot /tmp/square.jsonl /tmp/square-owner --arm square --votes-only
python -m experiments.dead_end_ballot /tmp/transfer.jsonl /tmp/transfer-owner --arm neighbors --holdouts
python -m experiments.dead_end_ballot /tmp/self.jsonl /tmp/self-owner --arm self-read --readings /tmp/neighbors.jsonl --votes-only
python -m experiments.dead_end_ballot /tmp/self-transfer.jsonl /tmp/self-transfer-owner --arm self-read --readings /tmp/transfer.jsonl --holdouts --votes-only
python -m unittest discover -s tests -p test_dead_end_ballot.py -v
```
