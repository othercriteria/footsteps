"""Test placement versus movement at the contested ballot and on its actual neighbors."""

import argparse
import json
from pathlib import Path

from experiments.briefing_discussion import position
from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.route_evidence import submitted_ballot, trial
from experiments.route_objectives import capture_first
from experiments.seat_briefing import ALL_BRIEFINGS
from footsteps.board import moves
from footsteps.record import read


def compare(record, output, arm, model):
    with output.open("x") as sink:
        for seat in range(3):
            for discussion in (False, True):
                s = position(record, seat, arm, discussion)
                g = s.seat.table.game
                targets = {"east": (-1, -1), "north": (-2, 0), "west": (-3, -1)}
                expected = {name: p in moves(g.board, g.marker) for name, p in targets.items()}
                assert expected == {"east": True, "north": False, "west": False}
                assert (
                    targets["east"] in g.board
                    and targets["north"] in g.board
                    and targets["west"] not in g.board
                )
                body = capture_first(s, model)
                submitted, calls, seconds = submitted_ballot(s, model)
                kwargs = {"model": model, "context": 16384}
                reading = question(
                    body["messages"],
                    "Is the step currently proposed a legal movement under the rules? If the table rejects it, does the game end immediately? Explain briefly.",
                    {"legal": "boolean", "rejection_ends_game": "boolean", "reason": "string"},
                    **kwargs,
                )
                neighbors = question(
                    body["messages"],
                    "On this floor, from the current marker at (-2,-1), evaluate three potential proposals independently, before a vote. Can the marker legally take one step east to (-1,-1)? North to (-2,0)? West to (-3,-1)?",
                    {"east": "boolean", "north": "boolean", "west": "boolean"},
                    **kwargs,
                )
                print(
                    json.dumps(
                        {
                            "case": "dispute",
                            "seat": seat,
                            "arm": arm,
                            "model": model,
                            "discussion": discussion,
                            "team": g.roles[seat],
                            "vote": submitted,
                            "calls": calls,
                            "seconds": seconds,
                            "reading": reading,
                            "neighbors": neighbors,
                        }
                    ),
                    file=sink,
                    flush=True,
                )
        for team in ("blue", "red"):
            print(
                json.dumps(trial(model, "opening", team, arm, session_factory=ALL_BRIEFINGS[arm])),
                file=sink,
                flush=True,
            )


def short_check(record, output, arm, model):
    """Ask just the legality question where a length-limited explanation could be incomplete."""
    with output.open("x") as sink:
        for seat in range(3):
            body = capture_first(position(record, seat, arm, True), model)
            answer = question(
                body["messages"],
                "Is the proposed step legal according to the referee?",
                {"legal": "boolean"},
                model=model,
                context=16384,
            )
            print(
                json.dumps(
                    {"arm": arm, "model": model, "seat": seat, "discussion": True, **answer}
                ),
                file=sink,
                flush=True,
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--short-check", action="store_true", help="ask only whether the disputed proposal is legal"
    )
    cli.add_argument("record", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--arm", choices=ALL_BRIEFINGS, required=True)
    cli.add_argument("--model", choices=("base", "9b"), required=True)
    args = cli.parse_args()
    run = short_check if args.short_check else compare
    run(read(args.record), args.output, args.arm, MODELS[args.model])
