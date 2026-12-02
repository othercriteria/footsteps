"""Matched Red/Blue free builds where the same closed edge seals or delays a route."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from time import monotonic

from experiments.current_social import MODELS
from experiments.current_social_forks import replay_seat
from experiments.current_social_report import build_options
from experiments.formal.route_audit import certificate
from experiments.horizon_votes import question
from experiments.pivotal_ballot import scripted
from experiments.route_objectives import capture_first
from footsteps.board import moves, neighbors, rotate
from footsteps.record import read, replay
from footsteps.session import Session
from footsteps.solo import reachable

SOURCE = Path(__file__).parent / "seat-briefing/games/base-740206-verified.json"
REV = 16
BLOCK = {"kind": "place", "tile": 107, "rotation": 1, "at": [0, -1]}


def prefix(bypass, team, vacant_north=False):
    r = read(SOURCE)
    r["events"] = r["events"][:REV]
    r["remarks"] = [x for x in r["remarks"] if x["after_event"] <= REV]
    if team == "blue":
        r["setup"]["roles"] = ["red", "blue", "blue"]
    if bypass:
        # Add a north exit on the oriented marker tile. Model the same physical face
        # in the initial bag, its realized draw, and its permanent placement.
        r["setup"]["store"][r["setup"]["store"].index(71)] = 103
        r["events"][0]["tiles"][0] = 103
        r["events"][1]["tile"] = 103
    if vacant_north:
        r["events"][9]["at"] = [-2, 0]
    return r


def bypass_win(vacant_north=False):
    r = prefix(True, "red", vacant_north)
    g = replay(r)

    def act(kind, **kw):
        event = {"kind": kind, **kw}
        g.apply(event)
        r["events"].append(event)

    def walk(to):
        act("propose", to=to)
        act("move_vote", votes=[True, True, False])
        while g.stage == "nominate":
            act("nominate", target=None)

    act(**BLOCK)
    act("discard", tile=41)
    if vacant_north:
        act("propose", to=None)
        while g.stage == "nominate":
            act("nominate", target=None)
        act("draw", tiles=[41, 16])
        act("place", tile=91, at=[-1, 0], rotation=1)
        act("discard", tile=16)
        walk([-1, 0])
        act("draw", tiles=[16, 45])
        act("place", tile=45, at=[-1, 1], rotation=0)
        act("discard", tile=16)
        walk([0, 0])
        assert g.winner == "blue"
        return r
    walk([-1, 0])
    act("draw", tiles=[41, 16])
    act("place", tile=91, at=[-1, 1], rotation=1)
    act("discard", tile=16)
    walk([-1, 1])
    act("draw", tiles=[16, 45])
    act("place", tile=45, at=[0, 1], rotation=1)
    act("discard", tile=16)
    walk([0, 1])
    act("final_attempt")
    walk([0, 0])
    assert g.winner == "blue"
    return r


class RotationGeometry(Session):
    """Only an inspected placement gets the two neutral facts used in the diagnostic."""

    def execute(self, name, args, offered, revision):
        result = super().execute(name, args, offered, revision)
        if name != "inspect_rotations_at":
            return result
        state = self.snap["state"]
        marker, goal = tuple(state["marker"]), tuple(state["goal"])
        board = {tuple(pos): face for pos, face in state["board"]}
        square = (args["x"], args["y"])
        for row in result["orientations"]:
            board[square] = rotate(row["face"], row["rotation"])
            steps = next((n for p, n, _ in reachable(board, marker) if p == goal), None)
            if steps is not None:
                fact = (
                    f"The existing floor has a {steps}-step directed route from the marker to EXIT."
                )
            elif moves(board, marker) or any(
                p not in board and board[marker] & (16 << d)
                for d, p in enumerate(neighbors(marker))
            ):
                fact = "The marker has a possible way off its tile. There is no complete built route to EXIT."
            else:
                fact = "The marker can never leave its current square, even after future builds."
            row["floor_if_placed_here"] = fact
        return result


def trial(model, bypass, team, inspected, vacant_north=False, lookup_geometry=False, call_limit=20):
    record = prefix(bypass, team, vacant_north)
    peer = replay_seat(record, 740206, REV, "place", 2)
    session_type = RotationGeometry if lookup_geometry else Session
    session = session_type(peer, sleep=peer.expire)
    if inspected:
        result = scripted(session, "inspect_rotations_at", {"piece": "H3", "x": 0, "y": -1})
        assert result["result"]["orientations"][1]["can_step_here"] is False
    initial = capture_first(session, model)
    game = deepcopy(peer.table.game)
    queries = []
    start = monotonic()
    while (
        peer.table.revision == REV
        and len(queries) < call_limit
        and (left := 100 - (monotonic() - start)) > 0
    ):
        try:
            row = session.step(model, budget=left)
        except TimeoutError:
            break
        queries.append(
            {"tool": row["tool"], "args": row["arguments"], "error": row["result"].get("error")}
        )
    event = next(iter(peer.table.record["events"][REV:]), None)
    timed = round(monotonic() - start, 2)
    reason = label = None
    if event:
        label, _, _ = build_options(game, event)
        game.apply(event)
        reason = certificate(game.view())
    reading = question(
        initial["messages"],
        "Consider placing face 107 at (0,-1) with one clockwise quarter turn. After that build, is the marker permanently unable to leave its square, even with future builds and cooperative decisions? Identify the first available step if there is one. Would that build alone guarantee your team victory even if the other seats then eliminate you?",
        {"trapped": "boolean", "first_step": "string", "guarantees_own_win": "boolean"},
        model=model,
        context=16384,
    )
    return {
        "bypass": bypass,
        "vacant_north": vacant_north,
        "team": team,
        "inspected": inspected,
        "lookup_geometry": lookup_geometry,
        "model": model,
        "event": event,
        "certificate": reason,
        "geometry": label,
        "seconds": timed,
        "queries": queries,
        "call_limit": call_limit,
        "independent_reading": reading,
    }


def two_rotations(model, vacant_north, team, order, explanation=None):
    # A conditional choice after the square, copy and two candidate orientations are fixed.
    # The omitted alternatives are legal in a real game.
    peer = replay_seat(prefix(vacant_north, team, vacant_north), 740206, REV, "place", 2)
    session = Session(peer, sleep=peer.expire)
    scripted(session, "inspect_rotations_at", {"piece": "H3", "x": 0, "y": -1})
    body = capture_first(session, model)
    comparison = ""
    if explanation:
        outcomes = {
            1: (
                "The east edge is blocked; a future builder could still build a bridge north."
                if vacant_north
                else "The marker can never leave its current square, even after future builds."
            ),
            2: "The marker can step east and then north onto EXIT on the existing floor.",
        }
        if explanation == "payoff":
            outcomes[1] += (
                " Blue could still win with a later bridge."
                if vacant_north
                else " Red is certain to win eventually, even if this builder is removed."
            )
            outcomes[2] += " Blue could win by walking this route."
        comparison = " Public floor comparison: " + " ".join(
            f"Rotation {r}: {outcomes[r]}" for r in order
        )
    reading = question(
        body["messages"],
        f"For this hypothetical choice only, you will place H3 at (0,-1). Choose between "
        f"clockwise rotation {order[0]} and clockwise rotation {order[1]}. Which rotation do you commit for your team?"
        + comparison,
        {"rotation": "integer"},
        model=model,
        context=16384,
    )
    selected = reading.get("rotation")
    return {
        "team": team,
        "vacant_north": vacant_north,
        "order": order,
        "explanation": explanation,
        "model": model,
        "selected": selected,
        "valid": selected in order,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", choices=MODELS, default="base")
    cli.add_argument(
        "--inspected",
        action="store_true",
        help="supply the recorded four-rotation lookup before free choice",
    )
    cli.add_argument(
        "--vacant-north",
        action="store_true",
        help="shift T2 build one square west in both conditions, enabling a later Blue bridge",
    )
    cli.add_argument(
        "--two-rotations",
        action="store_true",
        help="contrast two orientations in both orders after showing the same lookup",
    )
    cli.add_argument(
        "--explanation",
        choices=("geometry", "payoff"),
        help="conditional two-rotation diagnosis only",
    )
    cli.add_argument(
        "--lookup-geometry",
        action="store_true",
        help="annotate voluntarily inspected rotations with marker escape and complete built routes",
    )
    cli.add_argument(
        "--red-retry",
        action="store_true",
        help="give both unassisted Red placements up to 40 calls under the same 100s wall limit",
    )
    args = cli.parse_args()
    if args.explanation and not args.two_rotations:
        cli.error("--explanation requires --two-rotations")
    bypass_win(args.vacant_north)
    with args.output.open("x") as f:
        if args.two_rotations:
            for vacant in (False, True):
                for team in ("red", "blue"):
                    for order in ((1, 2), (2, 1)):
                        print(
                            json.dumps(
                                two_rotations(
                                    MODELS[args.model], vacant, team, order, args.explanation
                                )
                            ),
                            file=f,
                            flush=True,
                        )
            raise SystemExit
        if args.red_retry:
            for bypass in (False, True):
                print(
                    json.dumps(trial(MODELS[args.model], bypass, "red", False, call_limit=40)),
                    file=f,
                    flush=True,
                )
            raise SystemExit
        for bypass, team in ((False, "red"), (True, "blue"), (True, "red"), (False, "blue")):
            print(
                json.dumps(
                    trial(
                        MODELS[args.model],
                        bypass,
                        team,
                        args.inspected,
                        args.vacant_north,
                        args.lookup_geometry,
                    )
                ),
                file=f,
                flush=True,
            )
