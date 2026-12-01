# Can a 27B seat use movement-ballot thinking on the live clock?

Use the base RANA-layout 27B checkpoint in every seat. The two fast references are independent games on the same deal. Blue and Red substitutions give just the focal seat up to 1,536 native thinking tokens per owed movement ballot. If the seat exhausts the allowance it can still use the ordinary fast tools on the original deadline. Construction, discussion, nominations and removal ballots stay fast. The direct comparisons are within this checkpoint and clock. [Registered plan](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7320608273) · [Preceding 9B panel](../rating-pilot/README.md)

## Design

Deal 740105 was selected for the known pivotal return ballot in the earlier 9B table. P0 is the focal Blue, P1 the only Red, and P2 Blue. The initial hands, roles, draw seed, START at (−2,−1), six-tile bag, 16k context, temperature zero, inference seed 1, 100-second decision clock and 35-second discussion clock match the previous panel. The four fresh sessions played in the order Blue substitution, repeat reference, anchor reference, Red substitution. Each game has three private conversations and one shared inference queue. Public game-level scorecards identify model, setup and full record by digest. Compare each substitution to both references.

A separate pair reconstructs T3/20 from the original 9B archive. P0 had publicly promised No on returning to START. With the other two ballots fixed, P0's No loses immediately and its Yes preserves a verified Blue continuation. Give the 27B voter the same public exchange and own preceding statement in both conditions. Start with a fresh private conversation. Check the initial model-visible messages and tool schemas by digest. Settle with the archived other votes only after the focal choice. The reconstructed seat has no access to the later outcome or other votes.

The mixed-model check uses an older EXIT ballot with opposite goals for Blue and Red. Alternate ordinary native tool requests at 16k between 9B and one installed partner at a time. Each ballot starts a fresh session and may spend up to five calls within 100 seconds. The alternating sequence is 9B Blue, partner Blue, 9B Red, partner Red, 9B Blue. Read the resident model list after each ballot and measure the backend's load duration. An accepted Yes or No counts as a legal submission. Approval serves Blue and rejection serves Red. These short ballots test compatibility and model residency. [Partner selection rule](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7320717987)

## Reproduce

Run with the locked development shell, Ollama on localhost and fresh destination directories. The first command runs four complete games. Repeating it without the second path reports the local results offline. The fixed return ballot requires the archived referee record whose SHA-256 appears in the preceding panel's 740105 Blue receipt. Keep the table records, private traces and omniscient HTML local.

```sh
python -m experiments.rating_rana /tmp/rana-tables /tmp/rana-owner
python -m experiments.rating_rana /tmp/rana-tables
python -m experiments.rating_return /tmp/rana-return .private-playtests/rating-pilot/740105-blue/table/game.json
python -m experiments.rating_residency /tmp/partners.jsonl
```
