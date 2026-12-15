"""One warm, three-seat table for the December local-model scout (#251)."""

import argparse
import json
from functools import partial
from pathlib import Path
from random import Random

from experiments.current_social import make_deal
from experiments.persistent_runtime import warm_model
from experiments.persistent_table import play
from experiments.placement_reply import PlacementCommit
from footsteps.ollama import request
from footsteps.session import Session
from footsteps.table import Table

SEED = 25101
CONTEXT = 16384


def run(model, output, private, decision_tokens=240, commit_retry=False):
    output.mkdir(parents=True, exist_ok=False)
    warm_model(model, CONTEXT)
    tool = {
        "type": "function",
        "function": {
            "name": "get_state",
            "description": "Read your current game state.",
            "parameters": {"type": "object", "properties": {}},
        },
    }
    body = {
        "model": model,
        "messages": [{"role": "user", "content": "Call get_state now to inspect the game."}],
        "tools": [tool],
        "think": False,
        "stream": False,
        "options": {"num_ctx": CONTEXT, "num_predict": 240, "temperature": 0, "seed": 1},
    }
    reply = request(11434, "/api/chat", body, 60)
    calls = [call["function"] for call in reply["message"].get("tool_calls", [])]
    ready = any(call["name"] == "get_state" and call["arguments"] == {} for call in calls)
    receipt = {
        "model": model,
        "seed": SEED,
        "context": CONTEXT,
        "decision_tokens": decision_tokens,
        "commit_retry": commit_retry,
        "tool_names": [call["name"] for call in calls],
        "ready": ready,
        "reply_tokens": reply.get("eval_count"),
        "stop": reply.get("done_reason"),
    }
    (output / "preflight.json").write_text(json.dumps(receipt, indent=2) + "\n")
    if not ready:
        raise RuntimeError("The native tool-call check failed. See preflight.json.")
    table = Table(make_deal(SEED, 3, 1, 4), Random(f"draw/{SEED}"), 60, 25, early_ballot=True)
    play(
        output / "table",
        private,
        model,
        CONTEXT,
        60,
        25,
        table=table,
        session_class=partial(
            PlacementCommit if commit_retry else Session, decision_tokens=decision_tokens
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("output", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("--decision-tokens", type=int, default=240)
    parser.add_argument("--commit-retry", action="store_true")
    args = parser.parse_args()
    run(args.model, args.output, args.private, args.decision_tokens, args.commit_retry)
