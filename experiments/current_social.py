"""Whole social tables with the current persistent player and optional blinded substitution."""

import argparse
import shutil
from functools import partial
from pathlib import Path
from random import Random

from experiments.persistent_guest import LiveGuest
from experiments.persistent_table import play
from experiments.thinking_game import BallotSession, share_usage
from footsteps.game import with_exit_origin
from footsteps.table import Table, paper_setup

MODELS = {
    "base": "footsteps-qwen3.8:27b-rana-layout",
    "abliterated": "footsteps-qwen3.8:27b-rana-abliterated",
    "9b": "qwen3.5:9b-q8_0",
}
DEALS = {18101: (3, 1, 5, "blue"), 18102: (4, 2, 6, "red")}


def deal(seed):
    seats, hand, bag, _ = DEALS[seed]
    return make_deal(seed, seats, hand, bag)


def make_deal(seed, seats, hand, bag):
    setup = paper_setup(Random(seed), seats)
    setup.update(
        goal=[2, 1], hands=[tiles[:hand] for tiles in setup["hands"]], store=setup["store"][:bag]
    )
    return with_exit_origin(setup)


def run(seed, model, root, private, exchange):
    setup = deal(seed)
    guest = None
    if exchange is not None:
        exchange.mkdir(mode=0o700, exist_ok=False)
        here = Path(__file__).parent
        shutil.copyfile(here / "guest_client.py", exchange / "seat.py")
        shutil.copyfile(here.parent / "docs/rules.md", exchange / "rules.md")
        guest_team = DEALS[seed][3]
        guest = LiveGuest(exchange, setup["roles"].index(guest_team), private / "debrief.md")
    play_social(seed, setup, model, root, private, guest)


def play_social(
    seed,
    setup,
    model,
    root,
    private,
    guest=None,
    *,
    allowance=384,
    placement_allowance=0,
    placement_when="always",
):
    table = Table(setup, Random(f"draw/{seed}"), 100, 35, early_ballot=True)
    play(
        root,
        private,
        MODELS[model],
        16384,
        100,
        35,
        table=table,
        guest=guest,
        session_class=partial(
            BallotSession,
            allowance=allowance,
            placement_allowance=placement_allowance,
            placement_when=placement_when,
            private=private,
        ),
    )
    share_usage(
        root,
        private,
        "decision-thinking.jsonl" if placement_allowance else "movement-thinking.jsonl",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("seed", type=int, choices=DEALS)
    cli.add_argument("model", choices=MODELS)
    cli.add_argument("root", type=Path)
    cli.add_argument("private", type=Path)
    cli.add_argument("--exchange", type=Path, help="new directory for one live guest")
    args = cli.parse_args()
    run(args.seed, args.model, args.root, args.private, args.exchange)
