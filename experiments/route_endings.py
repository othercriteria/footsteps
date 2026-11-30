"""Compare three settlement checks on the current rules, with archived inference receipts."""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from random import Random

from experiments.ending_rules import settles
from experiments.offsets import deal, play_out
from footsteps.board import optimistic_length
from footsteps.game import CURRENT_RULES, Game, with_exit_origin
from footsteps.record import new_record, read, replay
from footsteps.solo import sealed

ROOT = Path(__file__).resolve().parents[1]
SEEDS = range(16900, 17100)


def projected(record):
    """Replay old choices on current rules, retaining original event numbers for receipts."""
    game = Game(record["setup"])
    old_ending = record["rules"] != CURRENT_RULES
    for n, event in enumerate(record["events"], 1):
        if game.winner:
            break
        if old_ending and game.final_attempt:
            if game.stage == "final_attempt":
                assert event["kind"] == "draw"
                event = {"kind": "final_attempt"}
            elif event["kind"] == "place":
                continue
            elif event["kind"] == "propose" and event["to"] != list(game.goal):
                event = dict(event, to=None)
        game.apply(event)
        yield n, event, game


def compare(record):
    # Capture the first eligible checkpoint. Count only subsequent real choices.
    cuts = {}
    slots = rounds = checks = 0
    for n, event, g in projected(record):
        if "votes" in event:
            slots += len(event["votes"])
        elif event["kind"] not in ("draw", "final_attempt"):
            slots += 1
        if not settles(event):
            continue
        rounds += 1
        if g.winner:
            continue
        checks += 1
        v = g.view()
        b, m, z = dict(v["board"]), v["marker"], v["goal"]
        for name, hit in (
            ("seal", sealed(b, m, z)),
            ("route", optimistic_length(b, m, z, v["store_count"]) is None),
        ):
            if hit:
                cuts.setdefault(name, (n, slots, rounds, checks))
    assert g.winner and g.winner == replay(record).winner
    if cuts:
        assert g.winner == "red"
    row = {"winner": g.winner, "end_frame": n, "decisions": slots, "rounds": rounds}
    for name in ("seal", "route"):
        frame, ds, rs, inspected = cuts.get(name, (None, slots, rounds, checks))
        row.update(
            {
                name + "_frame": frame,
                name + "_slots": slots - ds,
                name + "_rounds": rounds - rs,
                name + "_checks": inspected,
            }
        )
    assert row["route_slots"] >= row["seal_slots"]
    return row


def receipts(path, row):
    calls = list(path.parent.glob("seat-*.jsonl")) or list(path.parent.glob("calls.jsonl"))
    if not calls:
        return
    entries = [json.loads(line) for file in calls for line in file.read_text().splitlines()]
    for name in ("seal", "route"):
        start = row[name + "_frame"]
        saved = [
            r for r in entries if start is not None and start <= r["revision"] < row["end_frame"]
        ]
        row[name + "_calls"] = len(saved)
        row[name + "_request_seconds"] = round(sum(r["inference_seconds"] for r in saved), 3)


def panel():
    for p in [ROOT / "examples/crossing.json", *sorted((ROOT / "experiments").rglob("game.json"))]:
        record = read(p)
        if not replay(record).winner:
            continue
        row = compare(record)
        # Only align real receipts from identical prefixes, before the changed last turn.
        if row["route_frame"] is not None:
            changed_final = record["rules"] != CURRENT_RULES and any(
                g.final_attempt for _, _, g in projected(record)
            )
            if not changed_final:
                receipts(p, row)
        yield {"panel": "archive", "game": str(p.relative_to(ROOT)), **row}
    for seed in SEEDS:
        for policy in ("greedy", "exits", "route"):
            setup = with_exit_origin(deal(seed, (4, 2)))
            g, r = Game(setup), new_record(setup)
            play_out(g, r, policy, Random(f"draw/{seed}"), Random(f"choices/{seed}"))
            yield {"panel": policy, "game": seed, **compare(r)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    rows = list(panel())
    with args.out.open("w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    for group in dict.fromkeys(r["panel"] for r in rows):
        batch = [r for r in rows if r["panel"] == group]
        print(group, len(batch), Counter(r["winner"] for r in batch))
        for rule in ("seal", "route"):
            print(
                rule,
                sum(r[rule + "_frame"] is not None for r in batch),
                "earlier endings",
                sum(r[rule + "_slots"] for r in batch),
                "decisions",
                sum(r[rule + "_rounds"] for r in batch),
                "rounds",
            )
