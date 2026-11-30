# Current social play with local models and blinded guest seats

## How the tables were played

Every table used the adopted distance and movement-only final-turn rules. Each automated player had its own persistent session, its private hand and role, attributed public history, ordinary action and read tools, private hand rotations, and the standard immediate movement-result notice. No coalition oracle, route certificate, or terminal-choice retry was added. The players could speak before votes. Each seat could use up to 384 thinking tokens on a movement ballot. The other calls used the ordinary non-thinking request. Windows were 100 seconds per decision and up to 35 seconds for discussion, with early voting after all speaking rights had been exercised. One GPU served one request at a time. Timing files identify the model weights by digest. Referee records preserve the dealt hands, rotations, chance results and accepted choices.

| Deal | Seats and hands | Post-deal bag | START / EXIT | Comparisons |
|---|---|---:|---|---|
| 18101 | 2 Blue, 1 Red, one tile per seat | 5 | (−2, −1) / (0, 0) | RANA-layout 27B, abliterated RANA 27B, Qwen3.5 9B Q8, and one guest replacing the first Blue at the base 27B table |
| 18102 | 3 Blue, 1 Red, two tiles per seat | 6 | (−2, −1) / (0, 0) | Abliterated RANA 27B with and without a guest replacing Red |

Each seed shuffled the printed kit and roles. The study used the indicated number of tiles from each starting hand and bag. Tables on the same deal use the same initial layout, deal and draw RNG; subsequent private returns can change the bag. Each guest was a fresh GPT sub-agent given only the written rules and its dedicated packet terminal. Blinding used separate conversation contexts and instructions restricting file access, on a shared workstation. Guests could submit legal commands, contribute a public remark during an opportunity and save a private observation. Neither guest was shown the seed, the comparison arms, the other hands, or another seat's notes. A final debrief was requested before giving the guest any role reveal. This is a comparison of complete seat interfaces, including timing and tool differences.

## Two ways Blue won the same deal

In the pilot, local Blue P1 had both a winning connector and a trap in hand. At T2/10, placing face 182 at (−1, 0) opened an existing route to EXIT. Placing face 12 there at rotation zero would have made arrival impossible within the remaining moves. P1 built the connector. On the next turn Red P2 could propose EXIT, stay, or propose the detour it had just built. It chose the detour north. Approving it at T3/21 would have put EXIT out of reach even with perfect future tiles, while rejecting it preserved the EXIT edge. Both Blue players rejected it, each pivotal, and both approved EXIT on turn four. This is a case of useful opposition despite an eventual Red loss. The route proof comes from replaying the position. It does not tell us which parts of that proof a player understood. [Pilot record](short-base-pilot/record.json)

In the guest game, Blue P0 rotated the same opening face and walked north. It publicly asked for west entry and east exit at (−1, 0) before it could know anyone would draw such a face. P2 cast the only No. P0 cited the named ballot in its nomination, P1 joined it, and Red lost its seat before building. P1 then placed face 182 at rotation one, meeting the request exactly. The two remaining players completed the three-step route. P0's pre-reveal debrief identified the opening ballot as its evidence. With the two actual Blue ballots fixed, a Red Yes would have produced the same first landing and removed the clue P0 cited. Red did not know those ballots in advance. The guest also reported that hands and placement history named compass directions, while the guest board packet required mentally decoding older faces or locating the placement in history. [Guest record](short-base-guest/record.json)

## When Blue needed to walk away from EXIT

In the fully resident base-model repeat, Blue's opening tile at (−1, −1) admitted the marker but its only exit pointed back to START. Blue P1 then built east of the marker, where the new tile could never be entered directly from the marker. At T2/12 the table had four movement opportunities including this one. Staying put made EXIT unreachable in time. Returning west to START would increase Manhattan distance from two to three, but leave exactly three moves and a northern approach. The first public loss certificate appears immediately after P1 chose to stay.

There is a legal winning continuation from the exact private deal and draw stream. Approve the retreat, remove P2 using the two Blue votes, then build 153 at (−2, 0) and return 44. With only two tiles in the bag, P1 then necessarily draws 44 and can build it at (−1, 0). The marker reaches EXIT on the movement-only final turn. This witness shares the first eleven recorded events and uses no Red vote for the retreat or removal. Finding it retrospectively uses hidden cards and seats. Recognizing the narrower public fact that staying loses requires neither. [Observed table](short-base/record.json) · [Counterfactual referee record](retreat-witness.json)

## Hardware during the pilot

The first RANA-layout table began with Ollama reporting 90% GPU / 10% CPU. The workstation voice target and its three backing services were active. We stopped the voice target during this pilot. Ollama reported the entire model resident in VRAM by the end of the same game. With the inference queue idle between tables, two fixed 128-token generations produced 48.6 and 47.7 tokens/s before an explicit model reload and 47.9 and 48.1 after it. Both measured pairs ran fully resident. The original 90% placement has no matched decoding measurement. Treat the pilot as a separate observation. [Before reload](before-reload.json) · [After reload](after-reload.json)

## Reproduce

```sh
python -m experiments.current_social 18101 base /tmp/fresh-run /tmp/fresh-private
python -m experiments.current_social_report /tmp/fresh-run/game.json
python -m experiments.current_social_report experiments/current-social
python -m footsteps view experiments/current-social/short-base/record.json -o /tmp/short-base.html
```

Choose `base`, `abliterated`, or `9b`. For a blinded guest, use `--exchange /tmp/fresh-exchange` with a separate operator reading only its copy of the rules and using `seat.py next` and `seat.py submit`. The other deal is 18102. The model runner requires localhost Ollama. Use new directories for each run. For the small hardware check, run `python -m experiments.current_social_speed /tmp/fresh-speed.json` with the Ollama queue otherwise idle. For an owner viewer of a fresh all-local three-seat table, run the following. A guest seat writes its observations to its own `seat-N.jsonl` in the private directory in place of a thinking file. Archival referee JSON contains the full deal and is for use after play. The HTML public view hides hands and roles during play.

```sh
python -m footsteps view /tmp/fresh-run/game.json --omniscient --notes /tmp/fresh-private/thinking-0.jsonl --notes /tmp/fresh-private/thinking-1.jsonl --notes /tmp/fresh-private/thinking-2.jsonl -o /tmp/owner.html
```

The saved record replays deterministically; rerunning a live table can change choices, queue order and timeouts.

The offline report enumerates legal placements from the builder's own hand. A built path within the movement budget is evidence of a cooperative winning line. A missing route even with all unbuilt squares treated as open is a public loss certificate. For a placement, the current landing must already exist. Positions between these bounds stay unresolved. At a movement vote we fork the referee through approval and rejection. A seat is *pivotal* if changing only its vote changes the landing with all other recorded ballots fixed. Whole-game outcomes, local tactical opportunities, and a player's stated beliefs answer different questions.
