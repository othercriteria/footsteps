# Keep the last tile in the bag

Adopt the movement-only final turn for all new games. Ordinary turns have one build procedure. The penultimate nominations can still decide who gets to offer EXIT. A final placement can reveal something about the builder and can give a seat its first chance to build. We accept those costs for now. At the next paper table, ask the final proposer what they wanted to do and whether they had already placed a tile. [Quick rules](../../docs/quick-rules.md) · [Original trial](../final-attempt/README.md)

## What survives removing the build?

Suppose P0 moved next to EXIT with one tile left. Finish nominations. If P1 is removed, P2 can inherit the final proposal. If an edge to EXIT is open, P2 can stay or offer it to the table. A Blue P2 with one Blue and one Red voter can secure the win with the other Blue vote. A Red P2 can end the game by staying. With the edge closed, Red wins at the opening of the final turn. The tile stays in the bag in each case.

- **Geometry and ballot power.** Lean proves that every write-once extension of a board preserves the directed edge between the occupied marker square and EXIT. Project an old final proposal to itself if it goes to EXIT and to stay otherwise. This single choice preserves the winner for every ballot outcome. Every new choice also has an old counterpart. For arbitrary finite living teams, a Blue proposer can secure a Blue win against every set of Red ballots exactly when EXIT is legal and living Blues at least tie living Reds. The proposer can break that tie. A Red proposer can always stay. These claims concern positions at the last turn and assume the coordinating team can submit its chosen actions. [Lean theorems](../formal/FinalTurn.lean)
- **Turn order and termination.** TLC explored 523 distinct states from all seven three-seat role assignments with a living Blue, with EXIT open or closed. The model allows either outcome of each removal and final movement ballot. It checks that the successor is the first surviving seat after the preceding builder, that survivors have had their nomination opportunity unless alone, and that every play ends given eventual action or expiry. Counterexamples exposed three deliberately faulty rules. They adjudicated a blocked edge during nominations, retained a removed successor, or reopened a final vote indefinitely. [Specification](../formal/FinalOpening.tla) · [Checks and expected failures](../formal/check_opening.sh)
- **Connection to the referee.** In Python, 862 penultimate nomination histories checked successor, opening and last-Blue precedence for the same seats and edges. Across the 128 faces that admit entry from the west, 5,120 legal last builds and 20,736 projected settlement comparisons agreed. A separate enumeration checked 2,184 Yes/No/timeout ballot vectors across both endings with one to six living seats and a removed seat before the proposer. The geometry proof ranges over arbitrary boards. The executable comparisons exercise selected concrete boards. [Referee checks](../formal/final_conformance.py)

**A real difference for a voter.** Give the Blue proposer either face 40 or face 8 and give the unused face to Red. Keep P1’s hand, role, setup supply and the open EXIT edge identical. In the old ending the builder can place the held face north of START before proposing EXIT. Suppose Blue P1 approves only when that square shows 40. With the builder voting Yes and Red voting No, the two old games now have different winners. Under the adopted ending P1’s complete seat views at the ballot are identical, and the same policy rejects in both worlds. This is a legal, intentionally signal-sensitive policy. It demonstrates a lost public signal, while leaving open how much human players value it. The same referee check constructs all four games.

## Six additional local-model games

Each pair started with the same hands, store, seats, role assignments and draw seed. Open-EXIT deals begin one square west of EXIT with one bag tile. The approach deal begins at (−2, −1), three tiles in the bag, so Blue must make progress immediately. All three seats used independent persistent sessions on Qwen3.5 9B Q8 with an 8,192-token context, 60-second decisions and up to 20 seconds for early-opening discussion. Games ran separately. The two open-EXIT pairs used opposite ordering of endings.

| Deal | Old ending | Adopted ending | Model calls, old / adopted | Missed decisions, old / adopted |
| --- | --- | --- | ---: | ---: |
| Blue proposes first | [Offered EXIT, Blue won 2–1](blue-first-base-2/record.json) | [Offered EXIT, Blue won 2–1](blue-first-base-2-final-attempt/record.json) | 32 / 14 | 0 / 0 |
| Red proposes first | [Stayed, Red won](red-first-base-2/record.json) | [Stayed, Red won](red-first-base-2-final-attempt/record.json) | 21 / 3 | 0 / 0 |
| Three-turn approach | [Red on distance, turn 2](approach-base-2/record.json) | [Red on distance, turn 2](approach-base-2-final-attempt/record.json) | 57 / 97 | 0 / 1 |

In the adopted Blue-first game P2 publicly promised Yes, identified themself as Red, and voted No. The record establishes the discrepancy and leaves intent unresolved. In both approach games the first step passed unanimously and the second builder placed north of START and stayed, leaving two steps to EXIT with one tile. The adopted game included a timed-out return. Neither approach exercised the final opening. Each record sits beside its seat call receipts and timing. Workstation memory contention overlapped the games, so elapsed times and the missed return cannot establish a cost of either rule.

This panel exercises the two teams’ control over the final proposal. It offers little basis for predicting balance or enjoyment. The previous 484 projected historical and scripted games preserved every winner, but 17 of the 20 final actors in the historical panel would have been making their first placement. The strongest reason to revisit the decision would be hearing that players miss building or reading that last signal. [Previous panel and denominators](../final-attempt/README.md#count-after-applying-the-distance-rule)

## Reproduce

From the repository root, enter the default shell with `nix develop` or use the project’s direnv setup.

```sh
bash experiments/formal/check_final.sh
bash experiments/formal/check_opening.sh
python -m experiments.formal.final_conformance
python -m experiments.final_attempt
python -m footsteps view experiments/final-choice/blue-first-base-2-final-attempt/record.json --omniscient -o /tmp/blue-first.html
```

For fresh model games run the following once per case and ending, using new output directories. Model generation and inference scheduling can vary. Replaying a saved record fixes every actual draw, vote and timed-out choice.

```sh
python -m experiments.final_choice blue-first base-2-final-attempt /tmp/new-blue-first /tmp/new-blue-first-private
```

Cases are `blue-first`, `red-first` and `approach`. The study harness also accepts `base-2` for its historical control. New games of Footsteps use `base-2-final-attempt`, the existing trial identifier. Archived games replay under the identifier in their record.
