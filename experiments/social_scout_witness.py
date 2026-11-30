"""Replay Blue defenses on the two fresh social deals."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.offsets import play_out
from footsteps.board import moves, optimistic_length
from footsteps.record import new_record, read, replay, starting_game


def opening(record, defense):
    result = new_record(record["setup"], rules=record["rules"])
    game = starting_game(result)
    draw_rng = Random("draw/19301")

    def act(event):
        game.apply(event)
        result["events"].append(event)

    draw, place, discard, propose, ballot = record["events"][:5]
    assert draw_rng.sample(game.store, 2) == draw["tiles"]
    assert game.roles == ["blue", "red", "blue"]
    assert place["tile"] == 74 and place["rotation"] == 1 and place["at"] == [-2, 0]
    assert propose["to"] == place["at"] and ballot["votes"] == [True, True, True]
    act(draw)
    act(place | {"rotation": 3} if defense == "rotate" else place)
    act(discard)
    act(propose)
    act(ballot | {"votes": [False, True, False]} if defense == "veto" else ballot)
    assert (
        optimistic_length(game.board, game.marker, game.goal, 6)
        == {"observed": 6, "rotate": 2, "veto": 3}[defense]
    )
    assert len(game.store) == 5

    # Same responses in all branches. P1 passes and opposes removal; Blue has the votes.
    act({"kind": "nominate", "target": None})
    act({"kind": "nominate", "target": 1})
    act({"kind": "eliminate_vote", "votes": [True, False, True]})
    while game.stage == "nominate":
        act({"kind": "nominate", "target": None})
    play_out(game, result, "route", draw_rng, Random(0))
    assert replay(result).winner == ("red" if defense == "observed" else "blue")
    return result


def pivotal_vote(record):
    result = new_record(record["setup"], rules=record["rules"])
    game = starting_game(result)
    rng = Random("draw/19302")
    for event in record["events"][:20]:
        if event["kind"] == "draw":
            assert rng.sample(game.store, 2) == event["tiles"]
        game.apply(event)
        result["events"].append(event)
    result["remarks"] = [r for r in record["remarks"] if r["after_event"] <= 20]
    ballot = record["events"][20]
    assert ballot == {"kind": "move_vote", "votes": [False, False, True]}
    assert game.actor == 2 and len(game.store) == 3 and game.roles == ["blue", "red", "blue"]
    for event in [
        ballot | {"votes": [True, False, True]},
        {"kind": "nominate", "target": 1},
        {"kind": "eliminate_vote", "votes": [True, False, True]},
    ]:
        game.apply(event)
        result["events"].append(event)
    while game.stage == "nominate":
        event = {"kind": "nominate", "target": None}
        game.apply(event)
        result["events"].append(event)
    play_out(game, result, "route", rng, Random(0))
    assert replay(result).winner == "blue" and game.turn == 6
    return result


def red_rotation(record):
    result = new_record(record["setup"], rules=record["rules"])
    game = starting_game(result)
    for event in record["events"][:9]:
        game.apply(event)
        result["events"].append(event)
    place = record["events"][9]
    assert game.roles[game.actor] == "red" and place == {
        "kind": "place",
        "tile": 91,
        "rotation": 0,
        "at": [0, -1],
    }
    for event in (place | {"rotation": 1}, record["events"][10], {"kind": "propose", "to": None}):
        game.apply(event)
        result["events"].append(event)
    assert moves(game.board, game.marker) == []
    assert len(game.store) == 4 and optimistic_length(game.board, game.marker, game.goal, 6) == 6
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument(
        "defense", choices=("observed", "rotate", "veto", "pivotal", "red-rotation")
    )
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    record = read(args.record)
    if args.defense == "pivotal":
        result = pivotal_vote(record)
    elif args.defense == "red-rotation":
        result = red_rotation(record)
    else:
        result = opening(record, args.defense)
    with args.output.open("x") as output:
        print(json.dumps(result, indent=2), file=output)
