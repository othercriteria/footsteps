"""Matched local seats on both final proposers and a fresh three-turn social deal."""

import argparse
from pathlib import Path
from random import Random

from experiments.persistent_table import play
from footsteps.table import Table

CASES = ("blue-first", "red-first", "approach")
ENDINGS = ("base-2", "base-2-final-attempt")


def run(case, rules, root, private):
    approach = case == "approach"
    setup = {
        "roles": ["red", "blue", "blue"] if case == "red-first" else ["blue", "blue", "red"],
        "hands": [[40], [17], [136]],
        "start": [-2, -1] if approach else [-1, 0],
        "goal": [0, 0],
        "store": [255, 255, 255] if approach else [1],
    }
    table = Table(setup, Random(17002), seconds=60, discussion=20, early_ballot=True, rules=rules)
    play(root, private, "qwen3.5:9b-q8_0", 8192, 60, 20, table=table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("ending", choices=ENDINGS)
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    args = parser.parse_args()
    run(args.case, args.ending, args.root, args.private)
