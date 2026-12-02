"""Replay the first two movement ballots of each reader game, with and without forecasting."""

import argparse
import io
import json
from pathlib import Path
from random import Random

from experiments.blind_replay import CASES, HERE
from experiments.current_social import MODELS
from experiments.persistent_proposals import FixtureSeat
from experiments.route_evidence import submitted_ballot
from experiments.social_forecast import ForecastSeat
from footsteps.record import read
from footsteps.session import Session
from footsteps.table import Table


def peer_at(record, revision, seat):
    """Expose the seat's observations through this revision, including its public discussion."""
    table = Table(record["setup"], Random("draw/740206"), 100, 35, rules=record["rules"])
    peer = FixtureSeat(table, seat)
    for other in range(3):
        table.join(other, 0)
    assert table.record["events"] == record["events"][:1]
    for event in record["events"][1:revision]:
        table.commit(event)
        if table.game.stage in ("move_vote", "eliminate_vote"):
            table.open_decision(0)
            for r in record.get("remarks", []):
                if r["after_event"] == table.revision:
                    table.say(r["seat"], table.revision, r["text"], 0)
    assert table.revision == revision
    peer.now = table.opens
    return peer


def ballot(record, revision, seat, forecasting, model):
    peer = peer_at(record, revision, seat)
    table = peer.table
    assert table.game.stage == "move_vote"
    out = io.StringIO()
    s = ForecastSeat(peer, focal=seat, output=out) if forecasting else Session(peer)
    s.sleep = peer.expire
    vote, calls, seconds = submitted_ballot(s, model)
    others = record["events"][revision]["votes"]
    for i, actual in zip(table.game.alive.copy(), others, strict=True):
        if i != seat and actual is not None and table.revision == revision:
            table.submit(i, revision, {"vote": actual}, peer.now)
    if table.revision == revision:
        table.tick(table.deadline)
    s.refresh()
    comparison = json.loads(out.getvalue()) if out.getvalue() else None
    return {
        "seat": seat,
        "forecast": forecasting,
        "vote": vote,
        "calls": calls,
        "seconds": seconds,
        "comparison": comparison,
    }


def run(output, model):
    with output.open("x") as f:
        for case, (name, _) in CASES.items():
            r = read(HERE / "seat-briefing/games" / f"{name}.json")
            revisions = [i for i, e in enumerate(r["events"]) if e["kind"] == "move_vote"][:2]
            for n, rev in enumerate(revisions):
                for seat in (0, 2):
                    arms = (False, True) if (n + seat // 2) % 2 == 0 else (True, False)
                    for arm in arms:
                        row = ballot(r, rev, seat, arm, model)
                        print(
                            json.dumps(dict(case=case, revision=rev, model=model, **row)),
                            file=f,
                            flush=True,
                        )


def scores(path):
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    paired = {}
    for row in rows:
        pair = paired.setdefault((row["case"], row["revision"], row["seat"]), {})
        if row["forecast"] in pair:
            raise ValueError("duplicate study arm")
        pair[row["forecast"]] = row
    totals = {
        "paired_choices": len(paired),
        "both_committed": 0,
        "same_choice": 0,
        "peer_votes": 0,
        "predictions": 0,
        "correct": 0,
        "always_yes": 0,
        "copy_own_vote": 0,
    }
    for (case, rev, seat), pair in paired.items():
        ordinary, forecast = pair[False], pair[True]
        if ordinary["vote"] is not None and forecast["vote"] is not None:
            totals["both_committed"] += 1
            totals["same_choice"] += ordinary["vote"] == forecast["vote"]
        record = read(HERE / "seat-briefing/games" / f"{CASES[case][0]}.json")
        # These four registered ballots all have P0, P1 and P2 living.
        votes = record["events"][rev]["votes"]
        if len(votes) != 3:
            raise ValueError("expected three living seats at this checkpoint")
        guesses = (forecast["comparison"] or {}).get("predicted_peer_votes", {})
        for peer, vote in enumerate(votes):
            if peer == seat:
                continue
            expected = {True: "yes", False: "no", None: "timeout"}[vote]
            guess = guesses.get(str(peer))
            totals["peer_votes"] += 1
            totals["predictions"] += guess is not None
            totals["correct"] += guess == expected
            totals["always_yes"] += vote is True
            totals["copy_own_vote"] += forecast["vote"] is not None and vote == forecast["vote"]
    return totals


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", choices=MODELS, default="9b")
    cli.add_argument("--report", action="store_true", help="score a completed paired panel offline")
    args = cli.parse_args()
    if args.report:
        print(json.dumps(scores(args.output), indent=2))
    else:
        run(args.output, MODELS[args.model])
