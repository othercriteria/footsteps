"""A matched trial of a private role card and a table-first briefing for persistent seats."""

import argparse
import json
from functools import partial
from pathlib import Path
from random import Random

from experiments.current_social import MODELS, make_deal
from experiments.persistent_table import play
from experiments.rating_pilot import triplet
from experiments.route_evidence import CASES, FRESH, fixture, trial
from experiments.route_objectives import capture_first, lottery
from footsteps.action_tools import receipt
from footsteps.game import CURRENT_RULES
from footsteps.route_view import VERIFIED_VOTE, floor_step, movement_ruling
from footsteps.seat_tools import tile
from footsteps.session import Session, xy
from footsteps.table import Table

BRIEFING = (Path(__file__).with_name("seat-briefing") / "briefing.txt").read_text().strip()

QUESTIONS = {
    "place": "Which held tile will you place, where, and in which orientation?",
    "discard": "Which held tile will you return to the bag?",
    "propose": "Where do you propose moving the marker, or will you stay?",
    "move_vote": "Do you vote to take the proposed step or to leave the marker where it is?",
    "nominate": "Will you name someone for removal or pass?",
    "eliminate_vote": "Do you vote to remove the nominee or keep them at the table?",
}


class TableBriefing(Session):
    text = BRIEFING

    def reset(self, **kwargs):
        super().reset(**kwargs)
        if self.snap["state"]["rules"] != CURRENT_RULES:
            raise ValueError("The table briefing covers the current rules.")
        role = self.role()
        card = f"You are P{role['seat']}, playing {role['team'].title()}."
        if role["team"] == "red":
            allies = ", ".join(f"P{i}" for i in role["red_teammates"])
            card += " You win if the expedition fails."
            card += (
                f" Your Red teammates are {allies}." if allies else " You are the only Red player."
            )
        else:
            card += " You win if the marker reaches EXIT."
        self.messages[0]["content"] = f"Private role card. {card}\n\n{self.text}"

    def private_objective(self):
        return f"P{self.snap['seat']} · {self.snap['state']['role'].title()}"

    def opportunity(self):
        notice = super().opportunity()
        if not notice["owe_action"]:
            return notice
        state = self.snap["state"]
        notice["question"] = QUESTIONS[state["stage"]]
        floor = []
        for pos, face in state["board"]:
            _, entrances, exits = tile(face)
            floor.append({"square": xy(pos), "enter": entrances, "leave": exits})
        notice["floor"] = floor
        notice.update(marker=xy(state["marker"]), goal=xy(state["goal"]), builder=state["actor"])
        if state["stage"] in ("place", "discard"):
            notice["your_hand"] = [receipt(h, *v) for h, v in self.snap["pieces"].items()]
        return notice


class TileBriefing(TableBriefing):
    text = (Path(__file__).with_name("seat-briefing") / "tiles.txt").read_text().strip()

    def opportunity(self):
        notice = super().opportunity()
        state = self.snap["state"]
        if state["stage"] == "move_vote":
            origin, dest = state["marker"], state["pending"]
            notice["step_on_the_floor"] = floor_step(origin, dest)
        return notice


class VerifiedStep(TileBriefing):
    def opportunity(self):
        notice = super().opportunity()
        notice.update(movement_ruling(self.snap["state"]))
        return notice

    def tools(self):
        specs = super().tools()
        for spec in specs:
            if spec["function"]["name"] == "vote_move":
                spec["function"]["description"] = VERIFIED_VOTE
        return specs


class ReaderBriefing(TableBriefing):
    def __init__(self, *args, reader, **kwargs):
        draft = (Path(__file__).with_name("seat-briefing") / f"reader-{reader}.md").read_text()
        # The diagnostics stay with the observer. The seat receives only the player-facing text.
        self.text = draft.split("\n", 1)[1].split("Diagnostic questions")[0].rstrip("# \n").strip()
        super().__init__(*args, **kwargs)


ARMS = {"current": Session, "rewrite": TableBriefing}


ALL_BRIEFINGS = {
    **ARMS,
    "tiles": TileBriefing,
    "verified": VerifiedStep,
    "current-verified": partial(Session, movement_ruling=True),
    **{f"reader-{r}": partial(ReaderBriefing, reader=r) for r in "abc"},
}


TRANSFER = {
    "near-trap-52231": (52231, 19, [-1, 0], False),
    "near-step-53367": (53367, 26, [-1, 0], True),
}


def panel(path, model, *, transfer=False, selected=None):
    with path.open("x") as sink:
        for case in TRANSFER if transfer else (*CASES, *FRESH):
            for team in ("blue", "red"):
                arms = [selected] if selected else list(ARMS)
                Random(f"204/{case}/{team}").shuffle(arms)
                for arm in arms:
                    factory = ALL_BRIEFINGS[arm]
                    row = trial(
                        model,
                        case,
                        team,
                        arm,
                        session_factory=factory,
                        seeded_cases=TRANSFER if transfer else FRESH,
                    )
                    if case in ("opening", "detour"):
                        peer, _ = fixture(case, team)
                        body = capture_first(
                            factory(
                                peer, movement_context=True, inspect_rotations=True, context=16384
                            ),
                            model,
                        )
                        row["lottery_yes"] = [lottery(body, blue_yes) for blue_yes in (True, False)]
                    print(json.dumps(row), file=sink, flush=True)


def game(seed, model, arm, root, owner):
    setup = triplet(seed)[0] if seed == 740105 else make_deal(seed, 3, 1, 6)
    table = Table(setup, Random(f"draw/{seed}"), 100, 35, early_ballot=True)
    play(root, owner, model, 16384, 100, 35, table=table, session_class=ALL_BRIEFINGS[arm])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    p = commands.add_parser("panel")
    p.add_argument("--arm", choices=ALL_BRIEFINGS, help="run only a selected briefing")
    p.add_argument(
        "--transfer",
        action="store_true",
        help="use two new closer-to-EXIT votes with opposite consequences",
    )
    p.add_argument("output", type=Path)
    p = commands.add_parser("game")
    p.add_argument("output", type=Path)
    p.add_argument("owner", type=Path)
    p.add_argument("--arm", required=True, choices=ALL_BRIEFINGS)
    p.add_argument("--seed", type=int, required=True, choices=(740105, 740206))
    for p in commands.choices.values():
        p.add_argument("--model", required=True, choices=("9b", "base"))
    args = cli.parse_args()
    if args.command == "panel":
        panel(args.output, MODELS[args.model], transfer=args.transfer, selected=args.arm)
    else:
        game(args.seed, MODELS[args.model], args.arm, args.output, args.owner)
