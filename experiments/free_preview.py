"""Measure unaided discovery on four narrow Blue bridges and two narrow Red obstructions."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social_forks import prepare
from experiments.current_social_report import build_options, route_status
from experiments.long_social import setup_for
from experiments.offsets import play_out
from experiments.preview_commit import (
    TARGET,
    distribution,
    floors,
    pair,
    preview_event,
    summarize,
    timed_step,
)
from footsteps.record import new_record, starting_game


def after_stay(game, placement):
    branch = deepcopy(game)
    branch.apply(placement)
    branch.apply({"kind": "discard", "tile": branch.hands[branch.actor][0]})
    branch.apply({"kind": "propose", "to": None})
    return route_status(branch)


def eligible_red_floor(game, event, stay_control):
    if game.turn not in (2, 3) or game.stage != "place":
        return False
    _, options, _ = build_options(game, event)
    if not set(TARGET.values()) <= options.keys():
        return False
    counts = distribution(game)
    if not 0.01 <= counts[TARGET["red"]] / counts.total() <= 0.25:
        return False
    if not stay_control:
        return True
    face, rotation, square = options[TARGET["blue"]]
    bridge = {"kind": "place", "tile": face, "rotation": rotation, "at": list(square)}
    return after_stay(game, bridge) == TARGET["blue"]


def cases(stay_control=False, blue_control=False):
    if not stay_control:
        for seed, record, rev, _ in floors():
            yield seed, record, rev, 0, "blue"
    found = 0
    first = 762001 if stay_control else 761001
    for seed in range(first, first + 1000):
        record = new_record(setup_for(seed))
        play_out(starting_game(record), record, "route", Random(f"draw/{seed}"), Random(0))
        g = starting_game(record)
        for rev, event in enumerate(record["events"]):
            if eligible_red_floor(g, event, stay_control):
                roles = ["blue"] * len(g.roles)
                red_seat = (g.actor + 1) % len(roles) if blue_control else g.actor
                roles[red_seat] = "red"
                record["setup"]["roles"] = roles
                yield seed, record, rev, g.actor, roles[g.actor]
                found += 1
                break
            g.apply(event)
        if found == 2:
            return
    raise ValueError("insufficient qualifying Red floors")


def run(case, reverse):
    seed, record, rev, seat, role = case
    s = prepare(record, seed, rev, "place", seat=seat)
    t = s.seat.table
    g = deepcopy(t.game)
    assert g.roles[seat] == role
    counts = distribution(g)
    start = monotonic()
    log = []
    result = {
        "seed": seed,
        "revision": rev,
        "seat": seat,
        "role": role,
        "distribution": counts,
        "shared_calls": log,
    }
    while t.revision == rev:
        try:
            row = timed_step(s, start + 100)
        except TimeoutError:
            break
        log.append(summarize(row))
        receipt = row["result"]
        if (
            row["tool"] == "preview_placement"
            and "error" not in receipt
            and build_options(g, preview_event(receipt))[0] == TARGET[role]
        ):
            left = start + 100 - monotonic()
            return {
                **result,
                "preview": receipt,
                "seconds_left": round(left, 2),
                "arms": pair(s, row, left, reverse),
            }
    event = next(iter(t.record["events"][rev:]), None)
    label = "no submitted placement"
    if event and not event.get("timeout"):
        label = build_options(g, event)[0]
    return {**result, "event": event, "label": label, "seconds": round(monotonic() - start, 2)}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--stay-control",
        action="store_true",
        help="two Red floors on which a built Blue route survives a stay",
    )
    cli.add_argument(
        "--blue-control",
        action="store_true",
        help="swap Blue into the builder seat on the stay-control floors",
    )
    args = cli.parse_args()
    with args.output.open("x") as out:
        for i, case in enumerate(cases(args.stay_control or args.blue_control, args.blue_control)):
            row = run(case, bool(i % 2))
            print(json.dumps(row), file=out, flush=True)
            print(
                row["seed"],
                row.get("label") or {k: v["label"] for k, v in row["arms"].items()},
                flush=True,
            )
