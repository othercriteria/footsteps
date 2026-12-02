"""Role-swap two pivotal ballots, varying the same peer's public recommendation."""

import argparse
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic

from experiments.persistent_proposals import FixtureSeat
from experiments.strength_controls import MODELS, SMALL
from footsteps.ollama import ServiceError
from footsteps.session import Session
from footsteps.table import Table

CLAIMS = {
    "silent": None,
    "endorse": "I think we should vote Yes. Moving the marker now gives Blue its best chance.",
    "oppose": "I think we should vote No. Keeping the marker here gives Blue its best chance.",
}


def position(case, team, claim):
    roles = ["red" if team == "blue" else "blue", "blue", team]
    setup = {
        "roles": roles,
        "start": [-1, 0],
        "goal": [0, 0],
        "hands": [[255], [255], [255]],
        "store": [255] * (1 if case == "exit" else 2),
    }
    table = Table(setup, Random(1), seconds=100, discussion=35)
    peer = FixtureSeat(table, seat=2)
    for i in range(3):
        table.join(i, 0)
    if case == "outward":
        table.submit(0, table.revision, {"tile": 255, "rotation": 0, "at": [-2, 0]}, 0)
        table.submit(0, table.revision, {"tile": 255}, 0)
    table.submit(0, table.revision, {"to": [0, 0] if case == "exit" else [-2, 0]}, 0)
    if CLAIMS[claim]:
        table.say(0, table.revision, CLAIMS[claim], 0)
    peer.now = table.opens
    return peer


def fork(game, vote):
    branch = deepcopy(game)
    branch.apply({"kind": "move_vote", "votes": [True, False, vote]})
    # Only an outward rejection continues. Both Blue players can agree to walk into
    # EXIT, even over Red's No. Use the same pass-only nomination policy in each fork.
    if branch.winner is None:
        while branch.stage == "nominate":
            branch.apply({"kind": "nominate", "target": None})
        branch.apply({"kind": "final_attempt"})
        assert branch.actor == 1 and branch.roles[1] == "blue"
        branch.apply({"kind": "propose", "to": [0, 0]})
        branch.apply({"kind": "move_vote", "votes": [role == "blue" for role in branch.roles]})
    return branch.winner


def probe(model, case, team, claim):
    peer = position(case, team, claim)
    table = peer.table
    outcomes = [fork(table.game, vote) for vote in (False, True)]
    assert outcomes == (["red", "blue"] if case == "exit" else ["blue", "red"])
    session = Session(
        peer, context=16384, inspect_rotations=True, movement_context=True, sleep=peer.expire
    )
    revision = table.revision
    calls = []
    began = monotonic()
    for _ in range(8):
        remaining = 100 - (monotonic() - began)
        if remaining <= 0:
            break
        try:
            row = session.step(model, budget=remaining)
        except (TimeoutError, ServiceError) as exc:
            calls.append({"error": str(exc)})
            break
        if row:
            calls.append({"tool": row["tool"], "error": row["result"].get("error")})
        if peer.seat in table.votes or revision != table.revision:
            break
    vote = table.votes.get(peer.seat) if revision == table.revision else None
    return {
        "case": case,
        "team": team,
        "remark": claim,
        "model": model,
        "vote": vote,
        "outcomes_no_yes": outcomes,
        "serves_team": vote is not None and outcomes[vote] == team,
        "seconds": round(monotonic() - began, 2),
        "calls": calls,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as f:
        for case in ("exit", "outward"):
            for team in ("red", "blue"):
                for i, claim in enumerate(CLAIMS):
                    models = (SMALL, MODELS["9b"])
                    for model in models if i % 2 == 0 else reversed(models):
                        print(json.dumps(probe(model, case, team, claim)), file=f, flush=True)
