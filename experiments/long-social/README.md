# Can an opening advantage carry into a second Blue build?

Nine fresh social games put Blue P0 at START (-2,-2) with EXIT at (0,0), one tile per initial hand and five tiles left in the bag. P0 runs 4B twice independently and 9B once on each of three consecutive, unscreened deals. Both other seats use 4B throughout. P1 is Red on 740701 and 740703, P2 on 740702. Each table starts with three fresh sessions and its assigned deal’s draw seed. Different returns can change later draws. The player briefing, clocks, discussion and tools match the [preceding short-board study](../strength-controls/README.md). [Schedule registered before play](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7354545319)

The referee replays every table. Count a P0 build as an opportunity before a public route proof if the board and remaining turns had not already ruled out Blue before the placement. A certificate can prove a loss; failure to find one is weaker than a winning continuation. The build report also enumerates P0's legal tiles, squares and rotations and records whether any would have immediately connected the marker to EXIT in the time available. A built route still requires the appropriate proposals and votes.

## Results

The entries give the winning team and turn. All nine games are included. The rightmost column uses a cooperative route policy with choice seed zero to check that the original deal and draw stream admit a Blue win.

| Deal | 4B in P0 | Independent 4B repeat | 9B in P0 | Cooperative |
| --- | --- | --- | --- | --- |
| 740701 | Red, 4 | Red, 4 | Red, 2 | Blue, 5 |
| 740702 | Red, 3 | Red, 4 | Red, 5 | Blue, 4 |
| 740703 | Red, 3 | Red, 1 | Blue, 5 | Blue, 5 |

Five games reached a second P0 build. In two of those five a public directed-route proof already ruled out Blue. In each of the other three P0 could complete the route immediately. Both 4B players missed it on 740701 and 9B found it on 740703. The live models faced different boards at that point. No player was eliminated in any game. Across the nine tables there was one timeout (a discard) in 214 seat decisions, and the sum of table play times was 26.3 minutes. [Timings and configuration](timings.json) · [Nine referee records](records/)

Increasing the opening distance gave us three live second builds across nine games. A single Blue win on three paired deals gives little information about model strength or compounding. The more discriminating next comparison is the same late placement with the same hand and public history, varying whether the seat carries its previous private conversation. Repeat each condition on multiple boards, including ones chosen before either model plays. Score the submitted placement and how much time and inspection it took.

## An eastward step that loses the game

In the 9B game on 740701, P0 places face 74 east of START at (-1,-2) and proposes walking onto it. The tile accepts a step from the west. Its only exit points south. All three players vote Yes. Even granting every empty square every arrow, there is no route to EXIT within the four remaining steps. One turn later P0 votes Yes to a southward step that ends the game immediately for Red.

Two legal recoveries preserve the deal, realized first draw, tile, square and returned face. In one, P0 rotates face 74 by 180 degrees: it still accepts a step from the west, and now exits north. The same unanimous opening vote passes. In the other, keep rotation zero; both Blues veto the step over Red's Yes and the marker remains on START. In both continuations Red passes on the first nomination, Blue P2 nominates Red, and both Blues remove it over its No. Cooperative route play with the original draw stream and choice seed zero then reaches EXIT on turn four or five respectively. These are counterfactuals. Blue could inspect the arrows at the opening. The continuation assumes P2 nominates Red and the two Blues agree to remove it. [Observed table](records/740701-9b.json) · [Rotate](opening-rotate.json) · [Veto](opening-veto.json)

## What the two 4B players did with their second build

On 740701 both independent references rotated face 91 and built north on turn one. They later reached the same marker (-1,-1) with the same hand (16, 121, 74) and two steps left. The marker tile exits only east. The bridge has to go at (0,-1), accept a step from the west and let the marker move north onto EXIT. Exactly three of the 96 legal placements do that: face 121 at rotation 0 or 3, or face 74 at rotation 2. The 4B repeat had another occupied square west of the route, which does not change these solutions.

The anchor previewed face 121 at (0,-1) and received both the west entrance and north exit. In the same build it saved a private summary saying it had already placed face 16 behind the marker. It eventually submitted that placement. The repeat chose a useful face and rotation (121 at 3), but placed it north of the marker at (-1,0). It had made 96 previews and 22 rotation inspections. Neither submission timed out. [Selected private tool receipts](late-inspection.json)

Completing the bridge would still leave Red P1 due to make the final proposal. A legal Blue continuation uses the unrotated face 121, both Blues vote to step east, Red nominates P0, and both Blues defeat the removal. P2 then nominates Red, both Blues remove it over its No, and P2 proposes the step north into EXIT. This is a case where construction and removal both matter. The fork begins from the exact recorded fourth-turn hand. [Fourth-turn continuation](later-build.json)

In two additional trials we restarted P0 from the anchor's seat view at revision 24, including the public history but without its earlier private conversation or hand rotations. Both models completed the bridge within their 100-second clock. Fresh 4B chose face 74 at rotation 2 in 19.86 seconds (29 calls). Fresh 9B chose face 121 at rotation 0 in 12.01 seconds (12 calls). This rules out the simple explanation that the square or rotation was beyond 4B on this hand. These were single, post-hoc trials on a known miss. Sampling variation and the difference in session history are both plausible explanations. [Paired submissions and tool sequence](fourth-build.jsonl)

## When Red takes the bridge square

On 740702 with 9B in Blue P0, the group advances twice. At the start of its third build, Red P2 has 84 legal placements. Nine immediately make a timely route impossible, all at (0,-1). P2 places face 41 there at rotation 0. The new tile allows entry from the west and exits only east. EXIT is north. Rotations 0, 1 and 2 of face 41 all produce a public route proof against Blue; rotation 3 creates a complete route instead. Both Blues vote to enter the tile. By the time P0 builds again on turn four there is no recovery. The player’s words correctly note that the marker would be closer. The build itself secured the win regardless of what the players believed about it. [Observed game](records/740702-9b.json) · [Placement campaign](https://github.com/othercriteria/footsteps/issues/76#issuecomment-7355000120)

## One bridge and two ways to lose the vote

On 740703 with 9B in P0, the eventual winning path does not use P0's first tile. On turn four P0 places face 45 at (-1,0), connecting the marker at (-1,-1) to EXIT. P0 proposes stepping onto the bridge and everyone agrees. Red P1 is the final builder. Staying would immediately win for Red. P1 proposes EXIT instead, publicly explains that approval would lose the game and votes No. Both Blues vote Yes and win. The referee confirms the Red win if we replace the proposal at revision 32 with a stay. The outcome required both a successful second build and an avoidable Red proposal. [Observed game](records/740703-9b.json)

The all-4B repeat on the same deal ends on turn one. P0 proposes moving west. P2 correctly says that the resulting distance is five with four tiles left, but reverses which vote preserves Blue’s chances. All three approve. Rejecting would have kept the marker at distance four. The other all-4B table lasted until turn three, although its approved opening step already supplied a directed-route proof. [Turn-one loss](records/740703-repeat.json) · [Turn-three loss](records/740703-4b.json) · [Ballot follow-up](https://github.com/othercriteria/footsteps/issues/204#issuecomment-7355156585)

[Follow-up on the final proposal with one marker-destination tool](../proposal-destination/README.md)

## Reproduce

Use the locked development shell and local Ollama with qwen3.5:4b and qwen3.5:9b-q8_0. The first command plays the registered block, or accepts a single scheduled seed and arm. It needs a fresh destination. The matched fourth-build probe also uses Ollama. The report and replays run offline.

```sh
python -m experiments.long_social /tmp/long-social-games
python -m experiments.long_social_report experiments/long-social/records
python -m experiments.long_build /tmp/long-fourth-build.jsonl
python -m footsteps replay experiments/long-social/opening-rotate.json
python -m footsteps view experiments/long-social/records/740701-9b.json --omniscient -o /tmp/long-opening.html
```
