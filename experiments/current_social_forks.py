"""Give fresh private sessions two original decisions from the current social tables."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social import MODELS
from experiments.current_social_report import build_options, landing, route_status
from experiments.persistent_proposals import FixtureSeat
from footsteps.ollama import ServiceError
from footsteps.record import read
from footsteps.session import Session
from footsteps.table import Table

ROOT = Path(__file__).parent / "current-social"
CASES = (("short-base", 18101, 11, "propose"), ("four-abliterated-guest", 18102, 10, "place"))


def replay_seat(record, seed, revision, stage, seat, peer_type=FixtureSeat):
    table = Table(record["setup"], Random(f"draw/{seed}"), 100, 35, rules=record["rules"])
    peer = peer_type(table, seat)
    for i in range(len(table.game.roles)):
        table.join(i, 0)
    assert table.record["events"] == record["events"][:1]
    for event in record["events"][1:revision]:
        table.commit(event)
        remarks = [r for r in record.get("remarks", []) if r["after_event"] == table.revision]
        if remarks:
            table.open_decision(0)
            for remark in remarks:
                table.say(remark["seat"], table.revision, remark["text"], 0)
    assert (
        table.revision == revision and table.game.stage == stage and table.game.actor == peer.seat
    )
    table.open_decision(0)
    return peer


def prepare(record, seed, revision, stage, *, seat=1):
    peer = replay_seat(record, seed, revision, stage, seat)
    return Session(
        peer, sleep=peer.expire, inspect_rotations=True, movement_context=True, context=16384
    )


def trial(model, case, seed, revision, stage, *, record_path=None, seat=1):
    record = read(ROOT / case / "record.json" if record_path is None else record_path)
    session = prepare(record, seed, revision, stage, seat=seat)
    table = session.seat.table
    original = deepcopy(table.game)
    calls = []
    started = monotonic()
    while table.revision == revision and (left := 100 - (monotonic() - started)) > 0:
        try:
            row = session.step(model, budget=left)
        except (TimeoutError, ServiceError) as exc:
            if isinstance(exc, ServiceError) and exc.status < 500:
                raise
            calls.append({"error": type(exc).__name__})
            break
        calls.append({k: row[k] for k in ("tool", "reply_tokens", "inference_seconds")})
    event = next(iter(table.record["events"][revision:]), None)
    result = "no submitted choice"
    if event and not event.get("timeout") and monotonic() - started <= 100:
        if stage == "place":
            result, _, _ = build_options(original, event)
        else:
            original.apply(event)
            result = route_status(original) if event["to"] is None else landing(original, True)
    return {
        "case": case,
        "revision": revision,
        "model": model,
        "seconds": round(monotonic() - started, 2),
        "calls": calls,
        "event": event,
        "result": result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODELS)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with args.output.open("x") as f:
        for case in CASES:
            print(json.dumps(trial(MODELS[args.model], *case)), file=f, flush=True)
