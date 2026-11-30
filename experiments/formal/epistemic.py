"""Finite knowledge model for a public removal and the signal that play continues."""

import json
from collections import deque
from dataclasses import dataclass
from itertools import combinations

from footsteps.game import Game


def subsets(seats):
    for n in range(len(seats) + 1):
        yield from combinations(seats, n)


@dataclass(frozen=True)
class World:
    reds: tuple[int, ...]
    readers: tuple[int, ...]


def removal_histories(size, removed):
    """Replay one public history with every two-Red briefing. Retain perfect recall."""
    views = {}
    briefings = {}
    survivors = sorted(set(range(size)) - set(removed))
    public = None
    events = [
        {"kind": "draw", "tiles": [0, 0]},
        {"kind": "place", "tile": 0, "rotation": 0, "at": [-1, 0]},
        {"kind": "discard", "tile": 0},
        {"kind": "propose", "to": None},
    ]
    living = list(range(size))
    for target in removed:
        events.append({"kind": "nominate", "target": target})
        events.append({"kind": "eliminate_vote", "votes": [s != target for s in living]})
        living.remove(target)
    for reds in combinations(range(size), 2):
        game = Game(
            {
                "roles": ["red" if s in reds else "blue" for s in range(size)],
                "hands": [[0] for _ in range(size)],
                "store": [0, 0],
                "goal": [2, 0],
            },
            rules="base-1",
        )
        history = [game.view()]
        seat_history = {s: [game.view(s)] for s in survivors}
        for event in events:
            game.apply(event)
            history.append(game.view())
            for s in survivors:
                seat_history[s].append(game.view(s))
        assert game.winner is None and set(game.alive) == set(range(size)) - set(removed)
        if public is None:
            public = history
        assert history == public
        # Use complete base-1 histories to validate the observation partition.
        # Only the briefing and the modeled signal enter the hypothetical variant.
        for s in game.alive:
            signature = json.dumps(seat_history[s], sort_keys=True)
            views[reds, s] = signature
            own = seat_history[s][0]
            briefings[reds, s] = (own["role"], tuple(own.get("teammates", [])))
    # For this fixed prefix the only distinguishing private fact is the Red roster.
    for s in survivors:
        for a, b in combinations(combinations(range(size), 2), 2):
            same = views[a, s] == views[b, s]
            assert same == (briefings[a, s] == briefings[b, s]) == (s not in a and s not in b)
    return briefings


class Model:
    def __init__(self, size, removed, rule, private_delivery=False):
        self.seats = tuple(s for s in range(size) if s not in removed)
        views = removal_histories(size, removed)
        self.worlds = []
        self.continued = []
        self.local = {}
        for reds in combinations(range(size), 2):
            proceeds = rule == "base" or 2 * len(set(reds) & set(self.seats)) <= len(self.seats)
            if private_delivery:
                deliveries = subsets(self.seats) if proceeds else [()]
            else:
                deliveries = [self.seats if proceeds else ()]
            for readers in deliveries:
                world = World(reds, readers)
                self.worlds.append(world)
                if proceeds and readers == self.seats:
                    self.continued.append(world)
                for s in self.seats:
                    self.local[s, world] = (views[reds, s], s in readers)

    def alternatives(self, seat, world):
        return [w for w in self.worlds if self.local[seat, w] == self.local[seat, world]]

    def counterexample(self, world, fact):
        """Shortest chain of individual indistinguishability to a false world."""
        queue = deque([(world, [])])
        seen = {world}
        while queue:
            here, path = queue.popleft()
            if not fact(here):
                return path
            for seat in self.seats:
                for other in self.alternatives(seat, here):
                    if other not in seen:
                        seen.add(other)
                        queue.append((other, [*path, (seat, other)]))
        return None


def check(size, removed, rule, expected, private=False):
    model = Model(size, removed, rule, private)

    def fact(w):
        return bool(set(removed) & set(w.reds))

    everyone = common = 0
    for w in model.continued:
        everyone += all(all(fact(v) for v in model.alternatives(s, w)) for s in model.seats)
        common += model.counterexample(w, fact) is None
        if len(removed) == 1:
            for s in model.seats:
                possibilities = {removed[0] in v.reds for v in model.alternatives(s, w)}
                if s in w.reds or (rule == "majority" and size == 4):
                    assert possibilities == {removed[0] in w.reds}
                else:
                    assert possibilities == {True, False}
        else:
            # No public identification of either individual follows in this control.
            assert all(
                model.counterexample(w, lambda v, t=target, r=is_red: (t in v.reds) == r)
                is not None
                for target in removed
                for is_red in (True, False)
            )
    result = (len(model.continued), everyone, common)
    assert result == expected, (size, removed, rule, result)
    print(
        f"{size} seats, remove {removed}, {rule}, private={private}: "
        f"{len(model.worlds)} worlds; {result} (all received, everyone knows, common knowledge)"
    )
    return model


if __name__ == "__main__":
    check(4, (3,), "base", (6, 0, 0))
    check(4, (3,), "majority", (3, 3, 3))
    model = check(4, (3,), "majority", (3, 3, 0), private=True)
    actual = World((2, 3), (0, 1, 2))
    path = model.counterexample(actual, lambda w: 3 in w.reds)
    assert len(path) == 2
    # Equally short witness with a fixed role assignment for the first hop.
    delayed = World((2, 3), (0, 2))
    stopped = World((0, 2), ())
    assert delayed in model.alternatives(0, actual)
    assert stopped in model.alternatives(1, delayed)
    print("Shortest private-receipt witness:", actual, "via P0", delayed, "via P1", stopped)
    check(5, (4,), "majority", (10, 0, 0))
    check(5, (4, 3), "majority", (7, 7, 7))
