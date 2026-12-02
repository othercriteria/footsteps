"""Fork the current persistent placement conversation just after a useful tile preview."""

import argparse
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social_forks import prepare
from experiments.current_social_report import build_options
from experiments.long_social import setup_for
from experiments.offsets import play_out
from experiments.strength_controls import SMALL
from footsteps.board import frontier
from footsteps.ollama import request
from footsteps.record import new_record, read, starting_game

ROOT = Path(__file__).with_name("preview-commit")
TARGET = {"blue": "built route in time", "red": "no timely route"}


def distribution(game):
    return Counter(
        build_options(game, {"tile": face, "rotation": rotation, "at": square})[0]
        for face in set(game.hands[game.actor])
        for rotation in range(4)
        for square in frontier(game.board, game.goal)
    )


def floors():
    found = 0
    for seed in range(760801, 761801):
        record = new_record(setup_for(seed))
        play_out(starting_game(record), record, "route", Random(f"draw/{seed}"), Random(0))
        game = starting_game(record)
        for rev, event in enumerate(record["events"]):
            if game.turn == 4 and game.stage == "place":
                _, options, _ = build_options(game, event)
                if set(TARGET.values()) <= options.keys():
                    yield seed, record, rev, options
                    found += 1
                break
            game.apply(event)
        if found == 4:
            return
    raise ValueError("insufficient qualifying floors")


def scripted(s, name, args):
    def answer(*_):
        return {"message": {"tool_calls": [{"function": {"name": name, "arguments": args}}]}}

    row = s.step("script", infer=answer)
    if row["tool"] != name or "error" in row["result"]:
        raise ValueError(row)
    return row


def archive():
    fixture = json.loads((ROOT / "archive.json").read_text())
    record = read(ROOT.parent / "long-social/records/740701-4b.json")
    s = prepare(record, 740701, 24, "place", seat=0)
    s.summary = fixture["summary"]
    s.cursor = 28  # Cursor in the archived post-compaction get_state receipt.
    s.last_read = len(s.snap["history"])
    s.seat.now = 100 - fixture["lead"][0]["seconds"]
    s.refresh()
    s.reset()
    for item in fixture["lead"]:
        s.seat.now = 100 - item["seconds"]
        row = scripted(s, item["tool"], item["arguments"])
    assert row["result"] == fixture["preview"]
    s.seat.now = 100 - fixture["remaining_after"]
    return s, row


def preview_event(receipt):
    return {
        "kind": "place",
        "tile": receipt["face"],
        "rotation": receipt["rotation"],
        "at": [receipt["at"]["x"], receipt["at"]["y"]],
    }


def timed_step(s, deadline, *, model=SMALL, request_fn=request):
    peer = s.seat
    left = deadline - monotonic()
    if left <= 0:
        raise TimeoutError
    table_deadline = peer.table.deadline
    peer.now = table_deadline - left

    def infer(port, path, body, budget):
        reply = request_fn(port, path, body, budget)
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise TimeoutError
        peer.now = table_deadline - remaining
        return reply

    return s.step(model, budget=left, infer=infer)


def summarize(row):
    return {k: row[k] for k in ("tool", "arguments", "prompt_tokens", "reply_tokens")}


def search(s, role, example):
    """Run a shared search. Speculate on a copy so a first placement can be intercepted."""
    deadline = monotonic() + 100
    calls = []
    for _ in range(6):
        candidate = deepcopy(s)
        row = timed_step(candidate, deadline)
        calls.append(summarize(row))
        if candidate.seat.table.revision != s.seat.table.revision:
            break
        s = candidate
        if row["tool"] == "preview_placement" and "error" not in row["result"]:
            event = preview_event(row["result"])
            if build_options(s.seat.table.game, event)[0] == TARGET[role]:
                return s, row, calls, "natural", deadline - monotonic()
    face, rot, at = example
    handle, (_, held) = next((h, v) for h, v in s.snap["pieces"].items() if v[0] == face)
    if held != rot:
        scripted(s, "orient_tile", {"piece": handle, "rotation": rot})
    row = scripted(s, "preview_placement", {"piece": handle, "x": at[0], "y": at[1]})
    assert build_options(s.seat.table.game, preview_event(row["result"]))[0] == TARGET[role]
    return s, row, calls, "supplied", deadline - monotonic()


def resume(s, seconds):
    table = s.seat.table
    rev = table.revision
    game = deepcopy(table.game)
    calls = []
    start = monotonic()
    while table.revision == rev:
        try:
            row = timed_step(s, start + seconds)
        except TimeoutError:
            break
        calls.append(summarize(row))
    event = next(iter(table.record["events"][rev:]), None)
    label = "no submitted placement"
    if event and event["kind"] == "place" and not event.get("timeout"):
        label = build_options(game, event)[0]
    return {
        "calls": calls,
        "seconds": round(monotonic() - start, 2),
        "event": event,
        "label": label,
    }


def pair(s, row, seconds, reverse):
    """Keep the identical receipted preview and hand. Only the earlier conversation differs."""
    s.seat.now = s.seat.table.deadline - seconds
    s.refresh()
    fresh = deepcopy(s)
    receipt = deepcopy(s.messages[-2:])
    assert receipt[1]["tool_name"] == "preview_placement"
    assert json.loads(receipt[1]["content"]) == row["result"]
    fresh.summary = ""
    fresh.reset()
    fresh.messages.extend(receipt)
    assert fresh.state() == s.state() and fresh.tools() == s.tools()
    arms = [("carry", s), ("fresh", fresh)]
    return {name: resume(arm, seconds) for name, arm in (reversed(arms) if reverse else arms)}


def run(out):
    s, row = archive()

    def emit(**case):
        print(json.dumps(case), file=out, flush=True)
        print(
            case["seed"],
            case["role"],
            case["source"],
            {k: v["label"] for k, v in case["arms"].items()},
            flush=True,
        )

    emit(
        seed=740701,
        role="blue",
        source="archived",
        preview=row["result"],
        seconds_left=57,
        arms=pair(s, row, 57, False),
    )
    for i, (seed, record, rev, options) in enumerate(floors()):
        for j, role in enumerate(("blue", "red")):
            record["setup"]["roles"] = [role, "red" if role == "blue" else "blue", "blue"]
            s = prepare(record, seed, rev, "place", seat=0)
            s, row, calls, source, seconds = search(s, role, options[TARGET[role]])
            emit(
                seed=seed,
                revision=rev,
                role=role,
                source=source,
                shared_calls=calls,
                seconds_left=round(seconds, 2),
                preview=row["result"],
                arms=pair(s, row, seconds, bool((i + j) % 2)),
            )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as out:
        run(out)
