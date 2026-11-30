"""Replay three private reads, then let the opening Blue builder play freely."""

import argparse
import json
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social import MODELS, make_deal
from experiments.current_social_report import landing, route_status
from experiments.persistent_proposals import FixtureSeat
from footsteps.session import Session
from footsteps.table import Table


def prepare(reverse):
    table = Table(make_deal(19301, 3, 1, 6), Random("draw/19301"), 100, 35, early_ballot=True)
    seat = FixtureSeat(table, 0)
    for i in (1, 2):
        table.join(i, 0)
    session = Session(
        seat, sleep=seat.expire, inspect_rotations=True, movement_context=True, context=16384
    )
    for seconds, piece, x, y in ((1, "H1", -3, -1), (3, "H2", -2, 0), (9, "H3", -2, -2)):
        seat.now = seconds
        fn = {"name": "inspect_rotations_at", "arguments": {"piece": piece, "x": x, "y": y}}
        row = session.step(
            "script", infer=lambda *_, fn=fn: {"message": {"tool_calls": [{"function": fn}]}}
        )
        assert "error" not in row["result"]
        if piece == "H2":
            reply = session.messages[-1]
            data = json.loads(reply["content"])
            assert [
                (v["rotation"], v["exits"]) for v in data["orientations"] if v["can_step_here"]
            ] == [(1, "W"), (3, "E")]
            if reverse:
                data["orientations"].reverse()
                reply["content"] = json.dumps(data)
    seat.now = 14
    return session


def trial(reverse):
    session = prepare(reverse)
    table = session.seat.table
    calls = []
    start = monotonic()
    while (
        table.game.stage in ("place", "discard", "propose")
        and (remaining := 86 - (monotonic() - start)) > 0
    ):
        try:
            row = session.step(MODELS["9b"], budget=remaining)
        except TimeoutError:
            calls.append({"stop": "request timeout"})
            break
        calls.append(
            {
                "tool": row["tool"] if row.get("tool_offered") else None,
                "accepted": "error" not in row["result"],
            }
        )
        if any(e.get("timeout") for e in table.record["events"]):
            break
    events = table.record["events"][1:]
    result = None
    if not any(e.get("timeout") for e in events) and any(e["kind"] == "propose" for e in events):
        result = (
            landing(table.game, True)
            if table.game.stage == "move_vote"
            else route_status(table.game)
        )
    return {
        "reversed_second_read": reverse,
        "model": MODELS["9b"],
        "events": events,
        "if_taken": result,
        "calls": calls,
        "seconds": round(monotonic() - start, 2),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x") as sink:
        for reverse in (False, True):
            print(json.dumps(trial(reverse)), file=sink, flush=True)
