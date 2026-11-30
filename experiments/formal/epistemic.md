# What does continuing the game disclose?

With two Blue and two Red, remove P3 on the first nomination round. Everyone saw the removal. What can the survivors deduce from the moderator calling for the next decision?

Under base-1, any of the six Red rosters is compatible with continuation. Every surviving Red already knows P3's role from setup. For each surviving Blue there are still histories in which P3 was Blue and histories in which P3 was Red. Under an announced rule awarding Red victory at a **strict** living majority, removing a Blue would have ended the game immediately at 2 Red to 1 Blue. A public continuation therefore makes P3's Red role common knowledge among the survivors.

## The experiment

Keep the starting counts, rules and observation procedure common knowledge. Assign two Reds in every possible way. Use the same legal actions in every assignment. P0 draws, places a blank tile west of START, returns one tile and stays. P1 nominates the last seat. Everyone except the nominee votes Yes. For the second five-seat removal, P2 then nominates P3 using the same voting pattern. Nobody has reached EXIT or exhausted the bag. This conditions on observed choices without assuming any seat votes honestly, optimally or with a particular probability.

The program replays each prefix through the base-1 referee. It checks that the entire sequence of public snapshots is identical across assignments and that two surviving-seat histories are indistinguishable exactly when their private role briefings are. It then applies the hypothetical ending and its observation channel offline. The model evaluates the survivors at the instant they get the continuation signal, before further play or any terminal role reveal.

Each possible world specifies a Red roster and which survivors have received the signal. A seat **knows** a fact when it holds in every world consistent with that seat’s briefing and observation. A fact is **common knowledge** among the survivors when it holds throughout the connected component reached by following any survivor’s indistinguishability relation, any number of times. Breadth-first search also returns a shortest counterexample when such a world falsifies the fact.

| Starting seats and observation | Fact tested | Continued rosters | Everyone knows | Common knowledge |
|---|---|---:|---:|---:|
| 2 Blue / 2 Red, base-1, public continuation after one removal | P3 was Red | 6 | 0 | 0 |
| Same deal, majority ending, public continuation | P3 was Red | 3 | 3 | 3 |
| Same majority rule, private delivery, all three have actually received it | P3 was Red | 3 | 3 | 0 |
| 3 Blue / 2 Red, majority rule, public continuation after one removal | P4 was Red | 10 | 0 | 0 |
| Same five seats, public continuation after removing P4 then P3 | At least one of P4 and P3 was Red | 7 | 7 | 7 |

These are counts of assignments, not estimates of how people play. In the last row, removing two Blues would leave 2 Red and 1 Blue. Either individual could still be either color on the public evidence. Some seats can know more privately. In particular, Red began with the full roster.

## Everyone knows, yet it isn't common knowledge

In the private-delivery control a continuation message can arrive at any subset of survivors, without acknowledgments visible to their peers. Someone still waiting cannot distinguish delayed continuation from a stop whose result they have yet to see. There are 27 possible worlds for the four-seat control, including the three stopped deals. At the actual world everyone has received the message. The shortest counterexample takes two links:

1. P2 and the removed P3 are Red. Blue P0 has received the message. P0 considers it possible that P1 is still waiting, with the same roster.
2. In that alternative, Blue P1 has no message. For P1 the reds could instead be P0 and P2, with Blue P3 removed and the game stopped.

Thus P0 knows P3 was Red, but cannot know that P1 knows it. A public moderator announcement, modeled as heard by everyone with that delivery procedure common knowledge, collapses the second possibility. This illustrates a difference between two specified observation channels. It is not a finding about network delivery or a recommendation to expose more information in the live client.

## Reproduce and assess the tool choice

From the repository root:

```sh
python -m experiments.formal.epistemic
```

The program checks the table entries and the two-link witness. For this small slice an explicit Python possible-worlds model kept both the observations and the failure witness inspectable and reusable with the referee. MCMAS supports epistemic and strategic operators and would be worth a comparison if we start composing many knowledge queries over successive public moves and private observations. This experiment used Python only. [Executable model](epistemic.py) · [MCMAS project](https://sail.doc.ic.ac.uk/software/mcmas/) · [Announced-rule playtest #142](https://github.com/othercriteria/footsteps/issues/142)
