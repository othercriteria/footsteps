# Does movement-ballot thinking improve one seat's results?

The pilot replaces one fast seat at an otherwise fast three-seat table. Six fresh deals each have three games. The anchor has all fast seats. The Blue and Red games give one seat up to 1,536 thinking tokens per owed movement ballot, including tool calls. Every other action, including placement and removal votes, uses the ordinary fast policy. The reference and candidate use identical weights, tools, clocks and discussion. Elimination preserves the seat's interest in its team's final outcome. [Schedule and policy freeze](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7315691685) · [Predictive comparison specified before scoring](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7315739300)

## Results

| Deal | All fast | Thinker as Blue | Thinker as Red |
|---|---|---|---|
| 740101 | Blue | Blue | Red |
| 740102 | Blue | Blue | Red |
| 740103 | Red | Red | Blue |
| 740104 | Red | Red | Blue |
| 740105 | Blue | Red | Red |
| 740106 | Blue | Blue | Blue |

The anchor won four of six for Blue. A Blue thinker won three, gaining zero and losing one relative to the anchor. A Red thinker won three versus two at baseline, gaining three and losing two. The role-specific uplifts were −1/6 for Blue and +1/6 for Red. Their equally weighted mean was zero. [Aggregate receipts for all games](receipts.json)

The models submitted all 616 required choices before deadline. The three arms took 28.5, 29.9 and 22.4 minutes of play respectively (anchor, Blue, Red). Each run's closing Ollama receipt confirmed full GPU residency on the same 9B digest. The Blue candidates used thinking at all 16 of their movement ballots, spending 3,530 tokens. Red used it on all ten, spending 2,130. Fifteen Blue and nine Red opportunities came before the first public proof ruling out a timely route.

After seeing the first triplet, we added two diagnostics to the report. First, reverse the focal vote with the other ballots fixed and settle both choices with the referee. Seven Blue ballots changed the landing, all before a route proof. **Zero of the ten Red ballots changed the landing.** This leaves other routes of influence, including subsequent discussion and changes to the seat's own later actions. Second, find the first committed event differing from the anchor. Six of the twelve substitutions already differed before the first thinking request. That includes all three favorable Red flips. On 740101 Red's only use of thinking came after the floor already excluded a Blue win. Later analysis should compare two independent all-fast tables on the same deals to measure ordinary repeat variation.

| Held-out predictor | Brier | Log loss |
|---|---:|---:|
| Setup alone | 0.2661 | 0.7256 |
| Common effect | 0.2994 | 0.7936 |
| Partially pooled | 0.3023 | 0.7993 |
| Separate role effects | 0.2990 | 0.7925 |

The setup-only predictor did best among the four registered models. Even a constant 50% forecast scores 0.2500 and 0.6931 on these binary outcomes. Six held-out triplets from one lineup and one board configuration give little basis for choosing between the role models or displaying a rating. The most informative new comparison would hold the other ballots and discussion prefix fixed at decisions where the focal seat can change the landing, alongside repeat-anchor full games. A tactical result would answer a narrower question than full-game strength.

## Design

The current base-2-final-attempt referee and persistent seat come from commit ddd3f47. Each seat runs qwen3.5:9b-q8_0, 16k context, temperature zero, inference seed 1. The three independent sessions use one shared Ollama queue. A required decision has 100 seconds and a discussion has up to 35 seconds, closing early when everyone finishes. After the candidate spends its thinking allowance it can still use the ordinary fast tools on the original clock. Wall-clock scheduling and voluntary discussion can change outcomes on replay.

Seeds 740101–740106 generate one tile per starting hand, six post-deal bag tiles, START at (−2,−1), and EXIT at (0,0). P0 builds first. The Red seat runs P0/P1/P2 twice. The focal Blue is one seat clockwise from Red in the first three triplets and two in the last three. Each ordered pair of distinct physical seats appears once. In each triplet the three arms share initial hands, bag, roles and draw RNG seed. Returns can change later draws. The arm order is shuffled with its own recorded seed. Each table starts with fresh private conversations. Team assignment and policy allocation stay separate. One table contributes one winner.

## A pivotal loss on deal 740105

At T3/20 in the Blue-candidate game, the marker was at (−3,−1). P2 proposed returning to START at (−2,−1). P0 had promised No. Its private ballot calculation correctly reduced the distance from four to three, but it chose to honor the public promise. Red P1 voted Yes and Blue P2 voted against its own proposal. P0's No ended the game immediately: three further steps could not cover four squares.

Change only P0's vote at that ballot and the movement passes 2–1. There is a legal Blue win on the same draw stream. P0 nominates Red P1, the two Blues remove P1 over its No, and the remaining nominator passes. From there the existing cooperative route policy with choice seed zero lays tiles at (−1,−1) and (0,−1), and the Blues walk into EXIT on turn six. This witness needs agreement from P2 and subsequent competent play. At the earlier ballot P0 had neither the later votes nor the future draws. The example is a behavioral diagnosis selected after inspecting the panel.

## Reproduce

Run in the locked shell from the root with Ollama serving the 9B Q8 checkpoint. Use fresh local directories for the table records and owner traces. The published receipts contain game-level statistics and digests. The private words, hands and seat logs stay on the workstation. The runner also accepts a single scheduled seed and arm. The offline report replays each game, checks its setup against the schedule, verifies receipt eligibility, and scores the held-out predictions.

```sh
python -m experiments.rating_pilot /tmp/74-games /tmp/74-owner
python -m experiments.rating_report /tmp/74-games
python -m experiments.rating_report experiments/rating-pilot/receipts.json
```

## Reading the predictive comparison

Leave one intact triplet out at a time. Each model predicts a Blue win in all three arms from the other five triplets alone. For setup alone each table uses the same log odds. In the other models add the candidate's Blue strength for the Blue arm and subtract its Red strength for the Red arm. Treat games as independent conditional on these parameters for fitting. Scoring holds whole deals together. The model has no deal-specific features, so it cannot predict which held-out hands are easier.

The intercept has a symmetric prior consisting of four independent fair increments of ±0.5 log odds. Each role strength has the same prior marginal. The common, partial and separate models share four, two or zero increments between the two role strengths. The partial model therefore has prior correlation one half. Enumerate the finite grid, updating its weights by the likelihood of the training outcomes. Average over that posterior for each prediction. Report mean Brier score and log loss across all eighteen held-out predictions. Lower scores mean better predictions. One small panel can expose mistakes and saturation. Choosing a permanent pooling scheme would require fresh confirmation.

The matched win counts are the candidate's performance measure. Prediction errors are a measure of the rating model. With the fixed schedule, converting a focal win into a loss lowers both the role's score and any fixed positively weighted overall score. [Worked throwing example](../../docs/ratings.md#could-losing-on-purpose-improve-the-score)
