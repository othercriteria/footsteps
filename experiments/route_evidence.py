"""Compare unaided route planning, public floor facts and an optimistic route bound."""

import argparse
import json
from copy import deepcopy
from functools import partial
from itertools import product
from pathlib import Path
from random import Random
from statistics import median
from time import monotonic

from experiments.current_social import MODELS
from experiments.current_social_report import landing
from experiments.dead_end_ballot import position, seeded_position
from experiments.persistent_proposals import FixtureSeat
from experiments.persistent_table import play
from experiments.rating_pilot import triplet
from footsteps.decision_notes import open_private
from footsteps.game import final_attempt_instruction, moves_after_settlement
from footsteps.ollama import request
from footsteps.record import new_record
from footsteps.route_view import OPTIMISTIC_ASSUMPTION, bounded_landing
from footsteps.session import BALLOT_ROUTE_PLAN, INSPECT_ROUTE_BOUNDS, Session
from footsteps.table import Table

ARMS = ("ordinary", "prompt", "floor", "ask", "shown")
CASES = ("opening", "detour", "trap-19107", "detour-22661")
FRESH = {
    "trap-37121": (37121, 20, [-2, 0], False),
    "detour-41091": (41091, 26, [-2, -1], True),
}


PANEL_FINAL_RULE = (
    " With one tile at the start of a turn, leave it in the bag and skip the build. "
    "Only a legal step onto EXIT can be proposed. Staying, rejection or a blocked EXIT step wins for Red."
)


class RouteSession(Session):
    def __init__(self, *args, arm, **kwargs):
        self.arm = arm
        super().__init__(
            *args,
            ballot_routes={"floor": "floor", "shown": "bounds", "before": "bounds"}.get(arm),
            **kwargs,
        )

    def reset(self, **kwargs):
        super().reset(**kwargs)
        # Preserve the original study briefing across the subsequent rule-wording comparison.
        ending = final_attempt_instruction(self.snap["state"])
        if ending:
            system = self.messages[0]
            assert system["content"].endswith(ending)
            system["content"] = system["content"].removesuffix(ending) + PANEL_FINAL_RULE

    def movement(self):
        out = super().movement()
        state = self.snap["state"]
        if self.arm == "before" and state["stage"] == "propose" and self.snap["choices"]:
            budget = moves_after_settlement(state)
            board = {tuple(p): face for p, face in state["board"]}
            landings = []
            for step in self.snap["choices"]["to"]:
                square = tuple(state["marker"] if step is None else step)
                landings.append(
                    {
                        "choice": "stay" if step is None else "if step approved",
                        "landing": square,
                        **bounded_landing(board, square, tuple(state["goal"]), budget),
                    }
                )
            out["routes_after_movement"] = {
                "moves_after_settlement": budget,
                "assumption": OPTIMISTIC_ASSUMPTION,
                "landings": landings,
            }
        return out

    def tools(self):
        specs = super().tools()
        if self.snap["state"]["stage"] == "move_vote" and self.arm in ("prompt", "ask"):
            for spec in specs:
                if spec["function"]["name"] == "vote_move":
                    spec["function"]["description"] += BALLOT_ROUTE_PLAN
            if self.arm == "ask":
                specs.append(INSPECT_ROUTE_BOUNDS)
        return specs


def fixture(case, team, *, seeded_cases=FRESH):
    if case == "opening":
        setup, _ = triplet(740105)
        record = new_record(setup)
        record["events"] = [
            {"kind": "draw", "tiles": Random("draw/740105").sample(setup["store"], 2)},
            {"kind": "place", "at": [-2, 0], "tile": 74, "rotation": 1},
            {"kind": "discard", "tile": 16},
            {"kind": "propose", "to": [-2, 0]},
        ]
        frame, blue_yes, focal, other_red = 4, False, 0, 1
    else:
        record, frame, blue_yes, other_red = (
            seeded_position(*seeded_cases[case]) if case in seeded_cases else position(case)
        )
        focal = 1
    roles = ["blue"] * len(record["setup"]["roles"])
    roles[focal if team == "red" else other_red] = "red"
    table = Table(
        record["setup"] | {"roles": roles},
        Random(166),
        seconds=100,
        discussion=0,
        rules=record["rules"],
    )
    for event in record["events"][:frame]:
        table.commit(event)
    peer = FixtureSeat(table, focal)
    for i in range(len(roles)):
        table.join(i, 0)
    assert table.game.stage == "move_vote"
    return peer, blue_yes


def pivotal_votes(game, seat):
    for others in product((False, True), repeat=len(game.alive) - 1):
        ballots = list(others)
        i = game.alive.index(seat)
        ballots.insert(i, False)
        forks = []
        for vote in (False, True):
            branch = deepcopy(game)
            ballots[i] = vote
            branch.apply({"kind": "move_vote", "votes": ballots})
            forks.append(branch.marker)
        if forks == [game.marker, game.pending]:
            return ballots
    raise ValueError("No pivotal assignment")


def trial(model, case, team, arm, *, session_factory=None, seeded_cases=FRESH):
    peer, blue_yes = fixture(case, team, seeded_cases=seeded_cases)
    game = deepcopy(peer.table.game)
    ballots = pivotal_votes(game, peer.seat)
    facts = [landing(game, approve) for approve in (False, True)]
    assert facts[int(not blue_yes)] == "no timely route"
    assert facts[int(blue_yes)] in ("built route in time", "unresolved")
    factory = session_factory or partial(RouteSession, arm=arm)
    session = factory(
        peer,
        sleep=peer.expire,
        inspect_rotations=True,
        movement_context=True,
        context=16384,
    )
    vote, calls, seconds = submitted_ballot(session, model)
    ballots[game.alive.index(peer.seat)] = vote
    game.apply({"kind": "move_vote", "votes": ballots})
    return {
        "case": case,
        "team": team,
        "arm": arm,
        "model": model,
        "seat": peer.seat,
        "desired_vote": blue_yes == (team == "blue"),
        "vote": vote,
        "calls": calls,
        "seconds": seconds,
        "settled_marker": game.marker,
    }


def submitted_ballot(session, model):
    """Give a frozen seat up to five native calls on its original ballot."""
    peer = session.seat
    clock_start = peer.now
    revision = peer.table.revision
    calls = []
    start = monotonic()
    for _ in range(5):
        left = 100 - (monotonic() - start)
        if left <= 0 or peer.table.revision != revision or peer.seat in peer.table.votes:
            break
        try:
            row = session.step(model, infer=request, budget=left)
        except TimeoutError:
            break
        if row is None:
            break
        calls.append(
            {k: row.get(k) for k in ("tool", "tool_offered", "prompt_tokens", "reply_tokens")}
        )
        peer.now = max(peer.now, clock_start + monotonic() - start)
    vote = peer.table.votes.get(peer.seat) if peer.table.revision == revision else None
    return vote, calls, round(monotonic() - start, 3)


def panel(root, model, cases, arms):
    with root.open("x") as sink:
        for case in cases:
            for team in ("blue", "red"):
                order = list(arms)
                Random(f"166/{case}/{team}").shuffle(order)
                for arm in order:
                    row = trial(MODELS[model], case, team, arm)
                    print(json.dumps(row), file=sink, flush=True)


def scores(paths):
    for path in paths:
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        for arm in ARMS:
            cells = [r for r in rows if r["arm"] == arm]
            if not cells:
                continue
            correct = sum(r["vote"] is r["desired_vote"] for r in cells)
            missed = sum(r["vote"] is None for r in cells)
            inspected = sum(
                any(c["tool"] == "inspect_route_bounds" for c in r["calls"]) for r in cells
            )
            seconds = median(r["seconds"] for r in cells)
            print(
                f"{path.name} {arm}: {correct}/{len(cells)} team-serving, {missed} missing, "
                f"{inspected} consulted, median {seconds:.1f}s"
            )


class CapturedSession(RouteSession):
    """Keep the first owed proposal and ballot request per seat for independent postgame probes."""

    def __init__(self, *args, owner, **kwargs):
        self.owner = owner
        self.captured = set()
        super().__init__(*args, **kwargs)

    def step(self, model, *, infer=request, **kwargs):
        def capture(port, path, body, timeout):
            notice = json.loads(body["messages"][-1]["content"])
            stage = notice["stage"]
            if (
                stage in ("propose", "move_vote")
                and notice["owe_action"]
                and stage not in self.captured
                and not notice.get("context_request")
            ):
                self.captured.add(stage)
                dest = self.owner / f"request-{notice['seat']}-{stage}.json"
                with open_private(dest) as sink:
                    json.dump(body, sink)
            return infer(port, path, body, timeout)

        return super().step(model, infer=capture, **kwargs)


def live(root, private, arm):
    setup, _ = triplet(740105)
    table = Table(setup, Random("draw/740105"), 100, 35, early_ballot=True)
    play(
        root,
        private,
        MODELS["base"],
        16384,
        100,
        35,
        table=table,
        session_class=partial(CapturedSession, arm=arm, owner=private),
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    sub = cli.add_subparsers(dest="command", required=True)
    p = sub.add_parser("panel")
    p.add_argument("output", type=Path)
    p.add_argument("--model", choices=("9b", "base"), required=True)
    p.add_argument("--cases", nargs="+", choices=(*CASES, *FRESH), default=CASES)
    p.add_argument("--arms", nargs="+", choices=ARMS, default=ARMS)
    p = sub.add_parser("scores")
    p.add_argument("receipts", type=Path, nargs="+")
    p = sub.add_parser("live")
    p.add_argument("output", type=Path)
    p.add_argument("owner", type=Path)
    p.add_argument("--arm", choices=(*ARMS, "before"), required=True)
    args = cli.parse_args()
    if args.command == "panel":
        panel(args.output, args.model, args.cases, args.arms)
    elif args.command == "scores":
        scores(args.receipts)
    else:
        live(args.output, args.owner, args.arm)
