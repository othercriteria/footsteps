"""Score the scheduled Blue P0 substitutions, including games ending before a later build."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.current_social_report import describe
from experiments.long_social import ARMS, SEEDS, setup_for
from experiments.offsets import play_out
from experiments.strength_report import first_difference
from footsteps.record import new_record, read, starting_game


def score(record, anchor, seed):
    setup = setup_for(seed)
    if record["setup"] != setup or record["events"][0] != {
        "kind": "draw",
        "tiles": Random(f"draw/{seed}").sample(setup["store"], 2),
    }:
        raise ValueError("record does not match the scheduled deal and opening draw")
    (winner, turn, decisions, misses, remarks, proof), choices = describe(record)
    game = starting_game(record)
    builds = []
    removals = []
    build_rows = {r[0]: r for r in choices if r[2] == "build"}
    for index, event in enumerate(record["events"]):
        if event["kind"] == "place" and game.actor == 0:
            builds.append(
                {
                    "event": index + 1,
                    "turn": game.turn,
                    "before_proof": proof is None or index < proof[0],
                    "timeout": bool(event.get("timeout")),
                    "chosen_floor": build_rows[index + 1][4],
                    "could_build_complete_route": "built route in time" in build_rows[index + 1][5],
                }
            )
        nominee = game.pending if event["kind"] == "eliminate_vote" else None
        game.apply(event)
        if nominee is not None and nominee not in game.alive:
            removals.append({"event": index + 1, "seat": nominee})
    return {
        "winner": winner,
        "end_turn": turn,
        "decisions": decisions,
        "missed": misses,
        "remarks": remarks,
        "proof": None if proof is None else {"after_event": proof[0], "reason": proof[4]},
        "p0_builds": builds,
        "removals": removals,
        "p0_pivotal_movements": [
            row[0] for row in choices if isinstance(row[2], int) and 0 in row[7]
        ],
        "first_difference_from_anchor": first_difference(anchor, record),
    }


def cooperative_control(seed):
    record = new_record(setup_for(seed))
    game = starting_game(record)
    play_out(game, record, "route", Random(f"draw/{seed}"), Random(0))
    return {"seed": seed, "winner": game.winner, "end_turn": game.turn}


def report(records):
    rows = []
    for seed in SEEDS:
        anchor = read(records / f"{seed}-4b.json")
        for arm in ARMS:
            record = read(records / f"{seed}-{arm}.json")
            rows.append({"seed": seed, "arm": arm, **score(record, anchor, seed)})
    return rows


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("records", type=Path)
    args = cli.parse_args()
    print(
        json.dumps(
            {
                "tables": report(args.records),
                "cooperative": [cooperative_control(s) for s in SEEDS],
            },
            indent=2,
        )
    )
