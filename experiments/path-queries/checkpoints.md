# Private pathfinding on larger checkpoints

The [original trial](README.md) tested Qwen3.5 4B. This study repeats its 32 private placement decisions on each of Qwen3.5 9B Q8 and the base Qwen3.8 27B RANA layout. Every comparison uses a 16,384-token context, temperature zero, sampling seed one, thinking off and the same 100-second placement clock. Each checkpoint runs in its own block with warmup outside the clock. The table gives each model only the acting player's seat view. The [schedule was posted before inference](https://github.com/othercriteria/footsteps/issues/220).

## Outcome across checkpoints

| Checkpoint | Aligned builds without / with tool (8 each) | Ordinary seats querying (8) | Cued seats querying (4) | Cued deadline misses (4) |
| --- | --- | ---: | ---: | ---: |
| 4B reference | 4 / 2 | 0 | 4 | 2 |
| 9B Q8 | 1 / 1 | 0 | 0 | 0 |
| 27B RANA | 5 / 4 | 1 | 0 | 0 |

Both larger checkpoints finished **all 64 decisions**. None made a voluntary path call during a supplied-evidence or changed-orientation decision. Each decision in those controls was a single placement using the orientation in hand. Even when the same visible alternatives favor opposite teams, the held orientation alone predicted all 24 submissions. These are repeats on one hand, and the preparations were scripted. The results give no estimate of global playing strength. The 9B digest begins `a8ee95bc3592`, the 27B digest `05ec8ea1b9a8`. All 64 captured residency samples reported 16k context and the full model size in VRAM.

## 9B

On the eight matched free decisions 9B made **zero path calls**, with 16 valid preview IDs available in the tool arm. With or without the tool it completed a Blue bridge on 1/5 floors and a decisive Red obstruction on 0/3. All 16 decisions finished within the deadline. The four cued seats also made no path calls, although they received four successful preview receipts in total. Blue met the target on one of three cued hands, Red on none of one.

The demonstration produced a sharper counterexample than an aggregate score. On floor 763004 all twelve 9B demonstration/control decisions consisted of exactly one authored call, `place_tile`. The same piece and square were used every time. Both roles built the bridge when rotation zero was held (eight decisions), and both roles denied the route when rotation one was held (four). The supplied path receipts, the order of the two rotations, and switching the acting seat between Blue and Red did not change this pattern. This diagnoses the submitted action on this hand; it gives no basis to attribute a private belief to the player. [Free decisions](9b/results.jsonl) · [Cued receipts](9b/cue.jsonl) · [Evidence](9b/evidence.jsonl) · [Changed held orientation](9b/turned.jsonl)

## 27B

27B built two of five Blue bridges in each ordinary arm. It found three of three decisive Red obstructions without the tool, and two of three with it. On the third Red floor (763004) the tool-enabled placement left the outcome unresolved. That seat made no path query. These are placements with different tool menus on a small fixed panel; the one-build difference cannot be credited to reading a path.

**760806 is a positive control for using a verified candidate.** Blue inspected rotations, previewed face 188 at (-1,0) in rotation zero, asked `find_path(preview_id="r24p1")`, and got the two-step route from (-1,-1) via (-1,0) to EXIT. Its next call placed exactly that tile. The whole decision took 16.1 seconds. The no-tool seat also built that bridge. This was the only voluntary path query in the entire 27B block. On 760801 it missed the bridge without a preview. Across all four cue trials it issued no placement previews at all, so it never received the lookup example. This differs from 9B receiving the example and not following it. [Free decisions](27b/results.jsonl) · [Cue exposure](27b/cue.jsonl)

On 763004 all twelve 27B supplied-position submissions matched 9B’s exactly: bridge when face 44 was held in rotation zero, obstruction when it was held in rotation one, irrespective of role and presentation order. There was no timeout or subsequent tool search. [Evidence](27b/evidence.jsonl) · [Held orientation](27b/turned.jsonl)

## Implication for the next fork

For 4B, 760806 contains a verified bridge followed by 59 further calls and a timeout. For 27B on the identical floor the verified bridge was committed immediately. For 9B, no voluntary path result was obtained at all. A useful retention test would save a role-aligned preview, allow further inspection or hand rotation, and measure whether the model can intentionally return to it before the deadline. Cross the role, the final held orientation and which candidate paid off. Keep the 27B immediate commit as a positive control, and score acquisition separately from retention. An explicit way to refer back to a preview might help, but these trials do not establish a general need for a stronger stop-search prompt.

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

The [thinking-enabled replication](thinking.md) repeats the four panels with a 1,024-token output cap per authored inference and the same placement clock.
