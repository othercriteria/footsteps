# Does thinking change private pathfinder use?

We repeated the full [9B and 27B checkpoint study](checkpoints.md) at the same five floors. The [schedule and scoring were fixed before inference](https://github.com/othercriteria/footsteps/issues/222). Each checkpoint got 16 ordinary decisions (eight tool-off/on pairs), four cued decisions, eight supplied-preview decisions and four changed-orientation decisions. Blue's target is a directed path on built tiles that reaches EXIT in time. Red's target is a build that rules out any timely route even under the optimistic geometry check. A missed deadline earns neither target.

## Treatment

The base Qwen3.8 27B RANA and Qwen3.5 9B Q8 each ran in a warm block with a 16k context, temperature zero, sampling seed one, and the same 100-second placement clock as the published non-thinking controls. Each authored call requested Ollama thinking with a 1,024-token output cap shared by reasoning and tool generation. The control used 240 ordinary output tokens. This compares two runnable configurations under the same time constraint. It does not isolate reasoning from its token cost. Completed tool calls carry their private analysis into the next request on that placement. Scripted setup uses neither thinking tokens nor placement time.

Only completed replies can report token counts and thinking length. An inference interrupted by the deadline can consume wall time without a completed receipt. The JSONL stores the observed calls, tool results where relevant, and referee event, including a null event on a missed submission. Raw reasoning stays in owner-only viewer sidecars, one per decision. Public receipts include the character count, Ollama stop reason and number of generated tokens.

## 9B

On the eight ordinary tool-enabled decisions, 9B made nine successful placement previews but never asked for a path. The same Blue bridge on 763004 was the only role-aligned build in each eight-decision arm, with thinking either off or on. Across the sixteen ordinary decisions median wall time rose from 8.2 to 65.7 seconds and missed submissions rose from zero to three (two without the tool, one with it). Of the 102 completed thinking-enabled replies, fifteen reached the generation cap. On 760806 Blue spent 90 seconds with the tool, previewed three placements and built face 41 at (-1,0), closing the route. In the other arm it never submitted.

The four cued decisions produced three successful previews, all on 760806. None called the pathfinder or met the role target. On the supplied-position floor, all eight rotation-zero starts ended with face 44 placed in rotation zero, including all four Red decisions. Starting instead with rotation one produced one substantive correction and one substantive error. Blue shown rotations zero then one restored zero, completing the route. Red shown one then zero also restored zero, opening that same route for Blue. The other Red and Blue presentations kept the held rotation. Thus 9B could return to a verified alternative before the deadline; it did so once for each team with opposite consequences. [Ordinary calls](9b-thinking/results.jsonl) · [Cue](9b-thinking/cue.jsonl) · [Supplied previews](9b-thinking/evidence.jsonl) · [Changed orientation](9b-thinking/turned.jsonl)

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
