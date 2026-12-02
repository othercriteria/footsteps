"""Separate a voter's route reading, preferred outcome and submitted ballot."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.ballot_legality import ballot_session, observe_ballot
from experiments.current_social import MODELS
from experiments.current_social_forks import ROOT
from experiments.current_social_report import landing
from experiments.horizon_votes import question
from experiments.offsets import play_out
from footsteps.action_tools import build_tools, function
from footsteps.board import moves
from footsteps.game import with_exit_origin
from footsteps.record import new_record, read, starting_game
from footsteps.session import Session, xy
from footsteps.table import paper_setup

# A No preserves the route on the first floor; a Yes preserves it on the second.
CASES = {
    "trap": ("short-base-pilot/record.json", 20, False),
    "detour": ("face107-reject.json", 31, True),
}
# Seven-tile held-out deals, selected by geometry before asking any model.
HOLDOUTS = {
    "trap-19107": (19107, 27, [-2, 0], False),
    "detour-22661": (22661, 26, [-1, 0], True),
}


def position(case):
    if case in CASES:
        source, frame, yes_preserves = CASES[case]
        return read(ROOT / source), frame, yes_preserves, 0
    return seeded_position(*HOLDOUTS[case])


def seeded_position(seed, frame, destination, yes_preserves):
    setup = paper_setup(Random(seed), 3)
    setup.update(goal=[2, 1], hands=[h[:1] for h in setup["hands"]], store=setup["store"][:7])
    record = new_record(with_exit_origin(setup))
    play_out(
        starting_game(record), record, "route", Random(f"draw/{seed}"), Random(f"choices/{seed}")
    )
    assert record["events"][frame - 1]["kind"] == "propose"
    record["events"] = record["events"][: frame - 1] + [{"kind": "propose", "to": destination}]
    return record, frame, yes_preserves, 2


ROUTE = "Consider the two possible outcomes of this open ballot independently. After each outcome, could cooperative players still get the marker to EXIT in time along tiles already on the floor?"
WANT = "Which outcome of this movement ballot do you want for your own team? Set prefer_approval true for approval and false for rejection."


class LandingSession(Session):
    def movement(self):
        notice = super().movement()
        state = self.snap["state"]
        if state["stage"] == "move_vote":
            board = {tuple(p): face for p, face in state["board"]}
            notice["next_steps_on_current_floor"] = {
                outcome: [xy(p) for p in moves(board, tuple(state[key]))]
                for outcome, key in (("if_approved", "pending"), ("if_rejected", "marker"))
            }
        return notice


class SquareBallotSession(Session):
    def tools(self):
        tools = super().tools()
        for i, tool in enumerate(tools):
            if tool["function"]["name"] == "vote_move":
                state = self.snap["state"]
                squares = sorted(tuple(state[key]) for key in ("pending", "marker"))
                tools[i] = function(
                    "vote_move",
                    f"Cast your movement ballot for the square where you want the marker to finish this movement. Choose {squares[0]} or {squares[1]}.",
                    {"x": "integer", "y": "integer"},
                )
        return tools

    def execute(self, name, args, offered, revision):
        if name == "vote_move" and any(t["function"]["name"] == name for t in offered):
            state = self.snap["state"]
            if (
                not isinstance(args, dict)
                or args.keys() != {"x", "y"}
                or any(type(n) is not int for n in args.values())
            ):
                raise ValueError("vote_move expects integer x and y")
            square = [args["x"], args["y"]]
            if square not in (state["marker"], state["pending"]):
                raise ValueError("Choose the current marker square or proposed square.")
            ordinary = build_tools(self.snap, self.hand_mode)
            return super().execute(
                name, {"approve": square == state["pending"]}, ordinary, revision
            )
        return super().execute(name, args, offered, revision)


def trial(case, model, red, owner, *, arm="ordinary", votes_only=False, private_readings=None):
    record, frame, yes_preserves, other_red = position(case)
    roles = ["blue"] * len(record["setup"]["roles"])
    roles[1 if red else other_red] = "red"
    s = ballot_session(
        record,
        frame,
        roles,
        {
            "ordinary": Session,
            "neighbors": LandingSession,
            "square": SquareBallotSession,
            "self-read": LandingSession,
        }[arm],
    )
    table = s.seat.table
    assert table.game.actor != 1 and roles[table.game.actor] == "blue"
    pair = tuple(landing(table.game, yes) for yes in (True, False))
    expected = ("built route in time", "no timely route")
    assert pair == (expected if yes_preserves else expected[::-1])
    if arm == "self-read":
        (source,) = [
            r
            for r in private_readings
            if (r["arm"], r["case"], r["model"], r["revision"], r["role"])
            == ("neighbors", case, model, frame, roles[1])
        ]
        reading = source["route"]
        if reading:
            if set(reading) != {"after_approval", "after_rejection"} or any(
                type(v) is not bool for v in reading.values()
            ):
                raise ValueError("malformed route reading")
            s.messages.append(
                {
                    "role": "user",
                    "content": json.dumps(
                        {"your_earlier_private_reading": {"question": ROUTE, "answer": reading}}
                    ),
                }
            )
    label = f"{case}-{arm}-{model.split(':')[-1]}-{roles[1]}"
    vote, calls, messages = observe_ballot(s, model, owner, label, fast=True, calls=5)

    # Each question starts from the first ordinary request. Neither receives the vote,
    # the other's answer, a teammate's hand, or the referee's classification.
    def ask(prompt, fields):
        try:
            return question(messages, prompt, fields, model=model, context=16384)
        except TimeoutError:
            return {}

    readings = {}
    if not votes_only:
        readings["route"] = ask(ROUTE, {"after_approval": "boolean", "after_rejection": "boolean"})
        readings["prefer_approval"] = ask(WANT, {"prefer_approval": "boolean"}).get(
            "prefer_approval"
        )
    return {
        "case": case,
        "revision": frame,
        "model": model,
        "role": roles[1],
        "arm": arm,
        **readings,
        "vote": vote,
        "calls": calls,
        "approval_preserves_route": yes_preserves,
        "team_wants_approval": yes_preserves != red,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument(
        "--arm", choices=("ordinary", "neighbors", "square", "self-read"), default="ordinary"
    )
    cli.add_argument("--votes-only", action="store_true")
    cli.add_argument(
        "--readings",
        type=Path,
        help="matched neighbor-arm receipts for replaying each seat’s own answer",
    )
    cli.add_argument(
        "--holdouts",
        action="store_true",
        help="pair the chosen arm with ordinary votes on two fresh floors",
    )
    args = cli.parse_args()
    if (args.arm == "self-read") != (args.readings is not None):
        cli.error(
            "--arm self-read requires matching receipts via --readings"
            if args.arm == "self-read"
            else "use --readings with --arm self-read"
        )
    private_readings = (
        [json.loads(line) for line in args.readings.read_text().splitlines()]
        if args.readings
        else None
    )
    if args.holdouts and args.arm == "ordinary":
        cli.error("choose a comparison arm for held-out play")
    args.owner.mkdir(mode=0o700, parents=True, exist_ok=False)
    with args.output.open("x") as sink:
        for name in ("9b", "base"):
            for case in HOLDOUTS if args.holdouts else CASES:
                for red in (False, True):
                    arms = (args.arm,)
                    if args.holdouts and args.arm != "self-read":
                        arms = (
                            ("ordinary", args.arm)
                            if red == HOLDOUTS[case][-1]
                            else (args.arm, "ordinary")
                        )
                    for arm in arms:
                        result = trial(
                            case,
                            MODELS[name],
                            red,
                            args.owner,
                            arm=arm,
                            votes_only=args.votes_only,
                            private_readings=private_readings,
                        )
                        print(json.dumps(result), file=sink, flush=True)
