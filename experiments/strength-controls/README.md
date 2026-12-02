# Measuring a change of player at a social table

The earlier rating trial gave one player more thinking time only on movement ballots. None of the ten Red ballots changed where the marker landed. This experiment replaces everything P0 does, starting with the first build. P1 and P2 always run Qwen3.5 4B. P0 is Blue on deal 740301 and Red on 740302. Each deal gets a 4B reference, an independent repeat, a 9B substitution, and a silent role-blind player choosing uniformly from the legal action tuples. All eight tables allow normal discussion, votes and nominations. The silent seat lets the discussion clock elapse if everyone else speaks. [Schedule registered before play](https://github.com/othercriteria/footsteps/issues/74#issuecomment-7353446206)

The two deals use current rules, START at (-1,-1), EXIT at (0,0), one tile per starting hand and four tiles in the bag. Within a deal the setup, roles and initial draw match. Returns can change later draws. Each model plays a fresh persistent session with 16k context, fast native tools, a 100-second decision clock and 35 seconds for discussion, closing early if everyone speaks. The fast 9B is the Q8 checkpoint; the reference is the installed 4B. Execution order is shuffled within each block.

## Reading the Red game

At T2/12 on 740302 with 9B in Red P0, P1 proposes leaving (-1,0) for START at (-1,-1). Red tells the table this is “good for Red.” All three vote Yes. P2 passes on nominating P0. Later P2 builds west of START and the group walks back to (-1,0), where the only exit leads south. Red wins when the final turn opens.

There is a Blue recovery *after* the retreat. At event 14 nominate P0; the two Blues can remove it over its No. P2 already holds face 45. Place it east of START at (0,-1) in rotation 3. It accepts a step from the west and allows a step north into EXIT. Both Blues move east; P1 now gets the final proposal and the two Blues walk north. The fork keeps the observed draw and needs neither drawn tile for the build. Before choosing whether to nominate, P2 knew its own hand and heard P0’s remark. A public remark can be a bluff. [Played game](records/740302-9b.json) · [Replayable counterfactual](blue-recovery.json)

## Reproduce

Run from the locked Nix shell with 4B and 9B available in localhost Ollama. Use fresh output paths and keep the three GPU runs sequential. The report and viewer work offline.

```sh
python -m experiments.strength_controls /tmp/strength-games
python -m experiments.strength_ballots /tmp/strength-ballots.jsonl
python -m experiments.strength_openings /tmp/strength-openings.jsonl
python -m experiments.strength_report experiments/strength-controls/records
python -m footsteps view experiments/strength-controls/records/740302-9b.json --omniscient -o /tmp/played.html
python -m footsteps view experiments/strength-controls/blue-recovery.json --omniscient -o /tmp/recovery.html
```
