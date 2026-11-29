"""Compare complete localhost seat responses across sealed-ballot histories."""

from itertools import combinations, product
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from threading import Thread

from footsteps.ollama import Seat
from footsteps.session import Session
from footsteps.table import Table
from footsteps.table_server import TableServer


def ballot(size, kind):
    table = Table(
        {
            "roles": ["blue"] * (size - 1) + ["red"],
            "goal": [1, 0],
            "hands": [[seat] for seat in range(size)],
            "store": [255, 255],
        },
        Random(0),
        seconds=20,
        discussion=5,
    )
    for seat in range(size):
        table.join(seat, 0)
    table.submit(0, table.revision, {"at": [0, 1], "tile": 255, "rotation": 0}, 0)
    table.submit(0, table.revision, {"tile": 255}, 0)
    if kind == "move_vote":
        table.submit(0, table.revision, {"to": [1, 0]}, 0)
    else:
        table.submit(0, table.revision, {"to": None}, 0)
        table.submit(1, table.revision, {"target": 0}, 0)
    table.say(0, table.revision, "The ballot is about to open.", 1)
    assert table.game.stage == kind
    return table


def history(kind, votes):
    size = len(votes)
    table = ballot(size, kind)
    now = 5
    with (
        TemporaryDirectory() as folder,
        TableServer(table, Path(folder) / "game.json", clock=lambda: now) as server,
    ):
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.01})
        worker.start()
        try:
            peers = {
                s: Seat(f"http://127.0.0.1:{server.server_port}/#{token}")
                for token, s in server.tokens.items()
            }
            sessions = [Session(peers[s]) for s in range(size)]
            snapshots = [[] for _ in votes]

            def poll():
                for s, session in enumerate(sessions):
                    session.refresh()
                    snapshots[s].append(
                        (peers[s].call("/state"), session.snap, session.opportunity())
                    )

            poll()
            rev = table.revision
            for s, vote in enumerate(votes):
                now += 1
                if vote is not None:
                    receipt = peers[s].call("/choice", {"revision": rev, "choice": {"vote": vote}})
                    assert receipt["voted"] and receipt["choices"] is None
                poll()
            now = 24
            poll()
            now = 25
            # The common logical deadline reveals all ballots, ending the comparison.
            end = peers[0].call("/session")
            revealed = [row for row in end["history"] if row["kind"] == kind][-1]
            assert revealed["ballots"] == {str(s): v for s, v in enumerate(votes)}
            return snapshots
        finally:
            server.shutdown()
            worker.join()


def compare(size, kind):
    histories = {
        votes: history(kind, votes)
        for votes in product((None, True, False), repeat=size)
        if None in votes  # a timely last submission already revealed this world
    }
    comparisons = 0
    count_witness = None
    for (a, left), (b, right) in combinations(histories.items(), 2):
        different = [s for s in range(size) if a[s] != b[s]]
        if len(different) != 1:
            continue
        peer = different[0]
        for observer in range(size):
            if observer == peer:
                continue
            assert left[observer] == right[observer], (kind, a, b, observer)
            comparisons += 1
            # Inject the hypothetical field into copies of an actual final open snapshot.
            if (
                a.count(None) != b.count(None)
                and observer == 0
                and peer == 1
                and count_witness is None
            ):
                lview = left[observer][-1][0] | {"submittedCount": size - a.count(None)}
                rview = right[observer][-1][0] | {"submittedCount": size - b.count(None)}
                assert lview != rview
                count_witness = a, b
    assert count_witness is not None
    print(
        size,
        kind,
        len(histories),
        "open profiles,",
        comparisons,
        "paired observer histories;",
        "count witness",
        count_witness,
    )


if __name__ == "__main__":
    for seats in (2, 3):
        for stage in ("move_vote", "eliminate_vote"):
            compare(seats, stage)
