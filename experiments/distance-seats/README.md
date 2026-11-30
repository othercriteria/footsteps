# Can a seat read the distance ending during play?

At a movement ballot, the two possible landings and the post-build bag count settle any immediate distance loss. The persistent seat already had a private payoff reminder when it owed a decision. During discussion, its coordinate update omitted the bag count. This trial puts that public count beside the coordinates and shortens the clock explanation. The reminder and ordinary ballots remain available.

The optional per-decision `compare_landings` tool had a separate problem. At (−2, 0) with EXIT at (0, 0), a proposed east step and one bag tile left, staying gives Red the win. The tool could still name a next builder and suggest a tile from that seat's hand. It now reports the referee's winner for each landing. The east step leaves one tile for one step, so that row retains its route and next-builder information. The terminal row ends at the result. A directed trap inside the distance budget can still be an ongoing game. This tool was checked on frozen positions. The live persistent seats below use their own native tools.

## Matched play

Each checkout played one solitaire and one three-seat game through the localhost table. Both start two squares west of EXIT with two bag tiles. Each seat holds face 40 (west entrance, east exit) and both bag tiles are fully open. The first builder can make an eastward step legal. Approving that step keeps Blue alive at equality. Staying or rejecting it ends the game for Red. The social table seats Blue, Red, Blue in that order, so Red builds second if everyone survives.

All seats used the same local Qwen3.5 9B Q8 model, 8,192-token context, ordinary persistent prompt, rotation inspection and movement updates. Thinking and terminal-choice retries were off. The referee allowed 60 seconds per decision and 20 seconds for social discussion with early ballots. The runner warmed the model before each game. The timing files record its digest and full GPU residency.

| Deal | Winner | Model calls | Calls with errors | State reads | Missed decisions | Play seconds |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| [Incumbent solo](before-solo/record.json) | Blue | 18 | 4 | 3 | 0 | 23.96 |
| [Revised solo](after-solo/record.json) | Blue | 18 | 4 | 3 | 0 | 23.81 |
| [Incumbent social](before-social/record.json) | Red | 104 | 21 | 17 | 0 | 187.16 |
| [Revised social](after-social/record.json) | Blue | 90 | 16 | 20 | 0 | 141.96 |

Both solitaire builders completed the two-step crossing. At the first social ballot all three seats approved the east step in both games. The Red vote was public but could not overturn the two Blue votes. These runs supply little evidence about whether the new wording improves counting.

The difference came at nominations. In the incumbent game, Red survived to build on turn two. It could propose EXIT or a step back to START. It proposed START. Every seat voted No, leaving one square to EXIT and zero tiles. P2 argued for No because the expedition should be advancing toward EXIT. By the time that ballot opened, *both* outcomes awarded Red the game.

In the revised game, P1 volunteered “I'm Red seat 1” during the opening movement discussion. P0 nominated P1, citing its earlier pass. P2 publicly identified P1 as Red and joined P0 in voting to remove it. P2 then inherited the final build and proposed EXIT for a unanimous Blue win. The sequence shows why who gets the last proposal matters. It does not establish what caused either Blue voter to suspect P1.

The revised social table held one fewer removal ballot and had one fewer seat on the final movement ballot. It finished sooner yet made three more state reads. Treat the shorter clock time as a property of that particular game. The paired solitaire timings and state reads barely changed.

These deliberately simple deals exercise a rule boundary. They do not measure playing strength on random deals or isolate the effect of a single sentence. A public tool receipt records a model call even if it produces no accepted tool action. A decision timeout is counted only from a realized referee fallback or missing ballot. Concurrent social calls share the inference queue.

## Reproduce

Run from the repository root with the model available in local Ollama. Use fresh output directories. The runner writes a full referee record and public call receipts in the first directory and owner-only traces in the second.

```sh
python -m experiments.distance_seats solo /tmp/distance-solo /tmp/distance-solo-private
python -m experiments.distance_seats social /tmp/distance-social /tmp/distance-social-private
python -m experiments.persistent_table /tmp/distance-social
python -m footsteps view /tmp/distance-social/game.json -o /tmp/distance-social.html
```

For the incumbent comparison, run the same deal script with the package from commit `4839f09`. From a separate worktree at that revision, use `PYTHONPATH=. python /absolute/path/to/experiments/distance_seats.py social /tmp/distance-before /tmp/distance-before-private` and repeat for solitaire. A seed reproduces the deal and referee randomness. Inference timing and public discussion can diverge. Archived games here are named `record.json`; the timing and seat receipts accompany each one.
