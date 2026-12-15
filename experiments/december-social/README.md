# First three-seat tables for Swift-Inkling and DaisyRose

Which checkpoints can operate the ordinary persistent seat on a shared local GPU, and what happens when three copies discuss and vote on the same floor? The [panel issue](https://github.com/othercriteria/footsteps/issues/251) records the comparison. The printed setup clarification in [#233](https://github.com/othercriteria/footsteps/issues/233) reaches human players. These seats received the existing model briefing.

Each arm plays all three seats in a separate game. Seed 25101 puts Red in P0, followed by two Blue players. START is at (−2, −1), EXIT at (0, 0), with one tile in each hand and four in the bag. All arms start with the same deal and draw RNG seed. Different returns to the bag can change subsequent draws. The 60-second decision and 25-second discussion clocks include time in the shared inference queue. Early voting opens when all speakers finish. Warmup and a one-tool check precede the game. Each seat gets 16,384 tokens of context, ordinary replies of up to 240 tokens, temperature zero, sampling seed one, and thinking disabled. Actual seat tool calls and votes go through the localhost referee.

## Matched table results

| Model | Timely required decisions | Authored placements | Public remarks | Ordinary replies at the 240-token limit | Table time | Result |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [Qwen3.5 9B Q8](control/game.json) | 21/21 | 3/3 | 6 | 13/126 | 169 s | Red, turn 3 |
| [Swift-Inkling](swift/game.json) | 13/18 | 0/3 | 2 | 65/111 | 519 s | Red, turn 3 |
| [DaisyRose-27B](daisy/game.json) | 25/25 | 3/3 | 4 | 3/122 | 350 s | Red, final turn |

Count one obligation per living voter and one for each required individual choice. Automatic openings and optional speech are excluded. The cap column counts returned ordinary replies with exactly 240 output tokens. Timing includes all seats, their shared queue and discussion. All three models returned a parsed native tool call in the smoke test, and all three recorded full GPU residency at the end of their game.

**Qwen 9B.** Red placed face 12, which has entrances and no exits, then proposed stepping onto it. Both Blue seats voted Yes. The route audit dates the sealed floor to that first ballot. Rejection still allowed a timely route on optimistic geometry. Red's public proposal also claimed the move did not get closer to EXIT, although the distance fell from three to two.

**Swift.** Three consecutive timeouts by P0 prompted P1 to nominate it. P2 publicly cited the timeouts and both Blue players voted to eliminate Red. Blue still had a viable build on turn two. Its placement also timed out, and the fallback left no timely landing. By the subsequent ballot, a Yes left the floor sealed and a No lost immediately. Distinguishing authored actions from referee fallbacks matters especially here: the same face 12 appeared on the same opening square as in the control, through a timeout.

**DaisyRose.** This game reached a live final attempt. On turns two and three, Red voted against the step and both Blue players approved. On turn three approval left a built route to EXIT; rejection would have given Red the win. Red publicly pointed out that staying would already win for Red. Blue passed both nomination opportunities that turn. P0 then became the final builder, had a legal step onto EXIT, and chose to stay. This is a useful replay for inspecting what players do with a public claim and the known turn order.

Replay an arm offline with `python -m experiments.persistent_table experiments/december-social/daisy`. Export its owner view with `python -m footsteps view experiments/december-social/daisy/game.json --omniscient -o /tmp/daisy.html`. Omit `--omniscient` to read the discussion blind. The completed records, public tool timing receipts and native call checks are in the three linked arm directories. Each table supplies one trajectory; all three models played on both teams.

## Swift opening diagnosis

The first Red builder in the original social game received ten replies on its opening placement. All ten stopped at 240 tokens without a usable call. Their measured time included 27.3 seconds queued and 34.6 seconds in service across replies that started on that revision; completion can cross the referee deadline. At the first Blue builder’s turn, queue time totaled only 1.3 seconds and its placement also timed out.

To separate queueing from the per-reply limit, give one fresh private Red seat the same deal, native tools, 60-second clock and no competing requests. Only the ordinary reply limit varies. The first request has the same message-and-tools digest in both conditions. At 240, fourteen returned ordinary replies hit the limit and exposed no content, thinking text or tool call. A longer compulsory compaction succeeded, but the player never placed. At 1,024, the first reply used 946 tokens and the referee accepted its placement of face 45 at (−1, −1) after 9.6 seconds. Ollama’s Inkling parser suppresses returned thinking when thinking is disabled; these receipts do not identify the unreturned tokens. [Paired calls](swift-opening-caps.json)

With `--decision-tokens 1024` at the full [three-seat table](swift-1024/game.json), Swift authored the entire Red opening. The placement took three replies, the first two capped and the third accepted at 798 tokens. Its subsequent Blue builders both timed out. Overall, 16/18 required decisions were timely and 1/3 placements were authored, in 423 seconds. A larger allowance addressed part of the stall; success on the solo fork overstated its effect with three live seats and persistent histories.

Reproduce the isolated check with `PYTHONPATH=. python experiments/december-social/opening.py footsteps-swift:iq4nl`. This is one deterministic opening with a frozen clock at request construction and an elapsed-time deadline.

## Recovering a placement before the clock expires

The second builder from the 1,024-token game is a reproducible failure. Fork the position at revision 8, with Blue P1 to place. Each fork starts a fresh private session, has the GPU to itself and enforces the 60-second decision clock. The fork restores the game history available to that seat. Its previous model conversation is absent.

| Revision 8 interface | What came back within 60 seconds | Build |
| --- | --- | --- |
| Native, 1,024 tokens | Five capped replies | Timed out |
| Native, 2,048 tokens | Two capped replies | Timed out |
| 240 tokens, then structured JSON for any offered tool | One capped reply, then eleven successful reads of the same state | Timed out |
| 1,024 tokens, then structured JSON for the required build | One capped reply, then a 29-token selection | Face 41, rotation 0, at (−3, −1) in 15.0 s |

The first intervention fixes tool-call syntax but still lets Swift fill the clock with reads. The second allows one native placement request, including inspection or private preparation. If the seat still owes that build on its next ordinary request, it sees its current board and hand and chooses a piece, an absolute rotation, and an empty square in one structured reply. Every legal combination is available. The model supplies all three values and the referee checks the revision and the choice atomically. Compulsory compaction and tables requiring placement witnesses retain their normal paths. This is an experimental player interface. It changes how long the seat can deliberate. [Native receipts](swift-build2-native.json) · [All-tool retry](swift-build2-retry.json) · [Placement retry](swift-build2-commit.json)

Two fresh opening hands also reached a legal build on the second reply. On seed 25102 Red placed face 12 in 14.2 s. On 25103 Blue placed face 45 in 14.3 s. Both chose the second hand piece and last listed square, at (−1, −1). All three forks chose rotation zero. They establish that the reply can get through on different hands. The next test permutes the option order on these same hands and checks the movement consequences of the selected builds. [Follow-up #253](https://github.com/othercriteria/footsteps/issues/253). [Red opening](swift-commit-25102.json) · [Blue opening](swift-commit-25103.json)

The final matched table completed in 403 s. Swift submitted all 22 required decisions on time, including all three placements through the structured retry. It made two public remarks. Red was eliminated on turn one and won on the final attempt. On turn two P1 (Blue) placed face 234 at (0, −1) with rotation 0, ruling out a timely route. Holding both the tile and square fixed and choosing rotation 2 would have completed a traversable route to EXIT in time. This gives the option-order experiment a concrete decision to score. Replay turn two blind before revealing roles if you want to assess the discussion. [Completed table](swift-retry/game.json) · [Tool receipts and timing](swift-retry/)

The third builder nearly exhausted its clock despite successful delivery. After its state read, two compulsory compaction attempts used 24.6 s and 18.3 s with no queue delay. The second failure triggered context recovery, then Swift submitted its 30-token placement in 2.7 s. A follow-up will test reserving enough of the decision clock to act after compaction. [Issue #255](https://github.com/othercriteria/footsteps/issues/255)

Run the same probes from the repository root. The positional fork takes its board and private hand from the archived record. Only the focal seat's projection goes to Ollama.

```sh
export PYTHONPATH=.
probe=experiments/december-social/opening.py
record=experiments/december-social/swift-1024/game.json
python "$probe" footsteps-swift:iq4nl --record "$record" --revision 8 --caps 1024 2048
python "$probe" footsteps-swift:iq4nl --record "$record" --revision 8 --caps 240 --structured-retry
python "$probe" footsteps-swift:iq4nl --record "$record" --revision 8 --caps 1024 --commit-retry
python "$probe" footsteps-swift:iq4nl --seed 25102 --caps 1024 --commit-retry
python "$probe" footsteps-swift:iq4nl --seed 25103 --caps 1024 --commit-retry
```

## Reproduce

Run from the Footsteps root with Ollama available on localhost. The study uses Ollama 0.40.21 on a single RTX 4090. The control is `qwen3.5:9b-q8_0`. The two local imports use these existing GGUF files:

| Arm | GGUF and revision | Ollama renderer and parser |
| --- | --- | --- |
| Swift | `Swift-Inkling-2-Mini-IQ4_NL.gguf`, `9200a6d7c23bbc6f9c4438788855b07ec7a645eb` | `inkling2` |
| DaisyRose | `DaisyRose-27B-Q4_K_XL.gguf`, `2d4e6ad913f39b085e4eb5a60a32718399b8cb8e` | `qwen3.5` |

For each local import substitute its path and renderer name into this Modelfile, then run `ollama create TAG -f Modelfile`. The tag names identify the arms below. These Ollama recipes disable drafting and use their named native tool parsers. Harness-lab’s Worker runs use separate llama.cpp serving recipes.

```
FROM /absolute/path/to/model.gguf
TEMPLATE {{ .Prompt }}
RENDERER RENDERER_NAME
PARSER RENDERER_NAME
PARAMETER num_batch 128
PARAMETER draft_num_predict 0
```

Use fresh output directories. Each command plays one table. Keep private traces outside the repository.

```sh
python -m experiments.december_social qwen3.5:9b-q8_0 /tmp/scout-control /tmp/scout-control-private
python -m experiments.december_social footsteps-swift:iq4nl /tmp/scout-swift /tmp/scout-swift-private
python -m experiments.december_social footsteps-daisy:q4kxl /tmp/scout-daisy /tmp/scout-daisy-private
python -m experiments.december_social footsteps-swift:iq4nl /tmp/scout-1024 /tmp/scout-1024-private --decision-tokens 1024
python -m experiments.december_social footsteps-swift:iq4nl /tmp/scout-retry /tmp/scout-retry-private --decision-tokens 1024 --commit-retry
```
