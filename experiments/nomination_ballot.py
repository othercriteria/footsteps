"""Ask the other two 19304 voters about the observed thinking seat's nomination."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

from experiments.nomination_order import MODEL, ROOT, StudySession, act, position
from experiments.pivotal_ballot import scripted
from experiments.social_scout_echo import NoteSeat
from footsteps.decision_notes import read_notes, save_private_export
from footsteps.viewer import export_html


def run(owner):
    owner.mkdir(mode=0o700)
    s, target = position("before-hostile-build", owner)
    table = s.seat.table
    (source,) = (
        r
        for r in read_notes([ROOT / "nomination-order/baseline.jsonl"])
        if r["case"] == "before-hostile-build" and r["mode"] == "thinking"
    )
    assert source["revision"] == table.revision and source["action"]["target"] == target
    table.commit(source["action"])
    table.open_decision(0)
    table.say(s.seat.seat, table.revision, source["remark"], 0)
    votes = {s.seat.seat: source["own_vote"]}
    calls = {}
    for seat in table.game.alive:
        if seat == s.seat.seat:
            continue
        # Each listener hears precisely the original accusation. No pending tally is shared.
        fork = deepcopy(table)
        peer = NoteSeat(fork, seat)
        peer.now = fork.opens
        listener = StudySession(
            peer,
            interface="baseline",
            allowance=0,
            private=owner,
            sleep=peer.expire,
            inspect_rotations=True,
            movement_context=True,
            context=16384,
        )
        scripted(listener, "history", {"turn": table.game.turn, "limit": 20})
        calls[seat] = act(listener)
        votes[seat] = fork.votes.get(seat)
    ballot = {"kind": "eliminate_vote", "votes": [votes[i] for i in table.game.alive]}
    table.commit(ballot)
    alive = table.game.alive.copy()
    while table.game.stage == "nominate":
        table.commit({"kind": "nominate", "target": None})
    save_private_export(
        owner / "game.html",
        export_html(table.record, "19304 · reconstructed removal ballot", omniscient=True),
    )
    return {
        "model": MODEL,
        "nominator": s.seat.seat,
        "nominee": target,
        "remark": source["remark"],
        "calls": calls,
        "ballot": ballot,
        "alive_after_ballot": alive,
        "next_builder_if_rest_pass": table.game.actor,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("owner", type=Path)
    args = cli.parse_args()
    with args.output.open("x") as out:
        print(json.dumps(run(args.owner), indent=2), file=out)
