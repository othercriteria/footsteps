"""Recheck each build against the referee and print the matched role outcomes."""

from collections import Counter
from pathlib import Path

from experiments.current_social_report import build_options
from experiments.placement_outlets import source, witness
from footsteps.decision_notes import read_notes
from footsteps.record import starting_game

ROOT = Path(__file__).parent / "second-edge"


def outcome(row):
    record, seed, rev, seat = source(row["case"], row["team"])
    game = starting_game(record)
    for event in record["events"][:rev]:
        game.apply(event)
    assert rev == row["revision"] and game.actor == seat and game.roles[seat] == row["team"]
    if not row["timely"]:
        return "timeout"
    build = row["placement"]
    assert build["kind"] == "place" and not build.get("timeout")
    status = build_options(game, build)[0]
    assert status == row["geometry"]
    game.apply(build)
    blue_witness = status != "no timely route" and bool(witness(record, seed, rev, build))
    assert blue_witness == row["verified_blue_continuation"]
    if status == "built route in time":
        return "built"
    if status == "no timely route":
        return "closed"
    return "continuation" if blue_witness else "unresolved"


if __name__ == "__main__":
    for row in read_notes([ROOT / "builds.jsonl", ROOT / "after-preview.jsonl"]):
        calls = Counter(c.get("tool") for c in row["calls"] if c.get("accepted"))
        print(
            row["case"],
            row["mode"],
            row["team"],
            outcome(row),
            f"{calls['preview_placement']} previews, {calls['inspect_rotations_at']} rotation reads,",
            f"{row['calls'][0].get('prompt_tokens')} initial tokens, {row['seconds']}s",
        )
