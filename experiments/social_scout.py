"""Run fresh social tables with the ordinary persistent seats and discussion."""

import argparse
from pathlib import Path

from experiments.current_social import make_deal, play_social


def run(seed, model, root, private, allowance=384):
    play_social(seed, make_deal(seed, 3, 1, 6), model, root, private, allowance=allowance)
    (root / "game.json").rename(root / "record.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, choices=(19301, 19302))
    parser.add_argument("model", choices=("9b", "base"))
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument(
        "--allowance", type=int, default=384, help="thinking tokens per movement ballot"
    )
    args = parser.parse_args()
    if not 0 < args.allowance <= 8192:
        parser.error("choose a movement ballot allowance between 1 and 8192")
    run(args.seed, args.model, args.root, args.private, args.allowance)
