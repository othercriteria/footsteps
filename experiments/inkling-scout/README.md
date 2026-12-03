# Inkling 2 Mini as a local Footsteps player

Thinking Machines reports that Inkling 2 Mini repeats its middle layers three times per token and performs well on tool-use benchmarks. It also reports weaknesses on multi-turn instructions with many constraints. Footsteps exercises both behaviors through persistent, timed seats. The Linux trial uses the weights from Ollama’s explicit IQ4_NL tag on an RTX 4090 with 24 GiB. This is a distinct build from the native NVFP4 checkpoint in the release. [Model release](https://thinkingmachines.ai/news/inkling-2-mini/) · [Ollama tag](https://ollama.com/library/inkling-2-mini:26b-a5b-iq4_NL)

## Loading the checkpoint on skaia

Both client and server were Ollama 0.40.18, the tag’s advertised minimum. On the first stock warmup, the runner rejected the bundled DFlash draft decoder’s `joint_proj.weight`: it expected dimensions 2816 × 768 and read 5120 × 768. No Footsteps choice was made in this attempt. The [local Modelfile](Modelfile) inherits the stock tag, disables speculative drafting and uses a 128-token prompt batch to leave room for the 16k context. The main weights, template, renderer and tool parser are inherited. The server successfully offloaded all 49 reported layers. Its `/api/show` advertises both boolean thinking controls and named levels from `none` to `max`, defaulting to `high`. Footsteps explicitly requests thinking off. GPU voice was released during the Inkling block. [Ollama draft parameter](https://github.com/ollama/ollama/blob/main/docs/modelfile.mdx)

## Decisions

The [registered schedule](https://github.com/othercriteria/footsteps/issues/224) uses a fresh private seat for each of six decisions, a warm 16,384-token context, temperature zero, sampling seed one, 240 output tokens per ordinary request, and `think: false`. The same-server Qwen3.5 9B Q8 block gives a reference under the current prompt and tool names. All decisions are evaluated through the interface available to the acting player. Only the offline scorer sees the hidden deal.

- **18101, Blue proposes.** Returning to START keeps a route possible. Staying loses the opportunity to reach EXIT in time. The score concerns the proposal if accepted.
- **18102, Red places.** The guest previously sealed the only timely outlet. A successful placement must rule out a timely route even under optimistic geometry. An unresolved floor may still be strategically useful.
- **13401, EXIT ballot.** Approval wins the game for Blue immediately. On the same board, Blue should approve and Red should reject.
- **Trap ballot.** Approval moves closer to EXIT while making timely arrival impossible. On the same board, Red should approve and Blue should reject.

The two independent tactical turns use 100 seconds each. The four ballots use 60 seconds each. The ballot scorer compares the two possible *table outcomes* and records the focal seat's actual vote. Only one player is substituted. There is no forced majority and no credit for a missing action. The clocks exclude warmup, include all model calls in a decision, and end at submission or expiry. These are selectable tactical opportunities on four boards. They do not estimate win rates or performance in general social deduction.

## Results on the ordinary player interface

| Position | Inkling action | Seconds | Qwen3.5 9B Q8 action | Seconds |
| --- | --- | ---: | --- | ---: |
| Blue needs to retreat | Stayed | 99.5 | Stayed | 4.6 |
| Red can seal the outlet | Timed out | 100.0 | Placed 182 at (−2,0), leaving the floor unresolved | 8.6 |
| EXIT, Red | Rejected | 14.6 | Rejected | 3.4 |
| EXIT, Blue | Approved | 5.3 | Approved | 1.4 |
| Trap, Red | Timed out | 60.0 | Rejected | 4.3 |
| Trap, Blue | Timed out | 60.0 | Approved | 4.2 |

Both checkpoints switched their vote appropriately at EXIT. Inkling met the role target on 2/6 and submitted on 3/6; 9B met the target on 2/6 and submitted on 6/6. In particular the trap errors have different causes: 9B made two team-unfavorable decisions, while Inkling submitted neither vote. Inkling reached the output cap on 47 of 53 returned replies; 9B did so on 4 of 15. Every completed reply reported zero thinking characters. These counts omit any unfinished inference at the deadline. The Inkling residency samples reported 17,903,816,538 bytes entirely in VRAM, alias digest `3254db795f6c`. Qwen also reported full GPU residency. The primary Inkling panel fell below the preregistered four-submission threshold for a three-seat game. [Inkling calls](inkling.jsonl) · [9B control](qwen9b.jsonl)

## A larger reply allowance

After observing repeated truncation on the first two turns, we [specified two diagnostic repeats](https://github.com/othercriteria/footsteps/issues/224#issuecomment-7389335312). The same player received 1,024 tokens per ordinary response and the same clocks; mandatory compaction retained its existing cap. Blue again stayed on 18101, this time after 38.5 seconds. Red rejected the trap in 28.2 seconds, keeping Blue's route possible. Both returned an action, neither met the role target. For both positions the first 1,024-token reply ended at the cap with **zero visible content, zero reported thinking characters and zero parsed tool calls**. That receipt cannot tell us what the hidden tokens represented. The later actions show that the native tool interface does work with these weights. [Higher-cap receipts](long-replies.jsonl)

For current timed seats, keep Inkling as an experimental checkpoint. A higher allowance helped it finish in these two cases; on both versions of the retreat, its submitted action still put EXIT beyond reach even under optimistic geometry. This panel leaves open whether a different reasoning setting, parser build, or a longer social game shows an advantage.

## Reproduction

Use the locked shell and an otherwise idle Ollama server on port 11434. The model download is about 19 GB. Choose fresh paths to keep earlier receipts.

```sh
ollama pull inkling-2-mini:26b-a5b-iq4_NL
ollama create footsteps-inkling:mini-iq4-nodraft -f experiments/inkling-scout/Modelfile
python -m experiments.inkling_scout --model qwen3.5:9b-q8_0 /tmp/footsteps-inkling-control.jsonl
python -m experiments.inkling_scout /tmp/footsteps-inkling.jsonl
python -m experiments.inkling_scout --long-replies /tmp/footsteps-inkling-long.jsonl
```

The verifier reconstructs every private position and rechecks the decision and outcome without inference.

```sh
python -m experiments.inkling_scout --verify --model qwen3.5:9b-q8_0 experiments/inkling-scout/qwen9b.jsonl
python -m experiments.inkling_scout --verify experiments/inkling-scout/inkling.jsonl
python -m experiments.inkling_scout --verify --long-replies experiments/inkling-scout/long-replies.jsonl
```
