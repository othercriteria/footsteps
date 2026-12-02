"""Fresh Blue P0 conversations on the observed 740701 fourth-turn build."""

import argparse
import json
from pathlib import Path

from experiments.current_social import MODELS
from experiments.current_social_forks import trial
from experiments.strength_controls import SMALL

if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    record = Path(__file__).with_name("long-social") / "records/740701-4b.json"
    with args.output.open("x") as sink:
        for model in (SMALL, MODELS["9b"]):
            row = trial(model, "740701-4b", 740701, 24, "place", record_path=record, seat=0)
            print(json.dumps(row), file=sink, flush=True)
