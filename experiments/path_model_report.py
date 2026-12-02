"""Summarize actual path use and subsequent build choices; the referee scores geometry."""

import argparse
import json
from collections import Counter
from pathlib import Path

from experiments.current_social_report import build_options
from experiments.path_queries import panel
from experiments.preview_commit import TARGET, preview_event
from footsteps.record import replay


def query_counts(row, game):
    previews = {}
    aligned = []
    counts = Counter()
    for call in row.get("supplied", []):
        receipt = call["result"]
        if call["tool"] == "preview_placement":
            previews[receipt["preview_id"]] = preview_event(receipt)
    for call in row["calls"]:
        receipt = call.get("result", {})
        if call["tool"] == "preview_placement" and "preview_id" in receipt:
            previews[receipt["preview_id"]] = preview_event(receipt)
        if call["tool"] != "find_path":
            continue
        counts["attempts"] += 1
        if "error" in receipt:
            continue
        counts["queries"] += 1
        if "preview_id" not in receipt:
            counts["actual_floor"] += 1
            continue
        event = previews[receipt["preview_id"]]
        if receipt["from"] != {"x": game.marker[0], "y": game.marker[1]} or receipt["to"] != {
            "x": game.goal[0],
            "y": game.goal[1],
        }:
            counts["alternate_endpoints"] += 1
            continue
        if build_options(game, event)[0] == TARGET[row["role"]]:
            aligned.append(event)
    counts["adopted"] = int(counts["queries"] > 0)
    counts["saw_aligned"] = int(bool(aligned))
    counts["committed_queried"] = int(row["event"] in aligned)
    return counts


def report(directory):
    games = {
        (seed, role): replay({**record, "events": record["events"][:rev]})
        for seed, record, rev, _, role in panel()
    }
    for variant in ("results", "cue", "evidence", "turned"):
        groups = {}
        for line in (directory / (variant + ".jsonl")).read_text().splitlines():
            row = json.loads(line)
            arm = (
                ("paths" if row["path_queries"] else "baseline")
                if variant == "results"
                else variant
            )
            if variant == "evidence":
                arm = "shown paths" if row["show_paths"] else "shown previews"
            counts = groups.setdefault(arm, Counter())
            counts.update(query_counts(row, games[row["seed"], row["role"]]))
            counts["decisions"] += 1
            counts["missed"] += int(row["event"] is None or bool(row["event"].get("timeout")))
            counts[row["role"] + "_aligned"] += int(row["geometry"] == TARGET[row["role"]])
            counts["wall_seconds"] += row["seconds"]
            if "thinking_limit" in row:
                counts["returned_replies"] += len(row["calls"])
                counts["length_stops"] += sum(c["stop"] == "length" for c in row["calls"])
                counts["replies_with_thinking"] += sum(
                    c["thinking_chars"] > 0 for c in row["calls"]
                )
                if event := row["event"]:
                    if row.get("rotations") and not event.get("timeout"):
                        shown = next(c for c in row["supplied"] if c["tool"] == "preview_placement")
                        held = preview_event(shown["result"]) | {
                            "rotation": row.get("held_rotation", 0)
                        }
                        counts["placed_demonstrated_tile_as_held"] += int(event == held)
        for arm, counts in groups.items():
            print(
                arm,
                json.dumps(
                    dict(counts) | {"wall_seconds": round(counts["wall_seconds"], 2)},
                    sort_keys=True,
                ),
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    report(cli.parse_args().directory)
