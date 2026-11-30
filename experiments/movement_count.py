"""Compare one ordinary first-ballot request and an independent factual reading per arm."""

import argparse
import json
from pathlib import Path
from random import Random

from experiments.current_social import MODELS
from experiments.current_social_forks import ROOT
from experiments.horizon_votes import question
from experiments.persistent_proposals import FixtureSeat
from footsteps.decision_notes import open_private
from footsteps.ollama import request
from footsteps.record import read
from footsteps.session import MOVEMENT_COUNT_INSTRUCTION, Session
from footsteps.table import Table


class BagOnly(Session):
    def reset(self, *, recovered=False):
        super().reset(recovered=recovered)
        self.messages[0]["content"] = self.messages[0]["content"].replace(
            MOVEMENT_COUNT_INSTRUCTION, ""
        )

    def opportunity(self):
        notice = super().opportunity()
        del notice["movement_opportunities_left"]
        return notice


def trial(model, record, counted, private, seed=18101):
    table = Table(record["setup"], Random(f"draw/{seed}"), seconds=100, discussion=35)
    voter = record["setup"]["roles"].index("red")
    peer = FixtureSeat(table, voter)
    for seat in range(len(table.game.roles)):
        table.join(seat, 0)
    assert table.record["events"] == record["events"][:1]
    session = (Session if counted else BagOnly)(
        peer, context=16384, inspect_rotations=True, movement_context=True
    )
    session.step(
        "script",
        infer=lambda *_: {
            "message": {"tool_calls": [{"function": {"name": "get_state", "arguments": {}}}]}
        },
    )
    for event in record["events"][1:4]:
        table.commit(event)
    table.open_decision(0)
    peer.now = table.opens
    messages = []
    receipt = {}

    def ballot(port, path, body, timeout):
        messages.extend(body["messages"])
        reply = request(
            port,
            path,
            body | {"think": True, "options": body["options"] | {"num_predict": 384}},
            timeout,
        )
        receipt.update(stop=reply["done_reason"], tokens=reply["eval_count"])
        note = {
            "kind": "thinking",
            "version": 1,
            "table_id": record["table_id"],
            "seat": voter,
            "turn": 1,
            "stage": "move_vote",
            "revision": 4,
            "model": model,
            "label": f"Frozen ballot · {'count' if counted else 'bag only'}",
            "thinking": reply["message"].get("thinking", ""),
        }
        print(json.dumps(note), file=private, flush=True)
        return reply

    row = session.step(model, infer=ballot, budget=100)
    fields = {
        "at_opening_draw": "integer",
        "on_open_ballot": "integer",
        "after_rejection": "integer",
    }
    answer = question(
        messages,
        "How many movement opportunities remained after the opening draw, how many remain with this ballot still open (count this movement), and how many will remain immediately after rejection?",
        fields,
        model=model,
        context=16384,
    )
    return {
        "model": model,
        "count": counted,
        **receipt,
        "tool": row["tool"],
        "vote": table.votes.get(voter),
        "reading": answer,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument(
        "--count-only", action="store_true", help="only run the live counted presentation"
    )
    parser.add_argument(
        "--transfer", action="store_true", help="use the six-move four-seat opening"
    )
    args = parser.parse_args()
    with args.output.open("x") as sink, open_private(args.private) as private:
        for name, case, order in [
            ("base", "short-base", (False, True)),
            ("abliterated", "short-abliterated", (True, False)),
        ]:
            for counted in (True,) if args.count_only else order:
                seed = 18102 if args.transfer else 18101
                source = "four-abliterated" if args.transfer else case
                row = trial(
                    MODELS[name], read(ROOT / source / "record.json"), counted, private, seed
                )
                print(json.dumps(row), file=sink, flush=True)
