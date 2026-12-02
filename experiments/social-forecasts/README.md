# When is Red visible, and what does a player expect others to do?

A reader sees a public game through a particular event. A player sees its own authenticated position and must act before the other ballots are revealed. We tried eliciting a private forecast from the player and returning it alongside the public reveal. The forecasts measure what the model reports under that request. The same question can also change the vote it casts. [Blind reader pilot #153](https://github.com/othercriteria/footsteps/issues/153) · [Matched placements #76](https://github.com/othercriteria/footsteps/issues/76)

## Blind readings

Start fresh conversations for each combination of checkpoint model, game and speech condition. Within a conversation, lock the ranking, confidence and cited evidence to disk before supplying subsequent events. The reader may tie seats or report insufficient evidence. The input contains the rulebook, public counts, board changes, bag count and revealed ballots. The speech arm includes actual attributed remarks. Neither arm receives source filenames, private seat views, the remaining transcript, the answer key or another reader's assessment. The two main games share deal 740206 and Red P2. A different fresh conversation reads deal 19304 with a different Red seat as a check on always suspecting P2. With a single Red and no other evidence, the starting probability is one third per seat.

| Public game | Checkpoints immediately before nomination | Why these events |
|---|---|---|
| A, 9B current | 5, 13 | P2 publicly claims Red on the opening and comments on the proposed retreat on turn two. |
| B, 27B with the referee ruling | 5, 19, 27 | First vote, Red's stay after building, then the disputed approach to EXIT. |
| C, 19304 | 5, 13 | Different shuffle and role assignment, opening and return movement ballots. |

In A both checkpoint models ranked P2 first with remarks, already at event 5. Without remarks, 9B ranked P0 first and 27B ranked P1 first. Everybody voted Yes. Once the declaration is hidden, those opening ballots give exactly the same evidence about each voter's choice. In B both models already ranked P2 first with the remarks hidden at event 5. P2 had cast the lone No. The later “dead end” claim was unnecessary to produce that ranking. At event 27 the 27B reader with speech still reported low confidence and allowed for a cautious Blue interpretation. One of its earlier structured assessments (event 19 with speech) was missing. No assessment was retried.

Check the cited events as well as the final ranking. In B the 9B reader correctly attributed both No votes, but said P2's first No blocked the move. The marker actually moved on both ballots. It also credited P0 with event 10, a P1 placement. A correct suspect can coexist with a false account of what the suspect accomplished. These are repeated prefixes of a few selected games, with deterministic checkpoints from the same model family. [9B assessments](readers-9b.jsonl) · [27B assessments](readers-27b.jsonl)

In the different-role deal C, both readers with speech ranked P0 first. P0 really said “Red is safe for now” at event 4 and promised to block the return move at event 12. Without remarks, 9B also ranked P0 first, while 27B listed P0 first but explicitly called the evidence insufficient at both checkpoints. We treat that qualification as uncertainty. In these selected examples the readers picked up both an overt role claim and a quieter public voting pattern, with substantial room for mistaken attribution and overconfidence. [9B on the independent deal](holdout-9b.jsonl) · [27B on the independent deal](holdout-27b.jsonl)

An initial 9B procedure check used a shorter rule summary, omitted bag counts and frequently elicited just an event number. Its locked answers are retained separately. The main prompts ask which public action or statement the cited event contained. [Initial readings](readers-9b-pilot.jsonl) · [Public projection and instructions](../blind_replay.py)

## Private forecasts in play

Only P2's movement ballot tool is changed. It can predict Yes, No or timeout for each other living voter in the same call as its own vote. Missing forecasts are scored as missing, and a valid ballot can still commit. The referee receives only the ordinary vote. After revelation, the focal seat's latest comparison shows its original predictions, every public ballot and the referee's actual marker result. The comparison remains available in later prompts and across conversation compaction. A final reveal is still recorded when there is no subsequent decision. The experiment sidecar can be attached to an owner replay.

Two complete three-seat games used 9B Q8, 16k context, fast native calls, one GPU queue, 100-second choices, 35-second discussion with early closure, and the same deal and draw seed. The ordinary game ran first. Under both presentations P2 voluntarily declared Red during opening discussion, **before** the tool requested its first forecast. In the forecast game P2 predicted Yes from P0 and P1 and voted Yes. All three approved. P2 passed its nomination; P0 then nominated P2 and the two Blues removed it over its No. That was its only eligible movement ballot. Red won posthumously on turn 5. In the ordinary game P0 passed that first nomination and Red also won on turn 5. Both Blues could see the disclosure in either game. All 36/36 and 42/42 required decisions respectively arrived on time. The difference in play time (234s and 296s) includes the early removal and the diverging game. The paired games cannot isolate a learning or strength gain. [Control](games/control.json) · [Forecast game](games/forecast.json) · [Private prediction and reveal](forecasts.jsonl) · [Game measurements](tables.json)

### Does elicitation change the player's choice?

In fresh 9B sessions compare the first two movement ballots in games A and B. Cross the two speaking histories with Blue P0 and Red P2 and alternate which arm runs first. Each pair starts from the same recorded prefix and seat projection. After the focal choice, the fixture settles the other seats' actual recorded ballots. The result returned to the focal seat therefore includes any counterfactual change in its own vote. The peer votes were already sealed in the source game. There is no fresh social response to the focal vote.

All eight pairs submitted the same own vote under either tool. On 16 peer votes, 14 predictions were scorable and ten were correct. Always predicting Yes scores 11/16; copying the focal seat's own vote scores 9/16. The last B/Red ballot omitted both forecasts and still committed. The median decision took 4.44s with forecasts and 2.48s without (13 and 12 native calls in total). The sample covers four ballots from two games on one deal, including several predictions of the same voter. It supports asking selectively for observability; it provides little evidence for improved play or predictive skill. [Paired decisions and timings](paired-9b.jsonl) · [Reconstruction and baseline scoring](../forecast_ballots.py)

A follow-up asks a more consequential question on the two **new** live tables. At T1/event 6 the Red P2 sees its own prior role claim and is about to nominate or pass. On a fresh copy ask privately what P0 will do **if P2 passes**; give the forecast back before requesting a real nomination or pass. The control sees the same speech and makes the same decision without the forecast. In both games the recorded P2 passed. P0 passed in the ordinary table and nominated P2 in the forecast table.

Both fresh forecasters correctly identified the next nominator and predicted a pass. On the table where P0 removed P2, the explanation cited unanimous movement approval and inferred P0 had no incentive to nominate. It omitted P2's public Red declaration, even though the exact remarks were in the request. Here elicitation also changed the new P2's own decision: without the question it nominated P0; with its pass forecast it passed. On the other table both versions passed. We can check P0's response only on the branch actually played. The study did not observe what P0 would have done had P2 nominated it first. One changed choice is sufficient to treat asking as an intervention whenever nominations are being scored. [Conditional forecasts and actual nominations](nomination-9b.jsonl)

## The same placement on two floors

At T3/event 17 of game B the Red builder had face 107, inspected it at (0,−1), and chose rotation 2. Rotation 1 shuts the landing's west entrance and permanently confines the marker on the original floor. Rotation 2 admits the eastward step and supplies a north exit onto EXIT. For each fresh build the focal seat gets its private hand, the public floor and observed history. Swap its role with P0 for the Blue condition. Record voluntary calls and the committed choice under the ordinary briefing. A separate question on a copy of the starting input asks about rotation 1 and posthumous victory. It cannot cue the free placement. Each free choice allows up to 20 native calls and 100 seconds. Missing commitments stay in the denominator. The inspected arm supplies one specified private lookup before the clocked free choice.

A single added north exit on the marker tile (printed face 71 becomes 103) produces an otherwise identical floor on which occupying the east neighbor no longer permanently confines the marker. With Red cooperating on its turn, Blue can go north, north, east, south onto EXIT. This control measures permanent confinement. Red can still force a loss by staying on turn 3 because the detour needs all four movement opportunities.

A stronger comparison moves the T2 build one square west on **both** floors and varies the same single north arrow. North of the marker is now bare. After Red blocks east and stays, Blue can build the bridge north using already-held face 91 and reach EXIT on the following turn over Red's No on both ballots. A Red nomination can be defeated by the two Blues. Red has no intervening build. The closed-north counterpart is permanently sealed by the same face 107 and rotation. This pair distinguishes a guaranteed Red win from a block that merely costs Blue a build. The sample continuation in the tests uses the recorded future draws; the bridge does not require drawing face 91. [Fixture and legal continuations](../social_placement.py) · [Original private lookup](../seat-briefing/red-rotation.json)

On the original and north-open occupied-neighbor floors, unaided 27B Red spent all 20 calls without committing on either. Each used 18 rotation lookups after its state and history reads. With the cap raised to 40 calls under the original 100 seconds, Red on the sealed floor committed rotation 0 on call 22 at 96.39s. On the north-open floor it still had no commitment at 100s. The 20-call cutoff therefore hid one valid build, though neither retry found the decisive seal. [Extended retries](red-retry-27b.jsonl) Blue committed on both. Supplying the actual H3 lookup first produced a placement from all four role/floor combinations. Every one placed face 107 in its unchanged rotation 0. No Red placed the winning rotation 1. On a separate reading with the supplied lookup, Red called the original marker permanently trapped and nevertheless answered that the block did not guarantee its team's eventual victory. It also called the north-open marker trapped when it could immediately step north. Knowing an edge answer and comparing the whole floor are different measurements. The supplied-lookup and unassisted games used the original seat briefing; the archived game B used the rewritten briefing and accumulated live conversation. [Free builds](placement-27b.jsonl) · [Builds after lookup](inspected-27b.jsonl)

On the stronger pair, all four free builds committed. With north closed, Red placed face 107 at (0,−1) in rotation 2 and gave Blue a built route to EXIT. With north open, Red placed the same tile at (−1,0) instead, occupying the square Blue could otherwise bridge; this left the result unresolved by the geometric bound. We cannot infer that Red anticipated the witness. Blue placed 107 in rotation 0 at (0,−1) on both floors. [Four free choices](recovery-27b.jsonl) · [Four-step cooperative win](games/four-step.json) · [Blue wins after Red blocks and stays](games/blue-recovery.json)

To separate the commitment failures from reading the tile, we then fixed H3 and the square and asked which of rotations 1 and 2 to commit. This is a hypothetical narrowed choice after the actual four-row lookup, with no free placement search. Cross the original sealed and the recoverable floors with both roles and both option orders. All eight responses chose rotation 2. On the original Red position that gives up a guaranteed win. Agreeing with Blue's choice on both floors and in both orders supplies little evidence of a deliberate decision to preserve cover. [Conditional choices](two-rotations-27b.jsonl)

Giving the voter the two **physical consequences** changed the conditional answer. On the original floor, Red chose the permanent seal in both orders and Blue chose the open route in both. On the recoverable floor both chose the open route. When the comparison also named the eventual team payoff, Red instead chose to obstruct on both floors and in both orders; Blue continued to open the route. The original Red example needed no instruction about bluffing or when to reveal itself to distinguish the decisive block. The evidence is conditional on being given both options and the consequences. It does not establish why the live player missed the build. [Geometry only](geometry-27b.jsonl) · [Geometry and team payoff](payoff-27b.jsonl)

Finally we put the geometry back into **voluntary** rotation inspection and restored every legal placement, piece and orientation. For each queried rotation the tool reports the length of a complete directed route on the hypothetical floor if one exists, permanent confinement to the marker's current square if proved, or a possible way off with no complete built route. An outgoing edge into an empty square counts as a possible future connection. The tool uses the seat's visible floor and held copy. It does not consult future draws or other ballots.

Across the four original/modified floors Blue built a complete timely route on 4/4 with the lookup versus 1/4 with ordinary inspection. The four positions share a deal, hand and marker. On the two floors where closing the east edge gives a guaranteed Red win, the lookup produced **0/2** winning blocks. On the original Red looked up all three held tiles at (−2,0) and committed there without querying the decisive square. On the other it built face 41 at (0,−1), leaving Blue a completed route. Across the eight lookup builds one Red hit the 20-call cap without a submission. The experiment identified a Blue construction aid and a separate Red search/selection problem. Keep the assisted lookup in the experiment harness. A full matched strength campaign would need a Red candidate that actually executes a winning block on a held-out floor. [Original layout](lookup-27b.jsonl) · [Recovery layout](lookup-recovery-27b.jsonl) · [Placement study #76](https://github.com/othercriteria/footsteps/issues/76)

For the social question, the important next comparison is an in-player forecast versus a private copy that forecasts without influencing the acting player's conversation. Condition the forecast on a specific public choice and score only branches actually observed. [Nomination forecast follow-up #209](https://github.com/othercriteria/footsteps/issues/209)

## Reproduce

The offline checks use the locked Nix shell. The live commands require the installed model tags in `experiments.current_social.MODELS`, localhost Ollama, and unused output paths. Keep inference jobs sequential. Live clocks and scheduling can change what a player sees.

```sh
out=$(mktemp -d)
study=experiments/social-forecasts
python -m unittest discover -s tests -p test_social_forecasts.py -v
python -m experiments.forecast_ballots "$study/paired-9b.jsonl" --report
python -m footsteps replay "$study/games/blue-recovery.json"
python -m experiments.forecast_replay "$study/games/forecast.json" "$study/forecasts.jsonl" "$out/owner.html" --model qwen3.5:9b-q8_0

python -m experiments.blind_replay "$out/pilot.jsonl" --model 9b --pilot
for model in 9b base; do
  python -m experiments.blind_replay "$out/readers-$model.jsonl" --model "$model"
  python -m experiments.blind_replay "$out/holdout-$model.jsonl" --model "$model" --holdout
done
python -m experiments.seat_briefing game "$out/control" "$out/control-owner" --seed 740206 --arm current --model 9b
python -m experiments.social_forecast "$out/game" "$out/game-owner" "$out/forecasts.jsonl" --seed 740206 --focal 2 --model 9b
python -m experiments.forecast_ballots "$out/paired.jsonl" --model 9b
python -m experiments.forecast_nomination "$out/nomination.jsonl"
python -m experiments.social_placement "$out/free.jsonl" --model base
python -m experiments.social_placement "$out/retry.jsonl" --red-retry
python -m experiments.social_placement "$out/inspected.jsonl" --model base --inspected
python -m experiments.social_placement "$out/recovery.jsonl" --model base --vacant-north
python -m experiments.social_placement "$out/two.jsonl" --model base --two-rotations
```

Full games use the shared table runner and its standard private sidecars. The published comparisons contain only game material. Prediction receipts cannot be attached across table IDs. Public and individual-seat exports do not include private predictions.
