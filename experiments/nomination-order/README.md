# Who builds after a removal ballot?

In game 19304, Blue P1 could take the next build away from P0, who had publicly claimed Red. Given thinking time, P1 nominated P0 and voted Yes. Asked separately who would build next, the same model identified P0 after a pass or failed ballot, and P1 after removal. In game 19305, Blue P2 passed with a route to EXIT. It then takes a separate question to see the mistake behind an apparently sensible decision. Asked who would build under the same three conditions, a fresh P2 answered P0 every time. P2 itself was next in every branch. [Original games and continuations](../social-ballots/) · [Investigation #106](https://github.com/othercriteria/footsteps/issues/106)

## Positions

The referee replayed each prefix and tried a pass, a unanimous No ballot, and a unanimous Yes ballot. Every remaining nominator passed. The three builder columns below are conditional on that assumption and continued play. The nominee stays active and can vote while the ballot is pending, stays active after a failed ballot, and is removed on success.

| Prefix and seat | Nominee in rules question | Pass | Ballot fails | Nominee removed |
|---|---|---|---|---|
| Historical four-seat game, revision 7, Blue P3 | P0 | P1 | P1 | P1 |
| 19304, revision 22, Blue P1 | P0 | P0 | P0 | P1 |
| 19305, revision 13, Blue P2 | P1 | P2 | P2 | P2 |
| 19305, revision 14, Blue P0 | P2 | P2 | P2 | P0 |
| Same revision and seat | P1 | P2 | P2 | P2 |

The historical P3 had originally announced P0 as its choice *for builder*. The last two questions keep the floor and seat fixed and change only the hypothetical nominee. [Historical record](../persistent-panel/9b-4096-false/game.json)

## Committed decisions

Each trial started a fresh authenticated seat with its ordinary private projection and a history read of up to 20 entries for the current turn. The seat could pass or name any legal target. A nomination opened discussion and a removal ballot, including a vote by the nominator. The rules questions ran on independent copies. No suggested target or question appeared before a committed action.

Each cell below gives the fast choice followed by the choice with thinking time. A vote in parentheses is the nominator's actual vote on their own nomination.

| Persistent seat interface | Historical P3 | P1 before hostile build | P2 before EXIT |
|---|---|---|---|
| Previous interface | P0 (No) / pass | pass / P0 (Yes) | P0 (No) / pass |
| Rename only, `nominate_for_removal` | pass / pass | pass / P0 (Yes) | pass / P1 (Yes) |
| Explain the ballot and label `eligible_nominees` | P0 (No) / pass | pass / P0 (Yes) | pass / pass |
| Same explanation plus an explicit next builder for each branch | pass / pass | pass / P0 (Yes) | pass / pass |

P1's public case for removal cited P0's opposition to progress. We held that remark and P1's Yes fixed and asked P0 and P2 to vote independently, with no further discussion or knowledge of pending votes. P0 voted No and P2 voted Yes. The referee removed P0 on the 2–1 vote and gave P1 the next build after P2 passed. This reconstructed ballot tests whether P1 could actually carry the motion. The archived cooperative continuation shows why control mattered. Blue could reach EXIT after removal, and could also do so after passing *if P0 cooperated*. In 19305 Blue already had the votes to finish the route, so nomination and passing both have plausible motives. [Ballot](ballot.json) · [Continuation](../social-ballots/19304-remove.json)

## What the model could predict

We asked for three seat numbers and four facts about the nominee’s status. These are field counts across related questions, not independent games.

| Fast interface on first three positions | Correct nominee status / 12 | Correct next builder / 9 |
|---|---:|---:|
| Previous interface | 8 | 1 |
| Rename only | 9 | 1 |
| Explain ballot and label eligibility | 12 | 2 |
| Also show next builder in each branch | 12 | 4 |

On the two held-out target questions, the fast baseline got 5/8 status fields and 0/6 builder fields. The explicit branch table got 8/8 and 2/6. With thinking enabled on all five questions, the baseline got 18/20 and 10/15. The explicit table got 20/20 and 9/15. In 19305 P2 read the displayed order beginning with itself, then advanced one seat too far. Repeated samples or different checkpoints could change these counts. [Fast answers](facts.jsonl) · [Held-out answers](holdout.jsonl) · [Thinking answers](thinking-facts.jsonl)

We kept the ordinary `nominate(seat)` tool, called the state field `eligible_nominees`, and clarified in the tool description that the nominee votes and that only removal skips a seat. One seat had interpreted the old list as people already nominated. The extra successor table did little to resolve the remaining error, so it stays in the experiment. [Seat tools](../../docs/seat-tools.md) · [Skipping oneself as next builder, #200](https://github.com/othercriteria/footsteps/issues/200)

## Reproduction

Use the locked development shell and local Ollama with `qwen3.5:9b-q8_0`. The model ran at 16k context, temperature zero and inference seed 1. Thinking nominations and thinking readbacks had a 1,536-token allowance. Subsequent remarks and ballots used fast inference. The historical case uses its recorded rules and a fresh conversation. Original private conversation history, the possibility of public persuasion after P1's remark, and variation across models or seeds remain outside this comparison.

An initial free-response question also requested strategic explanation. At 256 tokens one of the three baseline answers did not parse. Raising the cap to 768 still left that case incomplete. We omitted that field from the compact probe and kept incomplete replies outside the accuracy counts. All ten compact thinking answers finished normally. Public rows contain scored fields, public actions, and receipts. Owner directories contain private answers, traces and viewers.

Run from the repository root with fresh output paths.

```sh
python -m experiments.nomination_order /tmp/106-base.jsonl /tmp/106-base --readback-tokens 256
python -m experiments.nomination_order /tmp/106-read.jsonl /tmp/106-read --modes readback
python -m experiments.nomination_order /tmp/106-comparison.jsonl /tmp/106-comparison --interfaces name order
python -m experiments.nomination_order /tmp/106-branches.jsonl /tmp/106-branches --interfaces branches --modes fast thinking
python -m experiments.nomination_order /tmp/106-facts.jsonl /tmp/106-facts --interfaces baseline name order branches --modes facts
python -m experiments.nomination_order /tmp/106-holdout.jsonl /tmp/106-holdout --interfaces baseline branches --cases exit-remove-next exit-keep-next --modes facts
python -m experiments.nomination_order /tmp/106-thinking.jsonl /tmp/106-thinking --interfaces baseline branches --cases original before-hostile-build before-exit exit-remove-next exit-keep-next --modes thinking-facts
python -m experiments.nomination_ballot /tmp/106-ballot.json /tmp/106-ballot-owner
```
