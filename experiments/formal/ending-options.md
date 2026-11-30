# Which dead turns are worth removing?

The distance ending studied here was adopted in base-2. The comparison below uses base-1 records. [Current rules](../../docs/rules.md#move)

**Try a public distance ending at the next paper comparison.** Once the marker has moved or stayed, award Blue its normal EXIT win. Otherwise, if the number of horizontal and vertical steps to EXIT exceeds the number of tiles left in the bag, award Red the win before nominations. Equality keeps play alive. One group move can close at most one square of distance and one bag tile pays for one group move. Even perfectly helpful draws, builders and voters cannot overcome a deficit.

On the printed four-east, two-north layout, eight bag tiles give two spare steps. Moving closer spends none of this margin, staying spends one and moving farther away spends two. At zero margin the next step can still rescue the expedition by moving closer. At negative margin it cannot. A facilitator can track two spare steps on paper instead of recounting an opaque bag. Use the endpoint counts if a group loses track. This version checks only after movement. Reachable openings and the normal final-draw EXIT precedence are preserved.

## What would it have cut?

The [offline comparison](../ending_rules.py) applies each rule independently to identical base-1 histories. At each movement settlement it first gives the existing referee its normal termination check. It then inspects the public floor and bag count at the remaining checkpoints. As a more demanding reference, the final row checks every nonterminal frame, including the build and the vote on a particular pending destination.

| Award Red if this condition holds | Games stopped early | Subsequent movement rounds | Subsequent decision slots |
|---|---:|---:|---:|
| Distance exceeds bag | 42 | 118 | 1,149 |
| Distance exceeds bag or current tile has no outgoing port | 42 | 124 | 1,287 |
| Marker is in a permanently sealed component | 12 | 45 | 504 |
| Distance exceeds bag or component is sealed | 42 | 138 | 1,384 |
| Full optimistic certificate at movement settlement | 42 | 141 | 1,393 |
| Full optimistic certificate at any public frame | 42 | 162 | 1,450 |

All 42 early endings in the distance row were Red wins. All 38 Blue wins survived every check. The denominator is 80 completed games, 27 distinct serialized setups, 377 movements and 3,988 decision slots. One unfinished record was excluded. The distance check alone would have omitted 1,113 of 3,853 slots in the 67 multiplayer games. A slot counts a placement, return, proposal, nomination, or an individual ballot, including timeouts. Wall-clock savings, enjoyment and behavior after announcing the rule were not measured. Repeated deals and heavy nomination rounds affect these totals. Reproduce with `python -m experiments.ending_rules` from the repository root.

Checking distance caught every archived loss *eventually*. It can miss a permanent trap for several turns. In named-23 the turn-two placement sealed the marker and left 148 slots. Checking the sealed component after movement would cut 142. The distance check would cut 88. In four-seat polling, the marker stepped to (−3, 0) with two bag tiles left and EXIT at (0, 0). Simple counting would end the game right there, with 21 slots left. Use these two positions to see whether the added work of tracing exits is worth doing at the table. [Sealing placement](../ballots/named-23/game.json) · [Distance loss](../ballot-polling/four/game.json) · [Certificate proof and interpretation](followups.md)

## A simplification of the final turn

There is no ordinary base-1 position where the final build can open the winning step. The marker stands on an occupied tile, EXIT is already placed, and neither tile can be overwritten. If they share a traversable edge, the builder could already propose EXIT. Otherwise, any available landing still leaves the marker short when the bag expires. Among 61 last builds, 20 began with the EXIT step open. All 20 were proposed and carried. The other 41 ended with 21 proposals to other tiles and 20 stays. The new tile could change **where** the expedition lost and what the builder revealed about its hand and intentions.

Test this as a separate variant: *When a builder starts a turn with one bag tile left, make a final attempt. Leave the tile in the bag. If there is a legal step from the marker to EXIT, the builder may propose it or stay. Resolve an EXIT proposal with ordinary discussion, voting and the builder's tie-break. Any outcome short of EXIT awards Red the win. If there is no legal EXIT step, Red wins immediately.* This applies to a one-tile starting bag too. Previous-turn nominations still occur under their ordinary rules. Every ordinary construction turn can now use a single instruction: draw two, place one, return one.

That variant alone would have removed 146 recorded decision slots. Its costs include losing the final build as a public signal and a possible last chance for a surviving player to place a tile. The open-EXIT branch must keep an actual decision. In the existing majority fork a Red seat can block the final move or let Blue through. The script checks both winners on that fixture outside the archive totals. A strict Red-majority ending would erase that difference and make continuation reveal information about past removals. [Majority fork](../nomination-publicity/README.md) · [Continuation and role knowledge](epistemic.md)

## Which actions still earn their place?

- **Forced stay.** In 81 of 377 proposal windows the marker had no legal step. Even with the distance ending, 49 such windows would still be played. A referee could record a public forced stay immediately after the build, then settle movement normally. Two archived forced stays were timeouts, so this would also change what the table learns about responsiveness. A blocked marker can gain a way out after a later build. Ending the whole game at every forced stay would be unsound.
- **Two-seat movement votes.** The nonbuilder cannot change a movement result, but players split four of 18 ballots and the builder voted No on its own proposal nine times. Treating a proposal as an irrevocable Yes would erase an exercised option to reconsider after discussion. Keep the ballot for the first trials. A later fast two-seat procedure could give the other seat the floor and ask the builder to confirm at the end. It would lose the public record of the other seat’s vote.
- **Single-face private returns.** Only eight of 316 return decisions had a single legal face. A visible shortcut conditional on the hand would reveal something about that hand. There is little payoff for changing the paper rule here.
- **Rotation and nominations.** Rotation still gives the same private hand several ways to build. A passed nomination can signal whom the seat is willing to keep. The revised half-arrow print addresses a reported usability problem directly. Collect evidence about rotation cost and sitting out separately before adding either change to the ending trial. [Rotation question](https://github.com/othercriteria/footsteps/issues/54) · [Earlier design review](../../docs/design-review.md)

## Trial order and player aids

Announce the distance rule before setup. Use matched settings and fresh shuffled deals for a base-1 table and a variant table. If there are two groups, reverse which rule they learn first. At each would-be ending, record the frame, whether the players already saw the loss, what action they still wanted, and whether counting interrupted the game. On the control table continue play and record actual time left. Keep the rule if participants can apply it unaided and regularly welcome the early settlement. If people want to finish deducing roles after the route dies, try a brief final accusation or debrief outside scoring before cutting more game. Test the final-attempt variant on its own, especially with a player who would have had their first build on the last turn.

Only after settling the rules, try a player-requested explanation in replay. A public query can say “Three steps to EXIT, two moves left” or display the board edges used in a seal. A search that finds an optimistic path can answer “no public proof of loss.” It cannot promise a win. A separate living-Red-count query must use the announced rule and precisely the caller's allowed observations. With two Blue and two Red at setup, the public base-1 interval after one removal is one to two living Reds. Under the announced majority ending, continuing in that state pins it to one. Expose the same public explanation to people and models, and record when an agent requests it. Showing an unsolicited answer to a deduction puzzle is itself a gameplay treatment. [Deferred player-aid question](https://github.com/othercriteria/footsteps/issues/166)

The comparisons are offline. A digital trial changing termination, final construction or forced-stay recording needs an explicit rules variant and replay fixtures for both endings, including the last-step tie. Existing base-1 records continue to adjudicate under base-1.
