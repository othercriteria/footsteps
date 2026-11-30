"""Inspect submitted choices on each recorded social table, including counterfactual landings."""

import argparse
import json
from copy import deepcopy
from itertools import product
from pathlib import Path
from random import Random

from experiments.current_social import DEALS, deal
from experiments.formal.route_audit import audit, opportunities
from experiments.offsets import play_out
from footsteps.board import frontier, moves, optimistic_length, rotate
from footsteps.game import Game
from footsteps.record import new_record, read, starting_game
from footsteps.solo import reachable, sealed


def landing(game, approve):
    """Settle the actual pending ballot under either outcome; inspect only public geometry."""
    branch = deepcopy(game)
    branch.apply({"kind": "move_vote", "votes": [approve] * len(game.alive)})
    return route_status(branch)


def route_status(branch):
    """Classify a settled movement using the referee result and remaining public geometry."""
    if branch.winner:
        return f"{branch.winner} wins"
    state = branch.view()
    board = dict(state["board"])
    pos, goal, remaining = state["marker"], state["goal"], state["store_count"]
    if optimistic_length(board, pos, goal, remaining) is None:
        return "no timely route"
    if any(square == goal and steps <= remaining for square, steps, _ in reachable(board, pos)):
        return "built route in time"
    return "unresolved"


def build_options(game, event):
    """Classify geometry using just the builder's projected hand, board and move budget."""
    view = game.view(game.actor)
    board = dict(view["board"])
    pos, goal = view["marker"], view["goal"]
    budget = opportunities(view)
    actual = None
    options = {}
    counts = {"candidates": 0, "permanently sealed": 0}
    chosen = (event["tile"], event["rotation"], tuple(event["at"]))
    for face, rotation, at in product(sorted(set(view["hand"])), range(4), frontier(board, goal)):
        floor = {**board, at: rotate(face, rotation)}
        if any(p == goal and steps <= budget for p, steps, _ in reachable(floor, pos)):
            label = "built route in time"
        elif all(
            optimistic_length(floor, p, goal, budget - 1) is None for p in (pos, *moves(floor, pos))
        ):
            label = "no timely route"
        else:
            label = "unresolved"
        counts["candidates"] += 1
        counts["permanently sealed"] += sealed(floor, pos, goal)
        options.setdefault(label, (face, rotation, at))
        if (face, rotation, at) == chosen:
            actual = label
    if actual is None:
        raise ValueError("recorded placement is absent from the builder’s legal options")
    return actual, options, counts


def describe(record):
    game = starting_game(record)
    rows = []
    misses = decisions = 0
    for frame, event in enumerate(record["events"], 1):
        kind = event["kind"]
        count = (
            len(event["votes"]) if "votes" in event else int(kind not in ("draw", "final_attempt"))
        )
        decisions += count
        misses += event.get("votes", []).count(None) + int(event.get("timeout", False))
        if kind == "place":
            actual, options, counts = build_options(game, event)
            rows.append((frame, game.turn, "build", game.actor, actual, options, counts))
        if kind == "propose":
            alternatives = {}
            for step in (None, *game.proposal_steps()):
                branch = deepcopy(game)
                branch.apply({"kind": "propose", "to": step})
                alternatives[step] = route_status(branch) if step is None else landing(branch, True)
            rows.append((frame, game.turn, "propose", game.actor, event["to"], alternatives))
        if kind == "move_vote":
            yes, no = (landing(game, v) for v in (True, False))
            pivotal = []
            for i, seat in enumerate(game.alive):
                # Count pivotal seats even when a missed vote would have counted as No.
                choices = []
                for value in (False, True):
                    fork = deepcopy(game)
                    ballots = list(event["votes"])
                    ballots[i] = value
                    fork.apply({"kind": kind, "votes": ballots})
                    choices.append(fork.marker)
                if choices[0] != choices[1]:
                    pivotal.append(seat)
            rows.append(
                (frame, game.turn, game.actor, game.pending, yes, no, event["votes"], pivotal)
            )
        game.apply(event)
    assert game.winner
    _, proof = audit(record)
    return (game.winner, game.turn, decisions, misses, len(record.get("remarks", [])), proof), rows


def model_seconds(directory, proof):
    """Recorded Ollama prefill and generation time, assigned to the revision at call start."""
    total = after = 0.0
    for path in directory.glob("seat-*.jsonl"):
        for line in path.read_text().splitlines():
            call = json.loads(line)
            seconds = (call.get("prefill_seconds") or 0) + (call.get("generation_seconds") or 0)
            total += seconds
            if proof and call["revision"] >= proof[0]:
                after += seconds
    return round(total, 1), round(after, 1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="a game record or the checked-in study directory")
    args = parser.parse_args()
    setups = [deal(seed) for seed in DEALS]
    for seed, setup in zip(DEALS, setups, strict=True):
        for policy in ("exits", "route", "greedy"):
            game = Game(setup)
            play_out(
                game, new_record(setup), policy, Random(f"draw/{seed}"), Random(f"choices/{seed}")
            )
            print(seed, "cooperative", policy, game.winner, game.turn)
    paths = [args.source] if args.source.is_file() else sorted(args.source.glob("*/record.json"))
    if not paths:
        parser.error("provide a game.json, a record.json, or a directory containing */record.json")
    for path in paths:
        record = read(path)
        assert record["setup"] in setups
        summary, votes = describe(record)
        print(path.parent.name, *summary, sep=" | ")
        if any(path.parent.glob("seat-*.jsonl")):
            print(
                "  model seconds (all, starting at or after proof)",
                model_seconds(path.parent, summary[-1]),
            )
        for vote in votes:
            print("  ", *vote, sep=" | ")
