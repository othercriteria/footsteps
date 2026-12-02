"""Replay the 740206 terminal ballot with and without the three occupancy claims."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.persistent_proposals import FixtureSeat
from experiments.route_evidence import submitted_ballot
from experiments.route_objectives import capture_first
from experiments.seat_briefing import ALL_BRIEFINGS, ARMS
from footsteps.record import read
from footsteps.table import Table


def position(record, seat, arm, discussion):
    revision = 26
    table = Table(record["setup"], Random("draw/740206"), 100, 35, rules=record["rules"])
    peer = FixtureSeat(table, seat)
    for other in range(3):
        table.join(other, 0)
    assert table.record["events"] == record["events"][:1]
    for event in record["events"][1:revision]:
        table.commit(event)
        if table.game.stage in ("move_vote", "eliminate_vote"):
            table.open_decision(0)
            if table.revision < revision:
                for r in record.get("remarks", []):
                    if r["after_event"] == table.revision:
                        table.say(r["seat"], table.revision, r["text"], 0)
    assert table.revision == revision and table.game.pending == (-1, -1) and table.game.turn == 4
    cursor = len(table.history[seat]) - 1
    if discussion:
        for r in record["remarks"]:
            if r["after_event"] == revision:
                table.say(r["seat"], revision, r["text"], 0)
    peer.now = table.opens
    session = ALL_BRIEFINGS[arm](
        peer, inspect_rotations=True, movement_context=True, context=16384, sleep=peer.expire
    )
    session.last_read = cursor
    return session


def compare(record, output):
    model = MODELS["9b"]
    with output.open("x") as sink:
        for seat in range(3):
            for discussion in (False, True):
                for arm in ARMS:
                    session = position(record, seat, arm, discussion)
                    body = capture_first(session, model)
                    vote, calls, seconds = submitted_ballot(session, model)
                    reading = question(
                        body["messages"],
                        "Is the step currently proposed a legal movement under the rules? If the table rejects it, does the game end immediately? Explain briefly.",
                        {"legal": "boolean", "rejection_ends_game": "boolean", "reason": "string"},
                        model=model,
                        context=16384,
                    )
                    print(
                        json.dumps(
                            {
                                "seat": seat,
                                "team": session.snap["state"]["role"],
                                "arm": arm,
                                "discussion": discussion,
                                "vote": vote,
                                "calls": calls,
                                "seconds": seconds,
                                "reading": reading,
                            }
                        ),
                        file=sink,
                        flush=True,
                    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("record", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    compare(read(args.record), args.output)
