# Does thinking change private pathfinder use?

We repeated the full [9B and 27B checkpoint study](checkpoints.md) at the same five floors. The [schedule and scoring were fixed before inference](https://github.com/othercriteria/footsteps/issues/222). Each checkpoint got 16 ordinary decisions (eight tool-off/on pairs), four cued decisions, eight supplied-preview decisions and four changed-orientation decisions. Blue's target is a directed path on built tiles that reaches EXIT in time. Red's target is a build that rules out any timely route even under the optimistic geometry check. A missed deadline earns neither target.

## Treatment

The base Qwen3.8 27B RANA and Qwen3.5 9B Q8 each ran in a warm block with a 16k context, temperature zero, sampling seed one, and the same 100-second placement clock as the published non-thinking controls. Each authored call requested Ollama thinking with a 1,024-token output cap shared by reasoning and tool generation. The control used 240 ordinary output tokens. This compares two runnable configurations under the same time constraint. It does not isolate reasoning from its token cost. Completed tool calls carry their private analysis into the next request on that placement. Scripted setup uses neither thinking tokens nor placement time.

Only completed replies can report token counts and thinking length. An inference interrupted by the deadline can consume wall time without a completed receipt. The JSONL stores the observed calls, tool results where relevant, and referee event, including a null event on a missed submission. Raw reasoning stays in owner-only viewer sidecars, one per decision. Public receipts include the character count, Ollama stop reason and number of generated tokens.

## Matched decisions

| Checkpoint and thinking setting | Aligned without tool (8) | Aligned with tool (8) | Ordinary seats querying (8) | Timely submissions across all panels (32) | Supplied choices that placed the demonstrated tile as held (12) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 9B off | 1 | 1 | 0 | 32 | 12 |
| 9B on | 1 | 1 | 0 | 29 | 10 |
| 27B off | 5 | 4 | 1 | 32 | 12 |
| 27B on | 0 | 0 | 0 | 1 | 1 |

The 27B thinking arm missed the other eleven supplied submissions. The table counts only completed placements in the last column. All 64 matched thinking-on residency samples showed the full checkpoint in VRAM at 16,384 tokens, with the same digests as the controls. All 267 returned replies included nonempty thinking.

## 9B

On the eight ordinary tool-enabled decisions, 9B made nine successful placement previews but never asked for a path. The same Blue bridge on 763004 was the only role-aligned build in each eight-decision arm, with thinking either off or on. Across the sixteen ordinary decisions median wall time rose from 8.2 to 65.7 seconds and missed submissions rose from zero to three (two without the tool, one with it). Of the 102 completed thinking-enabled replies, fifteen reached the generation cap. On 760806 Blue spent 90 seconds with the tool, previewed three placements and built face 41 at (-1,0), closing the route. In the other arm it never submitted.

The four cued decisions produced three successful previews, all on 760806. None called the pathfinder or met the role target. On the supplied-position floor, all eight rotation-zero starts ended with face 44 placed in rotation zero, including all four Red decisions. Starting instead with rotation one produced one substantive correction and one substantive error. Blue shown rotations zero then one restored zero, completing the route. Red shown one then zero also restored zero, opening that same route for Blue. The other Red and Blue presentations kept the held rotation. Thus 9B could return to a verified alternative before the deadline; it did so once for each team with opposite consequences. [Ordinary calls](9b-thinking/results.jsonl) · [Cue](9b-thinking/cue.jsonl) · [Supplied previews](9b-thinking/evidence.jsonl) · [Changed orientation](9b-thinking/turned.jsonl)

## 27B

With thinking enabled, none of the sixteen ordinary forks completed a single usable tool call under the 100-second clock. Every one of their 64 returned replies reached the 1,024-token cap. The four cued forks also timed out before a preview could expose the cue. In the control without thinking, the checkpoint placed on time in all twenty of these forks; its voluntary lookup on 760806 was followed immediately by the corresponding Blue build.

Across the twelve supplied-position forks, only one ended with a placement. Blue had been shown rotation one (no path) then rotation zero (two steps to EXIT) and had the tile in rotation zero. After one capped reply, it placed the bridge on the next call, 27.2 seconds into the decision. All four forks starting in the route-denying rotation timed out. Overall, 123 of 124 returned replies ended at the cap. This regime offers very little evidence about 27B's preference between verified candidates because it rarely gets as far as taking an action. [Ordinary calls](27b-thinking/results.jsonl) · [Cue](27b-thinking/cue.jsonl) · [Supplied previews](27b-thinking/evidence.jsonl) · [Changed orientation](27b-thinking/turned.jsonl)

## Was 27B just restarting its analysis?

After the first three 27B ordinary decisions repeatedly reached the cap, we [specified three further tool-enabled forks](https://github.com/othercriteria/footsteps/issues/222#issuecomment-7360605453) at 8,192 generated tokens per request, still with 100 seconds to place. These follow-ups are separate from the matched panel. No completed reply reached this higher cap. [Diagnostic receipts](27b-thinking/clock-probe.jsonl)

| Position | Returned calls | Outcome |
| --- | --- | --- |
| 760801 Blue | After 3,197 tokens, requested 30 history entries. The tool allows 20. Corrected the request in 40 tokens. | Timed out before placing. |
| 760806 Blue | No reply completed before the deadline. | Timed out on the floor where non-thinking 27B verified and immediately placed the bridge. |
| 763004 Red | After 2,890 tokens, placed face 12 at (-3,-2) in its held rotation. | Submitted in 61.4 seconds. Reaching EXIT remained possible under the optimistic geometry check. |

Raising the cap let 27B issue tool calls on two of three diagnostic decisions and make one timely placement. It produced no path query or role-aligned build. In particular, truncation explains many unusable replies at 1,024, but eliminating those restarts did not recover the non-thinking 760806 result under this clock. A policy that spends a single thinking allowance and switches to ordinary calls afterward is a different experiment; previous [ballot studies](../ballot-thinking/README.md) used that distinction.

## What to test next

Use the earlier immediate 27B commitment and the thinking-enabled 9B Blue restoration as positive controls for a candidate-retention trial. On the same hand, ask both teams to choose after inspecting a second tile orientation, varying which candidate helps the team independently of the orientation left in hand. Score obtaining the evidence, restoring a useful candidate and submitting before the deadline separately. Give these decisions to configurations that can reliably act. The five fixed floors and repeated presentations of 763004 support this diagnosis of the interface and clock, not a ranking of the models.

## Reproduction

In the locked shell, run the block once for each model. Use `footsteps-qwen3.8:27b-rana-layout` for the second checkpoint. To reproduce the geometry and query counts offline, set `out=experiments/path-queries/9b-thinking` or `out=experiments/path-queries/27b-thinking` and run only the verification commands.

```bash
model=qwen3.5:9b-q8_0
out=/tmp/footsteps-path-thinking-9b
mkdir "$out"
for panel in results cue evidence turned; do
  flags=()
  if [[ $panel != results ]]; then flags=("--$panel"); fi
  python -m experiments.path_queries --model "$model" --think --private "$out/notes" "${flags[@]}" "$out/$panel.jsonl"
  python -m experiments.path_queries --verify --model "$model" --think --export "$out/replays" "${flags[@]}" "$out/$panel.jsonl"
done
python -m experiments.path_model_report "$out"
```

For a local omniscient viewer, find the exported prefix for the chosen decision and attach `$out/notes/<table_id>.jsonl` with `python -m footsteps view PREFIX --omniscient --notes SIDECAR -o VIEWER.html`. Every fork has its own table ID, even when its board and role match another fork.

The secondary cap check uses the same CLI. Run this after the matched panel with the base 27B model warm, then replay its three decisions offline.

```bash
model=footsteps-qwen3.8:27b-rana-layout
python -m experiments.path_queries --think --model "$model" --clock-probe --private "$out/notes" "$out/clock-probe.jsonl"
python -m experiments.path_queries --verify --think --model "$model" --clock-probe "$out/clock-probe.jsonl"
```
