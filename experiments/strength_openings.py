"""Try a free Blue build on fresh, eligible hands in four directions."""

import argparse
import json
from copy import deepcopy
from itertools import count
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social import MODELS, make_deal
from experiments.current_social_report import build_options
from experiments.persistent_proposals import FixtureSeat
from experiments.strength_controls import SMALL
from experiments.strength_report import opening
from footsteps.ollama import ServiceError
from footsteps.session import Session
from footsteps.table import Table


def position(seed):
    setup = make_deal(seed, 3, 1, 4)
    offsets = [[-1, -1], [1, -1], [1, 1], [-1, 1]]
    setup.update(start=offsets[(seed - 740401) % 4], roles=["blue", "blue", "red"])
    table = Table(setup, Random(f"draw/{seed}"), 100, 35, early_ballot=True)
    peer = FixtureSeat(table)
    for seat in (1, 2):
        table.join(seat, 0)
    return peer


def panel():
    accepted = 0
    for seed in count(740401):
        peer = position(seed)
        options = opening(peer.table.record)
        if 0 < options["with_built_route"] <= options["legal_placements"] // 3:
            yield seed, options
            accepted += 1
        if accepted == 8:
            break


def trial(seed, model):
    peer = position(seed)
    game = deepcopy(peer.table.game)
    session = Session(
        peer, context=16384, movement_context=True, inspect_rotations=True, sleep=peer.expire
    )
    calls = []
    start = monotonic()
    while (
        peer.table.game.stage == "place"
        and len(calls) < 20
        and (left := 100 - (monotonic() - start)) > 0
    ):
        try:
            row = session.step(model, budget=left)
        except (ServiceError, TimeoutError) as exc:
            calls.append({"error": str(exc)})
            break
        calls.append({"tool": row["tool"], "error": row["result"].get("error")} if row else {})
    event = next(iter(peer.table.record["events"][1:]), None)
    submitted = event if event and event["kind"] == "place" and not event.get("timeout") else None
    label = build_options(game, submitted)[0] if submitted else None
    return {
        "model": model,
        "seed": seed,
        "start": game.start,
        "hand": game.hands[0],
        "placement": submitted,
        "built_route": label == "built route in time",
        "calls": calls,
        "seconds": round(monotonic() - start, 2),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as f:
        for i, (seed, options) in enumerate(panel()):
            models = (SMALL, MODELS["9b"])
            for model in models if i % 2 == 0 else reversed(models):
                print(json.dumps(options | trial(seed, model)), file=f, flush=True)
