"""Run a short base-2 table with the incumbent or revised persistent seat checkout."""

import argparse
from pathlib import Path
from random import Random

from experiments.persistent_table import play
from footsteps.game import CURRENT_RULES, FINAL_ATTEMPT_RULES
from footsteps.table import Table


def run(deal, root, private, *, rules=CURRENT_RULES):
    roles = ["blue"] if deal == "solo" else ["blue", "red", "blue"]
    setup = {
        "start": [-2, 0],
        "goal": [0, 0],
        "roles": roles,
        "hands": [[40] for _ in roles],
        "store": [255, 255],
    }
    table = Table(
        setup,
        Random(17401),
        seconds=60,
        discussion=0 if deal == "solo" else 20,
        early_ballot=True,
        rules=rules,
    )
    play(root, private, "qwen3.5:9b-q8_0", 8192, table.seconds, table.discussion, table=table)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("deal", choices=["solo", "social"])
    parser.add_argument("root", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument(
        "--final-attempt",
        action="store_const",
        dest="rules",
        const=FINAL_ATTEMPT_RULES,
        default=CURRENT_RULES,
    )
    args = parser.parse_args()
    run(args.deal, args.root, args.private, rules=args.rules)
