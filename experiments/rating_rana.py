"""Matched base 27B tables with an independent repeat of the fast reference."""

import argparse
import json
from itertools import zip_longest
from pathlib import Path
from random import Random

from experiments.rating_pilot import run, triplet
from experiments.rating_report import game_row
from footsteps.record import read

SEED = 740105


def quartet(root, owner):
    order = ["anchor", "repeat", "blue", "red"]
    Random(f"rana/{SEED}").shuffle(order)
    root.mkdir(mode=0o700)
    owner.mkdir(mode=0o700)
    for arm in order:
        print(f"Starting {arm}", flush=True)
        run(SEED, "anchor" if arm == "repeat" else arm, root / arm, owner / arm, model="base")


def report(root):
    setup, seats = triplet(SEED)
    assigned = dict(seats) | {"repeat": None}
    events = {arm: read(root / arm / "game.json")["events"] for arm in assigned}
    rows = {}
    for arm, focal in assigned.items():
        path = root / arm
        row = game_row(path, setup, focal)
        calls = list(map(json.loads, (path / "movement-thinking.jsonl").read_text().splitlines()))
        submitted = {c["revision"] for c in calls if type(c.get("submitted_vote")) is bool}
        row.update(
            direct_thinking_ballots=len(submitted),
            length_stops=sum(c["stop"] == "length" for c in calls),
            first_different_revision={
                ref: next(
                    (i for i, (a, b) in enumerate(zip_longest(events[ref], events[arm])) if a != b),
                    None,
                )
                for ref in ("anchor", "repeat")
                if ref != arm
            },
        )
        rows[arm] = row
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tables", type=Path)
    cli.add_argument("owner", type=Path, nargs="?", help="omit for an offline report")
    args = cli.parse_args()
    if args.owner is not None:
        quartet(args.tables, args.owner)
    print(json.dumps(report(args.tables), indent=2))
