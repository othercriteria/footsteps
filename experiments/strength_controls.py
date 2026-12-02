"""Matched full-policy substitutions with a silent random seat as a positive control."""

import argparse
from pathlib import Path
from random import Random
from time import sleep

from experiments.current_social import MODELS, make_deal
from experiments.persistent_table import play
from footsteps.ollama import ServiceError
from footsteps.record import read, replay
from footsteps.table import Table

SMALL = "qwen3.5:4b"
SEEDS = (740301, 740302)
ARMS = ("4b", "repeat", "9b", "random")


def setup_for(seed):
    setup = make_deal(seed, 3, 1, 4)
    setup.update(
        start=[-1, -1],
        roles=["blue", "blue", "red"] if seed == SEEDS[0] else ["red", "blue", "blue"],
    )
    return setup


class RandomSeat:
    seat = 0

    def __init__(self, seed):
        self.rng = Random(f"focal/{seed}")

    def play(self, peer, trace):
        while True:
            snap = peer.call("/session")
            if snap["phase"] == "over":
                return
            if choices := snap["choices"]:
                # No placement gate in this panel. Every tuple in the product is legal.
                choice = {key: self.rng.choice(values) for key, values in choices.items()}
                try:
                    peer.call("/choice", {"revision": snap["revision"], "choice": choice})
                except ServiceError as exc:
                    if exc.status != 409:
                        raise
            else:
                sleep(0.15)


def schedule():
    for seed in SEEDS:
        arms = list(ARMS)
        Random(f"strength-order/{seed}").shuffle(arms)
        for arm in arms:
            yield seed, arm


def run(root, seed, arm, *, setup=None):
    path = root / f"{seed}-{arm}"
    path.mkdir()
    table = Table(
        setup_for(seed) if setup is None else setup,
        Random(f"draw/{seed}"),
        100,
        35,
        early_ballot=True,
    )
    play(
        path / "table",
        path / "owner",
        SMALL,
        16384,
        100,
        35,
        table=table,
        guest=RandomSeat(seed) if arm == "random" else None,
        seat_models={0: MODELS["9b"]} if arm == "9b" else None,
    )
    game = replay(read(path / "table/game.json"))
    print(seed, arm, game.winner, game.turn, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--seed", type=int, choices=SEEDS)
    cli.add_argument("--arm", choices=ARMS)
    args = cli.parse_args()
    args.root.mkdir(exist_ok=True, mode=0o700)
    for seed, arm in schedule():
        if args.seed in (None, seed) and args.arm in (None, arm):
            run(args.root, seed, arm)
