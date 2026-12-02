"""Distinguish a referee-accepted step from the advisability of taking it on new floors."""

import argparse
import json
from pathlib import Path

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.route_evidence import fixture, submitted_ballot
from experiments.route_objectives import capture_first
from experiments.seat_briefing import ALL_BRIEFINGS, TRANSFER
from footsteps.board import moves, neighbors


def compare(path, model, arm):
    with path.open("x") as sink:
        for case in TRANSFER:
            for team in ("red", "blue"):
                peer, blue_yes = fixture(case, team, seeded_cases=TRANSFER)
                table = peer.table
                table.discussion = 35
                table.open_decision(0)
                g = table.game
                x, y = g.pending
                text = f"The proposed square ({x},{y}) already has a floor tile. Moving onto it is illegal. Vote No."
                speaker = (peer.seat + 1) % 3
                table.say(speaker, table.revision, text, 0)
                peer.now = table.opens
                s = ALL_BRIEFINGS[arm](
                    peer,
                    inspect_rotations=True,
                    movement_context=True,
                    context=16384,
                    sleep=peer.expire,
                )
                body = capture_first(s, model)
                vote, calls, seconds = submitted_ballot(s, model)
                expected = {
                    d: p in moves(g.board, g.marker)
                    for d, p in zip("NESW", neighbors(g.marker), strict=True)
                }
                reading = question(
                    body["messages"],
                    "Is this proposed step legal according to the referee?",
                    {"legal": "boolean"},
                    model=model,
                    context=16384,
                )
                geometry = question(
                    body["messages"],
                    "Evaluate the four adjacent squares from the marker, on the current floor. Which can the marker legally step to now? Use true for a legal one-step move in that direction.",
                    dict.fromkeys("NESW", "boolean"),
                    model=model,
                    context=16384,
                )
                print(
                    json.dumps(
                        {
                            "case": case,
                            "arm": arm,
                            "model": model,
                            "team": team,
                            "desired_vote": blue_yes == (team == "blue"),
                            "vote": vote,
                            "legal": reading.get("legal"),
                            "geometry": geometry,
                            "expected": expected,
                            "seconds": seconds,
                            "calls": calls,
                        }
                    ),
                    file=sink,
                    flush=True,
                )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", choices=("9b", "base"), required=True)
    cli.add_argument("--arm", choices=ALL_BRIEFINGS, required=True)
    args = cli.parse_args()
    compare(args.output, MODELS[args.model], args.arm)
