"""Score complete triplets from the fixed three-seat thinking pilot."""

import argparse
import json
from collections import Counter
from itertools import product
from math import comb, exp, log
from pathlib import Path

from experiments.rating_pilot import SEEDS, triplet
from footsteps.record import read, starting_game

ARMS = ("anchor", "blue", "red")
SHARED = {"setup_only": None, "common": 4, "partial": 2, "separate": 0}


def game_row(path, setup, focal):
    record = read(path / "game.json")
    if record["setup"] != setup:
        raise ValueError(f"{path}: initial setup differs from schedule")
    game = starting_game(record)
    ballots = []
    missed = decisions = 0
    for revision, event in enumerate(record["events"]):
        kind = event["kind"]
        if kind in ("move_vote", "eliminate_vote"):
            decisions += len(game.alive)
            missed += event["votes"].count(None)
            if kind == "move_vote" and focal in game.alive:
                ballots.append(revision)
        elif kind not in ("draw", "final_attempt"):
            decisions += 1
            missed += bool(event.get("timeout"))
        game.apply(event)
    if not game.winner:
        raise ValueError(f"{path}: unfinished game")
    timing = json.loads((path / "timing.json").read_text())
    calls = list(map(json.loads, (path / "movement-thinking.jsonl").read_text().splitlines()))
    if any(r["seat"] != focal or r["revision"] not in ballots for r in calls):
        raise ValueError(f"{path}: thinking outside assigned seat or movement ballot")
    ending = (
        "exit"
        if game.winner == "blue"
        else "elimination"
        if not any(game.roles[i] == "blue" for i in game.alive)
        else "final_attempt"
        if game.final_attempt
        else "distance"
    )
    return {
        "winner": game.winner,
        "ending": ending,
        "turn": game.turn,
        "opportunities": len(ballots),
        "ballots_with_thinking": len({r["revision"] for r in calls}),
        "thinking_tokens": sum(r["tokens"] for r in calls),
        "decisions": decisions,
        "missed": missed,
        "seconds": timing["play_seconds"],
    }


def coin_sum(n):
    return [(heads - n / 2, comb(n, heads) / 2**n) for heads in range(n + 1)]


def effects(shared):
    if shared is None:
        return {(0, 0): 1.0}
    prior = Counter()
    for (common, pc), (blue, pb), (red, pr) in product(
        coin_sum(shared), coin_sum(4 - shared), coin_sum(4 - shared)
    ):
        prior[common + blue, common + red] += pc * pb * pr
    return prior


def predict(train, shared):
    """Exact prior-grid posterior predictive P(Blue wins) in each arm."""
    blue_wins = [sum(d[i] for d in train) for i in range(len(ARMS))]
    weighted = [0.0] * len(ARMS)
    total = 0.0
    for (blue, red), p_roles in effects(shared).items():
        for setup, p_setup in coin_sum(4):
            probs = [1 / (1 + exp(-x)) for x in (setup, setup + blue, setup - red)]
            weight = p_roles * p_setup
            for wins, p in zip(blue_wins, probs, strict=True):
                weight *= p**wins * (1 - p) ** (len(train) - wins)
            total += weight
            for i, p in enumerate(probs):
                weighted[i] += weight * p
    return [p / total for p in weighted]


def held_out(deals, shared):
    losses = []
    for i, deal in enumerate(deals):
        ps = predict(deals[:i] + deals[i + 1 :], shared)
        losses.extend(
            ((y - p) ** 2, -log(p if y else 1 - p)) for y, p in zip(deal, ps, strict=True)
        )
    return {key: sum(col) / len(losses) for key, col in zip(("brier", "log_loss"), zip(*losses))}


def report(root):
    blocks = {}
    outcomes = []
    for seed in SEEDS:
        setup, assignments = triplet(seed)
        rows = {arm: game_row(root / f"{seed}-{arm}", setup, focal) for arm, focal in assignments}
        outcomes.append([rows[arm]["winner"] == "blue" for arm in ARMS])
        blocks[seed] = rows
    flips = {}
    for role in ("blue", "red"):
        changes = [
            int(d[role]["winner"] == role) - int(d["anchor"]["winner"] == role)
            for d in blocks.values()
        ]
        flips[role] = {"favorable": changes.count(1), "unfavorable": changes.count(-1)}
    return {
        "deals": blocks,
        "flips": flips,
        "held_out": {name: held_out(outcomes, n) for name, n in SHARED.items()},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    print(json.dumps(report(cli.parse_args().root), indent=2))
