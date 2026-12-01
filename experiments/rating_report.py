"""Score complete triplets from the fixed three-seat thinking pilot."""

import argparse
import hashlib
import json
from collections import Counter
from copy import deepcopy
from itertools import product, zip_longest
from math import comb, exp, log
from pathlib import Path

from experiments.formal.route_audit import audit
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
    pivotal = []
    missed = decisions = 0
    for revision, event in enumerate(record["events"]):
        kind = event["kind"]
        alternate = None
        if kind in ("move_vote", "eliminate_vote"):
            decisions += len(game.alive)
            missed += event["votes"].count(None)
            if kind == "move_vote" and focal in game.alive:
                ballots.append(revision)
                votes = event["votes"].copy()
                index = game.alive.index(focal)
                votes[index] = not bool(votes[index])
                alternate = deepcopy(game)
                alternate.apply(event | {"votes": votes})
        elif kind not in ("draw", "final_attempt"):
            decisions += 1
            missed += bool(event.get("timeout"))
        game.apply(event)
        if alternate is not None and alternate.marker != game.marker:
            pivotal.append(revision)
    if not game.winner:
        raise ValueError(f"{path}: unfinished game")
    timing = json.loads((path / "timing.json").read_text())
    calls = list(map(json.loads, (path / "movement-thinking.jsonl").read_text().splitlines()))
    if any(r["seat"] != focal or r["revision"] not in ballots for r in calls):
        raise ValueError(f"{path}: thinking outside assigned seat or movement ballot")
    _, proof = audit(record)
    live_ballots = [r for r in ballots if proof is None or r < proof[0]]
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
        "setup_sha256": hashlib.sha256(json.dumps(setup, sort_keys=True).encode()).hexdigest(),
        "record_sha256": hashlib.sha256((path / "game.json").read_bytes()).hexdigest(),
        "model_digest": timing["resident"]["digest"],
        "fully_resident": timing["resident"]["size"] == timing["resident"]["size_vram"],
        "winner": game.winner,
        "ending": ending,
        "turn": game.turn,
        "opportunities": len(ballots),
        "opportunities_before_route_proof": len(live_ballots),
        "first_thinking_revision": min((r["revision"] for r in calls), default=None),
        "pivotal_ballots": len(pivotal),
        "pivotal_before_route_proof": len(set(pivotal).intersection(live_ballots)),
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


def collect(root, seeds=SEEDS):
    blocks = {}
    for seed in seeds:
        setup, assignments = triplet(seed)
        rows = {arm: game_row(root / f"{seed}-{arm}", setup, focal) for arm, focal in assignments}
        anchor = read(root / f"{seed}-anchor" / "game.json")["events"]
        for arm in ("blue", "red"):
            events = read(root / f"{seed}-{arm}" / "game.json")["events"]
            # Revisions count preceding committed events, as in the inference receipts.
            rows[arm]["first_different_revision"] = next(
                (i for i, (a, b) in enumerate(zip_longest(anchor, events)) if a != b), None
            )
        blocks[seed] = rows
    return blocks


def score(blocks):
    outcomes = [[rows[arm]["winner"] == "blue" for arm in ARMS] for rows in blocks.values()]
    flips = {}
    for role in ("blue", "red"):
        changes = [
            int(d[role]["winner"] == role) - int(d["anchor"]["winner"] == role)
            for d in blocks.values()
        ]
        flips[role] = {"favorable": changes.count(1), "unfavorable": changes.count(-1)}
    return {
        "flips": flips,
        "held_out": {name: held_out(outcomes, n) for name, n in SHARED.items()},
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--receipts", action="store_true", help="emit only the game-level scorecards")
    args = cli.parse_args()
    blocks = json.loads(args.root.read_text()) if args.root.is_file() else collect(args.root)
    print(json.dumps(blocks if args.receipts else score(blocks), indent=2))
