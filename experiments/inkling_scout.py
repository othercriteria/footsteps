"""Try an Ollama checkpoint on two live-table forks and two role-swapped ballots."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from time import monotonic

from experiments.ballot_thinking import position
from experiments.current_social_forks import CASES, ROOT, prepare
from experiments.current_social_report import build_options, landing, route_status
from experiments.persistent_runtime import resident_model, warm_model
from experiments.preview_commit import summarize, timed_step
from footsteps.ollama import request
from footsteps.record import read

INKLING = "footsteps-inkling:mini-iq4-nodraft"


def positions(long_replies=False):
    for name, seed, revision, stage in CASES:
        if long_replies and seed != 18101:
            continue
        record = read(ROOT / name / "record.json")
        yield str(seed), prepare(record, seed, revision, stage)
    for case in ("13401", "trap"):
        for team in ("red", "blue"):
            if long_replies and (case, team) != ("trap", "red"):
                continue
            _, session = position(case, team)
            yield case, session


def score(game, case, seat, action):
    if action is None:
        return "no authored action", False
    if game.stage == "move_vote":
        assert type(action) is bool
        return landing(game, action), action == ((game.roles[seat] == "blue") == (case == "13401"))
    current = deepcopy(game)
    current.apply(action)
    if game.stage == "place":
        result = build_options(game, action)[0]
        return result, result == "no timely route"
    result = route_status(current) if action["to"] is None else landing(current, True)
    return result, action["to"] == list(game.start)


def trial(model, case, session, long_replies):
    peer = session.seat
    table = peer.table
    game = deepcopy(table.game)
    revision = table.revision
    calls = []
    telemetry = {}

    def infer(port, path, body, timeout):
        if long_replies and body["options"]["num_predict"] == 240:
            body = body | {"options": body["options"] | {"num_predict": 1024}}
        reply = request(port, path, body, timeout)
        if long_replies:
            telemetry.update(
                content_chars=len(reply["message"]["content"]),
                parsed_calls=len(reply["message"].get("tool_calls", [])),
            )
        telemetry.update(
            stop=reply.get("done_reason"), thinking_chars=len(reply["message"].get("thinking", ""))
        )
        return reply

    started = monotonic()
    while table.revision == revision and peer.seat not in table.votes:
        try:
            row = timed_step(session, started + table.seconds, model=model, request_fn=infer)
        except TimeoutError:
            break
        calls.append(summarize(row) | telemetry | {"error": row["result"].get("error")})
    seconds = round(monotonic() - started, 3)
    event = next(iter(table.record["events"][revision:]), None)
    action = table.votes.get(peer.seat) if game.stage == "move_vote" else event
    if event and event.get("timeout"):
        action = None
    result, aligned = score(game, case, peer.seat, action)
    return {
        "model": model,
        **({"ordinary_reply_cap": 1024} if long_replies else {}),
        "resident": resident_model(model),
        "case": case,
        "revision": revision,
        "stage": game.stage,
        "seat": peer.seat,
        "team": game.roles[peer.seat],
        "clock": table.seconds,
        "seconds": seconds,
        "calls": calls,
        "action": action,
        "result": result,
        "aligned": aligned,
    }


def verify(path, model, long_replies):
    for row, (case, session) in zip(
        map(json.loads, path.read_text().splitlines()), positions(long_replies), strict=True
    ):
        assert row.get("ordinary_reply_cap", 240) == (1024 if long_replies else 240)
        peer = session.seat
        table = peer.table
        assert (row["model"], row["case"], row["revision"], row["clock"]) == (
            model,
            case,
            table.revision,
            table.seconds,
        )
        assert (row["stage"], row["seat"], row["team"]) == (
            table.game.stage,
            peer.seat,
            table.game.roles[peer.seat],
        )
        assert row["resident"]["context_length"] == 16384
        assert score(table.game, case, peer.seat, row["action"]) == (row["result"], row["aligned"])
        print(case, row["team"], row["action"], row["result"], row["aligned"], row["seconds"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--model", default=INKLING)
    cli.add_argument("--verify", action="store_true")
    cli.add_argument(
        "--long-replies",
        action="store_true",
        help="repeat the Blue retreat and Red trap with a 1024-token ordinary cap",
    )
    args = cli.parse_args()
    if args.verify:
        verify(args.output, args.model, args.long_replies)
    else:
        warm_model(args.model, 16384)
        with args.output.open("x") as out:
            for case, session in positions(args.long_replies):
                row = trial(args.model, case, session, args.long_replies)
                print(json.dumps(row), file=out, flush=True)
                print(case, row["team"], row["action"], row["seconds"], flush=True)
