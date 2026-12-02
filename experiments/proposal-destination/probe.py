"""Run from the checkout under test with PYTHONPATH=. and a fresh output file."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.current_social_forks import trial

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = json.loads(Path("experiments/long-social/records/740703-9b.json").read_text())
    with args.output.open("x") as out, TemporaryDirectory() as tmp:
        for role, roles in (("red", ["blue", "red", "blue"]), ("blue", ["red", "blue", "blue"])):
            record["setup"]["roles"] = roles
            case = Path(tmp) / "record.json"
            case.write_text(json.dumps(record))
            row = trial("qwen3.5:4b", "740703-9b", 740703, 32, "propose", record_path=case, seat=1)
            print(json.dumps({"role": role, **row}), file=out, flush=True)
