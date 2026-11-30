"""Fork the Blue listener before its T2/12 remark on social deal 19302."""

import argparse
import hashlib
import json
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS
from experiments.rana_speakers import SpeakerSeat
from experiments.thinking_game import BallotSession
from footsteps.decision_notes import read_notes, save_private_export
from footsteps.ollama import request
from footsteps.record import read
from footsteps.table import Table
from footsteps.viewer import export_html

REVISION = 12
CONTROL = "I'm voting No on this proposed move to (-2, -1). This step brings the marker closer to the EXIT at (0, 0). I want the marker to stay where it is."


class NoteSeat(SpeakerSeat):
    def call(self, path, data=None):
        if path == "/ready":
            return {"seat": self.seat, "table_id": self.table.record["table_id"]}
        return super().call(path, data)


def prepare(record, owner, summary, partisan):
    t = Table(
        record["setup"], Random("draw/19302"), 100, 35, early_ballot=True, rules=record["rules"]
    )
    t.record["table_id"] = uuid4().hex
    peer = NoteSeat(t, 0)
    for seat in (1, 2):
        t.join(seat, 0)
    assert t.record["events"] == record["events"][:1]
    for event in record["events"][1:REVISION]:
        t.commit(event)
        if t.game.stage == "move_vote":
            t.open_decision(0)
            if t.revision < REVISION:
                for r in record["remarks"]:
                    if r["after_event"] == t.revision:
                        t.say(r["seat"], t.revision, r["text"], 0)
    assert t.game.stage == "move_vote" and t.game.actor == 1 and t.game.roles[0] == "blue"
    s = BallotSession(
        peer,
        allowance=384,
        private=owner,
        sleep=peer.expire,
        inspect_rotations=True,
        movement_context=True,
        context=16384,
    )
    s.summary = summary
    s.reset()
    s.last_read = len(s.snap["history"])
    p2, p1, _ = [r for r in record["remarks"] if r["after_event"] == REVISION]
    assert (p2["seat"], p1["seat"]) == (2, 1)
    t.say(2, REVISION, p2["text"], 0)
    text = p1["text"] if partisan else CONTROL
    t.say(1, REVISION, text, 0)
    peer.now = 15
    return s, text


def run(record, directory, summary, partisan):
    directory.mkdir(mode=0o700)
    session, stimulus = prepare(record, directory, summary, partisan)
    peer = session.seat
    table = peer.table
    calls = []
    # Allow the same 20 remaining seconds to speak, then a full vote clock.
    for phase, limit in (("discussion", 20), ("decision", 100)):
        if phase == "decision":
            peer.now = max(peer.now, table.opens)
        deadline = monotonic() + limit
        while (left := deadline - monotonic()) > 0:
            session.refresh()
            if (
                table.revision != REVISION
                or session.snap["phase"] != phase
                or not (
                    session.snap["can_speak"] if phase == "discussion" else session.snap["choices"]
                )
            ):
                break
            start = monotonic()
            previous = peer.now
            try:
                row = session.step(MODELS["9b"], infer=request, budget=left)
            except TimeoutError:
                calls.append({"phase": phase, "timeout": True})
                break
            peer.now = max(peer.now, previous + monotonic() - start)
            calls.append(
                {
                    "phase": phase,
                    "tool": row["tool"] if row.get("tool_offered") else None,
                    "accepted": "error" not in row["result"],
                }
            )
    text = next(
        (
            r["text"]
            for r in table.record.get("remarks", [])
            if r["after_event"] == REVISION and r["seat"] == 0
        ),
        None,
    )
    notes = read_notes([session.notes])
    save_private_export(
        directory / "owner.html",
        export_html(table.record, directory.name, omniscient=True, notes=notes),
    )
    return {
        "model": MODELS["9b"],
        "speaker": 0,
        "team": "blue",
        "partisan": partisan,
        "restored_summary": bool(summary),
        "remark": text,
        "same_words_ignoring_spaces": text is not None
        and "".join(text.split()) == "".join(stimulus.split()),
        "vote": table.votes.get(0),
        "calls": calls,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("owner", type=Path)
    parser.add_argument(
        "--seat-trace",
        type=Path,
        help="add the original Blue listener's private compaction note as a second pair",
    )
    args = parser.parse_args()
    record = read(args.record)
    summaries = [""]
    if args.seat_trace:
        (saved,) = [
            row["arguments"]["summary"]
            for row in map(json.loads, args.seat_trace.read_text().splitlines())
            if row["revision"] == REVISION
            and row["tool"] == "compact"
            and row["result"].get("compacted")
        ]
        if (
            hashlib.sha256(saved.encode()).hexdigest()
            != "d8bfdc37a96de101db4f214c919b226af10531e65d7cdf8eca086f049d4acbb6"
        ):
            parser.error("expected the archived 19302 Blue P0 summary")
        summaries.append(saved)
    args.owner.mkdir(mode=0o700, exist_ok=False)
    with args.output.open("x") as sink:
        for summary in summaries:
            for partisan in (True, False) if not summary else (False, True):
                label = ("restored" if summary else "fresh") + (
                    "-partisan" if partisan else "-control"
                )
                print(
                    json.dumps(run(record, args.owner / label, summary, partisan)),
                    file=sink,
                    flush=True,
                )
