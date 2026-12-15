"""Compare reply caps on a fresh builder's opening decision."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social import make_deal
from experiments.current_social_forks import replay_seat
from experiments.december_social import CONTEXT, SEED
from experiments.persistent_proposals import FixtureSeat
from experiments.persistent_runtime import warm_model
from experiments.placement_reply import PlacementCommit, PlacementRetry
from experiments.preview_commit import timed_step
from footsteps.ollama import request
from footsteps.record import read, starting_game
from footsteps.session import Session
from footsteps.table import Table


def measure(
    model, cap, seed=SEED, structured_retry=False, record=None, revision=1, commit_retry=False
):
    if record is None:
        table = Table(make_deal(seed, 3, 1, 4), Random(f"draw/{seed}"), 60, 25, early_ballot=True)
        seat = FixtureSeat(table)
        for other in (1, 2):
            table.join(other, 0)
    else:
        game = starting_game(record)
        for event in record["events"][:revision]:
            game.apply(event)
        seat = replay_seat(record, seed, revision, "place", game.actor)
        table = seat.table
        table.seconds, table.discussion, table.early_ballot = 60, 25, True
        table.open_decision(0)
    session_class = PlacementRetry if structured_retry else Session
    if commit_retry:
        session_class = PlacementCommit
    session = session_class(
        seat,
        sleep=seat.expire,
        inspect_rotations=True,
        movement_context=True,
        context=CONTEXT,
        decision_tokens=cap,
    )
    calls = []
    started = monotonic()
    deadline = started + 60
    revision = table.revision

    def infer(port, path, body, budget):
        prompt = json.dumps([body["messages"], body["tools"]], sort_keys=True).encode()
        before = monotonic()
        reply = request(port, path, body, budget)
        message = reply["message"]
        calls.append(
            {
                "prompt_sha256": hashlib.sha256(prompt).hexdigest(),
                "limit": body["options"]["num_predict"],
                "seconds": round(monotonic() - before, 3),
                "stop": reply.get("done_reason"),
                "tokens": reply.get("eval_count"),
                "content_chars": len(message.get("content", "")),
                "thinking_chars": len(message.get("thinking", "")),
                "parsed_calls": len(message.get("tool_calls", [])),
            }
        )
        return reply

    while table.revision == revision:
        try:
            row = timed_step(session, deadline, model=model, request_fn=infer)
        except TimeoutError:
            break
        calls[-1].update(
            tool=row["tool"],
            accepted="error" not in row["result"],
            structured_retry=row.get("structured_retry", False),
        )
    event = next(iter(table.record["events"][revision:]), None)
    return {
        "model": model,
        "seed": seed,
        "revision": revision,
        "cap": cap,
        "seconds": round(monotonic() - started, 3),
        "calls": calls,
        "event": event,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("model")
    cli.add_argument("--seed", type=int, default=SEED)
    cli.add_argument("--caps", nargs="+", type=int, default=[240, 1024])
    retry = cli.add_mutually_exclusive_group()
    retry.add_argument("--structured-retry", action="store_true")
    retry.add_argument("--commit-retry", action="store_true")
    cli.add_argument("--record", type=Path, help="replay a recorded position up to --revision")
    cli.add_argument("--revision", type=int, default=1)
    args = cli.parse_args()
    record = read(args.record) if args.record else None
    warm_model(args.model, CONTEXT)
    results = [
        measure(
            args.model,
            cap,
            args.seed,
            args.structured_retry,
            record,
            args.revision,
            args.commit_retry,
        )
        for cap in args.caps
    ]
    assert len({r["calls"][0]["prompt_sha256"] for r in results if r["calls"]}) <= 1
    print(json.dumps(results, indent=2))
