# Can a 4B reader follow the opening?

The old replay said “The floor is ready for the first draw” and immediately discussed rejecting a proposal. At that point nobody has proposed a step. The new opening names the marker, START, EXIT and the first builder. It describes only what happens on this turn. A movement ballot now reports whether the vote passed and where the marker actually went. The final-turn frame explains the builder's choice when it arises. Replay setup uses the rules recorded with that game, including the older one-tile draw.

The player briefing serves a different reader. A player needs to know the consequences before voting. Its ordinary-turn example counts two across and one up to EXIT, then compares three steps with two and with three bag tiles. Its final-turn paragraph names the three ways Red can win that turn. The referee still decides each outcome. The [complete rule and worked ballot](../../docs/rules.md) cover the same cases.

## What the model read

Each question starts a fresh Qwen3.5 4B chat with only the old or new opening message or player system briefing, then a short scenario and three questions. All three answers must match for the reading to count. The expected winner comes from the referee’s movement check. Model tag `qwen3.5:4b`, 16k context, thinking off, temperature 0, seed 1. Run arms in alternating order. The opening questions supply the marker, EXIT and bag count. They deliberately ask what a reader can learn from the frame alone. The old ordinary opening never gives a draw count.

| Reading | Earlier | Revised |
| --- | ---: | ---: |
| What the first player does, including the archived one-tile draw | 1/4 | 4/4 |
| Ordinary movement and distance, development examples | 4/6 | 4/6 |
| Final-turn stay, failed vote and approved EXIT step | 1/3 | 3/3 |
| Two additional ordinary stays at (2, 2), with three or four tiles | 1/2 | 1/2 |
| All cases | 7/15 | 12/15 |

“Nobody draws or builds” still produced a one-tile draw on both final openings. “P0 draws zero tiles and places no tile” resolved both. On ordinary turns the model could apply the worked rejection and distinguish the turn that *leaves* one tile in the bag from the turn that *starts* with one. It missed the immediate Red win after an approved step to (-2, -1). On another approved step it gave the right winner status but said the marker stayed. On the two extra cases, it handled equality and missed the loss when distance exceeded the bag by one. Keep movement, landing and win status separately observable.

These are single readings by one checkpoint. Reusing examples to revise wording makes them development cases. The two extra examples change the coordinates and bag count, but only test staying. None of these counts measures strategic play or establishes a reading grade.

## Reproduce

In the locked development shell with the model available on localhost Ollama, use a fresh output path.

```sh
python -m experiments.plain_setup /tmp/footsteps-reading.jsonl
python -m experiments.plain_setup /tmp/footsteps-first-draft.jsonl --draft first-draft.json
python -m experiments.plain_setup /tmp/footsteps-second-draft.jsonl --draft second-draft.json
```

The [old text](earlier-text.json) comes from commit `e34eb03`. The [first](4b.jsonl), [second](revised-4b.jsonl) and [final readings](final-4b.jsonl) include each answer and its expected values. For earlier studies that generate fresh player conversations, use their original commit to reproduce the wording they tested.
