"""Find comparable choices in completed scout games, before a public route loss."""

import argparse
import json
from pathlib import Path

from experiments.current_social_report import describe
from experiments.formal.route_audit import certificate, opportunities
from footsteps.board import moves, optimistic_length, rotate
from footsteps.record import read, starting_game


def rotation_choices(record):
    """Keep the placed square, printed face and proposed landing fixed."""
    game = starting_game(record)
    events = record["events"]
    for i, event in enumerate(events):
        if certificate(game.view()):
            break
        if event["kind"] == "place":
            at = tuple(event["at"])
            # After a current-rules placement, the hand return precedes the proposal.
            proposal = events[i + 2]
            if proposal["kind"] == "propose" and proposal["to"] == event["at"]:
                lengths = {}
                # After the return, the bag counts the *future* moves after this one.
                remaining = opportunities(game.view()) - 1
                for rotation in range(4):
                    board = game.board | {at: rotate(event["tile"], rotation)}
                    if at in moves(board, game.marker):
                        lengths[rotation] = optimistic_length(board, at, game.goal, remaining)
                yield {
                    "event": i + 1,
                    "builder": game.actor,
                    "role": game.roles[game.actor],
                    "face": event["tile"],
                    "at": at,
                    "chosen_rotation": event["rotation"],
                    "future_moves": remaining,
                    "optimistic_steps_by_enterable_rotation": lengths,
                }
        game.apply(event)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path, nargs="+")
    for path in parser.parse_args().records:
        record = read(path)
        outcome, choices = describe(record)
        print(path, *outcome)
        for choice in choices:
            print(*choice)
        for rotation in rotation_choices(record):
            print(json.dumps(rotation))
