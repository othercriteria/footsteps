"""Rerun the two timed-out 9B decisions from deal 18101 at their first saved summary."""

import argparse
import json
from pathlib import Path
from time import monotonic

from experiments.current_social import MODELS
from experiments.current_social_forks import ROOT, prepare
from footsteps.ollama import ServiceError, request
from footsteps.record import read

RECORD = ROOT / "short-9b" / "record.json"
CASES = ((17, 2, "place"), (26, 0, "discard"))


def trial(record, revision, seat, stage, owner, seconds):
    s = prepare(record, 18101, revision, stage, seat=seat)
    if owner:
        rows = [
            json.loads(line) for line in (owner / f"seat-{seat}.jsonl").read_text().splitlines()
        ]
        compact = next(
            r
            for r in rows
            if r["revision"] == revision and r["tool"] == "compact" and r["result"].get("compacted")
        )
        s.summary = compact["arguments"]["summary"]
    s.last_read = len(s.snap["history"])
    s.reset()
    calls = []
    start = monotonic()
    table = s.seat.table

    def infer(port, path, body, budget):
        reply = request(port, path, body, budget)
        msg = reply["message"]
        calls.append(
            {
                "stop": reply.get("done_reason"),
                "tokens": reply["eval_count"],
                "content_chars": len(msg.get("content", "")),
                "thinking_chars": len(msg.get("thinking", "")),
                "native_calls": len(msg.get("tool_calls", [])),
            }
        )
        return reply

    while table.revision == revision and (left := seconds - (monotonic() - start)) > 0:
        s.seat.now = seconds - left
        try:
            row = s.step(MODELS["9b"], budget=left, infer=infer)
        except (TimeoutError, ServiceError) as exc:
            if isinstance(exc, ServiceError) and exc.status < 500:
                raise
            calls.append({"error": type(exc).__name__})
            break
        if row:
            calls[-1]["tool"] = row["tool"]
            calls[-1]["retry"] = row.get("decision_retry", False)
            calls[-1]["error"] = row["result"].get("error")
    elapsed = monotonic() - start
    event = next(iter(table.record["events"][revision:]), None)
    return {
        "stage": stage,
        "revision": revision,
        "seat": seat,
        "calls": calls,
        "seconds": round(elapsed, 2),
        "submitted": bool(event and not event.get("timeout") and elapsed <= seconds),
        "event": event,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--owner",
        type=Path,
        help="restore the original seat-authored summary from local private receipts",
    )
    cli.add_argument("--seconds", type=int, default=100)
    args = cli.parse_args()
    with args.output.open("x") as sink:
        for case in CASES:
            print(
                json.dumps(trial(read(RECORD), *case, args.owner, args.seconds)),
                file=sink,
                flush=True,
            )
