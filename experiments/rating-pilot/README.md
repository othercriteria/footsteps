# Does movement-ballot thinking improve one seat's results?

The pilot replaces one fast seat at an otherwise fast three-seat table. Six fresh deals each have three games. The anchor has all fast seats. The Blue and Red games give one seat up to 1,536 thinking tokens per owed movement ballot, including tool calls. Every other action, including placement and removal votes, uses the ordinary fast policy. The reference and candidate use identical weights, tools, clocks and discussion. Elimination preserves the seat's interest in its team's final outcome. [Schedule and policy freeze](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7315691685) · [Predictive comparison specified before scoring](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7315739300)

## Design

The current base-2-final-attempt referee and persistent seat come from commit ddd3f47. Each seat runs qwen3.5:9b-q8_0, 16k context, temperature zero, inference seed 1. The three independent sessions use one shared Ollama queue. A required decision has 100 seconds and a discussion has up to 35 seconds, closing early when everyone finishes. After the candidate spends its thinking allowance it can still use the ordinary fast tools on the original clock. Wall-clock scheduling and voluntary discussion can change outcomes on replay.

Seeds 740101–740106 generate one tile per starting hand, six post-deal bag tiles, START at (−2,−1), and EXIT at (0,0). P0 builds first. The Red seat runs P0/P1/P2 twice. The focal Blue is one seat clockwise from Red in the first three triplets and two in the last three. Each ordered pair of distinct physical seats appears once. In each triplet the three arms share initial hands, bag, roles and draw RNG seed. Returns can change later draws. The arm order is shuffled with its own recorded seed. Each table starts with fresh private conversations. Team assignment and policy allocation stay separate. One table contributes one winner.

## Reproduce

Run in the locked shell from the root with Ollama serving the 9B Q8 checkpoint. Use new public and owner directories. The runner also accepts a single scheduled seed and arm. The offline report replays each game, checks its setup against the schedule, verifies receipt eligibility, and scores the held-out predictions.

```sh
python -m experiments.rating_pilot /tmp/74-games /tmp/74-owner
python -m experiments.rating_report /tmp/74-games
python -m experiments.rating_report experiments/rating-pilot/receipts.json
```

## Reading the predictive comparison

Leave one intact triplet out at a time. Each model predicts a Blue win in all three arms from the other five triplets alone. For setup alone each table uses the same log odds. In the other models add the candidate's Blue strength for the Blue arm and subtract its Red strength for the Red arm. Treat games as independent conditional on these parameters for fitting. Scoring holds whole deals together. The model has no deal-specific features, so it cannot predict which held-out hands are easier.

The intercept has a symmetric prior consisting of four independent fair increments of ±0.5 log odds. Each role strength has the same prior marginal. The common, partial and separate models share four, two or zero increments between the two role strengths. The partial model therefore has prior correlation one half. Enumerate the finite grid, updating its weights by the likelihood of the training outcomes. Average over that posterior for each prediction. Report mean Brier score and log loss across all eighteen held-out predictions. Lower scores mean better predictions. One small panel can expose mistakes and saturation. Choosing a permanent pooling scheme would require fresh confirmation.

The matched win counts are the candidate's performance measure. Prediction errors are a measure of the rating model. With the fixed schedule, converting a focal win into a loss lowers both the role's score and any fixed positively weighted overall score. [Worked throwing example](../../docs/ratings.md#could-losing-on-purpose-improve-the-score)
