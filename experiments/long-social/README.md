# Can an opening advantage carry into a second Blue build?

Nine fresh social games put Blue P0 at START (-2,-2) with EXIT at (0,0), one tile per initial hand and five tiles left in the bag. P0 runs 4B twice independently and 9B once on each of three consecutive, unscreened deals. Both other seats use 4B throughout. P1 is Red on 740701 and 740703, P2 on 740702. Each table starts with three fresh sessions and its assigned deal’s draw seed. Different returns can change later draws. The player briefing, clocks, discussion and tools match the [preceding short-board study](../strength-controls/README.md). [Schedule registered before play](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7354545319)

The referee replays every table. Count a P0 build as an opportunity before a public route proof if the board and remaining turns had not already ruled out Blue before the placement. A certificate can prove a loss; failure to find one is weaker than a winning continuation. The build report also enumerates P0's legal tiles, squares and rotations and records whether any would have immediately connected the marker to EXIT in the time available. A built route still requires the appropriate proposals and votes.

## An eastward step that loses the game

In the 9B game on 740701, P0 places face 74 east of START at (-1,-2) and proposes walking onto it. The tile accepts a step from the west. Its only exit points south. All three players vote Yes. Even granting every empty square every arrow, there is no route to EXIT within the four remaining steps. One turn later P0 votes Yes to a southward step that ends the game immediately for Red.

Two legal recoveries preserve the deal, realized first draw, tile, square and returned face. In one, P0 rotates face 74 by 180 degrees: it still accepts a step from the west, and now exits north. The same unanimous opening vote passes. In the other, keep rotation zero; both Blues veto the step over Red's Yes and the marker remains on START. In both continuations Red passes on the first nomination, Blue P2 nominates Red, and both Blues remove it over its No. Cooperative route play with the original draw stream and choice seed zero then reaches EXIT on turn four or five respectively. These are counterfactuals; at the opening Blue could see the arrows but had no evidence that Red would consent to the later play. [Observed table](records/740701-9b.json) · [Rotate](opening-rotate.json) · [Veto](opening-veto.json)

## Reproduce

Use the locked development shell and local Ollama with qwen3.5:4b and qwen3.5:9b-q8_0. The first command plays the registered block, or accepts a single scheduled seed and arm. It needs a fresh destination. The remaining commands run offline.

```sh
python -m experiments.long_social /tmp/long-social-games
python -m experiments.long_social_report experiments/long-social/records
python -m footsteps replay experiments/long-social/opening-rotate.json
python -m footsteps view experiments/long-social/records/740701-9b.json --omniscient -o /tmp/long-opening.html
```
