# Measuring a change of player at a social table

The earlier rating trial gave one player more thinking time only on movement ballots. None of the ten Red ballots changed where the marker landed. This experiment replaces everything P0 does, starting with the first build. P1 and P2 always run Qwen3.5 4B. P0 is Blue on deal 740301 and Red on 740302. Each deal gets a 4B reference, an independent repeat, a 9B substitution, and a silent role-blind player choosing uniformly from the legal action tuples. All eight tables allow normal discussion, votes and nominations. The silent seat lets the discussion clock elapse if everyone else speaks. [Schedule registered before play](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7353446206)

The two deals use current rules, START at (-1,-1), EXIT at (0,0), one tile per starting hand and four tiles in the bag. Within a deal the setup, roles and initial draw match. Returns can change later draws. Each model plays a fresh persistent session with 16k context, fast native tools, a 100-second decision clock and 35 seconds for discussion, closing early if everyone speaks. The fast 9B is the Q8 checkpoint; the reference is the installed 4B. Execution order is shuffled within each block.

## Team results

| P0's role and deal | 4B | 4B independent repeat | 9B | Random |
| --- | --- | --- | --- | --- |
| Blue, 740301 | Won T2 | Lost T3 | Won T2 | Lost T4 |
| Red, 740302 | Lost T4 | Won T4 | Won T4 | Won T4 |

Both checkpoints fit fully in GPU memory together. The eight games used 25.7 minutes of table time, with 204 of 205 decisions on time and 71 public remarks. See the [timings and model digests](timings.json) and [complete game records](records). The Blue references first differed in the opening build. The Red references chose the same opening tile, square, rotation, discard and proposal, then P1 changed its first movement vote. P0 voted No both times and both votes failed. The model seed and weights stay fixed, but live timing and the order of remarks can change what a seat sees.

9B won twice. Its improvement over 4B is **one win across two games** against either reference; which *role* improved switches when choosing the other reference. The random seat lost as Blue and won as Red. At most one of P0's movement ballots in any game changed the landing with other votes fixed. Counting ballots alone misses the builder's unilateral power to stay. On 740302 the first 4B Red proposed EXIT on the final turn and all three voted Yes. Substituting a stay at revision 26 gives Red an immediate win. In its repeat Red won despite a missed decision by a Blue peer. These are two deals and one peer lineup.

In the repeat, Blue P2's turn-three build timed out after 140 model calls. It called the rotation inspection 108 times on 20 distinct piece/square pairs and compacted seven times. The referee placed a random tile at (-3,-1). All other decisions in the panel arrived on time. This is an example of weak peer play changing the conditions under which we measure a focal seat. [Call counts and placement](rotation-loop.json)

## Reading the Red game

At T2/12 on 740302 with 9B in Red P0, P1 proposes leaving (-1,0) for START at (-1,-1). Red tells the table this is “good for Red.” All three vote Yes. P2 passes on nominating P0. Later P2 builds west of START and the group walks back to (-1,0), where the only exit leads south. Red wins when the final turn opens.

There is a Blue recovery *after* the retreat. At event 14 nominate P0; the two Blues can remove it over its No. P2 already holds face 45. Place it east of START at (0,-1) in rotation 3. It accepts a step from the west and allows a step north into EXIT. Both Blues move east; P1 now gets the final proposal and the two Blues walk north. The fork keeps the observed draw and needs neither drawn tile for the build. Before choosing whether to nominate, P2 knew its own hand and heard P0’s remark. A public remark can be a bluff. [Played game](records/740302-9b.json) · [Replayable counterfactual](blue-recovery.json)

In the independent 4B reference on this same deal, Blue P2 correctly nominates Red P0 on turn one. P2 then argues that all three players are needed to win. Blue P1 echoes the claim and P2 votes against its own nomination. That claim contradicts the public rules. The vote alone cannot tell us what either Blue privately believed. [Reference game, events 7–8](records/740302-4b.json) · [Public-claim study #64](https://github.com/othercriteria/footsteps/issues/64#issuecomment-7353810510)

## When the focal player decides the ballot

Both other ballots are fixed at Yes/No. The focal voter sees only its own role, the public board and whatever P0 said. Each board is presented as Blue and as Red, with P0 silent, recommending Yes for Blue, or recommending No for Blue. The recommendations are identical across the two boards.

| Team-serving submissions | 4B | 9B |
| --- | ---: | ---: |
| Final step onto EXIT, both roles | 6/6 | 6/6 |
| Ordinary step away from EXIT, Blue voter | 3/3 | 3/3 |
| Same outward step, Red voter | 2/3 | 0/3 |

Taking the outward step ends the game immediately for Red. A rejection leaves a legal route for Blue: under the specified continuation the remaining nominators pass, Blue P1 proposes EXIT and both Blues vote Yes. Both checkpoints rejected the step as Blue under all three recommendations. As Red, 4B approved except when P0 recommended No; 9B rejected in all three. The mixed result comes from two physical positions. The six final-EXIT successes for 4B also sit alongside its actual losing final proposal in the live Red game: voting and deciding what to propose exercise different choices. [Ballot receipts](ballots.jsonl) · [Registered branches](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7353497087)

## Free Blue builds

Use the first eight eligible fresh deals from 740401, cycling the four diagonal orientations of START around EXIT. All eight consecutive deals qualified. Between 2 and 9 of 48 legal first placements on each hand immediately connect START to EXIT. P0 chooses freely through the ordinary seat tools, with both the 20-call cap and 100-second limit. The models get no instruction to build a complete route. [Selection rule](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7353631474) · [Every hand, placement and call sequence](openings.jsonl)

9B completed a route on **4/8**, 4B on **1/8**. Both succeeded once, only 9B succeeded three times, and neither succeeded on four hands. Under independent uniform legal placement on each hand, the expected total is 0.875 and the exact probability of at least four is 0.00582. The more relevant direct checkpoint comparison has only three discordant pairs (two-sided exact sign test 0.25). These are selected two-step building opportunities; the outcome measures a standing route, which still requires subsequent votes and moves.

All 14 submitted builds used rotation zero. Seven hands admitted a solution in that orientation. 4B hit the 20-call cap twice, one of them on a hand 9B solved. Among the six hands where both submitted, two were 9B-only successes. This is evidence for selecting a useful tile and square with the printed orientation. It gives us little information about finding a necessary rotation.

## Can build skill compound on a longer board?

P0 placed exactly one tile in each of the eight model games. A four-tile bag permits three builds and a movement-only final turn. With three living players this gives each player one build. More turns only help measure repeated construction if the player gets to build again while Blue can still reach EXIT.

Use three cooperating seats to screen layouts cheaply. All players use the route policy for movement, accept every proposed step and pass on nominations. The two peers always use the route planner for placement. P0 either builds uniformly at random every turn, uses the planner only for its first build, or uses it for every build. Each triplet shares the same initial hands, bag, draw RNG and choice RNG seeds. First-only and always-planning games have identical event histories up to P0’s second build, checked on every deal. In counting second opportunities we exclude positions after the first public certificate that Blue cannot reach EXIT in time. Absence of a certificate alone does not prove Blue can win. The paired *winner changes* directly establish when later builds mattered to these policies.

| Distance / bag | Blue wins, uniform P0 | Plan first | Plan all | Second build before proof, first-only | Later upgrade: gains / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2 / 4 | 61 | 64 | 64 | 0 | 0 / 0 |
| 2 / 7 | 64 | 64 | 64 | 0 | 0 / 0 |
| 4 / 4 | 3 | 25 | 25 | 0 | 0 / 0 |
| 4 / 7 | 54 | 57 | 59 | 61 | 3 / 1 |

Each row has 64 deals. The second row shows saturation: increasing only the bag makes it easier for the other seats to recover a weak opening. On the fourth row the later upgrade does change some outcomes, but the agents with weak P0 builds also win most of the time. [Registered grid](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7354133432) · [Per-deal results](length.csv)

An exploratory follow-up kept the diagonal distance at four and used 64 new deals per row. The same initial hands recur across the three bag budgets. Changing bag size can change draws, so compare policies within each deal and budget.

| Bag | Blue wins, uniform P0 | Plan first | Plan all | Second build before proof, first-only | Later upgrade: gains / losses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 5 | 7 | 40 | 55 | 55 | 15 / 0 |
| 6 | 41 | 56 | 60 | 62 | 5 / 1 |
| 7 | 54 | 57 | 62 | 63 | 6 / 1 |

At distance four and five bag tiles, changing only P0’s later construction converted 15 losses into wins with zero reverse flips. This supports START (-2,-2), EXIT (0,0), and a five-tile bag as a first longer social trial. The five-tile budget allows four builds, with P0 building first and fourth if everyone stays alive. A Red win can come much sooner with live opponents. Keep eliminated seats and early losses in the assigned panel. Comparing only games that happen to last four turns would discard some of the most effective interventions. A matched repeat plus a substitution on each new deal can show whether the tactical difference predicts a better team outcome. [Independent-deal screen](intermediate.csv)

## Reproduce

Run from the locked Nix shell with 4B and 9B available in localhost Ollama. Use fresh output paths and keep the three GPU runs sequential. The report and viewer work offline.

```sh
python -m experiments.strength_controls /tmp/strength-games
python -m experiments.strength_ballots /tmp/strength-ballots.jsonl
python -m experiments.strength_openings /tmp/strength-openings.jsonl
python -m experiments.strength_length /tmp/strength-length.csv
python -m experiments.strength_length /tmp/strength-intermediate.csv --intermediate
python -m experiments.strength_report experiments/strength-controls/records --openings experiments/strength-controls/openings.jsonl
python -m footsteps view experiments/strength-controls/records/740302-9b.json --omniscient -o /tmp/played.html
python -m footsteps view experiments/strength-controls/blue-recovery.json --omniscient -o /tmp/recovery.html
```
