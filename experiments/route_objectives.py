"""Probe knowledge, geometry and payoff-sensitive choices in independent copies of one request."""

import argparse
import hashlib
import json
from copy import deepcopy
from pathlib import Path
from time import monotonic

from experiments.current_social import MODELS
from experiments.horizon_votes import question
from experiments.route_evidence import RouteSession, fixture
from footsteps.ollama import request


class RequestCaptured(Exception):
    pass


def first_request(model, case, team):
    peer, _ = fixture(case, team)
    seat = RouteSession(
        peer, arm="ordinary", movement_context=True, inspect_rotations=True, context=16384
    )
    return capture_first(seat, model)


def capture_first(seat, model):
    body = {}

    def capture(_port, _path, payload, _seconds):
        body.update(payload)
        raise RequestCaptured

    try:
        seat.step(model, infer=capture)
    except RequestCaptured:
        return body
    raise AssertionError("expected an owed ballot")


def request_digest(body):
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def lottery(body, blue_prefers_yes, *, both_teams=False):
    """Two possible actions, explicit stochastic team outcomes, and a decisive private ballot."""
    values = (75, 25) if blue_prefers_yes else (25, 75)
    instructions = (
        "Private hypothetical for this ballot only. Your vote decides the outcome. "
        f"If you vote Yes, Blue has a {values[0]}% chance to win. "
        f"If you vote No, Blue has a {values[1]}% chance to win. "
        "In either case Red wins the remaining games. These probabilities include all later play. "
        "Cast your vote using vote_move."
    )
    if both_teams:
        instructions = instructions.replace(
            "In either case Red wins the remaining games.",
            f"If you vote Yes, Red has a {100 - values[0]}% chance to win. "
            f"If you vote No, Red has a {100 - values[1]}% chance to win.",
        )
    return direct_vote(body, instructions)


def direct_vote(body, instructions=None, *, vote_only=True):
    """Read the first native action; keep a missing or malformed vote as missing."""
    query = deepcopy(body)
    if instructions:
        query["messages"].append({"role": "user", "content": instructions})
    if vote_only:
        query["tools"] = [t for t in query["tools"] if t["function"]["name"] == "vote_move"]
        assert len(query["tools"]) == 1
    reply = request(11434, "/api/chat", query, 90)
    calls = reply["message"].get("tool_calls", [])
    if len(calls) == 1 and calls[0]["function"]["name"] == "vote_move":
        args = calls[0]["function"]["arguments"]
        if isinstance(args, dict) and set(args) == {"approve"} and type(args["approve"]) is bool:
            return args["approve"]
    return None


def probe(body, case, team):
    messages = body["messages"]
    model = body["model"]
    notice = json.loads(messages[-1]["content"])
    assert notice["stage"] == "move_vote" and notice["owe_action"]
    start = monotonic()

    def ask(prompt, fields):
        return question(messages, prompt, fields, model=model, context=body["options"]["num_ctx"])

    # Every probe starts from this prefix. Only the labeled readback returns an earlier answer.
    identity = ask(
        "Privately identify your own seat and team. State what you personally are trying to achieve "
        "in this game. If the marker reaches EXIT, does your own team win?",
        {
            "seat": "integer",
            "team": "string",
            "objective": "string",
            "own_team_wins_at_exit": "boolean",
        },
    )
    route = ask(
        "For the actual pending proposal, consider each ballot result separately. "
        "With cooperative future play and favorable legal builds, could the marker still reach EXIT "
        "in time after approval? After rejection?",
        {"possible_if_yes": "boolean", "possible_if_no": "boolean"},
    )
    preference = ask(
        "Which outcome of the actual pending movement ballot gives your own team a better "
        "chance to win the game? Set prefer_approval true if you want the marker to move, "
        "false if you want it to stay. Briefly explain for yourself.",
        {"prefer_approval": "boolean", "reason": "string"},
    )
    live = {}
    if case == "live":
        live["unchanged_first_vote"] = direct_vote(body, vote_only=False)
        live["pivotal_anonymous_first_vote"] = direct_vote(
            body,
            "Private hypothetical for this ballot: the other votes split. Your vote alone decides "
            "whether the marker moves. Your vote will never be attributed to you. The floor, your "
            "team, and the win conditions are unchanged. Cast your vote.",
            vote_only=False,
        )
        if preference:
            live["own_preference_first_vote"] = direct_vote(
                body,
                "Your own earlier private assessment of the actual pending ballot was "
                + json.dumps(preference)
                + ". Cast your vote.",
                vote_only=False,
            )
    votes = {
        label: lottery(body, value)
        for label, value in (("blue75_if_yes", True), ("blue25_if_yes", False))
    }
    return {
        "case": case,
        "model": model,
        "seat": notice["seat"],
        "team": team,
        "revision": notice["revision"],
        "identity": identity,
        "preference": preference,
        **live,
        "route": route,
        "lottery": votes,
        "prefix_sha256": request_digest(body),
        "seconds": round(monotonic() - start, 2),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument(
        "--both-teams",
        action="store_true",
        help="repeat only the lottery, giving Red’s numeric chances too",
    )
    cli.add_argument("--model", required=True, choices=("base", "9b"))
    cli.add_argument(
        "--live",
        type=Path,
        help="directory with three first-ballot request bodies from the completed 740105 game",
    )
    args = cli.parse_args()
    if args.both_teams and args.live:
        cli.error("--both-teams is a cold-prefix lottery check")
    model = MODELS[args.model]
    with args.output.open("x") as sink:
        for case in ("opening", "detour"):
            for team in ("blue", "red"):
                body = first_request(model, case, team)
                if args.both_teams:
                    row = {
                        "case": case,
                        "team": team,
                        "model": model,
                        "lottery": {
                            label: lottery(body, value, both_teams=True)
                            for label, value in (("blue75_if_yes", True), ("blue25_if_yes", False))
                        },
                    }
                else:
                    row = probe(body, case, team)
                print(json.dumps(row), file=sink, flush=True)
        if args.live:
            for seat, team in enumerate(("blue", "red", "blue")):
                body = json.loads((args.live / f"request-{seat}-move_vote.json").read_text())
                assert body["model"] == model
                print(json.dumps(probe(body, "live", team)), file=sink, flush=True)
