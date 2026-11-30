"""Bridge the last-turn proof to placements, ballots and private seat views."""

from copy import copy, deepcopy
from itertools import product
from random import Random

from footsteps.board import frontier
from footsteps.game import Game
from footsteps.table import Table

OLD, NEW = "base-2", "base-2-final-attempt"


def after_penultimate_move(face, rules, roles):
    # Enter a placed tile from the west. Its east exit can be open or closed.
    g = Game(
        {
            "goal": [2, 0],
            "roles": roles,
            "hands": [[face], [17], [8]],
            "store": [0, 255],
        },
        rules=rules,
    )
    for event in [
        {"kind": "draw", "tiles": [0, 255]},
        {"kind": "place", "tile": face, "at": [1, 0], "rotation": 0},
        {"kind": "discard", "tile": 0},
        {"kind": "propose", "to": [1, 0]},
        {"kind": "move_vote", "votes": [True] * 3},
    ]:
        g.apply(event)
    return g


def at_last_turn(face, rules):
    g = after_penultimate_move(face, rules, ["blue", "blue", "red"])
    while g.stage == "nominate":
        g.apply({"kind": "nominate", "target": None})
    return g


def check_openings():
    # Explore every pass, every other living nominee, and both removal outcomes.
    # Keep the expected speaking order and successor independent of the referee queue.
    def walk(g, living, heard, open_edge):
        if not any(g.roles[i] == "blue" for i in living):
            assert g.winner == "red" and g.turn == 1
            return 1

        due = [i for i in (1, 2, 0) if i in living and i not in heard]
        if len(living) == 1 or not due:
            successor = next(i for i in (1, 2, 0) if i in living)
            assert g.stage == "final_attempt" and (g.turn, g.actor) == (2, successor)
            hands = deepcopy(g.hands)
            g.apply({"kind": "final_attempt"})
            assert g.store == [0] and g.hands == hands
            assert (g.stage, g.winner) == (("propose", None) if open_edge else ("over", "red"))
            return 1

        speaker = due[0]
        assert g.stage == "nominate" and g.queue[0] == speaker
        heard = heard | {speaker}
        passed = deepcopy(g)
        passed.apply({"kind": "nominate", "target": None})
        histories = walk(passed, living, heard, open_edge)
        for nominee in living - {speaker}:
            for remove in (False, True):
                fork = deepcopy(g)
                fork.apply({"kind": "nominate", "target": nominee})
                fork.apply({"kind": "eliminate_vote", "votes": [remove] * len(living)})
                survivors = living - {nominee} if remove else living
                histories += walk(fork, survivors, heard, open_edge)
        return histories

    count = 0
    for roles in product(("red", "blue"), repeat=3):
        if "blue" in roles:
            for face in (8, 40):
                g = after_penultimate_move(face, NEW, list(roles))
                count += walk(g, {0, 1, 2}, set(), face == 40)
    print(count, "three-seat penultimate nomination histories")


def winning_line(g, dest, carried):
    fork = copy(g)  # Terminal proposal and ballot touch no shared hands or board.
    fork.apply({"kind": "propose", "to": dest})
    if dest is not None:
        fork.apply({"kind": "move_vote", "votes": [carried] * len(fork.alive)})
    assert fork.winner is not None
    return fork.winner


def check_extensions():
    placements = outcomes = 0
    for face in range(256):
        if not face & 8:
            continue
        old, new = (at_last_turn(face, rules) for rules in (OLD, NEW))
        old.apply({"kind": "draw", "tiles": [0]})
        new.apply({"kind": "final_attempt"})
        assert (new.winner is None) == bool(face & 32)
        for tile, at, rotation in product(
            old.hands[old.actor], frontier(old.board, old.goal), range(4)
        ):
            built = deepcopy(old)
            built.apply({"kind": "place", "tile": tile, "at": at, "rotation": rotation})
            placements += 1
            assert (built.goal in built.proposal_steps()) == (new.winner is None)
            for dest, carried in product([None, *built.proposal_steps()], (False, True)):
                projection = dest if dest == new.goal else None
                terminal = new.winner or winning_line(new, projection, carried)
                assert winning_line(built, dest, carried) == terminal
                outcomes += 1
    print(placements, "legal last builds;", outcomes, "projected settlement comparisons")


def check_ballots():
    checked = 0
    for count in range(1, 7):
        for rules in (OLD, NEW):
            # Start with one extra seat. Remove seat 0 on turn one; the next
            # proposer is seat 1 while its index in the ballot vector is zero.
            n = count + 1
            g = Game(
                {
                    "goal": [2, 0],
                    "roles": ["blue"] * n,
                    "hands": [[40] for _ in range(n)],
                    "store": [0, 0],
                },
                rules=rules,
            )
            for e in [
                {"kind": "draw", "tiles": [0, 0]},
                {"kind": "place", "tile": 40, "at": [1, 0], "rotation": 0},
                {"kind": "discard", "tile": 0},
                {"kind": "propose", "to": [1, 0]},
                {"kind": "move_vote", "votes": [True] * n},
                {"kind": "nominate", "target": 0},
                {"kind": "eliminate_vote", "votes": [True] * n},
            ]:
                g.apply(e)
            while g.stage == "nominate":
                g.apply({"kind": "nominate", "target": None})
            if rules == OLD:
                g.apply({"kind": "draw", "tiles": [0]})
                g.apply({"kind": "place", "tile": 0, "at": [-1, 0], "rotation": 0})
            else:
                g.apply({"kind": "final_attempt"})
            g.apply({"kind": "propose", "to": [2, 0]})
            assert g.actor == 1 and g.alive == list(range(1, n))
            for votes in product((True, False, None), repeat=count):
                yes = votes.count(True)
                passed = yes > count - yes or (yes == count - yes and votes[0] is True)
                fork = copy(g)
                fork.apply({"kind": "move_vote", "votes": list(votes)})
                assert fork.winner == ("blue" if passed else "red")
                checked += 1
    print(checked, "ballots, living sizes 1 through 6 with a removed seat")


def signal_world(rules, face, hidden):
    t = Table(
        {
            "goal": [1, 0],
            "roles": ["blue", "blue", "red"],
            "hands": [[face], [17], [hidden]],
            "store": [0],
        },
        Random(1),
        discussion=0,
        rules=rules,
    )
    for s in range(3):
        t.join(s, 0)
    if rules == OLD:
        t.submit(0, t.revision, {"tile": face, "rotation": 0, "at": [0, 1]}, 0)
    t.submit(0, t.revision, {"to": [1, 0]}, 0)
    observer = t.view(1, 0, structured_history=True)
    return observer, t


def check_information():
    for rules in (OLD, NEW):
        worlds = [signal_world(rules, f, h) for f, h in [(40, 8), (8, 40)]]
        views = [view for view, _ in worlds]
        assert (views[0] == views[1]) == (rules == NEW)
        wins = []
        for view, t in worlds:
            # A legal conditional policy, deliberately not a team-optimal voter.
            visible = dict(view["state"]["board"])
            approve = visible.get((0, 1)) == 40
            for s, v in enumerate((True, approve, False)):
                t.submit(s, t.revision, {"vote": v}, 0)
            wins.append(t.game.winner)
        assert wins == (["blue", "red"] if rules == OLD else ["red", "red"])
        print(rules, "same P1 ballot view:", views[0] == views[1], "winners:", wins)


if __name__ == "__main__":
    check_openings()
    check_extensions()
    check_ballots()
    check_information()
