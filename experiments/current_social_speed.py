"""Measure steady-state RANA decoding on a fixed request with an otherwise idle Ollama queue."""

import argparse
import json
from pathlib import Path

from experiments.current_social import MODELS
from experiments.persistent_runtime import resident_model
from footsteps.ollama import request


def sample():
    model = MODELS["base"]
    body = {
        "model": model,
        "stream": False,
        "think": False,
        "messages": [
            {
                "role": "user",
                "content": "List every integer from 1 to 300 separated by a comma. Write only the list.",
            }
        ],
        "options": {"temperature": 0, "seed": 1, "num_ctx": 16384, "num_predict": 128},
    }
    rows = []
    for _ in range(2):
        result = request(11434, "/api/chat", body, 150)
        rows.append(
            {
                k: result[k]
                for k in (
                    "done_reason",
                    "prompt_eval_count",
                    "prompt_eval_duration",
                    "eval_count",
                    "eval_duration",
                    "load_duration",
                )
            }
        )
    return {"resident": resident_model(model), "requests": rows}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as f:
        json.dump(sample(), f, indent=2)
        f.write("\n")
