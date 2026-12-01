# Can a 27B seat use movement-ballot thinking on the live clock?

Use the base RANA-layout 27B checkpoint in every seat. The two fast references are independent games on the same deal. Blue and Red substitutions give just the focal seat up to 1,536 native thinking tokens per owed movement ballot. If the seat exhausts the allowance it can still use the ordinary fast tools on the original deadline. Construction, discussion, nominations and removal ballots stay fast. The direct comparisons are within this checkpoint and clock. [Registered plan](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7320608273) · [Preceding 9B panel](../rating-pilot/README.md)

## What the 27B actually did

All four games ended in Red wins. All 117 required choices arrived before deadline. Each game had the same opening placement, movement proposal and ballots. P0 Blue and P2 Blue voted to move north onto the new tile; P1 Red voted against. The marker got one square closer to EXIT, but its only way off the landing was west. Even granting every unbuilt square every connection, there was no route to EXIT in the five remaining moves. From the same deal and draw stream, changing only P0's vote to No preserves a Blue win: after P1 passes, P2 nominates Red P1, the Blues remove P1 over its No, P0 passes and the cooperative route policy (choice seed zero) finishes on turn four.

| 27B lineup | Winner | Timely decisions | Play time | Focal thinking ballots |
|---|---|---:|---:|---|
| All fast (anchor) | Red T5 | 30/30 | 7m21s | — |
| All fast (independent repeat) | Red T5 | 30/30 | 6m10s | — |
| Blue P0 thinker | Red T5 | 30/30 | 6m29s | 1 direct vote |
| Red P1 thinker | Red T4 | 27/27 | 8m08s | 2 cap stops, 2 fast retries |

The two independent fast tables first differed at event 17, well after Blue's opening vote had closed the route. Blue's thinker spent 82 tokens (4.5 seconds) on the pivotal Yes. Its reasoning favored the decrease in distance. Red's thinker identified the west-only exit in its first draft and reached the 1,536-token ceiling while still considering the geometry. It subsequently voted No on a fast retry. That vote could not overturn the other two Yes ballots. Red's second ballot was pivotal for the landing, but the opening had already settled which team could win. This one selected deal gives no separation in strength by wins. [Game-level receipts](tables.json)

On the reconstructed 9B return ballot, both 27B policies voted Yes and preserved Blue's chance. Fast took 3.1 seconds. Thinking spent its full allowance without a tool submission, followed by a fast Yes, taking 36.8 seconds in all. The saved draft correctly identified that rejecting the step loses immediately. Both policies received byte-identical initial messages and offered tools. Compared with the earlier live 9B No, these are fresh private conversations. They isolate thinking within 27B and do not establish a checkpoint ranking. [Matched ballot receipts](return.json)

## Design

Deal 740105 was selected for the known pivotal return ballot in the earlier 9B table. P0 is the focal Blue, P1 the only Red, and P2 Blue. The initial hands, roles, draw seed, START at (−2,−1), six-tile bag, 16k context, temperature zero, inference seed 1, 100-second decision clock and 35-second discussion clock match the previous panel. The four fresh sessions played in the order Blue substitution, repeat reference, anchor reference, Red substitution. Each game has three private conversations and one shared inference queue. Public game-level scorecards identify model, setup and full record by digest. Compare each substitution to both references.

A separate pair reconstructs T3/20 from the original 9B archive. P0 had publicly promised No on returning to START. With the other two ballots fixed, P0's No loses immediately and its Yes preserves a verified Blue continuation. Give the 27B voter the same public exchange and own preceding statement in both conditions. Start with a fresh private conversation. Check the initial model-visible messages and tool schemas by digest. Settle with the archived other votes only after the focal choice. The reconstructed seat has no access to the later outcome or other votes.

The mixed-model check uses an older EXIT ballot with opposite goals for Blue and Red. Alternate ordinary native tool requests at 16k between 9B and one installed partner at a time. Each ballot starts a fresh session and may spend up to five calls within 100 seconds. The alternating sequence is 9B Blue, partner Blue, 9B Red, partner Red, 9B Blue. Read the resident model list after each ballot and measure the backend's load duration. An accepted Yes or No counts as a legal submission. Approval serves Blue and rejection serves Red. These short ballots test compatibility and model residency. [Partner selection rule](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7320717987)

## Which checkpoints can share a live table?

With the workstation voice services active, Qwen3.5 9B Q8 and Qwen3.5 4B stayed fully on the GPU together at 16k. The backend reported 9.54 and 3.65 GB respectively. After the initial loads, alternating requests spent about one millisecond on loading. Each model voted Yes as Blue and No as Red on the same EXIT proposal. Llama 3.1 8B remained loaded with 9B, but only 70.6% of its reported bytes were in VRAM. It submitted neither ballot within the five-call probe. It tried the movement-vote tool twice as Blue and repeatedly inspected its role as Red. [Alternating requests and residency](partners.jsonl)

On a complete all-fast table, 4B played Blue P0 with 9B in the other two seats. All 58 decisions arrived on time across six turns, with 27 public remarks in 5m06s. Three of P0's six movement ballots were pivotal. On the final turn, 4B publicly identified EXIT as an immediate Blue win and voted Yes with P2 over Red's No. Earlier P0 had endorsed a retreat as progress, so the finishing vote and the team win are a useful compatibility demonstration with mixed strategic play. All four 27B games had zero remarks. [Mixed-game scorecard](mixed.json)

After selecting 4B, we also tried the installed Qwen3 8B Q8 under a temporary voice pause. It cast a native ballot in both roles, approving EXIT both times. The resident list showed only the most recently requested checkpoint, fully in VRAM. After 8B's first load of 22.5 seconds, switching back and forth took 4.2–5.2 seconds of backend loading on each request. Memory placement and latencies describe this server, its other GPU clients, the quantizations and the selected context. [Qwen 8B alternating requests](same-size.jsonl)

Finally we directly alternated the 9B and base 27B checkpoints with voice paused. The resident list contained only the just-requested model after every ballot. Across four switches the backend spent 5.15–6.54 seconds per switch loading, 23.52 seconds of the 31.28 seconds of total ballot wall time. Both models cast the team-serving vote in both roles. This makes a head-to-head game feasible, but frequent tool calls by different seats could spend a substantial part of the clock loading weights. The measurement covers short ballots with recently used model files on this host. All three speech-release wrappers verified restoration of the initial voice services. [Direct 9B/27B switches](direct-pair.jsonl)

## Reproduce

Run with the locked development shell, Ollama on localhost and fresh destination directories. The first command runs four complete games. Repeating it without the second path reports the local results offline. The fixed return ballot requires the archived referee record whose SHA-256 appears in the preceding panel's 740105 Blue receipt. Keep the table records, private traces and omniscient HTML local.

```sh
python -m experiments.rating_rana /tmp/rana-tables /tmp/rana-owner
python -m experiments.rating_rana /tmp/rana-tables
python -m experiments.rating_return /tmp/rana-return .private-playtests/rating-pilot/740105-blue/table/game.json
python -m experiments.rating_residency /tmp/partners.jsonl
python -m experiments.rating_mixed /tmp/mixed-table /tmp/mixed-owner qwen3.5:4b
python -m experiments.rating_residency /tmp/same-size.jsonl --partner qwen3:8b-q8_0
python -m experiments.rating_residency /tmp/direct-pair.jsonl --partner footsteps-qwen3.8:27b-rana-layout
```
