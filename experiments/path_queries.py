"""Matched placement decisions with optional exact-floor BFS queries."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic

from experiments.current_social_forks import replay_seat
from experiments.current_social_report import build_options
from experiments.free_preview import after_stay, cases, eligible_red_floor
from experiments.long_social import setup_for
from experiments.offsets import play_out
from experiments.preview_commit import TARGET, floors, scripted, summarize, timed_step
from footsteps.board import rotate
from footsteps.path_query import find_path
from footsteps.record import new_record, replay, starting_game
from footsteps.session import Session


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


def show_previews(s, rotations, show_paths):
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
    supply("orient_tile", piece=piece, rotation=0)
    return calls


def trial(case, enabled, rotations=(), show_paths=False):
    seed, record, rev, seat, role = case
    peer = replay_seat(record, seed, rev, "place", seat)
    s = Session(peer, sleep=peer.expire, context=16384, path_queries=enabled)
    game = deepcopy(peer.table.game)
    supplied = show_previews(s, rotations, show_paths) if rotations else []
    calls = []
    start = monotonic()
    while peer.table.revision == rev:
        try:
            row = timed_step(s, start + 100)
        except TimeoutError:
            break
        call = summarize(row)
        if row["tool"] in ("find_path", "preview_placement") or "error" in row["result"]:
            call["result"] = row["result"]
        calls.append(call)
    event = next(iter(peer.table.record["events"][rev:]), None)
    return {
        "seed": seed,
        "rev": rev,
        "seat": seat,
        "role": role,
        "path_queries": enabled,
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


def schedule(evidence):
    if evidence:
        new_seed = transfer()[0]
        for case in panel():
            if case[0] == new_seed:
                for index, rotations in enumerate(((0, 1), (1, 0))):
                    for show in (
                        (True, False) if (index + int(case[4] == "blue")) % 2 else (False, True)
                    ):
                        yield case, True, rotations, show
    else:
        for index, case in enumerate(panel()):
            for enabled in (True, False) if index % 2 else (False, True):
                yield case, enabled, (), False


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


def verify(rows, evidence):
    trials = list(schedule(evidence))
    assert len(rows) == len(trials)
    for row, (case, enabled, rotations, show) in zip(rows, trials, strict=True):
        seed, record, rev, seat, role = case
        assert (row["seed"], row["role"], row["path_queries"]) == (seed, role, enabled)
        assert tuple(row.get("rotations", ())) == rotations and row.get("show_paths", False) == show
        prefix = {**record, "events": record["events"][:rev]}
        game = replay(prefix)
        assert row["rev"] == rev and row["seat"] == seat and game.roles[seat] == role
        verify_queries(row, game.view(seat))
        event = row["event"]
        if event:
            replay({**prefix, "events": [*prefix["events"], event]})
        geometry = (
            build_options(game, event)[0]
            if event and not event.get("timeout")
            else "no submitted placement"
        )
        assert geometry == row["geometry"]
        if rotations:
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
    cli.add_argument(
        "--evidence",
        action="store_true",
        help="compare two scripted previews with and without path receipts",
    )
    args = cli.parse_args()
    if args.verify:
        verify([json.loads(line) for line in args.output.read_text().splitlines()], args.evidence)
    else:
        with args.output.open("x") as out:
            for case, enabled, rotations, show in schedule(args.evidence):
                row = trial(case, enabled, rotations, show)
                print(json.dumps(row), file=out, flush=True)
                print(row["seed"], row["role"], enabled, row["geometry"], flush=True)
