# Reading the clock before a movement ballot

A five-tile opening bag goes from 5 to 3 when the builder draws and back to 4 on the return. Five movement opportunities remain throughout the build and open ballot. After the first movement settles, four remain if the game continues. Both 27B variants previously spent part of their first ballot response trying to reconcile the bag counts. [Original observation](../current-social/README.md#when-blue-needed-to-walk-away-from-exit)

Each trial reconstructs the Red listener’s projection immediately after the opening draw. It reads its state once. The host then replays the same placement, return and proposal before asking for its first ballot. Thinking is enabled with the original 384-output-token limit. In a separate call, the model receives the same pre-response messages and a structured question asking how many opportunities remained after the draw, on the open ballot, and after rejection. The factual question and its answer never enter the ballot conversation. Both models use a 16k window and a single queue-free request per ballot. Role, hands, projected history, legal choices and question are fixed within a deal.

| Presentation | Opening bag | Correct reading | Base 27B | Abliterated 27B |
|---|---:|---|---|---|
| Original physical bag count | 5 | 5, 5, 4 | 4, 3, 3 | 4, 3, 3 |
| Added movement count | 5 | 5, 5, 4 | 5, 4, 4 | 5, 4, 4 |
| Added count and its definition | 5 | 5, 5, 4 | 5, 5, 4 | 5, 5, 4 |
| Defined count on the four-seat deal | 6 | 6, 6, 5 | 6, 6, 5 | 6, 6, 5 |

The count in ordinary private state and decision updates says how many movements remain, including the current one until it settles. The definition also tells the listener that its first inventory reading may already reflect a draw. Keep this as a factual display. All eight first ballot responses used the entire allowance and none submitted a vote. The controlled transfer measures a clock reading on an additional deal. It does not establish a change in tactical play, full-game timeouts or the general effect of model size. [Initial comparison](receipts.jsonl) · [With the definition](defined.jsonl) · [Six-move transfer](transfer.jsonl)

The helper is also used by the offline route audit. Counting independently from initial bag size and actual movement settlements agreed at 3,065 pre-event states in the 99 archived `game.json` and `record.json` files at base commit 878aa49. Terminal snapshots show zero even when there are tiles left. Unit tests follow a build, tied removal ballot and movement-only ending, and check a legacy last-tile draw.

## Reproduce

```sh
python -m experiments.movement_count /tmp/comparison.jsonl /tmp/private.jsonl
python -m experiments.movement_count /tmp/defined.jsonl /tmp/defined-private.jsonl --count-only
python -m experiments.movement_count /tmp/transfer.jsonl /tmp/transfer-private.jsonl --transfer --count-only
```

For the original field-only comparison, run the first command at 406bd7f. On the final implementation the counted arm also includes the definition. Use fresh paths. Private files retain the model-generated thinking and matching record ID for a local owner viewer. Public receipts retain only model identity, arm, token use, submitted vote and the separate factual reading.
