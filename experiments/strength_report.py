"""Replay the registered full-game block, keeping each deal and reference repeat together."""

import argparse
import json
from itertools import product, zip_longest
from pathlib import Path

from experiments.current_social_report import describe
from experiments.strength_controls import ARMS, SEEDS, setup_for
from footsteps.board import frontier, rotate
from footsteps.record import read, starting_game
from footsteps.solo import reachable


def opening(record):
    game = starting_game(record)
    game.apply(record["events"][0])
    view = game.view(0)
    board = dict(view["board"])
    alternatives = product(sorted(set(view["hand"])), range(4), frontier(board, game.goal))
    routes = total = 0
    for face, rotation, at in alternatives:
        floor = board | {at: rotate(face, rotation)}
        routes += any(
            p == game.goal and steps <= len(record["setup"]["store"])
            for p, steps, _ in reachable(floor, game.marker)
        )
        total += 1
    return {"with_built_route": routes, "legal_placements": total}


def first_difference(anchor, record):
    for i, (a, b) in enumerate(zip_longest(anchor["events"], record["events"]), 1):
        if a != b:
            return i
    return None


def score(records):
    results = []
    for seed in SEEDS:
        setup = setup_for(seed)
        anchor = read(records / f"{seed}-4b.json")
        for arm in ARMS:
            r = read(records / f"{seed}-{arm}.json")
            if r["setup"] != setup or r["events"][0] != anchor["events"][0]:
                raise ValueError("setup or opening draw differs within the deal")
            (winner, turn, decisions, misses, remarks, proof), choices = describe(r)
            ballots = [row for row in choices if len(row) == 8]
            build = next(row for row in choices if row[2] == "build")
            results.append(
                {
                    "seed": seed,
                    "arm": arm,
                    "focal_team": setup["roles"][0],
                    "winner": winner,
                    "turn": turn,
                    "decisions": decisions,
                    "misses": misses,
                    "remarks": remarks,
                    "pivotal_focal_movement_events": [row[0] for row in ballots if 0 in row[7]],
                    "first_different_event_from_4b": first_difference(anchor, r),
                    "first_no_route_after_events": proof[0] if proof else None,
                    "opening": opening(r) | {"chosen": build[4]},
                }
            )
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("records", type=Path)
    args = cli.parse_args()
    print(json.dumps(score(args.records), indent=2))
