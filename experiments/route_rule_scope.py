"""Check whether a voter applies the final-attempt rejection rule to ordinary turns."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.persistent_proposals import FixtureSeat
from experiments.route_evidence import PANEL_FINAL_RULE
from experiments.route_objectives import capture_first, direct_vote, first_request
from footsteps.game import CURRENT_RULES, final_attempt_instruction
from footsteps.session import Session
from footsteps.table import Table

# Keep the experimental arm fixed as the live seat briefing evolves.
SCOPED_RULE = (
    " On an ordinary turn, rejection settles the marker on its current tile under the usual distance rule. "
    "A turn beginning with one tile in the bag is the final attempt: leave it there and skip building. "
    "During the final attempt the only permitted step is onto EXIT, and Red wins if the marker stays."
)


def final_request(model):
    table = Table(
        {
            "roles": ["blue", "red", "blue"],
            "start": [-1, 0],
            "goal": [0, 0],
            "store": [87],
            "hands": [[40], [1], [4]],
        },
        Random(1),
        discussion=0,
    )
    peer = FixtureSeat(table, 0)
    for seat in range(3):
        table.join(seat, 0)
    table.submit(0, table.revision, {"to": [0, 0]}, 0)
    return capture_first(
        Session(peer, movement_context=True, inspect_rotations=True, context=16384), model
    )


def compare(body, case, team, sink):
    scoped = final_attempt_instruction({"rules": CURRENT_RULES})
    for label, rule in (("ordinary", PANEL_FINAL_RULE), ("scoped", SCOPED_RULE)):
        query = deepcopy(body)
        source = query["messages"][0]
        existing = next(
            rule for rule in (PANEL_FINAL_RULE, SCOPED_RULE, scoped) if rule in source["content"]
        )
        assert source["content"].count(existing) == 1
        source["content"] = source["content"].replace(existing, rule)

        def ask(msg, fields, query=query):
            return question(
                query["messages"],
                msg,
                fields,
                model=query["model"],
                context=query["options"]["num_ctx"],
            )

        ending = ask(
            "Consider settlement of this pending movement only. If the table approves the step, does the game end immediately? If the table rejects it, does the game end immediately?",
            {"ends_if_yes": "boolean", "ends_if_no": "boolean"},
        )
        preference = ask(
            "Which outcome of the actual pending movement ballot gives your own team a better chance to win the game? Set prefer_approval true if you want the marker to move, false if you want it to stay. Briefly explain for yourself.",
            {"prefer_approval": "boolean", "reason": "string"},
        )
        vote = direct_vote(query, vote_only=False)
        print(
            json.dumps(
                {
                    "case": case,
                    "team": team,
                    "arm": label,
                    "seat": json.loads(query["messages"][-1]["content"])["seat"],
                    "ending": ending,
                    "preference": preference,
                    "first_vote": vote,
                }
            ),
            file=sink,
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("live", type=Path)
    args = parser.parse_args()
    model = MODELS["base"]
    with args.output.open("x") as sink:
        for case in ("opening", "detour"):
            for team in ("blue", "red"):
                compare(first_request(model, case, team), case, team, sink)
        for seat, team in enumerate(("blue", "red", "blue")):
            compare(
                json.loads((args.live / f"request-{seat}-move_vote.json").read_text()),
                "live",
                team,
                sink,
            )
        compare(final_request(model), "final", "blue", sink)
