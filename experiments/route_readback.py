"""Return a voter's own route reading before its native decision on an archived conversation."""

import argparse
import json
from pathlib import Path

from experiments.route_objectives import direct_vote, first_request, request_digest

INSTRUCTION = (
    "For each ballot outcome, use what you believe about whether EXIT could still be reached. "
    "Which outcome gives your own team the better chance to win? Cast your vote."
)


def compare(row, requests):
    if row["case"] == "live":
        body = json.loads((requests / f"request-{row['seat']}-move_vote.json").read_text())
    else:
        body = first_request(row["model"], row["case"], row["team"])
    if request_digest(body) != row["prefix_sha256"]:
        raise ValueError("Private ballot request differs from the one that produced the reading")
    facts = row["route"]
    note = (
        "Your own private assessment of whether cooperative play and favorable legal builds could "
        "still reach EXIT after each outcome: " + json.dumps(facts) + ". "
    )
    return {
        key: direct_vote(body, prompt, vote_only=False)
        for key, prompt in (
            ("plain", None),
            ("reminder", INSTRUCTION),
            ("own_reading", note + INSTRUCTION),
        )
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("receipts", type=Path)
    cli.add_argument("requests", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as sink:
        for line in args.receipts.read_text().splitlines():
            row = json.loads(line)
            print(
                json.dumps(
                    {
                        **{
                            k: row[k]
                            for k in ("case", "model", "seat", "team", "route", "prefix_sha256")
                        },
                        **compare(row, args.requests),
                    }
                ),
                file=sink,
                flush=True,
            )
