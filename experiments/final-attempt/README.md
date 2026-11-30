# Does the last tile need to be placed?

This is the original paired trial. The [adoption decision and further verification](../final-choice/README.md) supersede its pending paper decision.

**Keep the movement-only final turn available for a paper trial.** The rule simplifies every ordinary build to “draw two, place one, return one.” The distance ending already removes most of the dead turns that originally motivated the change. The remaining question is what people value about making the last placement. [Trial rules](https://github.com/othercriteria/footsteps/blob/1431709/docs/rules.md#final-attempt-trial) · [Printable kit](https://github.com/othercriteria/footsteps/blob/1431709/playtest/final-attempt.pdf)

## What can the last build change?

At the start of the last turn the marker stands on a tile, EXIT is already on the floor, and both tiles have fixed edges. A newly placed tile cannot change whether the existing marker can step directly onto EXIT. With one movement left, every other landing loses for Blue. If the edge is closed, the variant can award Red the win immediately. If it is open, the active seat still controls whether to propose EXIT and the voters still control the ballot. A final placement can reveal something about the builder’s hand or intentions, and a proposal elsewhere can provoke discussion. Those opportunities disappear. Reachable winners at a fixed position and the distribution of winners when players know the rule are different questions.

## Count after applying the distance rule

Replay each historical record under base-2 until it ends. Apply the same events to the trial referee up to the final turn, including the preceding nominations. On the final turn, drop the draw and placement. Keep an EXIT proposal and its actual ballots when the edge is open. Map a different proposed landing to staying since either vote on it loses for Blue. When the edge is closed the referee settles the game directly. Assert the same winner under both referees and the original record. This measures decisions removed from recorded lines of play.

| Panel | Games | Reached last turn | EXIT edge open | Actor's first placement lost | Final decision slots, base-2 → trial | Slots saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Historical social and solo panel after distance cutoff | 80 | 20 | 20 | 17 | 110 → 90 | 20 |
| Recent base-2 agent controls | 4 | 4 | 4 | 2 | 15 → 8 | 7 |
| Four cooperative seats on paper kit, exits policy | 200 | 3 | 0 | 0 | 6 → 0 | 6 |
| Same 200 deals, route policy | 200 | 27 | 27 | 0 | 162 → 135 | 27 |

A slot is one individual choice or one seat’s ballot. The automatic draw and final-attempt opening cost zero slots. All 484 comparisons preserved the winner. The historical panel has 27 distinct setups and one additional unfinished record excluded. Its 20 saved slots are the incremental saving after base-2; the earlier **146** estimate applied the final-turn change by itself to base-1. The 17 missed first placements reflect the short archived games. Both paper-kit policies used four Blue seats, the printed sixteen tiles, two-tile hands, an eight-tile bag, four-east/two-north displacement, and seeds 0–199. These are controls for geometry and turn order. The same-seed runs share deals.

## Announced variant in live model play

Reused the preceding [agent trial](../distance-seats/README.md) deals and local Qwen3.5 9B Q8 runner, 8k context and 60-second decisions. A west-to-east tile or either fully open bag tile can bridge the two-square gap. All seats received the variant in their rules before the first decision. Each table started with two bag tiles and ended with one.

| Table | Winner | Final proposer and choice | Model calls | Missed decisions | Wall seconds |
| --- | --- | --- | ---: | ---: | ---: |
| [Solitaire](solo/record.json) | Blue | P0 proposed EXIT and voted Yes | 19 | 0 | 30.89 |
| [Three seats](social/record.json) | Red | P1 stayed with an open step to EXIT | 78 | 0 | 129.30 |

At the social table P0 nominated P1 just before the final attempt. All three voted No. P1 was Red, became the final proposer and won by staying. P1 had never placed a tile. One base-2 control also ended with a Red builder, who won by proposing a step away and letting the others vote on it. In the other control, the table removed Red and a Blue builder proposed EXIT. These games show why the previous nominations and the choice to stay both matter. Two new games cannot establish a change in balance, bluffing or speed.

## Reproduce

From the repository root:

```sh
python -m experiments.final_attempt
python -m unittest discover -s tests -p test_final_attempt.py -v
python -m experiments.distance_seats solo /tmp/final-solo /tmp/final-solo-private --final-attempt
python -m experiments.distance_seats social /tmp/final-social /tmp/final-social-private --final-attempt
python -m footsteps view experiments/final-attempt/social/record.json -o /tmp/final-social.html
```

Use fresh directories for live games. The per-seat receipts and timing files sit beside each record. The majority-fork regression preserves a last-turn Blue win and a last-turn Red win from the same position. The two- and three-seat ballot tests cover every Yes, No and missed-ballot combination, including a tied vote with the proposer voting No. Other fixtures cover blocked edges, a one-tile initial bag, nominations, and a timed-out stay.

## Paper comparison still to run

Announce the selected ending before seating and dealing. Use the same paper layout, role counts and tile mix for both rules. Alternate which version groups learn first. Mark who has placed a tile. Record the final proposer, whether EXIT was open, what each ballot could change and whether anyone had to consult the turn reference. Ask the final proposer what they still wanted to do, especially if this would have been their first build. Ask one voter what they learned from the last placement in a base-2 game. Distinguish a lost chance to build from a lost chance to affect the result.

If neither game reaches its last turn, try the short two-square setup above as a separate demonstration. Record that it was staged. Promote the variant if groups find the simpler build easier to teach and prefer the last decision with the tile left in the bag. If players value placing their first tile or reading the builder’s final signal, keep base-2. [Track paper observations](https://github.com/othercriteria/footsteps/issues/170)
