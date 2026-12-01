"""Run fresh social tables with the ordinary persistent seats and discussion."""

import argparse
from pathlib import Path

from experiments.current_social import make_deal, play_social


def run(
    seed,
    model,
    root,
    private,
    allowance=384,
    placement_allowance=None,
    placement_when="wall-or-read",
):
    if placement_allowance is None:
        placement_allowance = 1536 if model == "9b" else 0
    play_social(
        seed,
        make_deal(seed, 3, 1, 6),
        model,
        root,
        private,
        allowance=allowance,
        placement_allowance=placement_allowance,
        placement_when=placement_when,
    )
    (root / "game.json").rename(root / "record.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, help="deal and draw seed")
    parser.add_argument("model", choices=("9b", "base"))
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument(
        "--allowance", type=int, default=384, help="thinking tokens per movement ballot"
    )
    parser.add_argument(
        "--placement-allowance",
        type=int,
        help="thinking tokens per qualifying build (default 1536 for 9B, otherwise 0)",
    )
    parser.add_argument(
        "--placement-when",
        choices=("wall-or-read", "read", "always"),
        default="wall-or-read",
        help="start thinking with an impassable piece and open marker exit, after a blocked placement read, or on every build",
    )
    args = parser.parse_args()
    if args.placement_allowance is not None and not 0 <= args.placement_allowance <= 8192:
        parser.error("choose a placement allowance between 0 and 8192")
    if not 0 < args.allowance <= 8192:
        parser.error("choose a movement ballot allowance between 1 and 8192")
    run(
        args.seed,
        args.model,
        args.root,
        args.private,
        args.allowance,
        args.placement_allowance,
        args.placement_when,
    )
