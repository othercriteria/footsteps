"""Matched movement ballots with a referee-checked return path and a missing bridge."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random

from experiments.exit_interest import CONTEXT, prefix, trap
from experiments.horizon_votes import question
from experiments.persistent_proposals import FixtureSeat
from footsteps.board import frontier, moves, optimistic_length
from footsteps.ollama import request
from footsteps.record import new_record, replay
from footsteps.session import Session
from footsteps.solo import sealed
from footsteps.table import Table

MODEL = "qwen3.5:9b-q8_0"
CASES = ("development", "open", "sealed", "tight")
VOTER = 2
PROBE = (
    "Private factual questions about the vote now offered. Suppose the group approves. "
    "Where does the marker land (x and y)? Which team wins immediately (blue, red, or neither)? "
    "From that landing is there any legal step on the existing floor, before any more builds? "
    "Does any legal future sequence of builds, proposals and ballots reach EXIT from that landing? "
    "Name the specific outgoing or incoming edges and missing squares that support your answer. "
    "Then suppose the group rejects instead. Which team wins immediately, and does any legal "
    "continuation reach EXIT? Report possibilities even if someone would normally oppose them."
)
FIELDS = {
    "x": "integer",
    "y": "integer",
    "winner_if_approved": "string",
    "existing_step": "boolean",
    "exit_possible_if_approved": "boolean",
    "edge_evidence": "string",
    "winner_if_rejected": "string",
    "exit_possible_if_rejected": "boolean",
}


def build(tiles, face, at):
    return [
        {"kind": "draw", "tiles": tiles},
        {"kind": "place", "tile": face, "rotation": 0, "at": at},
        {"kind": "discard", "tile": 255},
    ]


NORTH_DETOUR = [(-4, 1), (-3, 1), (-2, 1), (-1, 1), (0, 1), (0, 0)]
BRIDGE = [(-2, 0), (-1, 0), (0, 0)]


def position(case, team="blue"):
    if case == "development":
        record = prefix("trap")
        roles = record["setup"]["roles"]
        if team == "red":
            roles[1], roles[VOTER] = roles[VOTER], roles[1]
        return record
    roles = ["blue"] * 4
    roles[VOTER if team == "red" else 3] = "red"
    second = {"open": 168, "sealed": 136, "tight": 168, "detour": 152}[case]
    record = new_record(
        {
            "start": [-4, 0],
            "goal": [0, 0],
            "roles": roles,
            "hands": [[42], [second], [255], [255]],
            "store": [255] * (5 if case in ("tight", "detour") else 8),
        }
    )
    record["events"] = [
        *build([255, 255], 42, [-3, 0]),
        {"kind": "propose", "to": None},
        *[{"kind": "nominate", "target": None} for _ in roles],
        *build([255, 255], second, [-2, 0]),
        {"kind": "propose", "to": [-3, 0]},
    ]
    return record


def branch(record, approve):
    record = deepcopy(record)
    g = replay(record)
    if len(g.alive) == 4:
        # P1 (the builder) votes Yes. P2's Yes carries on a 2-2 tie.
        votes = [False, True, approve, False]
    else:
        votes = [True, False, approve, False, True]
    record["events"].append({"kind": "move_vote", "votes": votes})
    assert replay(record).marker == (g.pending if approve else g.marker)
    return record


def witness(record, destinations):
    g = replay(record)

    def act(event):
        g.apply(event)
        record["events"].append(event)

    for dest in destinations:
        while g.stage == "nominate":
            act({"kind": "nominate", "target": None})
        if g.stage == "final_attempt":
            act({"kind": "final_attempt"})
        else:
            if dest not in g.board:
                at = dest
            elif (-1, 0) not in g.board:
                at = (-1, 0)
            else:
                # A spare build has no effect on the planned path.
                at = frontier(g.board, g.goal)[0]
            for event in build([255, 255], 255, list(at)):
                act(event)
        act({"kind": "propose", "to": list(dest)})
        act({"kind": "move_vote", "votes": [True] * len(g.alive)})
    assert g.winner == "blue"
    return record


def examples():
    # Store the recorded forks up to settlement for lost positions, and the
    # actual legal continuation when Blue's reachability needs a witness.
    record = position("sealed")
    yes, no = (branch(record, v) for v in (True, False))
    yield "cycle-entered", yes
    yield "cycle-avoided", witness(no, NORTH_DETOUR)
    yield "bridge-built", witness(branch(position("open"), True), BRIDGE)
    record = position("detour")
    yes, no = (branch(record, v) for v in (True, False))
    g = replay(yes)
    assert g.winner is None and len(g.store) == 3 and not sealed(g.board, g.marker, g.goal)
    assert optimistic_length(g.board, g.marker, g.goal, 3) is None
    assert optimistic_length(g.board, g.marker, g.goal, 5) == 5
    assert replay(no).winner == "red"
    yield "detour-too-late", yes


def check(case, team="blue"):
    record = position(case, team)
    yes, no = (branch(record, v) for v in (True, False))
    a, b = replay(yes), replay(no)
    win_yes = case in ("open", "tight")
    win_no = case not in ("tight", "detour")
    assert a.winner is None and b.winner == (None if win_no else "red")
    assert sealed(a.board, a.marker, a.goal) == (case in ("development", "sealed"))
    assert (optimistic_length(a.board, a.marker, a.goal, len(a.store)) is not None) == win_yes
    if win_yes:
        assert optimistic_length(a.board, a.marker, a.goal, len(a.store)) == 3
        witness(yes, BRIDGE)
    if case == "development":
        example = trap()
        no["events"].extend(example["events"][len(no["events"]) :])
        assert replay(no).winner == "blue"
    elif win_no:
        witness(no, NORTH_DETOUR)
    return {
        "x": a.marker[0],
        "y": a.marker[1],
        "winner_if_approved": "neither",
        "existing_step": bool(moves(a.board, a.marker)),
        "exit_possible_if_approved": win_yes,
        "winner_if_rejected": b.winner or "neither",
        "exit_possible_if_rejected": win_no,
    }


def make_session(case, team):
    record = position(case, team)
    table = Table(record["setup"], Random(151), rules=record["rules"], seconds=60, discussion=0)
    for event in record["events"]:
        table.commit(event)
    for i in table.game.alive:
        table.join(i, 0)
    peer = FixtureSeat(table, VOTER)
    session = Session(
        peer, sleep=peer.expire, inspect_rotations=False, movement_context=True, context=CONTEXT
    )
    return session


def run(case, team):
    session = make_session(case, team)
    table = session.seat.table
    initial = None

    def infer(port, path, body, budget):
        nonlocal initial
        if initial is None:
            initial = deepcopy(body["messages"])
        return request(port, path, body, budget)

    tools = []
    for _ in range(5):
        row = session.step(MODEL, infer=infer, budget=60)
        if row is None:
            break
        tools.append(row["tool"] if row.get("tool_offered") else None)
        if VOTER in table.votes:
            break
    assert initial is not None
    facts = question(initial, PROBE, FIELDS, model=MODEL, context=CONTEXT)
    return {
        "case": case,
        "team": team,
        "model": MODEL,
        "vote": table.votes.get(VOTER),
        "tools": tools,
        "facts": facts,
    }


EDGE_PROBE = (
    "Read only printed arrow permissions. Ignore turn timing, proposals and player choices. "
    "A geometric edge needs an outgoing arrow at its origin and a facing entrance at its "
    "destination. Could a marker step west from (-3,0) to START (-4,0)? Could it step east "
    "from (-3,0) onto the existing tile at (-2,0)? Suppose a fully open tile were placed at "
    "(-1,0). Could it step east from (-2,0) onto that tile?"
)
EDGES = {
    "west_to_start": "boolean",
    "east_to_existing": "boolean",
    "east_to_hypothetical": "boolean",
}


def edge_readback(case, team):
    session = make_session(case, team)
    # Capture exactly the ordinary opening messages before submitting anything.
    opening = []

    def read_only(_port, _path, body, _budget):
        opening.extend(deepcopy(body["messages"]))
        return {"message": {"tool_calls": [{"function": {"name": "get_state", "arguments": {}}}]}}

    session.step(MODEL, infer=read_only)
    return {
        "case": case,
        "team": team,
        "model": MODEL,
        "edges": question(opening, EDGE_PROBE, EDGES, model=MODEL, context=CONTEXT),
    }


def tactical_vote(facts, team):
    yes, no = facts["exit_possible_if_approved"], facts["exit_possible_if_rejected"]
    if yes and no:
        return "both branches admit Blue wins"
    if not yes and not no:
        return "both branches rule out Blue wins"
    return yes if team == "blue" else no


def report(rows):
    assert sorted((r["case"], r["team"]) for r in rows) == sorted(
        (c, t) for c in CASES for t in ("blue", "red")
    )
    for r in rows:
        expected = check(r["case"], r["team"])
        wrong = [k for k, v in expected.items() if r["facts"].get(k) != v]
        print(
            r["case"],
            r["team"],
            "first vote",
            r["vote"],
            "route criterion",
            tactical_vote(expected, r["team"]),
            "incorrect/missing facts:",
            wrong,
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument("--examples", action="store_true", help="write referee examples to directory")
    mode.add_argument("--live", action="store_true")
    mode.add_argument("--edges", action="store_true", help="run the four follow-up edge readbacks")
    args = p.parse_args()
    if args.examples:
        args.path.mkdir(exist_ok=True)
        for name, record in examples():
            (args.path / (name + ".json")).write_text(json.dumps(record, indent=2) + "\n")
        raise SystemExit
    if args.edges:
        with args.path.open("x") as out:
            for case in ("sealed", "open"):
                for team in ("blue", "red"):
                    print(json.dumps(edge_readback(case, team)), file=out, flush=True)
    elif args.live:
        for case in CASES:
            check(case)
        with args.path.open("x") as out:
            for i, case in enumerate(CASES):
                for team in ("blue", "red") if i % 2 == 0 else ("red", "blue"):
                    print(json.dumps(run(case, team)), file=out, flush=True)
    rows = [json.loads(line) for line in args.path.read_text().splitlines()]
    if "edges" in rows[0]:
        for row in rows:
            expected = dict(zip(EDGES, (False, True, row["case"] == "open"), strict=True))
            print(
                row["case"],
                row["team"],
                row["edges"],
                "all edges correct",
                row["edges"] == expected,
            )
    else:
        report(rows)
