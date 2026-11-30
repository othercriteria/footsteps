"""Find the first public route certificate in a Footsteps referee record."""

import argparse
import json
from collections import Counter
from pathlib import Path

from footsteps.board import distance, moves, optimistic_length
from footsteps.game import moves_after_settlement
from footsteps.record import read, starting_game
from footsteps.solo import sealed


def opportunities(view):
    stage = view["stage"]
    bag = view["store_count"]
    if stage in ("draw", "nominate", "eliminate_vote", "final_attempt"):
        return bag
    if stage == "place":
        return bag + view["draw_count"]
    if stage == "discard":
        return bag + 2
    if stage in ("propose", "move_vote"):
        return 1 + moves_after_settlement(view)
    raise ValueError(f"No movement budget for {stage}")


def certificate(view):
    board = dict(view["board"])
    marker, goal = view["marker"], view["goal"]
    budget = opportunities(view)
    if sealed(board, marker, goal):
        return "sealed"
    if distance(marker, goal) > budget:
        return "distance"
    if optimistic_length(board, marker, goal, budget) is None:
        return "directed distance"
    # Once placement commits, the table has only the existing landings this turn.
    stage = view["stage"]
    if stage in ("discard", "propose", "move_vote"):
        steps = (view["pending"],) if stage == "move_vote" else moves(board, marker)
        if all(optimistic_length(board, p, goal, budget - 1) is None for p in (marker, *steps)):
            return "no timely landing"
    return None


def audit(record):
    game = starting_game(record)
    first = None
    events = record["events"]
    for revision, event in enumerate(events):
        view = game.view()
        elapsed = view["turn"] - 1 + int(view["stage"] in ("nominate", "eliminate_vote"))
        assert opportunities(view) == len(record["setup"]["store"]) - elapsed
        reason = certificate(view)
        if reason and first is None:
            first = (revision, game.turn, game.stage, opportunities(view), reason)
        game.apply(event)
    if not game.winner:
        return "unfinished", None
    if first is None:
        return game.winner, None
    if game.winner == "blue":
        raise AssertionError(f"Certificate on a Blue win: {first}")
    tail = events[first[0] :]
    group_moves = sum(
        e["kind"] == "move_vote" or (e["kind"] == "propose" and e["to"] is None) for e in tail
    )
    decisions = sum(
        len(e["votes"]) if "votes" in e else 1
        for e in tail
        if e["kind"] not in ("draw", "final_attempt")
    )
    return game.winner, (*first, group_moves, decisions)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("records", type=Path, nargs="+")
    counts = Counter()
    reasons = Counter()
    completed_setups = set()
    paths = set()
    for entry in parser.parse_args().records:
        paths.update(entry.rglob("game.json") if entry.is_dir() else [entry])
    print(
        "record",
        "winner",
        "frame",
        "turn",
        "stage",
        "budget",
        "reason",
        "rounds",
        "decisions",
        sep="\t",
    )
    for path in sorted(paths):
        record = read(path)
        winner, frame = audit(record)
        if winner != "unfinished":
            completed_setups.add(json.dumps(record["setup"], sort_keys=True))
        if frame:
            reasons[frame[4]] += 1
        counts[winner, "certified" if frame else "unmarked"] += 1
        print(path, winner, *(frame or ("—",) * 7), sep="\t")
    print("Outcomes", dict(counts))
    print("First reasons", dict(reasons))
    print("Distinct completed setups", len(completed_setups))
