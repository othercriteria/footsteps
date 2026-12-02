"""Nine complete social tables testing repeated builds by Blue P0."""

import argparse
from pathlib import Path
from random import Random

from experiments.current_social import make_deal
from experiments.strength_controls import run

SEEDS = (740701, 740702, 740703)
ARMS = ("4b", "repeat", "9b")


def setup_for(seed):
    setup = make_deal(seed, 3, 1, 5)
    red = 2 if seed == 740702 else 1
    setup.update(start=[-2, -2], roles=["red" if seat == red else "blue" for seat in range(3)])
    return setup


def schedule():
    for seed in SEEDS:
        order = list(ARMS)
        Random(f"long-order/{seed}").shuffle(order)
        for arm in order:
            yield seed, arm


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--seed", type=int, choices=SEEDS)
    cli.add_argument("--arm", choices=ARMS)
    args = cli.parse_args()
    args.root.mkdir(exist_ok=True, mode=0o700)
    for seed, arm in schedule():
        if args.seed in (None, seed) and args.arm in (None, arm):
            run(args.root, seed, arm, setup=setup_for(seed))
