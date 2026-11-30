# The final step as a finite model

Suppose two living players are voting on a legal step into EXIT on the last movement opportunity. The builder says Yes and the other voter says No. The builder breaks the tie, the marker reaches EXIT, and Blue wins. The current rule leaves one tile in the bag. More generally, with exactly two living seats, the builder decides **every proposed movement ballot**. Agreement is unanimous and disagreement is the builder's tie to break. A builder timeout counts as No. The other seat still gets a public ballot, can speak before the vote, and can become the next builder if play continues. With three living seats any two Yes votes suffice.

The pilot checks this adjudication and one independent promise made by the live table. When a seat can first vote, its snapshot must include every accepted discussion remark in order, including the last word that opened voting early. [Base rules](../../docs/rules.md) · [Original formalization question](https://github.com/othercriteria/footsteps/issues/123)

The [final-turn decision](../final-choice/README.md) extends this pilot with a Lean proof of coalition guarantees, a temporal model of nominations and a concrete signaling counterexample.

## Run the comparison

Enter the default development shell with `nix develop`. The shell includes Lean, TLC and Python. From the repository root:

```sh
bash experiments/formal/check.sh
python -m experiments.formal.conformance
```

The first command runs TLC 2.19 from the locked TLA+ tools package in a temporary directory and prints the counterexamples. The script requires both clean models to pass and each deliberate fault to violate its named invariant. The second command deals a real game, submits legal actions with explicit times, checks each seat's first ballot snapshot, then adjudicates and replays the saved in-memory record. No model inference or workstation GPU is involved. [Specification](LastStep.tla) · [Configuration](LastStep.cfg) · [Concrete schedule check](conformance.py)

| Living seats | Reachable model states | Concrete table schedules | Result |
|---|---:|---:|---|
| 2 | 73 | 65 | Both invariants held. Every concrete result agreed with the two-seat rule. |
| 3 | 746 | 1,264 | Both invariants held. Every concrete result agreed with a two-Yes majority. |

With the tool installed, the five model runs took about five seconds combined on the development workstation. TLC merges paths that reach the same state. The concrete check counts histories separately, enumerating every ordered subset of speakers and timely voters and every Yes/No assignment to those voters. The different denominators reflect those choices.

## How the check can fail

| Deliberate change to the model | Example counterexample | What the Python check observes |
|---|---|---|
| Apply a strict majority to movement | Discussion expires. P0 votes Yes and P1 votes No. The faulty rule leaves the marker at START and gives Red the win. | The revealed tie moves the marker to EXIT and awards Blue the win. |
| Give depletion precedence | Both say Yes. The faulty rule lands on EXIT and still awards Red the win. | Replaying those same final ballots awards Blue the win. |
| Open voting, then publish the last remark in a separate action | P0 speaks, then P1 speaks. A poll between opening and publication offers a ballot whose history contains only P0. Eventual delivery is too late for that poll. | Both seats can vote after P1 speaks, see P0 then P1 in their history, and have the full voting allowance. |

These are deliberately introduced faults. The production paths passed the comparisons. For a concrete last-draw fixture, each seat starts empty, the bag contains one face 0, START is at (0, 0) and EXIT is one step east. P0 draws the tile, places it north of START and proposes stepping east. This prefix is legal despite the blank new tile. The concrete check starts discussion at time 0, accepts remarks at time 2, opens at 2 if everyone spoke or at 5 otherwise, and expires missing ballots 20 units after opening. [Existing fake-clock tests](../../tests/test_table.py)

## Scope of the result

The TLA+ model starts **after** the legal proposal. Its board has two relevant marker locations and its bag is already empty. Seat 0 is the builder. There is one voting revision, at most one remark per living seat, and a remark's identity is its author. Order is retained. A single public history represents a serialized host snapshot. Time is reduced to two ordered events, discussion expiry and vote expiry. Explicit Yes and No remain distinguishable from timeout at reveal. Commuting histories can share a state without any seat-symmetry reduction.

This is an exhaustive safety check within those bounds. It establishes no general correspondence theorem about Python, hidden knowledge, delivery to a disconnected client, or progress under arbitrary scheduling. For a termination claim we would need the host clock to advance and expired deadlines to be serviced even when every player is silent. Navigation, construction and role inference each need their own state and observation boundaries.

## Follow-up results

The [paired ballot study, general route proof and replay audit](followups.md) implement the two directions proposed below. The [epistemic experiment](epistemic.md) checks which roles survivors can deduce from a public continuation.

## Directions proposed after the pilot

- **Use TLA+/TLC for the next protocol question.** Its transition relation represents both expiry and player actions, and the counterexample identifies the exact intermediate state at which a poll could distinguish two designs. Next, pair two copies of one ballot and vary only another seat's pending submission. Compare the observer's complete seat projection at the same logical time until reveal. A submitted-count leak should make the check fail. [TLC documentation](https://docs.tlapl.us/using:tlc:start) · [Paired-history follow-up #160](https://github.com/othercriteria/footsteps/issues/160)
- **Keep Python for executable witnesses.** The two- and three-seat ballot oracles fit on one line each. Driving real seat calls also checks field values such as the full countdown. Reuse a trace as a referee replay or a fake-clock schedule whenever the formal model exposes a disputed behavior.
- **Use a proof assistant when a claim needs arbitrary board or bag sizes.** A candidate is the soundness of a public loss certificate. Giving every empty square fully open connections can only add possible routes. If even that optimistic distance exceeds the remaining movement opportunities, Blue cannot arrive in time. A Lean proof could quantify over future placements and moves by induction. The first obligation is to define exactly how many moves remain at each phase, including the current ballot. The offline audit can supply last-turn and detour examples before investing in that proof. Lean was considered here as a proof tool and was not benchmarked on the protocol. [Lean reference](https://lean-lang.org/doc/reference/latest/Introduction/) · [Replay audit #152](https://github.com/othercriteria/footsteps/issues/152)
