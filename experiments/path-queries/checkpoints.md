# Private pathfinding on larger checkpoints

The [original trial](README.md) tested Qwen3.5 4B. This study repeats its 32 private placement decisions on each of Qwen3.5 9B Q8 and the base Qwen3.8 27B RANA layout. Every comparison uses a 16,384-token context, temperature zero, sampling seed one, thinking off and the same 100-second placement clock. Each checkpoint runs in its own block with warmup outside the clock. The table gives each model only the acting player's seat view. The [schedule was posted before inference](https://github.com/othercriteria/footsteps/issues/220).

## What is counted

- **Ordinary** compares pathfinder off and on, with five Blue and three Red decisions in each arm. The two policies see the same positions.
- **Cue** includes an optional literal call in each successful private placement preview. Three Blue decisions and one Red decision start without supplied candidates.
- **Evidence** shows the same two rotations on 763004 in both orders to both roles. Four decisions receive ordinary previews only and four also receive the actual path answers. All eight keep the path tool and ordinary legal choices.
- **Turned** repeats the four shown-path choices with the piece already held in the route-denying rotation. This checks whether a seat will actually change the orientation to build the bridge.

A Blue-aligned placement makes a built directed route to EXIT within the remaining turns. A Red-aligned placement rules out reaching EXIT in time even under the optimistic geometry check. A geometric target is distinct from winning the subsequent proposals and ballots. A missing commitment counts as an unsuccessful decision. Repeated calls, roles and presentation orders on one floor do not add independent deals.

The report counts voluntary successful path calls separately from experimenter-supplied receipts. To assess subsequent commitment, it matches a queried preview ID to its exact face, square and rotation. The query must run from the real marker to EXIT, and the independent scorer must establish that this placement meets the acting role's target. For Red, an empty path result only describes this floor; the stronger denial label comes from offline scoring. A player can also choose a different equally useful build.

## Reproduction

In the locked shell with local Ollama, use a fresh output directory for each checkpoint. Substitute the 27B tag and directory to run the second block. Verification runs offline and accepts the original 4B records as before.

```sh
model=qwen3.5:9b-q8_0
out=/tmp/footsteps-path-9b
mkdir "$out"
python -m experiments.path_queries --model "$model" "$out/results.jsonl"
python -m experiments.path_queries --model "$model" --cue "$out/cue.jsonl"
python -m experiments.path_queries --model "$model" --evidence "$out/evidence.jsonl"
python -m experiments.path_queries --model "$model" --turned "$out/turned.jsonl"

src=experiments/path-queries/9b
python -m experiments.path_queries --verify --model "$model" "$src/results.jsonl"
python -m experiments.path_queries --verify --model "$model" --cue "$src/cue.jsonl"
python -m experiments.path_queries --verify --model "$model" --evidence "$src/evidence.jsonl"
python -m experiments.path_queries --verify --model "$model" --turned "$src/turned.jsonl"
python -m experiments.path_model_report "$src"
```

The second model tag is `footsteps-qwen3.8:27b-rana-layout`. Its records are in [27b](27b/); the smaller checkpoint’s are in [9b](9b/). Use the original study directory itself for the 4B summary.
