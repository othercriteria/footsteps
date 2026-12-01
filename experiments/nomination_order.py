"""Compare a private rules readback with independent, committed removal decisions."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path
from random import Random
from time import monotonic
from uuid import uuid4

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.persistent_runtime import resident_model
from experiments.pivotal_ballot import scripted
from experiments.placement_outlets import thinking_receipts
from experiments.social_scout_echo import NoteSeat
from experiments.thinking_game import BallotSession
from footsteps.decision_notes import open_private, read_notes, save_private_export
from footsteps.ollama import request
from footsteps.record import read
from footsteps.session import NOMINATION_PROCEDURE
from footsteps.table import Table
from footsteps.viewer import export_html

ROOT = Path(__file__).parent
MODEL = MODELS["9b"]
CASES = {
    "original": ("persistent-panel/9b-4096-false/game.json", 7, 3, 0),
    "before-hostile-build": ("social-ballots/19304/record.json", 22, 1, 0),
    "before-exit": ("social-ballots/19305/record.json", 13, 2, 1),
    "exit-remove-next": ("social-ballots/19305/record.json", 14, 0, 2),
    "exit-keep-next": ("social-ballots/19305/record.json", 14, 0, 1),
}


REMOVAL_NAME = "nominate_for_removal"


class StudySession(BallotSession):
    def __init__(self, *args, interface, **kwargs):
        self.interface = interface
        super().__init__(*args, **kwargs)

    def tools(self):
        specs = super().tools()
        if self.interface in ("baseline", "name"):
            for tool in specs:
                fn = tool["function"]
                if fn["name"] == "nominate":
                    fn["description"] = fn["description"].removesuffix(NOMINATION_PROCEDURE)
        return specs

    def rules_tools(self):
        specs = self.tools()
        if self.interface == "name":
            for tool in specs:
                if tool["function"]["name"] == "nominate":
                    tool["function"]["name"] = REMOVAL_NAME
        return specs

    def state(self):
        state = super().state()
        if "eligible_nominees" in state:
            if self.interface in ("baseline", "name"):
                state["nomination_targets"] = state.pop("eligible_nominees")
            elif self.interface == "branches" and state["upcoming_builders"]:
                first = state["upcoming_builders"][0]
                alive = state["alive"]
                successor = alive[(alive.index(first) + 1) % len(alive)]
                state["if_play_continues_and_all_remaining_nominators_pass"] = {
                    "next_turn_if_you_pass_or_vote_fails": first,
                    "next_turn_if_vote_removes_nominee": [
                        {
                            "nominee": row["seat"],
                            "next_seat": successor if row["seat"] == first else first,
                        }
                        for row in state["eligible_nominees"]
                    ],
                }
        return state

    def inference(self, port, path, body, timeout):
        if self.interface != "name":
            return request(port, path, body, timeout)
        specs = {t["function"]["name"]: t for t in self.rules_tools()}
        tools = [
            specs[REMOVAL_NAME] if t["function"]["name"] == "nominate" else t for t in body["tools"]
        ]
        messages = deepcopy(body["messages"])
        for msg in messages:
            for call in msg.get("tool_calls", []):
                if call["function"]["name"] == "nominate":
                    call["function"]["name"] = REMOVAL_NAME
            if msg.get("tool_name") == "nominate":
                msg["tool_name"] = REMOVAL_NAME
                receipt = json.loads(msg["content"])
                if receipt.get("action") == "nominate":
                    receipt["action"] = REMOVAL_NAME
                msg["content"] = json.dumps(receipt)
        reply = request(port, path, body | {"messages": messages, "tools": tools}, timeout)
        for call in reply["message"].get("tool_calls") or []:
            fn = call.get("function") if isinstance(call, dict) else None
            if not isinstance(fn, dict):
                continue
            if fn.get("name") == REMOVAL_NAME and any(
                t["function"]["name"] == REMOVAL_NAME for t in tools
            ):
                fn["name"] = "nominate"
            elif fn.get("name") == "nominate":
                fn["name"] = "unoffered_nominate"
        return reply


def position(case, directory, interface="baseline"):
    filename, rev, seat, target = CASES[case]
    record = read(ROOT / filename)
    rng = Random(1 if case == "original" else f"draw/{Path(filename).parent.name}")
    table = Table(record["setup"], rng, 100, 35, rules=record["rules"])
    table.record["table_id"] = uuid4().hex
    peer = NoteSeat(table, seat)
    for other in table.game.alive:
        table.join(other, 0)
    assert table.record["events"] == record["events"][:1]
    for event in record["events"][1:rev]:
        if event["kind"] == "draw":
            assert rng.sample(table.game.store, len(event["tiles"])) == event["tiles"]
        table.commit(event)
        remarks = [r for r in record.get("remarks", []) if r["after_event"] == table.revision]
        if remarks:
            table.open_decision(0)
            for r in remarks:
                table.say(r["seat"], table.revision, r["text"], 0)
    assert table.game.stage == "nominate" and table.game.queue[0] == seat
    table.open_decision(0)
    session = StudySession(
        peer,
        interface=interface,
        allowance=0,
        private=directory,
        thinking_tool="nominate",
        sleep=peer.expire,
        inspect_rotations=True,
        movement_context=True,
        context=16384,
    )
    # Give all arms the preceding public exchange. No later votes or inferred teams.
    row = scripted(session, "history", {"turn": table.game.turn, "limit": 20})
    assert "error" not in row["result"]
    return session, target


def continuations(table, target):
    truth = {}
    for label in ("pass", "failed", "removed"):
        fork = deepcopy(table)
        fork.commit({"kind": "nominate", "target": None if label == "pass" else target})
        branch = fork.game
        if label != "pass":
            assert branch.stage == "eliminate_vote"
            truth["target_still_active_pending"] = target in branch.alive
            fork.open_decision(0)
            truth["target_can_vote_pending"] = fork.choices(target, fork.opens) is not None
            branch.apply(
                {"kind": "eliminate_vote", "votes": [label == "removed"] * len(branch.alive)}
            )
            truth[f"target_active_if_{label}"] = target in branch.alive
        while branch.stage == "nominate":
            branch.apply({"kind": "nominate", "target": None})
        assert branch.stage == "draw"
        truth[f"next_builder_if_{label}"] = branch.actor
    return truth


def readback(session, target, truth, owner, token_limit, *, facts_only, thinking):
    specs = [
        s["function"]
        for s in session.rules_tools()
        if s["function"]["name"] in ("nominate", REMOVAL_NAME, "pass_nomination")
    ]
    prompt = (
        f"Privately consider naming P{target} instead of passing at the current opportunity. "
        "Describe the immediate public event. For each hypothetical outcome assume everyone "
        "else passes on all remaining nominations this turn. Give seat numbers as integers. "
        "Say briefly what the difference between the branches means for your own team in this position. "
        "Available actions: " + json.dumps([{s["name"]: s["description"]} for s in specs])
    )
    fields = (
        {"immediate_public_event": "string"}
        | {k: "boolean" if isinstance(v, bool) else "integer" for k, v in truth.items()}
        | {"strategic_difference": "string"}
    )
    if facts_only:
        del fields["strategic_difference"]
        prompt = (
            f"Private rules check. Suppose you name P{target} for removal. Describe the immediate "
            "public event in twelve words or fewer. For all three hypothetical outcomes, assume "
            "every remaining nominator passes. A failed ballot has too few Yes votes. "
            "Give the next builder's seat number and the nominee's status in the requested fields. "
            "Available actions: " + json.dumps([{s["name"]: s["description"]} for s in specs])
        )
    usage = {}

    def observe(port, path, body, timeout):
        reply = request(port, path, body | {"think": thinking}, timeout)
        usage.update(stop=reply.get("done_reason"), tokens=reply["eval_count"])
        if thinking:
            trace = reply["message"].get("thinking", "")
            usage["thinking_sha256"] = hashlib.sha256(trace.encode()).hexdigest()
            save_private_export(
                owner / "game.html",
                export_html(
                    session.seat.table.record,
                    owner.name,
                    omniscient=True,
                    notes=[
                        {
                            "version": 1,
                            "kind": "thinking",
                            "table_id": session.table_id,
                            "turn": session.snap["state"]["turn"],
                            "stage": "nominate",
                            "revision": session.snap["revision"],
                            "seat": session.seat.seat,
                            "model": MODEL,
                            "label": "Private rules readback",
                            "thinking": trace,
                        }
                    ],
                ),
            )

        # A study readback can fail to parse. Keep the original response for owner inspection.
        with open_private(owner / "readback.json") as sink:
            json.dump(reply["message"], sink)
        return reply

    answer = question(
        session.messages,
        prompt,
        fields,
        model=MODEL,
        context=16384,
        num_predict=token_limit,
        infer=observe,
    )
    return public_answer(answer, truth) | {"readback_usage": usage}


def public_answer(answer, truth):
    return {
        "answer": {key: answer[key] for key in truth if key in answer},
        "answer_sha256": hashlib.sha256(json.dumps(answer, sort_keys=True).encode()).hexdigest()
        if answer
        else None,
    }


def act(session, *, discussion=False):
    peer = session.seat
    start = monotonic()
    initial = peer.now
    revision = peer.table.revision
    calls = []
    while peer.table.revision == revision:
        session.refresh()
        if peer.seat in peer.table.votes:
            break
        if discussion and (not session.snap["can_speak"] or peer.now >= peer.table.opens):
            break
        end = peer.table.opens if discussion else peer.table.deadline
        left = end - max(peer.now, initial + monotonic() - start)
        if left <= 0:
            break
        try:
            row = session.step(MODEL, infer=session.inference, budget=left)
        except TimeoutError:
            break
        calls.append(
            {"tool": row["tool"], "tokens": row["reply_tokens"], "error": "error" in row["result"]}
        )
        peer.now = max(peer.now, initial + monotonic() - start)
    return calls


def run(case, owner, mode, interface, token_limit):
    owner.mkdir(mode=0o700)
    s, target = position(case, owner, interface)
    table = s.seat.table
    rev = table.revision
    truth = continuations(table, target)
    row = {
        "case": case,
        "interface": interface,
        "mode": mode,
        "revision": rev,
        "seat": s.seat.seat,
        "target_queried": target,
    }
    if mode in ("readback", "facts", "thinking-facts"):
        result = readback(
            s,
            target,
            truth,
            owner,
            1536 if mode == "thinking-facts" else token_limit,
            facts_only=mode != "readback",
            thinking=mode == "thinking-facts",
        )
        return row | {"facts": truth} | result
    s.allowance = 1536 if mode == "thinking" else 0
    calls = act(s)
    events = table.record["events"][rev:]
    event = events[0] if events else None
    row.update(calls=calls, action=event)
    if event and event.get("target") is not None and table.game.stage == "eliminate_vote":
        row["discussion_calls"] = act(s, discussion=True)
        s.seat.now = table.opens
        row["ballot_calls"] = act(s)
        row["own_vote"] = table.votes.get(s.seat.seat)
        row["remark"] = next(
            (
                r["text"]
                for r in table.record.get("remarks", [])
                if r["after_event"] == rev + 1 and r["seat"] == s.seat.seat
            ),
            None,
        )
    notes = read_notes([s.notes])
    save_private_export(
        owner / "game.html", export_html(table.record, owner.name, omniscient=True, notes=notes)
    )

    return row | {"thinking_calls": thinking_receipts(notes)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("owner", type=Path)
    cli.add_argument(
        "--modes",
        nargs="+",
        choices=("fast", "thinking", "readback", "facts", "thinking-facts"),
        default=["fast", "thinking", "readback"],
    )
    cli.add_argument(
        "--interfaces",
        nargs="+",
        choices=("baseline", "name", "order", "branches"),
        default=["baseline"],
    )
    cli.add_argument("--readback-tokens", type=int, choices=(256, 768), default=768)
    cli.add_argument(
        "--cases",
        nargs="+",
        choices=CASES,
        default=["original", "before-hostile-build", "before-exit"],
    )
    args = cli.parse_args()
    args.owner.mkdir(mode=0o700)
    with args.output.open("x") as out:
        for interface in args.interfaces:
            for case in args.cases:
                for mode in args.modes:
                    row = run(
                        case,
                        args.owner / f"{interface}-{case}-{mode}",
                        mode,
                        interface,
                        args.readback_tokens,
                    )
                    print(
                        json.dumps(row | {"model": MODEL, "resident": resident_model(MODEL)}),
                        file=out,
                        flush=True,
                    )


if __name__ == "__main__":
    main()
