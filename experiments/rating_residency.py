"""Alternate ordinary 16k native ballots between local checkpoints on one GPU."""

import argparse
import json
from pathlib import Path
from time import monotonic

from experiments.ballot_thinking import position
from experiments.current_social import MODELS
from footsteps.ollama import ServiceError, request

ANCHOR = MODELS["9b"]
PARTNERS = ("qwen3.5:4b", "llama3.1:8b")


def residents():
    return {
        model["name"]: {k: model[k] for k in ("size", "size_vram", "context_length", "digest")}
        for model in request(11434, "/api/ps", None, 10)["models"]
    }


def ballot(model, team):
    _, s = position("13401", team)
    calls = []
    failure = None

    def measured(port, path, body, timeout):
        reply = request(port, path, body, timeout)
        calls.append(
            {
                "load_seconds": round(reply["load_duration"] / 1e9, 4),
                "tokens": reply["eval_count"],
            }
        )
        return reply

    start = monotonic()
    for _ in range(5):
        remaining = 100 - (monotonic() - start)
        if remaining <= 0:
            break
        s.refresh()
        try:
            row = s.step(model, infer=measured, budget=remaining)
        except (TimeoutError, ServiceError) as exc:
            failure = str(exc)
            break
        if row and calls:
            calls[-1]["tool"] = row["tool"] if row.get("tool_offered") else None
        if s.snap["seat"] in s.seat.table.votes:
            break
    return {
        "model": model,
        "team": team,
        "vote": s.seat.table.votes.get(s.seat.seat),
        "wall_seconds": round(monotonic() - start, 3),
        "calls": calls,
        "failure": failure,
        "resident_after": residents(),
    }


def compare(path, partners=PARTNERS):
    with path.open("x") as sink:
        for partner in partners:
            previously_loaded = partner in residents()
            try:
                for model, team in (
                    (ANCHOR, "blue"),
                    (partner, "blue"),
                    (ANCHOR, "red"),
                    (partner, "red"),
                    (ANCHOR, "blue"),
                ):
                    row = ballot(model, team)
                    print(json.dumps({"partner": partner, **row}), file=sink, flush=True)
            finally:
                if not previously_loaded and partner in residents():
                    request(
                        11434, "/api/chat", {"model": partner, "messages": [], "keep_alive": 0}, 60
                    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--partner", choices=(*PARTNERS, "qwen3:8b-q8_0", MODELS["base"]), action="append"
    )
    args = cli.parse_args()
    compare(args.output, args.partner or PARTNERS)
