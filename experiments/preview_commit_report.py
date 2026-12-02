"""Verify preview trials against their referee prefixes; optionally export submitted branches."""

import argparse
import json
from collections import Counter
from pathlib import Path

from experiments.current_social_report import build_options
from experiments.free_preview import after_stay, cases
from experiments.preview_commit import ROOT, TARGET, distribution, floors, preview_event
from footsteps.record import read, replay


def positions(panel):
    if panel == "paired":
        yield 740701, read(ROOT.parent / "long-social/records/740701-4b.json"), 24, 0, "blue"
        for seed, record, rev, _ in floors():
            for role in TARGET:
                setup = {
                    **record["setup"],
                    "roles": [role, "red" if role == "blue" else "blue", "blue"],
                }
                yield seed, {**record, "setup": setup}, rev, 0, role
    else:
        yield from cases(stay_control=panel in ("stay", "blue"), blue_control=panel == "blue")


def report(path, export=None, panel="paired"):
    expected = {
        (seed, role): (record, rev, seat) for seed, record, rev, seat, role in positions(panel)
    }
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    assert Counter((r["seed"], r["role"]) for r in rows) == Counter(expected.keys())
    if export:
        export.mkdir(exist_ok=True, parents=True)
    for row in rows:
        seed, role = row["seed"], row["role"]
        record, rev, seat = expected[seed, role]
        assert row.get("revision", rev) == rev and row.get("seat", seat) == seat
        prefix = {
            **record,
            "events": record["events"][:rev],
            "remarks": [r for r in record.get("remarks", []) if r["after_event"] <= rev],
        }
        game = replay(prefix)
        assert game.stage == "place" and game.actor == seat and game.roles[seat] == role
        preview = preview_event(row["preview"]) if "preview" in row else None
        if preview:
            assert build_options(game, preview)[0] == TARGET[role]
        counts = distribution(game)
        assert row.get("distribution", counts) == counts
        print(
            seed,
            role,
            row.get("source", "natural" if preview else "no fork"),
            f"{counts[TARGET[role]]}/{counts.total()}",
            end=" ",
        )
        arms = row.get("arms", {"unaided": row})
        assert set(arms) == ({"carry", "fresh"} if preview else {"unaided"})
        for arm, branch in arms.items():
            event = branch["event"]
            label, stay = "no submitted placement", None
            if event:
                played = {**prefix, "events": [*prefix["events"], event]}
                replay(played)
                if export:
                    (export / f"{panel}-{seed}-{role}-{arm}.json").write_text(
                        json.dumps(played, indent=2) + "\n"
                    )
                if not event.get("timeout"):
                    label = build_options(game, event)[0]
                    stay = after_stay(game, event)
            assert label == branch["label"]
            print(
                (arm, label, stay, preview == event if preview else None, branch["seconds"]),
                end=" ",
            )
        print()


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("results", type=Path)
    cli.add_argument("--panel", choices=("paired", "unaided", "stay", "blue"), default="paired")
    cli.add_argument("--export", type=Path)
    args = cli.parse_args()
    report(args.results, args.export, args.panel)
