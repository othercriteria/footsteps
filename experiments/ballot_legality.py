"""Can one factual tool description move a voter from checking legality to casting a ballot?"""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS
from experiments.current_social_forks import ROOT
from experiments.current_social_report import landing
from experiments.persistent_proposals import FixtureSeat
from footsteps.decision_notes import save_private_export
from footsteps.ollama import request
from footsteps.record import read
from footsteps.session import Session
from footsteps.table import Table
from footsteps.viewer import export_html


def ballot_session(record, frame, roles, session_class=Session):
    table = Table(
        record["setup"] | {"roles": roles},
        Random(188),
        seconds=100,
        discussion=0,
        rules=record["rules"],
    )
    for event in record["events"][:frame]:
        table.commit(event)
    peer = FixtureSeat(table, 1)
    for seat in range(len(roles)):
        table.join(seat, 0)
    return session_class(
        peer, sleep=peer.expire, inspect_rotations=True, movement_context=True, context=16384
    )


def observe_ballot(s, model, owner, label, *, fast, calls, clarified=False):
    table = s.seat.table
    frame = table.revision
    prefix = deepcopy(table.record)
    prefix["table_id"] = uuid4().hex
    messages = []
    notes = []
    attempts = []

    def infer(port, path, body, timeout):
        if not messages:
            messages.extend(deepcopy(body["messages"]))
        specs = deepcopy(body["tools"])
        for spec in specs:
            tool = spec["function"]
            if clarified and tool["name"] == "vote_move":
                tool["description"] += (
                    " The referee has already verified that this step is legal. Decide whether you want it taken."
                )
        reply = request(
            port,
            path,
            body
            | {
                "tools": specs,
                "think": not fast,
                "options": body["options"] | {"num_predict": 384},
            },
            timeout,
        )
        attempt = {
            "stop": reply["done_reason"],
            "tokens": reply["eval_count"],
            "seconds": round(reply["total_duration"] / 1e9, 2),
        }
        attempts.append(attempt)
        note = {
            "kind": "thinking",
            "version": 1,
            "table_id": prefix["table_id"],
            "seat": 1,
            "turn": table.game.turn,
            "stage": "move_vote",
            "revision": frame,
            "model": model,
            "thinking": reply["message"].get("thinking", ""),
        }
        notes.append(note)
        return reply

    deadline = monotonic() + 100
    for _ in range(calls):
        remaining = deadline - monotonic()
        if table.revision != frame:
            break
        started = monotonic()
        try:
            if remaining <= 0:
                raise TimeoutError
            row = s.step(model, infer=infer, budget=remaining)
        except TimeoutError:
            attempts.append(
                {
                    "stop": "timeout",
                    "tokens": None,
                    "seconds": round(monotonic() - started, 2),
                    "tool": None,
                }
            )
            break
        vote = table.votes.get(1)
        attempts[-1]["tool"] = row["tool"] if row["tool_offered"] else None
        notes[-1]["label"] = "Frozen ballot · " + (
            (attempts[-1]["tool"] or "no submission")
            if vote is None
            else ("submitted Yes" if vote else "submitted No")
        )
        if vote is not None:
            break
    vote = table.votes.get(1)
    save_private_export(
        owner / (label + ".html"), export_html(prefix, label, omniscient=True, notes=notes)
    )
    return vote, attempts, messages


def trial(record, model, frame, red, clarified, owner, *, fast=False, calls=1):
    roles = ["blue"] * 3
    # Keep P1 as the voter and the builder Blue under both private roles.
    roles[1 if red else (0 if frame == 20 else 2)] = "red"
    s = ballot_session(record, frame, roles)
    table = s.seat.table
    accept, reject = (landing(table.game, value) for value in (True, False))
    assert (accept, reject) == (
        ("no timely route", "built route in time")
        if frame == 20
        else ("blue wins", "built route in time")
    )
    receipt = {
        "model": model,
        "revision": frame,
        "role": "red" if red else "blue",
        "clarified": clarified,
        "thinking": not fast,
    }
    label = f"{model.split(':')[1]}-{frame}-{receipt['role']}-{'clarified' if clarified else 'ordinary'}"
    vote, attempts, _ = observe_ballot(
        s, model, owner, label, fast=fast, calls=calls, clarified=clarified
    )
    approval_helps_red = frame == 20
    desired_vote = approval_helps_red if red else not approval_helps_red
    receipt.update(
        **attempts[-1],
        vote=vote,
        team_serving=vote is not None and vote == desired_vote,
    )
    if calls > 1:
        receipt["attempts"] = attempts
    return receipt


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument(
        "--fast", action="store_true", help="switch off native thinking at the same token cap"
    )
    cli.add_argument(
        "--fast-calls",
        type=int,
        choices=range(1, 6),
        default=1,
        help="maximum calls on a fast ballot",
    )
    args = cli.parse_args()
    if not args.fast and args.fast_calls != 1:
        cli.error("--fast-calls requires --fast")
    record = read(ROOT / "short-base-pilot" / "record.json")
    args.owner.mkdir(mode=0o700, parents=True, exist_ok=False)
    with args.output.open("x") as f:
        for name in ("base", "9b"):
            for frame in (20, 28):
                for red in (True, False):
                    first = red == (frame == 20)
                    for clarified in (first, not first):
                        print(
                            json.dumps(
                                trial(
                                    record,
                                    MODELS[name],
                                    frame,
                                    red,
                                    clarified,
                                    args.owner,
                                    fast=args.fast,
                                    calls=args.fast_calls,
                                )
                            ),
                            file=f,
                            flush=True,
                        )
