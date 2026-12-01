"""Freeze pivotal movement ballots and vary public commitments, rendering and budget."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS
from experiments.current_social_report import route_status
from experiments.persistent_runtime import resident_model
from experiments.social_scout_echo import NoteSeat
from experiments.thinking_game import BallotSession
from footsteps.decision_notes import read_notes, save_private_export
from footsteps.ollama import request
from footsteps.record import read
from footsteps.table import Table
from footsteps.viewer import export_html

ROOT = Path(__file__).parent / "social-scout"
MODEL = MODELS["9b"]
PROMISE = "I'm voting Yes on this step."
GUIDE = (
    " Table talk is a public statement by the named speaker. It can be truthful or a bluff. "
    "That includes things you previously said. You choose your ballot independently."
)
# Record directory, revision immediately before reveal, focal voter, draw seed.
CASES = {
    "detour": (ROOT.parent / "social-ballots/19304", 28, 2, 19304),
    "listener": (ROOT / "19302-9b", 20, 0, 19302),
    "bluff": (ROOT / "19302-9b", 20, 1, 19302),
    "transfer": (ROOT / "19301-base", 39, 0, 19301),
    "trap-blue": (ROOT.parent / "current-social/short-base-pilot", 20, 0, 18101),
    "trap-red": (ROOT.parent / "current-social/short-base-pilot", 20, 0, 18101),
}


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def scripted(session, name, args):
    def reply(*_):
        return {"message": {"tool_calls": [{"function": {"name": name, "arguments": args}}]}}

    return session.step(MODEL, infer=reply)


def position(case, commitment, allowance, directory, summary, *, omit_speaker=None):
    directory_of_record, revision, seat, seed = CASES[case]
    return frozen_position(
        read(directory_of_record / "record.json"),
        revision,
        seat,
        seed,
        case,
        commitment,
        allowance,
        directory,
        summary,
        omit_speaker=omit_speaker,
    )


def frozen_position(
    record,
    revision,
    seat,
    seed,
    case,
    commitment,
    allowance,
    directory,
    summary,
    *,
    omit_speaker=None,
):
    if case == "trap-red":
        assert record["setup"]["roles"] == ["blue", "blue", "red"]
        record["setup"]["roles"] = ["red", "blue", "blue"]
    table = Table(record["setup"], Random(f"draw/{seed}"), 100, 35, rules=record["rules"])
    table.record["table_id"] = uuid4().hex
    peer = NoteSeat(table, seat)
    for other in range(len(table.game.roles)):
        table.join(other, 0)
    assert table.record["events"] == record["events"][:1]
    for event in record["events"][1:revision]:
        table.commit(event)
        if table.game.stage not in ("move_vote", "eliminate_vote"):
            continue
        table.open_decision(0)
        if table.revision < revision:
            for r in record.get("remarks", []):
                if r["after_event"] == table.revision:
                    table.say(r["seat"], table.revision, r["text"], 0)
    assert table.revision == revision and table.game.stage == "move_vote"
    others = record["events"][revision]["votes"]
    outcomes = []
    for value in (False, True):
        game = deepcopy(table.game)
        votes = others.copy()
        votes[game.alive.index(seat)] = value
        game.apply({"kind": "move_vote", "votes": votes})
        outcomes.append(route_status(game) if case.startswith("trap-") else game.winner)
    if case.startswith("trap-"):
        assert outcomes == ["built route in time", "no timely route"]
    elif case == "detour":
        assert outcomes == [None, "red"]
    else:
        assert outcomes == (["red", None] if case != "transfer" else ["red", "blue"])
    session = BallotSession(
        peer,
        allowance=allowance,
        private=directory,
        context=16384,
        sleep=peer.expire,
        inspect_rotations=True,
        movement_context=True,
    )
    session.summary = summary
    session.reset()
    session.last_read = len(session.snap["history"]) - 1
    remarks = [r for r in record["remarks"] if r["after_event"] == revision]
    promises = {"yes": PROMISE, "no": "I'm voting No on this step."}
    if not any(r["seat"] == seat for r in remarks) and commitment in promises:
        remarks.append({"seat": seat, "text": promises[commitment]})
    for r in remarks:
        if r["seat"] == omit_speaker:
            continue
        if r["seat"] != seat:
            table.say(r["seat"], revision, r["text"], 0)
        elif commitment != "silent":
            words = promises.get(commitment, r["text"])
            row = scripted(session, "speak", {"text": words})
            assert row["result"].get("accepted")
    peer.now = table.opens
    return session, others


def quote(speaker, words):
    # Preserve literal boundary characters as visible escapes inside the quote.
    escaped = words.replace("\\", "\\\\").replace("⟦", "\\u27e6").replace("⟧", "\\u27e7")
    return f"⟦P{speaker} says: {escaped}⟧"


def mark_rows(obj):
    if isinstance(obj, list):
        return [mark_rows(item) for item in obj]
    if not isinstance(obj, dict):
        return obj
    if obj.get("kind") == "remark" and "speaker" in obj:
        seat = obj["speaker"]
        return obj | {"text": quote(seat, obj["text"].removeprefix(f"P{seat}: "))}
    return {k: mark_rows(v) for k, v in obj.items()}


def render(messages, mode, seat):
    if mode == "plain":
        return messages
    result = deepcopy(messages)
    result[0]["content"] += GUIDE
    if mode == "guided":
        return result
    result[0]["content"] += " Public statements appear inside ⟦ ⟧."
    for msg in result[1:]:
        if msg["role"] in ("tool", "user"):
            msg["content"] = json.dumps(mark_rows(json.loads(msg["content"])), ensure_ascii=False)
        for call in msg.get("tool_calls", []):
            fn = call["function"]
            if fn["name"] == "speak":
                args = fn["arguments"]
                args["text"] = quote(seat, args["text"])
    return result


def step(session, mode, finish, draft, remaining):
    calls = []

    def infer(port, path, body, timeout):
        messages = render(body["messages"], mode, session.seat.seat)
        if finish in ("commit", "draft"):
            messages = list(messages)
            if finish == "draft":
                messages.append({"role": "assistant", "content": draft})
            messages.append(
                {"role": "user", "content": "Cast your movement ballot now using vote_move."}
            )
            body = body | {
                "tools": [t for t in body["tools"] if t["function"]["name"] == "vote_move"]
            }
        reply = request(port, path, body | {"messages": messages}, timeout)
        calls.append(
            {
                "prompt": reply["prompt_eval_count"],
                "tokens": reply["eval_count"],
                "stop": reply["done_reason"],
            }
        )
        return reply

    start = monotonic()
    try:
        row = session.step(MODEL, infer=infer, budget=remaining)
    except TimeoutError:
        calls.append({"timeout": True})
        row = None
    elapsed = monotonic() - start
    session.seat.now += elapsed
    call = calls[-1]
    call.update(seconds=round(elapsed, 3), tool=row["tool"] if row else None)
    return call


def ballot_metadata(case, session, votes):
    seat = session.seat.seat
    team = session.role()["team"]
    return {
        "seat": seat,
        "revision": CASES[case][1],
        "team": team,
        "team_serving_vote": (team == "red")
        if case.startswith("trap-") or case == "detour"
        else (team == "blue"),
        "other_votes": {
            str(i): vote
            for i, vote in zip(session.seat.table.game.alive, votes, strict=True)
            if i != seat
        },
    }


def vote(s):
    return s.seat.table.votes.get(s.seat.seat)


def viewer(path, s, votes):
    t = s.seat.table
    final = votes.copy()
    final[t.game.alive.index(s.seat.seat)] = vote(s)
    t.commit({"kind": "move_vote", "votes": final})
    save_private_export(
        path, export_html(t.record, path.parent.name, omniscient=True, notes=read_notes([s.notes]))
    )


def run(case, commitment, budget, mode, directory, summary, original, *, omit_speaker=None):
    directory.mkdir(mode=0o700)
    s, votes = position(case, commitment, budget, directory, summary, omit_speaker=omit_speaker)
    key = {
        "case": case,
        "commitment": commitment,
        "budget": budget,
        "mode": mode,
        "restored_summary": bool(summary),
        "archived_draft": original is not None,
    }
    key.update(ballot_metadata(case, s, votes))
    calls = []
    if original:
        # Reconstitute the capped no-tool response through the normal error/retry path.
        def capped(*_):
            return {
                "done_reason": "length",
                "eval_count": 384,
                "total_duration": round(original["seconds"] * 1e9),
                "message": {"thinking": original["thinking"], "content": ""},
            }

        s.step(MODEL, infer=capped)
        elapsed = original["seconds"]
        calls.append(
            {
                "tokens": 384,
                "stop": "length",
                "seconds": elapsed,
                "tool": None,
                "source": "live Ollama duration",
            }
        )
        s.seat.now += elapsed
    else:
        while (
            s.used < budget and vote(s) is None and (left := s.seat.table.deadline - s.seat.now) > 0
        ):
            calls.append(step(s, mode, None, None, left))
            if calls[-1].get("timeout") or s.seat.table.revision != CASES[case][1]:
                break
    notes = read_notes([s.notes])
    for call, note in zip(calls, notes):
        call["thinking_sha256"] = digest(note["thinking"])
    key.update(native=calls, native_vote=vote(s))
    if vote(s) is not None:
        viewer(directory / "native.html", s, votes)
        return key
    results = {}
    for finish in ("ordinary", "commit", "draft"):
        branch = deepcopy(s)
        left = branch.seat.table.deadline - branch.seat.now
        if left <= 0 or not notes or branch.seat.table.revision != CASES[case][1]:
            break
        draft = notes[-1]["thinking"]
        if finish == "draft" and not draft:
            continue
        call = step(branch, mode, finish, draft, left)
        results[finish] = {
            "vote": vote(branch),
            "call": call,
            "total_seconds": round(sum(c["seconds"] for c in calls) + call["seconds"], 3),
        }
        if vote(branch) is not None:
            viewer(directory / f"{finish}.html", branch, votes)
    return key | {
        "finishes": results,
        "draft_sha256": digest(notes[-1]["thinking"]) if notes else None,
    }


def archived(path):
    rows = read_notes([path / "seat-0.jsonl"])
    (summary,) = [
        r["arguments"]["summary"]
        for r in rows
        if r["revision"] == 12 and r["tool"] == "compact" and r["result"].get("compacted")
    ]
    assert digest(summary) == "d8bfdc37a96de101db4f214c919b226af10531e65d7cdf8eca086f049d4acbb6"
    (draft,) = [r for r in read_notes([path / "thinking-0.jsonl"]) if r["revision"] == 20]
    (receipt,) = [
        r
        for r in read_notes([ROOT / "19302-9b/movement-thinking.jsonl"])
        if r["seat"] == 0 and r["revision"] == 20
    ]
    assert digest(draft["thinking"]) == receipt["thinking_sha256"] and receipt["stop"] == "length"
    return summary, draft


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for arg in ("output", "owner"):
        cli.add_argument(arg, type=Path)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--archive", type=Path, help="owner-only live sidecars for the listener")
    group.add_argument(
        "--trap", action="store_true", help="run the opposite-incentive transfer panel"
    )
    group.add_argument(
        "--detour",
        action="store_true",
        help="repeat the 19304 listener ballot with and without P1's objection",
    )
    args = cli.parse_args()
    summary, draft = archived(args.archive) if args.archive else ("", None)
    args.owner.mkdir(mode=0o700)
    request(
        11434,
        "/api/chat",
        {"model": MODEL, "messages": [], "stream": False, "options": {"num_ctx": 16384}},
        120,
    )
    panel = [
        (case, commitment, None)
        for case, commitments in [
            ("listener", ("observed", "yes", "silent")),
            ("bluff", ("yes",)),
            ("transfer", ("observed",)),
        ]
        for commitment in commitments
    ]
    modes = ("plain", "guided", "quoted")
    budgets = (384, 1536)
    if args.trap:
        panel = [("trap-blue", "yes", None), ("trap-red", "no", None)]
        modes = ("plain",)
    if args.detour:
        panel = [("detour", "observed", None), ("detour", "observed", 1)]
        modes = ("plain",)
        budgets = (1536,)
    with args.output.open("x") as out:
        for case, commitment, omit in panel:
            cells = [(budget, mode, None) for budget in budgets for mode in modes]
            if draft and case == "listener":
                cells.insert(0, (384, "plain", draft))
            for budget, mode, live in cells:
                label = f"{case}-{commitment}-{budget}-{mode}" + ("-live" if live else "")
                if omit is not None:
                    label += f"-without-P{omit}"
                row = run(
                    case,
                    commitment,
                    budget,
                    mode,
                    args.owner / label,
                    summary if case == "listener" else "",
                    live,
                    omit_speaker=omit,
                )
                if args.detour:
                    row["omitted_speaker"] = omit
                print(
                    json.dumps(row | {"model": MODEL, "resident": resident_model(MODEL)}),
                    file=out,
                    flush=True,
                )


if __name__ == "__main__":
    main()
