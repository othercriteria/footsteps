"""Run fresh social tables with the ordinary persistent seats and discussion."""

import argparse
from pathlib import Path

from experiments.current_social import make_deal, play_social


def run(seed, model, root, private):
    play_social(seed, make_deal(seed, 3, 1, 6), model, root, private)
    (root / "game.json").rename(root / "record.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, choices=(19301, 19302))
    parser.add_argument("model", choices=("9b", "base"))
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    args = parser.parse_args()
    run(args.seed, args.model, args.root, args.private)
