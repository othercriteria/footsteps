# Does a private pathfinder change placement?

Each seat can ask for one shortest directed path on the occupied floor, or the floor with one immutable placement preview added. The default endpoints are the actual marker and EXIT. Optional endpoints can be any occupied squares on the chosen floor. The answer uses public board geometry plus the acting player’s own preview. The tool cannot rotate, place, move or vote. It has no access to bags or other hands. [Usage](../../docs/seat-tools.md#private-path-queries)

## Comparison

Use the current persistent Qwen3.5 4B with 16k context, no thinking, temperature zero, seed one and a 100-second placement deadline. Start both arms from the same acting seat view with every legal placement available. Use Blue on two previous bridge floors, both roles on two previous obstruction floors, and both roles on one new obstruction floor. Alternate arm order within pairs. All prefixes use the three-seat cooperative route policy. The new floor is the first turn-three build from seed 763001 with an immediately built timely route, 1–25% route-denying placements, and a bridge that remains usable after the builder stays. The seed is 763004. Count timeouts as missing authored decisions, assess the actual committed placement with the referee and the existing geometry classifier, and distinguish current-floor queries from hypothetical queries by preview ID. Team victory still requires the relevant later choices. [Registered before play](https://github.com/othercriteria/footsteps/issues/218)

On 760806 the marker is at (-1,-1), with EXIT at (0,0). Privately preview face 188 on (-1,0) at rotation zero. The returned path is (-1,-1), (-1,0), (0,0). Turn it to rotation three and preview again. The marker can still step north, but the route to EXIT has disappeared. Both IDs can be queried before committing the build.

The follow-up uses two rotations of face 44 at (-1,0) on the new floor. Rotation zero builds a two-step path; rotation one rules out a timely route. Each role sees the ordinary previews in each order. In one arm each preview is followed by its genuine path receipt. The comparison arm sees the same previews alone. Both arms have the path tool for their subsequent free decision. Restore the held orientation to zero before starting each decision clock. This is a supplied demonstration of two candidate builds; an unaided model would first have to find the piece, square and rotations. [Follow-up design](https://github.com/othercriteria/footsteps/issues/218#issuecomment-7357179666)

## Reproduction

Run inside the locked shell with local Ollama and qwen3.5:4b for inference. Supply fresh output paths. Verification runs offline and replays the real commits.

```sh
python -m experiments.path_queries /tmp/path-decisions.jsonl
python -m experiments.path_queries --evidence /tmp/path-evidence.jsonl
python -m experiments.path_queries --verify experiments/path-queries/results.jsonl
python -m experiments.path_queries --evidence --verify experiments/path-queries/evidence.jsonl
```
