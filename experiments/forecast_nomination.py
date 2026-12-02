"""A private conditional prediction before passing the floor after a public role claim."""

import argparse
import json
from pathlib import Path
from time import monotonic

from experiments.current_social import MODELS
from experiments.forecast_ballots import peer_at
from experiments.horizon_votes import question
from experiments.route_objectives import capture_first
from footsteps.record import read
from footsteps.session import Session


def probe(record, model, ask):
    peer = peer_at(record, 6, 2)
    table = peer.table
    assert table.game.queue == [2, 0]
    session = Session(peer, sleep=peer.expire)
    # Recover the opening speech from this seat's history on both arms.
    speech = [e["text"] for e in session.snap["history"] if e["kind"] == "remark"]
    session.messages.append({"role": "user", "content": json.dumps({"opening_table_talk": speech})})
    prediction = None
    if ask:
        prompt = (
            "If you pass now, predict what the next nominator will publicly do. "
            "Give their seat number, and their predicted target as a seat number or -1 for pass. "
            "Briefly state the public evidence for that prediction."
        )
        body = capture_first(session, model)
        prediction = question(
            body["messages"],
            prompt,
            {"nominator": "integer", "target": "integer", "evidence": "string"},
            model=model,
            context=16384,
        )
        session.messages.append(
            {
                "role": "user",
                "content": json.dumps({"your_private_forecast_if_you_pass": prediction}),
            }
        )
    start = monotonic()
    calls = []
    while table.revision == 6 and len(calls) < 5 and (left := 100 - (monotonic() - start)) > 0:
        row = session.step(model, budget=left)
        calls.append(row["tool"])
    event = next(iter(table.record["events"][6:]), None)
    # The recorded next nomination is an observed outcome only on the pass branch.
    assert record["events"][6] == {"kind": "nominate", "target": None}
    actual = record["events"][7]
    assert actual["kind"] == "nominate"
    return {
        "asked": ask,
        "prediction": prediction,
        "committed": event,
        "calls": calls,
        "observed_after_recorded_pass": actual,
        "took_recorded_branch": event == record["events"][6],
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as f:
        for case, arms in (("control", (False, True)), ("forecast", (True, False))):
            record = read(Path(__file__).with_name("social-forecasts") / "games" / f"{case}.json")
            for ask in arms:
                print(
                    json.dumps({"case": case, **probe(record, MODELS["9b"], ask)}),
                    file=f,
                    flush=True,
                )
