"""Check the finite last-step schedules through the real table with a logical clock."""

from itertools import permutations, product
from random import Random

from footsteps.record import replay
from footsteps.table import Table


def play(seats, speakers, voters, responses):
    setup = {
        "roles": ["blue"] * (seats - 1) + ["red"],
        "hands": [[] for _ in range(seats)],
        "store": [0],
        "goal": [1, 0],
    }
    table = Table(setup, Random(0), discussion=5, seconds=20, early_ballot=True)
    for seat in range(seats):
        table.join(seat, 0)
    table.submit(0, table.revision, {"at": [0, 1], "tile": 0, "rotation": 0}, 0)
    table.submit(0, table.revision, {"to": [1, 0]}, 0)
    rev = table.revision
    for seat in speakers:
        assert table.view(seat, 2)["phase"] == "discussion"
        table.say(seat, rev, f"Remark from P{seat}", 2)
    opens = 2 if len(speakers) == seats else 5
    for seat in range(seats):
        view = table.view(seat, opens, structured_history=True)
        remarks = [row["speaker"] for row in view["history"] if row["kind"] == "remark"]
        assert tuple(remarks) == speakers and view["choices"] == {"vote": [True, False]}
        assert view["seconds_left"] == 20
    ballots = [None] * seats
    for seat, response in zip(voters, responses, strict=True):
        table.submit(seat, rev, {"vote": response}, opens)
        ballots[seat] = response
    if len(voters) < seats:
        table.tick(opens + 20)
    step = ballots[0] is True if seats == 2 else ballots.count(True) >= 2
    assert table.record["events"][-1] == {"kind": "move_vote", "votes": ballots}
    for game in (table.game, replay(table.record)):
        assert game.marker == (game.goal if step else game.start)
        assert game.winner == ("blue" if step else "red")


def orders(seats):
    for length in range(seats + 1):
        yield from permutations(range(seats), length)


if __name__ == "__main__":
    for count in (2, 3):
        checked = 0
        for speakers in orders(count):
            for voters in orders(count):
                for responses in product((True, False), repeat=len(voters)):
                    play(count, speakers, voters, responses)
                    checked += 1
        print(f"{count} seats: {checked} concrete schedules passed")
