"""Replay the registered full-game block, keeping each deal and reference repeat together."""

import argparse
import json
from itertools import product, zip_longest
from pathlib import Path

from experiments.current_social import MODELS
from experiments.current_social_report import describe
from experiments.strength_controls import ARMS, SEEDS, SMALL, setup_for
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
            # describe() labels builds and proposals with a string and ballots with the builder's seat.
            pivotal = [row[0] for row in choices if isinstance(row[2], int) and 0 in row[7]]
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
                    "pivotal_focal_movement_events": pivotal,
                    "pivotal_before_route_proof": [
                        i for i in pivotal if proof is None or i - 1 < proof[0]
                    ],
                    "first_different_event_from_4b": first_difference(anchor, r),
                    "first_no_route_after_events": proof[0] if proof else None,
                    "opening": opening(r) | {"chosen": build[4]},
                }
            )
    return results


def paired_openings(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    small = {r["seed"]: r for r in rows if r["model"] == SMALL}
    large = {r["seed"]: r for r in rows if r["model"] == MODELS["9b"]}
    if len(rows) != 16 or len(small) != 8 or small.keys() != large.keys():
        raise ValueError("expected two checkpoints on each of eight deals")
    # Exact distribution of successes for one independent uniform placement per deal.
    distribution = [1.0]
    for seed, a in small.items():
        b = large[seed]
        for key in ("start", "hand", "with_built_route", "legal_placements"):
            if a[key] != b[key]:
                raise ValueError("the checkpoints received different opening positions")
        p = a["with_built_route"] / a["legal_placements"]
        updated = [0.0] * (len(distribution) + 1)
        for k, probability in enumerate(distribution):
            updated[k] += (1 - p) * probability
            updated[k + 1] += p * probability
        distribution = updated
    scores = {
        model: sum(r["built_route"] for r in group.values())
        for model, group in ((SMALL, small), (MODELS["9b"], large))
    }
    return {
        "scores": scores,
        "uniform_expected": sum(k * prob for k, prob in enumerate(distribution)),
        "uniform_probability_of_at_least_observed": {
            model: sum(distribution[n:]) for model, n in scores.items()
        },
        "only_4b": [
            seed for seed in small if small[seed]["built_route"] and not large[seed]["built_route"]
        ],
        "only_9b": [
            seed for seed in small if large[seed]["built_route"] and not small[seed]["built_route"]
        ],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("records", type=Path)
    cli.add_argument(
        "--openings", type=Path, help="also score a completed eight-deal free-build panel"
    )
    args = cli.parse_args()
    result = {"games": score(args.records)}
    if args.openings:
        result["openings"] = paired_openings(args.openings)
    print(json.dumps(result, indent=2))
