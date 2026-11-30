# Sealed ballots and route certificates

## Can a player detect another seat's sealed submission?

For a fixed observer, compare two histories with the same ballot, public prefix, private hand and role, observer actions and logical clock. Let exactly one other seat submit independently in either history. While both ballots are open, the observer should see equal responses at every corresponding poll. The submitting seat sees its own receipt. Reveal, including a reveal triggered earlier in one world by the final submission, ends the comparison.

The [paired TLA+ model](Sealed.tla) interleaves the peer's inputs independently and synchronizes everyone else's. It explores both movement and removal, every ordering of legal submissions, and two open clock values followed by expiry. The fixed public prefix is shared. The modeled projection includes ballot kind, offered choice, personal submission status, relative private cursor and countdown. TLC reached 130 paired states with two living seats and 422 with three. Both searches exhausted their queues with the equality invariant intact.

An intentionally public submission count broke the invariant in **one action**, the shortest possible witness. At the same time on the same open ballot, P1 votes Yes in the left history and remains pending in the right. P0 can still vote in both. The hypothetical counts are 1 and 0. This also explains why a progress indicator for collecting secret ballots would disclose information under the current rules.

The [concrete comparison](sealed.py) starts separate authenticated localhost tables and polls the entire JSON bodies of both seat endpoints plus the persistent player's opportunity with its live cursor. It compares histories before voting, after each scheduled seat slot, and one tick before expiry. Each seat gets a fixed time slot in ascending order. The full model explores alternative orderings. The real host acknowledges timely submitters, and at expiry its history reveals the expected Yes, No or timeout for each seat.

| Living seats | Open vote profiles per ballot kind | Paired observer histories per kind |
|---|---:|---:|
| 2 | 5 | 6 |
| 3 | 19 | 90 |

All **192** matched comparisons passed across both kinds. Adding the hypothetical count to copies of real snapshots distinguished the two worlds in the same one-vote witness. The observation boundary is game-visible JSON and the session opportunity at a matched logical clock. It excludes HTTP latency, traffic measurement, privileged host records and unrelated differences in the observer's earlier experience. This is bounded evidence for these seat interfaces. [Privacy question #160](https://github.com/othercriteria/footsteps/issues/160)

## When is the route publicly lost?

The [Lean proof](Route.lean) allows arbitrary integer coordinates, directed ingress and egress, a natural-number movement budget, and arbitrary write-once extensions of the board between moves. Even adding many tiles for free is allowed. On the optimistic board every empty cell admits and sends in every direction. An actual edge is an optimistic edge, and adding tiles can only remove optimistic edges. Induction over builds, stays and steps then maps every successful future play to a path within the original optimistic budget (`route_sound`). Its contrapositive is the loss certificate (`certified_loss`). A reachable component closed under optimistic edges and excluding EXIT rules out arrival for **every** budget (`closed_component`).

Count group movement opportunities **including the current one if still available**. Let *b* be the public bag count at this exact snapshot.

| Phase | Opportunities left |
|---|---:|
| Final attempt opening, proposal, or ballot | 1 |
| Before the ordinary draw, or during nominations and removal votes | b |
| Archived one-tile placement, ordinary proposal, or ordinary movement ballot | b + 1 |
| Placement after drawing two, or waiting for the return | b + 2 |

The original Lean model checks the arithmetic for both historical draw paths, the required return, movement settlement and the handoff to the next builder. The [audit](route_audit.py) also compares this budget on every nonterminal frame with the original post-deal count minus movement rounds already settled. It uses only the public view to make a certificate. At a proposal or return the first step must already be on the board. At a pending ballot the only landings are the current square and the proposal. It checks each permitted landing with one fewer opportunity. The Lean corollary `no_timely_landing` covers this restriction. Unknown future tiles and votes always favor reachability.

The proof concerns the mathematical transition system. The Python search, replay decoder and their correspondence to the Lean definitions are exercised by the audit and remain outside the machine proof. In particular, a possible optimistic path may need tiles the builder cannot draw. An unmarked frame means these tests yielded no certificate. “First” below means the first nonterminal public frame satisfying one of the tests.

### Earliest certified frames worth watching

Frames count committed referee events from the initial frame 0. Remaining rounds include the current movement if still owed. Remaining decisions count one for each placement, return, proposal or nomination and each individual ballot, including timeout slots. Draws and speech are excluded. They measure how much procedure remains after the winner is settled by the floor.

| Replay | First frame and reason | Movement rounds / decisions remaining | Earlier public assessment |
|---|---|---:|---|
| [Named ballots 23](../ballots/named-23/game.json) | T2 / 15. Face 45 sends only east. Placing face 12 there closes the marker's only way out into a tile with no onward exit. | 7 / 148 | No earlier recorded remarks. |
| [Reference ballots 23](../ballots/reference-23/game.json) | T2 / 15. Same placement and certificate on the same setup. | 7 / 143 | No earlier recorded remarks. Count this as a repeated setup. |
| [Four-seat polling](../ballot-polling/four/game.json) | T1 / 5. The marker moved to (−3, 0) with two moves remaining to reach (0, 0). | 2 / 21 | All four speakers had described the proposed step as safe or as progress. |
| [Five-seat 14102](../nomination-publicity/14102/game.json) | T2 / 12. After placement, neither staying nor any legal landing leaves a route in the remaining budget. | 2 / 30 | Players disputed whether the opening proposal approached EXIT. None had declared the route lost. |
| [Worked crossing](../../examples/crossing.json) | Blue reaches EXIT on the last opportunity. No certificate at any earlier frame, including the empty-bag movement ballot. | — | Last-turn precedence control. |

At base revision `a0c1d89`, the worked crossing plus every archived file named `game.json` under `experiments/` contained **80 completed games on 27 distinct serialized setups** and one interrupted prefix. All 38 Blue wins stayed unmarked and all 42 Red wins had a pre-adjudication certificate. The earliest reasons were 5 permanent seals, 19 Manhattan-distance bounds, 7 directed-distance bounds, and 11 positions with no timely first landing. These are overlapping studies and selected records. The counts do not estimate how often a human table plays out a foregone conclusion. Elimination or a failed final ballot could also award Red a win on a still-viable floor.

For a paper session, pause the named-23 replay at event 15, conceal later events and ask what each player still wants to do. A certificate records when construction and movement cease to affect the team result. The players can tell us whether deduction and discussion still justify playing on. [Audit question #152](https://github.com/othercriteria/footsteps/issues/152)

## Reproduce from the repository root

Enter the default development shell with `nix develop` for Lean and TLC. The Python endpoint comparison needs loopback access.

```sh
bash experiments/formal/check.sh
python -m experiments.formal.sealed
lean experiments/formal/Route.lean
python -m experiments.formal.route_audit examples/crossing.json experiments
python -m footsteps view experiments/ballots/named-23/game.json -o /tmp/named-23.html
```

Open the viewer at `#event=15` to inspect the sealing placement with its public history.
