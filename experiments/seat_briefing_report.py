"""Summarize paired ballots and completed clean-sheet tables without a model service."""

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import median

from experiments.current_social import MODELS, make_deal
from experiments.current_social_report import describe
from experiments.rating_pilot import triplet
from footsteps.record import read


def ballots(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    arms = {arm: {} for arm in ("current", "rewrite")}
    for row in rows:
        key = row["case"], row["team"]
        cells = arms[row["arm"]]
        if key in cells:
            raise ValueError(f"duplicate seat {key} in {path}")
        cells[key] = row
    if arms["current"].keys() != arms["rewrite"].keys():
        raise ValueError(f"unmatched seats in {path}")
    for arm, cells in arms.items():
        results = {}
        for team in ("red", "blue"):
            seats = [r for r in cells.values() if r["team"] == team]
            lotteries = [r["lottery_yes"] for r in seats if "lottery_yes" in r]
            desired = [team == "blue", team != "blue"]
            results[team] = {
                "correct": sum(r["vote"] is r["desired_vote"] for r in seats),
                "submitted": sum(r["vote"] is not None for r in seats),
                "ballots": len(seats),
                "lottery_correct": sum(
                    v is w for pair in lotteries for v, w in zip(pair, desired, strict=True)
                ),
                "lottery_choices": 2 * len(lotteries),
            }
        print(
            path.name,
            arm,
            results,
            "median seconds",
            round(median(r["seconds"] for r in cells.values()), 1),
        )
    for key, old in arms["current"].items():
        new = arms["rewrite"][key]
        if new["desired_vote"] != old["desired_vote"]:
            raise ValueError(f"unmatched ballot outcomes {key}")
        if new["vote"] != old["vote"]:
            print(
                *key, "wanted", old["desired_vote"], "current", old["vote"], "rewrite", new["vote"]
            )


def table_receipt(folder, model, seed, arm):
    record = read(folder / "game.json")
    expected = triplet(seed)[0] if seed == 740105 else make_deal(seed, 3, 1, 6)
    if record["setup"] != expected:
        raise ValueError(f"{folder}: setup differs from scheduled deal")
    summary, frames = describe(record)
    winner, turn, decisions, missed, remarks, proof = summary
    timing = json.loads((folder / "timing.json").read_text())
    if timing["model"] != MODELS[model] or timing["num_ctx"] != 16384:
        raise ValueError(f"{folder}: unexpected model or context")
    calls = [
        json.loads(line)
        for seat in range(3)
        for line in (folder / f"seat-{seat}.jsonl").read_text().splitlines()
    ]
    votes = [
        {
            "event": event,
            "turn": t,
            "builder": builder,
            "to": pos,
            "if_yes": yes,
            "if_no": no,
            "votes": ballots,
            "pivotal": pivotal,
        }
        for event, t, builder, pos, yes, no, ballots, pivotal in (
            r for r in frames if r[2] not in ("build", "propose")
        )
    ]
    return {
        "model": model,
        "seed": seed,
        "arm": arm,
        "winner": winner,
        "turn": turn,
        "decisions": decisions,
        "missed": missed,
        "public_remarks": remarks,
        "first_route_certificate": proof,
        "movement_votes": votes,
        "play_seconds": timing["play_seconds"],
        "model_digest": timing["resident"]["digest"],
        "fully_resident_on_gpu": timing["resident"]["size"] == timing["resident"]["size_vram"],
        "calls": len(calls),
        "calls_by_tool": dict(Counter(r["tool"] or "(none)" for r in calls)),
        "failed_calls": sum(r["error"] for r in calls),
        "generated_tokens": sum(r["reply_tokens"] or 0 for r in calls),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    sub.add_parser("ballots").add_argument("receipts", type=Path, nargs="+")
    p = sub.add_parser("tables")
    p.add_argument("root", type=Path)
    args = cli.parse_args()
    if args.command == "ballots":
        for path in args.receipts:
            ballots(path)
    else:
        tables = [
            table_receipt(args.root / f"{model}-{seed}-{arm}", model, seed, arm)
            for model, seed, arms in (
                ("9b", 740206, ("current", "rewrite", "verified")),
                ("base", 740105, ("current", "rewrite")),
                ("base", 740206, ("verified", "current")),
            )
            for arm in arms
        ]
        print(json.dumps(tables, indent=2))
