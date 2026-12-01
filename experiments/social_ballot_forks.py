"""Replay two social choices on deal 19304, then let every remaining player cooperate."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.offsets import play_out
from footsteps.record import new_record, read, replay, starting_game


def continuation(record, revision, change):
    result = new_record(record["setup"], rules=record["rules"])
    game = starting_game(result)
    draws = Random("draw/19304")

    def act(event):
        game.apply(event)
        result["events"].append(event)

    for event in record["events"][:revision]:
        if event["kind"] == "draw":
            assert draws.sample(game.store, 2) == event["tiles"]
        act(event)
    if revision == 4:
        assert game.stage == "move_vote" and game.pending == (-3, -1)
        act({"kind": "move_vote", "votes": [True, not change, not change]})
    else:
        assert revision == 22 and game.stage == "nominate" and game.queue[0] == 1
        if change:
            act({"kind": "nominate", "target": 0})
            act({"kind": "eliminate_vote", "votes": [False, True, True]})
    while game.stage == "nominate":
        act({"kind": "nominate", "target": None})
    play_out(game, result, "route", draws, Random(0))
    assert replay(result).winner == "blue"
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path, help="new directory for the four legal continuations")
    args = cli.parse_args()
    record = read(Path(__file__).parent / "social-ballots/19304/record.json")
    args.output.mkdir()
    for name, revision, change in (
        ("19304-accept", 4, False),
        ("19304-veto", 4, True),
        ("19304-pass", 22, False),
        ("19304-remove", 22, True),
    ):
        branch = continuation(record, revision, change)
        (args.output / f"{name}.json").write_text(json.dumps(branch, indent=2) + "\n")
