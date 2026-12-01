"""One complete social table with a non-thinking substitute at Blue P0."""

import argparse
from pathlib import Path
from random import Random

from experiments.persistent_table import play
from experiments.rating_pilot import triplet
from experiments.rating_rana import SEED
from experiments.rating_residency import ANCHOR, PARTNERS
from footsteps.table import Table


def run(tables, owner, partner):
    setup, seats = triplet(SEED)
    focal = dict(seats)["blue"]
    table = Table(setup, Random(f"draw/{SEED}"), 100, 35, early_ballot=True)
    play(tables, owner, ANCHOR, 16384, 100, 35, table=table, seat_models={focal: partner})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tables", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument("partner", choices=PARTNERS)
    args = cli.parse_args()
    run(args.tables, args.owner, args.partner)
