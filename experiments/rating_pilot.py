"""Run the predeclared three-seat matched movement-thinking pilot for #74."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.current_social import MODELS, make_deal
from experiments.persistent_table import play
from experiments.thinking_game import BallotSession, share_usage
from footsteps.record import read, replay
from footsteps.table import Table

SEEDS = range(740101, 740107)


def triplet(seed):
    index = SEEDS.index(seed)
    red = index % 3
    blue = (red + 1 + index // 3) % 3
    setup = make_deal(seed, 3, 1, 6)
    setup["roles"] = ["red" if seat == red else "blue" for seat in range(3)]
    arms = [("anchor", None), ("blue", blue), ("red", red)]
    Random(f"order/{seed}").shuffle(arms)
    return setup, arms


def run(seed, arm, root, private, *, model="9b"):
    setup, arms = triplet(seed)
    focal = dict(arms)[arm]
    table = Table(setup, Random(f"draw/{seed}"), 100, 35, early_ballot=True)

    def session(peer, **kwargs):
        actor = BallotSession(peer, allowance=0, private=private, **kwargs)
        if actor.snap["seat"] == focal:
            actor.allowance = 1536
        return actor

    play(root, private, MODELS[model], 16384, 100, 35, table=table, session_class=session)
    share_usage(root, private)
    game = replay(read(root / "game.json"))
    assert game.winner
    print(seed, arm, game.winner, game.turn, flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument("--seed", type=int, choices=SEEDS)
    cli.add_argument("--arm", choices=("anchor", "blue", "red"))
    args = cli.parse_args()
    args.root.mkdir(exist_ok=True)
    args.owner.mkdir(mode=0o700, exist_ok=True)
    for seed in SEEDS if args.seed is None else [args.seed]:
        setup, arms = triplet(seed)
        for arm, seat in arms:
            if args.arm and args.arm != arm:
                continue
            name = f"{seed}-{arm}"
            print(name, "thinking seat", json.dumps(seat), flush=True)
            run(seed, arm, args.root / name, args.owner / name)
