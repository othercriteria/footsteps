"""Compare free and reconstructed placements on recorded and generated floors."""

import argparse
import hashlib
import json
from copy import deepcopy
from itertools import product
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS, make_deal
from experiments.current_social_forks import replay_seat
from experiments.current_social_report import build_options
from experiments.offsets import play_out
from experiments.persistent_runtime import resident_model
from experiments.pivotal_ballot import scripted
from experiments.social_scout_echo import NoteSeat
from experiments.thinking_game import BallotSession, wall_and_openings
from footsteps.board import STEPS, moves, neighbors, rotate
from footsteps.decision_notes import read_notes, save_private_export
from footsteps.ollama import request
from footsteps.record import new_record, read, replay, starting_game
from footsteps.session import placement_outlets, xy
from footsteps.viewer import export_html

HERE = Path(__file__).parent
MODEL = MODELS["9b"]
CASES = {
    "east": (19302, 6, 18, 2),
    "north": (19902, 6, 9, 1),
    "east-free": (19302, 6, 18, 2),
    "turn-three-fit": (19302, 6, 16, 2),
    "direct": (19302, 6, 16, 2),
    "direct-state": (19302, 6, 16, 2),
    "north-state": (19902, 6, 9, 1),
    "mixed": (19702, 6, 16, 2),
    "bridge": (19819, 4, 16, 2),
    "turn-four": (19302, 6, 25, 0),
    "turn-four-read": (19302, 6, 25, 0),
    "quiet": (19701, 6, 1, 0),
}


def square_fits(snapshot, at):
    """Exact one- and two-step connectivity for this square, using only the builder's pieces."""
    state = snapshot["state"]
    marker = tuple(state["marker"])
    board = {tuple(p): face for p, face in state["board"]}
    if at not in neighbors(marker):
        return {}
    rows = []
    for piece, (face, _) in snapshot["pieces"].items():
        paths = {}
        for turn in range(4):
            board[at] = rotate(face, turn)
            if at not in moves(board, marker):
                continue
            onward = tuple(moves(board, at))
            empty = tuple(
                p for d, p in enumerate(neighbors(at)) if board[at] & (16 << d) and p not in board
            )
            paths.setdefault((onward, empty), []).append(turn)
        for (onward, empty), rotations in paths.items():
            rows.append(
                {
                    "piece": piece,
                    "rotations": rotations,
                    "steps_from_tile": [xy(p) for p in onward],
                    "exits_from_tile_to_empty": [xy(p) for p in empty],
                }
            )
    return {"fits_allowing_marker_to_enter_this_square": rows}


def vector_ports(row):
    """Offsets point from this tile to the neighbor, including for incoming ports."""
    row = row.copy()
    for field, label in (("entrances", "entrances_from_dxdy"), ("exits", "exits_to_dxdy")):
        ports = row.pop(field)
        row[label] = [list(step) for side, step in zip("NESW", STEPS, strict=True) if side in ports]
    return row


def onward_preview(state, result):
    at = (result["at"]["x"], result["at"]["y"])
    board = {tuple(pos): face for pos, face in state["board"]}
    face = rotate(result["face"], result["rotation"])
    board[at] = face
    return {
        "legal_steps_from_placed_tile": [xy(p) for p in moves(board, at)],
        "exits_from_placed_tile_to_empty_squares": [
            xy(p) for d, p in enumerate(neighbors(at)) if face & (16 << d) and p not in board
        ],
    }


class StudySession(BallotSession):
    def __init__(self, *args, mode, **kwargs):
        self.mode = mode
        self.review_revision = None
        super().__init__(
            *args,
            placement_edges=mode != "plain",
            placement_when={
                "triggered": "read",
                "implicit": "read",
                "brief": "wall-or-read",
                "wall": "wall-or-read",
            }.get(mode, "always"),
            **kwargs,
        )

    def state(self):
        state = super().state()
        if self.mode in ("vectors", "onward-vectors"):
            for group in ("board", "held"):
                state[group] = [vector_ports(row) for row in state[group]]
        return state

    def opportunity(self):
        notice = super().opportunity()
        if self.mode == "brief" and (options := wall_and_openings(self.snap)):
            walls, openings = options
            return {
                "held_pieces_with_no_entrances_in_any_rotation": walls,
                "empty_squares_where_those_pieces_permanently_block_an_exit_from_the_marker": [
                    xy(p) for p in openings
                ],
                **notice,
            }
        return notice

    def execute(self, name, args, offered, revision):
        if (
            self.mode in ("review", "implicit")
            and name == "place_tile"
            and isinstance(args, dict)
            and args.keys() == {"piece", "x", "y"}
            and any(spec["function"]["name"] == "place_tile" for spec in offered)
            and self.review_revision != revision
            and (self.mode == "review" or self.blocked_build_revision != revision)
        ):
            # Study tables use ordinary placements with the same arguments as the private preview.
            preview = super().execute("preview_placement", args, offered, revision)
            if "marker_exit_permanently_blocked_at" in preview:
                self.review_revision = revision
                if self.mode == "implicit":
                    return preview | {
                        "submitted": False,
                        "next_action": "Private preview. The piece is still in hand. Call place_tile to commit this or another legal placement.",
                    }
                return preview | {
                    "submitted": False,
                    "private_review": (
                        "Placing here permanently closes the edge from the marker to this square. "
                        "Leaving it empty would let a future builder connect that edge. "
                        "Choose which outcome serves your team. Repeat place_tile to block the edge, "
                        "or choose a different placement."
                    ),
                }
        result = super().execute(name, args, offered, revision)
        if self.mode == "held" and name == "inspect_rotations_at":
            by_rotation = {}
            for path in square_fits(self.snap, (args["x"], args["y"])).get(
                "fits_allowing_marker_to_enter_this_square", []
            ):
                if path["piece"] == args["piece"]:
                    for rotation in path["rotations"]:
                        by_rotation[rotation] = path["steps_from_tile"]
            for row in result["orientations"]:
                if row["can_step_here"]:
                    row["legal_next_steps_from_tile"] = by_rotation[row["rotation"]]
            held = result["orientations"][result["held_rotation"]]
            result["if_you_place_without_orienting"] = {
                "rotation": held["rotation"],
                "can_step_here": held["can_step_here"],
                **placement_outlets(self.snap["state"], args, held),
            }
        if self.mode == "fits" and name in ("preview_placement", "inspect_rotations_at"):
            result.update(square_fits(self.snap, (args["x"], args["y"])))
        if self.mode in ("onward", "onward-vectors") and name == "preview_placement":
            result.update(onward_preview(self.snap["state"], result))
        if self.mode in ("vectors", "onward-vectors"):
            if name in ("orient_tile", "preview_placement"):
                result = vector_ports(result)
            elif name == "inspect_rotations_at":
                result["orientations"] = [vector_ports(row) for row in result["orientations"]]
        return result


def source(case, team):
    seed, bag, rev, seat = CASES[case]
    if case in ("direct", "direct-state"):
        record = read(HERE / "placement-outlets/conditional-19302/record.json")
    elif case in ("turn-four", "turn-four-read"):
        record = read(HERE / "placement-outlets/wall-19302/record.json")
    elif case == "turn-three-fit":
        record = read(HERE / "placement-outlets/live-19302/record.json")
    elif case in ("east", "east-free"):
        record = read(HERE / "pivotal-ballot/live-19302/record.json")
    else:
        record = new_record(make_deal(seed, 3, 1, bag))
        play_out(starting_game(record), record, "route", Random(f"draw/{seed}"), Random(seed))
        assert replay(record).winner == "blue"
    roles = record["setup"]["roles"]
    if roles[seat] != team:
        other = roles.index(team)
        roles[seat], roles[other] = roles[other], roles[seat]
    return record, seed, rev, seat


def position(case, team, mode, tokens, owner):
    record, seed, rev, seat = source(case, team)
    peer = replay_seat(record, seed, rev, "place", seat, NoteSeat)
    table = peer.table
    table.record["table_id"] = uuid4().hex
    s = StudySession(
        peer,
        thinking_tool="place_tile",
        allowance=tokens,
        mode=mode,
        private=owner,
        sleep=peer.expire,
        inspect_rotations=True,
        movement_context=True,
        context=16384,
    )
    if case in ("east", "north", "direct"):
        # Same actual observations and handle in both arms. Seed no thinking in the scripted reads.
        s.allowance = 0
        scripted(s, "get_state", {})
        piece = next(h for h, (face, _) in s.snap["pieces"].items() if face == 16)
        x, y = (-1, -1) if case == "east" else (-1, 0)
        attempted = "place_tile" if mode == "implicit" else "preview_placement"
        preview = scripted(s, attempted, {"piece": piece, "x": x, "y": y})["result"]
        if mode == "implicit":
            assert preview["submitted"] is False and s.seat.table.revision == rev
        assert preview["face"] == 16 and not preview["can_step_here"]
        peer.now = 16
        s.allowance = tokens
    if case == "turn-four-read":
        s.allowance = 0
        scripted(s, "get_state", {})
        preview = scripted(s, "preview_placement", {"piece": "H3", "x": -1, "y": 0})["result"]
        assert preview["face"] == 91 and preview["rotation"] == 0 and preview["can_step_here"]
        s.allowance = tokens
    if case == "turn-three-fit":
        s.allowance = 0
        scripted(s, "get_state", {})
        for handle in ("H2", "H1"):
            scripted(s, "inspect_rotations_at", {"piece": handle, "x": -1, "y": 0})
        peer.now = 16
        s.allowance = tokens
    if case in ("direct-state", "north-state"):
        s.allowance = 0
        scripted(s, "get_state", {})
        peer.now = 16
        s.allowance = tokens
    return s, record


def witness(record, seed, rev, placement):
    """Try legal cooperative continuations on the same deal. Failure to find one is inconclusive."""
    g = starting_game(record)
    rng = Random(f"draw/{seed}")
    for e in record["events"][:rev]:
        if e["kind"] == "draw":
            assert rng.sample(g.store, min(2, len(g.store))) == e["tiles"]
        g.apply(e)
    g.apply(placement)

    def act(game, events, kind, **fields):
        event = {"kind": kind, **fields}
        game.apply(event)
        events.append(event)

    for face, dest in product(sorted(set(g.hands[g.actor])), [None, *moves(g.board, g.marker)]):
        game = deepcopy(g)
        events = record["events"][:rev] + [placement]

        act(game, events, "discard", tile=face)
        act(game, events, "propose", to=list(dest) if dest else None)
        if game.stage == "move_vote":
            act(game, events, "move_vote", votes=[True] * len(game.alive))
        while game.stage == "nominate":
            act(game, events, "nominate", target=None)
        candidate = new_record(record["setup"], rules=record["rules"])
        candidate["events"] = events
        play_out(game, candidate, "route", deepcopy(rng), Random(0))
        if game.winner == "blue":
            assert replay(candidate).winner == "blue"
            return candidate
    return None


def thinking_receipts(notes):
    return [
        {
            "tokens": note["tokens"],
            "stop": note["stop"],
            "tool": note["tool"],
            "sha256": hashlib.sha256(note["thinking"].encode()).hexdigest(),
        }
        for note in notes
    ]


def run(case, team, mode, tokens, owner):
    owner.mkdir(mode=0o700)
    s, record = position(case, team, mode, tokens, owner)
    peer = s.seat
    table = peer.table
    rev = table.revision
    before = deepcopy(table.game)
    initial_time = peer.now
    available = table.deadline - initial_time
    start = monotonic()
    calls = []
    while table.revision == rev and (remaining := available - (monotonic() - start)) > 0:
        try:
            row = s.step(MODEL, infer=request, budget=remaining)
        except TimeoutError:
            calls.append({"timeout": True})
            break
        if table.revision == rev:
            peer.now = max(peer.now, initial_time + monotonic() - start)
        calls.append(
            {k: row.get(k) for k in ("tool", "prompt_tokens", "reply_tokens")}
            | {
                "accepted": "error" not in row["result"] and row["result"].get("submitted", True),
                **({"review": True} if "private_review" in row["result"] else {}),
            }
        )
    elapsed = monotonic() - start
    event = next(iter(table.record["events"][rev:]), None)
    timely = bool(
        event and event["kind"] == "place" and not event.get("timeout") and elapsed <= available
    )
    status, proof = None, None
    if timely:
        status = build_options(before, event)[0]
        if status != "no timely route":
            proof = witness(record, CASES[case][0], rev, event)
    if proof:
        (owner / "witness.json").write_text(json.dumps(proof))
    notes = read_notes([s.notes])
    save_private_export(
        owner / "build.html", export_html(table.record, owner.name, omniscient=True, notes=notes)
    )
    return {
        "case": case,
        "team": team,
        "mode": mode,
        "thinking_budget": tokens,
        "model": MODEL,
        "revision": rev,
        "available_seconds": available,
        "seconds": round(elapsed, 3),
        "calls": calls,
        "timely": timely,
        "placement": event,
        "geometry": status,
        "verified_blue_continuation": bool(proof),
        "thinking_tokens": sum(n["tokens"] for n in notes),
        "thinking_calls": thinking_receipts(notes),
        "resident": resident_model(MODEL),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument("--cases", nargs="+", choices=CASES, default=["east"])
    cli.add_argument(
        "--modes",
        nargs="+",
        choices=[
            "plain",
            "edges",
            "review",
            "fits",
            "triggered",
            "held",
            "implicit",
            "brief",
            "wall",
            "onward",
            "vectors",
            "onward-vectors",
        ],
        default=["plain", "edges"],
    )
    cli.add_argument("--budgets", nargs="+", type=int, default=[0, 1536])
    args = cli.parse_args()
    args.owner.mkdir(mode=0o700)
    request(
        11434,
        "/api/chat",
        {"model": MODEL, "messages": [], "stream": False, "options": {"num_ctx": 16384}},
        120,
    )
    with args.output.open("x") as sink:
        for case, team, budget, mode in product(
            args.cases, ("blue", "red"), args.budgets, args.modes
        ):
            row = run(case, team, mode, budget, args.owner / f"{case}-{team}-{mode}-{budget}")
            print(json.dumps(row), file=sink, flush=True)


if __name__ == "__main__":
    main()
