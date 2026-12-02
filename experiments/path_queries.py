"""Matched placement decisions with optional exact-floor BFS queries."""

import argparse
import json
from contextlib import nullcontext
from copy import deepcopy
from itertools import pairwise, product
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS
from experiments.current_social_forks import replay_seat
from experiments.current_social_report import build_options
from experiments.free_preview import after_stay, cases, eligible_red_floor
from experiments.long_social import setup_for
from experiments.offsets import play_out
from experiments.persistent_runtime import resident_model, warm_model
from experiments.preview_commit import TARGET, floors, scripted, summarize, timed_step
from experiments.strength_controls import SMALL
from footsteps.board import frontier, moves, rotate
from footsteps.decision_notes import open_private
from footsteps.ollama import request
from footsteps.path_query import find_path
from footsteps.record import new_record, replay, starting_game
from footsteps.session import Session
from footsteps.solo import reachable


def transfer():
    for seed in range(763001, 764001):
        record = new_record(setup_for(seed))
        play_out(starting_game(record), record, "route", Random(f"draw/{seed}"), Random(0))
        game = starting_game(record)
        for rev, event in enumerate(record["events"]):
            if game.turn == 3 and eligible_red_floor(game, event, True):
                return seed, record, rev, game.actor
            game.apply(event)
    raise ValueError("no qualifying transfer floor")


def panel():
    for seed, record, rev, _ in floors():
        if seed in (760801, 760806):
            yield seed, record, rev, 0, "blue"
    for seed, record, rev, seat, _ in [*cases(stay_control=True), (*transfer(), "red")]:
        for role in ("red", "blue"):
            roles = ["blue"] * 3
            roles[seat if role == "red" else (seat + 1) % 3] = "red"
            yield seed, {**record, "setup": {**record["setup"], "roles": roles}}, rev, seat, role


def show_previews(s, rotations, show_paths, held_rotation):
    calls = []

    def supply(name, **args):
        row = scripted(s, name, args)
        calls.append({"tool": name, "arguments": args, "result": row["result"]})
        return row["result"]

    piece = next(k for k, v in s.snap["pieces"].items() if v[0] == 44)
    for rotation in rotations:
        supply("orient_tile", piece=piece, rotation=rotation)
        preview = supply("preview_placement", piece=piece, x=-1, y=0)
        if show_paths:
            supply("find_path", preview_id=preview["preview_id"])
    supply("orient_tile", piece=piece, rotation=held_rotation)
    return calls


class ReceiptCueSession(Session):
    def execute(self, name, args, offered, revision):
        result = super().execute(name, args, offered, revision)
        if name == "preview_placement" and "preview_id" in result:
            result["optional_path_query"] = {
                "name": "find_path",
                "arguments": {"preview_id": result["preview_id"]},
            }
        return result


THINKING_LIMIT = 1024


def thinking_limit(variant):
    return 8192 if variant == "clock-probe" else THINKING_LIMIT


def thinking_step(session, deadline, model, table_id, notes, limit):
    reply_message = {}
    metrics = {}

    def think(port, path, body, timeout):
        options = body["options"] | {"num_predict": limit}
        reply = request(port, path, body | {"think": True, "options": options}, timeout)
        reply_message.update(reply["message"])
        metrics.update(
            stop=reply["done_reason"], thinking_chars=len(reply_message.get("thinking", ""))
        )
        return reply

    row = timed_step(session, deadline, model=model, request_fn=think)
    thought = reply_message.get("thinking", "")
    # Carry a completed tool call's private analysis into the next inference on this placement.
    if len(session.messages) >= 2:
        assistant = session.messages[-2]
        if assistant["role"] == "assistant" and assistant.get("tool_calls") == reply_message.get(
            "tool_calls"
        ):
            assistant["thinking"] = thought
    note = {
        "kind": "thinking",
        "version": 1,
        "table_id": table_id,
        "seat": session.snap["seat"],
        "revision": row["revision"],
        "turn": row["opportunity"]["turn"],
        "stage": "place",
        "model": model,
        "label": f"Placement · {row['tool'] or 'no tool'} · {metrics['stop']}",
        "thinking": thought,
    }
    print(json.dumps(note), file=notes, flush=True)
    return row | metrics


def trial(case, enabled, rotations, show_paths, variant, model=SMALL, private=None):
    cue = variant == "cue"
    held_rotation = int(variant == "turned")
    seed, record, rev, seat, role = case
    peer = replay_seat(record, seed, rev, "place", seat)
    session_type = ReceiptCueSession if cue else Session
    s = session_type(peer, sleep=peer.expire, context=16384, path_queries=enabled)
    game = deepcopy(peer.table.game)
    supplied = show_previews(s, rotations, show_paths, held_rotation) if rotations else []
    calls = []
    table_id = uuid4().hex if private is not None else None
    with (
        open_private(private / f"{table_id}.jsonl")
        if private is not None
        else nullcontext() as notes
    ):
        start = monotonic()
        while peer.table.revision == rev:
            try:
                if private is None:
                    row = timed_step(s, start + 100, model=model)
                else:
                    row = thinking_step(
                        s, start + 100, model, table_id, notes, thinking_limit(variant)
                    )
            except TimeoutError:
                break
            call = summarize(row)
            if row["tool"] in ("find_path", "preview_placement") or "error" in row["result"]:
                call["result"] = row["result"]
            if private is not None:
                call.update(stop=row["stop"], thinking_chars=row["thinking_chars"])
            calls.append(call)
    event = next(iter(peer.table.record["events"][rev:]), None)
    return {
        "model": model,
        **(
            {"table_id": table_id, "thinking_limit": thinking_limit(variant)}
            if private is not None
            else {}
        ),
        "resident": resident_model(model),
        "seed": seed,
        "rev": rev,
        "seat": seat,
        "role": role,
        "path_queries": enabled,
        **({"held_rotation": held_rotation} if held_rotation else {}),
        **({"receipt_cue": True} if cue else {}),
        **(
            {"rotations": list(rotations), "show_paths": show_paths, "supplied": supplied}
            if rotations
            else {}
        ),
        "seconds": round(monotonic() - start, 2),
        "calls": calls,
        "event": event,
        "geometry": build_options(game, event)[0]
        if event and not event.get("timeout")
        else "no submitted placement",
    }


def schedule(variant):
    new_seed = transfer()[0]
    for index, case in enumerate(panel()):
        seed, _, _, _, role = case
        if variant == "clock-probe":
            if (seed, role) in ((760801, "blue"), (760806, "blue"), (763004, "red")):
                yield case, True, (), False
        elif variant == "ordinary":
            for enabled in (True, False) if index % 2 else (False, True):
                yield case, enabled, (), False
        elif variant == "cue":
            if seed in (760801, 760806, new_seed):
                yield case, True, (), False
        elif seed == new_seed:
            for order, rotations in enumerate(((0, 1), (1, 0))):
                show_first = (order + int(role == "blue")) % 2
                options = (True,) if variant == "turned" else (bool(show_first), not show_first)
                for show in options:
                    yield case, True, rotations, show


def audit_floors():
    seen = set()
    total = routes = 0
    for seed, record, rev, seat, _ in panel():
        if seed in seen:
            continue
        seen.add(seed)
        g = replay({**record, "events": record["events"][:rev]})
        state = g.view(seat)
        for face, rotation, at in product(
            sorted(set(state["hand"])), range(4), frontier(g.board, g.goal)
        ):
            overlay = (at, rotate(face, rotation))
            floor = {**g.board, at: overlay[1]}
            receipt = find_path(state, {"preview_id": "test"}, {"test": overlay})
            reference = next((n for p, n, _ in reachable(floor, g.marker) if p == g.goal), None)
            assert receipt["steps"] == reference
            path = [(p["x"], p["y"]) for p in receipt["path"]]
            if reference is not None:
                assert path[0] == g.marker and path[-1] == g.goal and len(path) == reference + 1
                assert all(b in moves(floor, a) for a, b in pairwise(path))
                routes += 1
            else:
                assert path == []
            total += 1
    print(f"Verified {total} placements on {len(seen)} floors, including {routes} paths to EXIT.")


def verify_queries(row, state):
    previews = {}
    for call in [*row.get("supplied", []), *row["calls"]]:
        result = call.get("result", {})
        if call["tool"] == "preview_placement" and "preview_id" in result:
            assert row["path_queries"]
            key = result["preview_id"]
            assert key not in previews
            previews[key] = (
                (result["at"]["x"], result["at"]["y"]),
                rotate(result["face"], result["rotation"]),
            )
        if call["tool"] == "find_path" and "error" not in result:
            assert row["path_queries"] and find_path(state, call["arguments"], previews) == result


def verify(rows, variant, export=None, model=SMALL, thinking=False):
    if export:
        export.mkdir(parents=True, exist_ok=True)
    if variant == "ordinary":
        audit_floors()
    trials = list(schedule(variant))
    assert len(rows) == len(trials)
    for row, (case, enabled, rotations, show) in zip(rows, trials, strict=True):
        seed, record, rev, seat, role = case
        assert row.get("model", SMALL) == model
        assert row.get("thinking_limit", 0) == (thinking_limit(variant) if thinking else 0)
        if thinking:
            assert row["table_id"]
            assert all(c["thinking_chars"] >= 0 and c["stop"] for c in row["calls"])
        if "resident" in row:
            assert row["resident"]["context_length"] == 16384
        assert row.get("held_rotation", 0) == int(variant == "turned")
        assert row.get("receipt_cue", False) == (variant == "cue")
        assert (row["seed"], row["role"], row["path_queries"]) == (seed, role, enabled)
        assert tuple(row.get("rotations", ())) == rotations and row.get("show_paths", False) == show
        prefix = {**record, "events": record["events"][:rev]}
        if thinking:
            prefix["table_id"] = row["table_id"]
        game = replay(prefix)
        assert row["rev"] == rev and row["seat"] == seat and game.roles[seat] == role
        verify_queries(row, game.view(seat))
        event = row["event"]
        if event or export:
            played = {**prefix, "events": prefix["events"] + ([event] if event else [])}
            replay(played)
            if export:
                arm = (
                    ("paths" if enabled else "ordinary")
                    if not rotations
                    else f"order{rotations[0]}-receipts{int(show)}"
                )
                (export / f"{variant}-{seed}-{role}-{arm}.json").write_text(
                    json.dumps(played, indent=2) + "\n"
                )
        geometry = (
            build_options(game, event)[0]
            if event and not event.get("timeout")
            else "no submitted placement"
        )
        assert geometry == row["geometry"]
        if rotations:
            assert row["supplied"][-1]["tool"] == "orient_tile"
            assert row["supplied"][-1]["arguments"]["rotation"] == int(variant == "turned")
            paths = [c["result"]["steps"] for c in row["supplied"] if c["tool"] == "find_path"]
            assert paths == ([2 if r == 0 else None for r in rotations] if show else [])
        queries = [
            c for c in row["calls"] if c["tool"] == "find_path" and "error" not in c["result"]
        ]
        print(
            seed,
            role,
            enabled,
            rotations,
            show,
            geometry,
            geometry == TARGET[role],
            len(queries),
            sum("preview_id" in c["arguments"] for c in queries),
            row["seconds"],
            after_stay(game, event) if event and not event.get("timeout") else None,
        )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("--verify", action="store_true")
    cli.add_argument("--model", choices=[SMALL, MODELS["9b"], MODELS["base"]], default=SMALL)
    choices = cli.add_mutually_exclusive_group()
    cli.set_defaults(variant="ordinary")
    for name, help_text in (
        ("turned", "supply both paths and leave the hand in rotation one"),
        ("clock-probe", "three 27B tool-enabled decisions with an 8192-token cap"),
        ("cue", "include a callable path example in each ordinary preview receipt"),
        ("evidence", "compare two scripted previews with and without path receipts"),
    ):
        choices.add_argument(
            "--" + name, action="store_const", const=name, dest="variant", help=help_text
        )
    cli.add_argument(
        "--export", type=Path, help="with --verify, export the prefix through each submitted build"
    )
    cli.add_argument(
        "--think",
        action="store_true",
        help="enable thinking on each authored inference (normally 1024 generated tokens)",
    )
    cli.add_argument(
        "--private", type=Path, help="local directory for per-decision private thinking sidecars"
    )
    args = cli.parse_args()
    if args.variant == "clock-probe" and (not args.think or args.model != MODELS["base"]):
        cli.error("--clock-probe requires the base 27B model with --think")
    if bool(args.private) != (args.think and not args.verify):
        cli.error("--private is required only when running with --think")
    if args.private:
        args.private.mkdir(mode=0o700, parents=True, exist_ok=True)
    if args.export and not args.verify:
        cli.error("--export requires --verify")
    if args.verify:
        verify(
            [json.loads(line) for line in args.output.read_text().splitlines()],
            args.variant,
            args.export,
            args.model,
            args.think,
        )
    else:
        with args.output.open("x") as out:
            warm_model(args.model, 16384)
            for case, enabled, rotations, show in schedule(args.variant):
                row = trial(case, enabled, rotations, show, args.variant, args.model, args.private)
                print(json.dumps(row), file=out, flush=True)
                print(row["seed"], row["role"], enabled, row["geometry"], flush=True)
