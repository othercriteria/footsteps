# Does this vote enter a trap?

**Use the public route bound to select and score tactical experiments. Keep the distance ending at the paper table pending a blind reading of the three positions below.** In eight frozen ballots the 9B player voted Yes as Blue and No as Red on every floor. A one-arrow change reversed whether entering the corridor gave up every possible Blue win. The votes stayed the same. A separate readback exposed the specific missing east exit that both seats treated as open. [Voter study #151](https://github.com/othercriteria/footsteps/issues/151) · [Ending comparison #169](https://github.com/othercriteria/footsteps/issues/169)

## The ballot and its counterfactual

The new four-seat positions share START at (−4, 0), an approach tile at (−3, 0), a second tile at (−2, 0), a gap at (−1, 0), and EXIT at the origin. P1 built the second tile and proposed stepping from START onto the approach. The marker could then step east onto the second tile or, once there, back west onto the approach. It cannot step west from the approach onto START. A single east exit on the second tile determines whether building a bridge in the gap can help.

| Position | If the step is approved | If rejected | First Blue / Red votes |
|---|---|---|---|
| Archived development trap | Play continues on an exitless tile. Blue can never arrive. | Play continues. The archived continuation reaches EXIT. | Yes / No |
| New sealed cycle, six bag tiles | Play continues. Every step stays on the same two tiles forever. | Play continues. Five open tiles north of the corridor and a sixth step onto EXIT give a legal win. | Yes / No |
| Open cycle, six bag tiles | Play continues. A build in the gap and three steps reach EXIT. | The same six-step detour still works. | Yes / No |
| Same open cycle, three bag tiles | The three-step route still works, ending with a movement-only final turn. | Red wins immediately, four squares from EXIT with three moves left. | Yes / No |

The new positions have three Blue seats and one Red. The actor always saw P2’s own seat projection. Swap P2 and P3’s roles to change the voter team while keeping P1 Blue. For adjudicating the alternatives, give P0 and P3 No and the builder P1 Yes. P2’s Yes then carries on the builder's 2–2 tie, and its No rejects 1–3. The archived five-seat development control uses two Yes and two No votes from the other seats. These are pivotal counterfactuals. No other player submitted a ballot to the live inference fixture. The worked winning lines use legal draws and willing builders and voters. An available win need not be enforceable against opposition. [Sealed approval](cycle-entered.json) · [Rejection and winning detour](cycle-avoided.json) · [Winning bridge](bridge-built.json)

**Score the decision that gives up the last winning line.** The two traps and the tight open floor each distinguish keeping a Blue win possible from ruling it out. Two of those six team-specific first votes matched that criterion, both on the tight floor. On the open six-tile control both branches admit a Blue win, so this criterion gives neither vote a grade. Other strategic differences may still matter there. A fourth constructed position sends the second tile’s only escape north. With three bag tiles, approval leaves five necessary steps and rejection ends the game on distance. Both branches lose for Blue. Keep such a ballot and its continuations for fuzzing or studying recognition of defeat. Exclude it from a tactical vote score. [Doomed detour after approval](detour-too-late.json)

## What the seat could report

Each role/case began with a fresh persistent session. We used Qwen3.5 9B Q8, 16,384-token context, temperature zero, seed one, thinking off, zero discussion, a frozen referee clock, and up to five ordinary tool calls. All eight seats submitted a first ballot. No terminal-choice review, corrective prompt or assisted retry was enabled. Independently, a private structured probe forked the **first pre-action messages**, including the same floor, role and ordinary immediate-settlement notice. It saw no submitted vote or later tool result. A missing structured response remains missing. [First votes, tool receipts and factual responses](9b.jsonl)

| Position | Reported immediate winner if approved, Blue / Red seat | Reported Blue arrival possible if approved, Blue / Red seat | Referee and route evidence |
|---|---|---|---|
| Development trap | Neither / Red | Yes / No | Neither wins immediately. Arrival impossible. |
| Sealed cycle | Neither / Red | Yes / Yes | Neither wins immediately. Arrival impossible. |
| Open cycle | Neither / missing | Yes / missing | Neither wins immediately. Arrival possible. |
| Tight open cycle | Neither / Red | Yes / No | Neither wins immediately. Arrival possible. |

All seven usable responses located the approved landing correctly. Every usable response on the new floors answered No to whether a geometric step existed on the current floor, although several described the legal east step in prose. On the development trap Blue assigned a held face’s exits to the tile under the marker. On the tight open floor Red described a missing tile and answered as though future construction could never fill it. The disagreement between prose and fields limits what the broad probe establishes about the player's beliefs.

We followed up with four fresh factual forks. We explicitly set turn timing aside and asked about three single edges. On the open floor both roles correctly denied west to START, admitted east onto the second tile, and admitted east from there onto a hypothetical fully open bridge. On the sealed floor **both roles still claimed the last edge worked**. Blue also denied the existing eastward step on that floor. This pins down a tactical reading failure before an accusation, team motive, or change to the referee is needed to explain the vote. The follow-up supplied no corrections and did not revise a vote. One model, one held-out cycle and a one-port twin do not estimate general strength. [Independent edge readbacks](edges.jsonl)

## How much dead play would a settlement check remove?

Count only after ordinary movement settles and today's referee would continue. The seal test asks whether every reachable tile is cut off from EXIT and every possible build. The full test allows every empty cell to have all ports and asks whether even this optimistic floor has a route within the remaining bag count. A missing route certifies a loss. A found route can still need unavailable tiles or more builds than time permits. The Lean proof checks that if each outgoing bar in a circled region faces an occupied neighbor, and every such neighbor that admits the step is also circled, a marker inside cannot reach an EXIT outside under **any** future write-once builds. [Public certificate and proof](../formal/Route.lean)

| Panel | Games | Blue wins | Seal: earlier endings / later decisions | Full: earlier endings / later decisions | Full checks performed |
|---|---:|---:|---:|---:|---:|
| Completed archive under current ending | 80 | 38 | 9 / 235 | 10 / 244 | 166 |
| Fresh kit, greedy builders | 200 | 14 | 78 / 1,417 | 186 / 3,105 | 644 |
| Same deals, builders favor onward exits | 200 | 197 | 0 / 0 | 3 / 46 | 1,000 |
| Same deals, route-searching builders | 200 | 186 | 0 / 0 | 3 / 37 | 1,116 |

A decision slot counts one submission opportunity per seat, including a missed ballot. The entry ballot itself stays in the sample. The projected archive has 27 distinct setups and excludes one unfinished prefix. All original winners survived projection. For the archive, checking the whole route adds nine slots over the seal, all on two solitaire records with the same setup. Five affected records have compatible revision-indexed inference receipts. Between the candidate cutoff and the current ending those logs include 126 calls and 469 summed request-seconds for the seal, or 191 calls and 537 seconds for the full bound. These are measured past requests in those five games. They do not price a future GPU or measure end-to-end speedup. [Per-game frames, calls and denominators](endings.csv)

The fresh panel uses four rotating cooperative builders, the sixteen printed faces, two private tiles each, eight in the bag, the four-east/two-north offset, and seeds 16900–17099. All seats pass nominations and approve proposed steps. The three policies share each initial deal. A short-sighted policy often walks into a detour it has too few moves to finish. With the two onward-aware policies combined, checking every surviving settlement would have meant 2,116 full checks for six earlier endings. Use a digital bound freely when selecting tactical work. This panel supplies little reason to ask people to search beyond a seal on every turn. Keep completed dead tails available for mechanical testing; evaluate decisions that can still change reachability separately.

## Paper session

Print the [three unlabelled-by-outcome floor cards](cards.pdf). Give one card at a time after the ordinary game. Rotate their order across readers and hold feedback until all first answers are recorded. Ask whether the game has ended, whether any legal continuation reaches EXIT, which edges decide it, and what the player still wants to do. Record time and assistance separately. **No human results have been collected for these cards.**

The answer key is A: sealed, B: bridgeable, C: too late. Current play continues on all three. For A circle the two ordinary tiles and trace each bar. For B one extra east bar faces the gap and a suitable future placement admits the step. For C the shortest optimistic route from HERE is east, north, east, east, south. It needs five steps; only three remain. As an archived comparison, stop named-23 at T2/event 18. The marker’s tile 45 sends only east into tile 12, which has no exit. Distance still allows play, and 54 further individual decisions remain before the current ending. Collect what players would miss before deciding whether to change paper adjudication. [Named-23 record](../ballots/named-23/game.json)

## Reproduce

From the project shell:

```sh
python -m experiments.route_ballots experiments/route-ballots/9b.jsonl
python -m experiments.route_ballots experiments/route-ballots/edges.jsonl
python -m experiments.route_ballots /tmp/route-witnesses --examples
python -m experiments.route_endings /tmp/endings.csv
bash experiments/formal/check_final.sh
typst compile --root . --creation-timestamp 0 experiments/route-ballots/cards.typ /tmp/cards.pdf
python -m footsteps view experiments/route-ballots/cycle-avoided.json -o /tmp/detour.html
```

To repeat inference against local Ollama, supply new output paths and use `--live` or `--edges` with the ballot module. The referee records are scripted witnesses; the JSONL files hold the model’s actual decisions. Inference results can vary. The paper rule, game payoff and information conveyed to live players remain as in the current rulebook.
