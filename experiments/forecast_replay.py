"""Attach the operator's private forecast comparison to its resolved ballot in an owner replay."""

import argparse
from pathlib import Path

from footsteps.decision_notes import read_notes, save_private_export
from footsteps.record import read, starting_game
from footsteps.viewer import export_html


def owner_notes(record, rows, model):
    game = starting_game(record)
    by_revision = {r["revision"]: r for r in rows}
    if len(by_revision) != len(rows) or any(
        not record.get("table_id") or r.get("table_id") != record["table_id"] for r in rows
    ):
        raise ValueError("forecasts must be unique and from this table")
    notes = []
    for rev, event in enumerate(record["events"]):
        if (row := by_revision.pop(rev, None)) is not None:
            if (
                event["kind"] != "move_vote"
                or row["turn"] != game.turn
                or row["seat"] not in game.alive
            ):
                raise ValueError("forecast does not match the ballot")
            votes = {
                str(i): {True: "yes", False: "no", None: "timeout"}[v]
                for i, v in zip(game.alive, event["votes"], strict=True)
            }
            if votes[str(row["seat"])] == "timeout":
                raise ValueError("forecast has no committed focal vote")
            predicted = row["predicted_peer_votes"]
            if row["revealed_ballots"] != votes or predicted.keys() != votes.keys() - {
                str(row["seat"])
            }:
                raise ValueError("forecast refers to different voters or revealed ballots")
            details = ", ".join(
                f"P{k} {v or 'unreported'} (actual {votes[k]})" for k, v in predicted.items()
            )
            notes.append(
                {
                    "version": 1,
                    "table_id": record["table_id"],
                    "stage": "move_vote",
                    "turn": game.turn,
                    "revision": rev,
                    "seat": row["seat"],
                    "model": model,
                    "choice": {"vote": event["votes"][game.alive.index(row["seat"])]},
                    "reason": "My private pre-reveal forecast: " + details + ".",
                }
            )
        game.apply(event)
    if by_revision:
        raise ValueError("forecast falls outside the completed record")
    return notes


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("record", type=Path)
    cli.add_argument("forecasts", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", required=True)
    args = cli.parse_args()
    record = read(args.record)
    notes = owner_notes(record, read_notes([args.forecasts]), args.model)
    save_private_export(
        args.output,
        export_html(record, "Private forecasts and revealed ballots", omniscient=True, notes=notes),
    )
