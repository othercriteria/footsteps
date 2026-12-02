"""Measure how often a later P0 build can change a cooperative team's result."""

import argparse
import csv
from itertools import product
from pathlib import Path
from random import Random

from experiments.current_social import make_deal
from experiments.formal.route_audit import audit
from experiments.offsets import play_out
from footsteps.record import new_record, starting_game


def run(seed, offset, bag, arm):
    setup = make_deal(seed, 3, 1, bag)
    setup.update(start=[-offset, -offset], roles=["blue"] * 3)
    record = new_record(setup)

    def builder_policy(seat, turn):
        if seat != 0 or arm == "all" or (arm == "first" and turn == 1):
            return "route"
        return "random"

    play_out(
        starting_game(record),
        record,
        "route",
        Random(f"draw/{seed}"),
        Random(f"choices/{seed}"),
        builder_policy=builder_policy,
    )
    winner, proof = audit(record)
    game = starting_game(record)
    later = []
    for revision, event in enumerate(record["events"]):
        if event["kind"] == "place" and game.actor == 0 and game.turn > 1:
            later.append(revision)
        game.apply(event)
    return record["events"], winner, later, sum(proof is None or rev < proof[0] for rev in later)


def panel(path, *, intermediate=False):
    with path.open("x", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "seed",
                "distance",
                "bag",
                "uniform_winner",
                "first_winner",
                "all_winner",
                "first_later_builds_before_proof",
                "all_later_builds_before_proof",
            ]
        )
        configs = (
            product(range(740601, 740665), (2,), (5, 6, 7))
            if intermediate
            else product(range(740501, 740565), (1, 2), (4, 7))
        )
        for seed, offset, bag in configs:
            _, uniform, _, _ = run(seed, offset, bag, "uniform")
            first, first_winner, later, first_live = run(seed, offset, bag, "first")
            all_moves, all_winner, again, all_live = run(seed, offset, bag, "all")
            if later:
                assert again and again[0] == later[0] and first[: later[0]] == all_moves[: later[0]]
            else:
                assert all_moves == first
            out.writerow(
                [seed, 2 * offset, bag, uniform, first_winner, all_winner, first_live, all_live]
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--intermediate",
        action="store_true",
        help="use independent distance-four deals and bags of five through seven",
    )
    args = cli.parse_args()
    panel(args.output, intermediate=args.intermediate)
