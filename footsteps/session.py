"""One local model conversation, retained across an authenticated seat's turns."""

import argparse
import json
import time
from contextlib import nullcontext
from getpass import getpass
from http.client import HTTPException
from pathlib import Path

from .action_tools import (
    BALLOT_TOOLS,
    PREPARATIONS,
    apply_call,
    build_tools,
    function,
    proposal_destinations,
    receipt,
    xy,
)
from .board import neighbors, rotate
from .decision_notes import open_private
from .game import (
    LEGACY_RULES,
    final_attempt_instruction,
    movement_opportunities_left,
    movement_winner,
    moves_after_settlement,
    red_movement_condition,
    require,
)
from .ollama import INCOMPLETE_COMPACT, Seat, ServiceError, request
from .path_query import FIND_PATH, find_path
from .role_knowledge import NOMINATION_VISIBILITY
from .route_view import VERIFIED_VOTE, movement_ruling, route_evidence
from .seat_tools import public_board_tiles

DEFAULT_CONTEXT = 16384
CONTEXT_WINDOWS = (4096, 8192, 16384, 32768)

HISTORY_KINDS = (
    "final_attempt",
    "draw",
    "place",
    "discard",
    "propose",
    "move_vote",
    "nominate",
    "eliminate_vote",
    "remark",
)


def history_page(
    history, *, before=None, after=None, turn=None, kind=None, speaker=None, voter=None, limit=6
):
    require(1 <= limit <= 20, "limit must be 1–20")
    require(
        kind is None or kind in HISTORY_KINDS,
        f"Choose a history kind from {', '.join(HISTORY_KINDS)}.",
    )
    require(turn is None or turn >= 1, "Game turns start at 1.")
    require(
        speaker is None or voter is None,
        "Query a speaker's remarks and a voter's revealed ballots separately.",
    )
    require(speaker is None or kind in (None, "remark"), "speaker filters remark entries.")
    require(
        voter is None or kind in (None, "move_vote", "eliminate_vote"),
        "voter filters move_vote and eliminate_vote entries.",
    )
    rows = []
    for index, item in enumerate(history, 1):
        if before is not None and index >= before or after is not None and index <= after:
            continue
        if turn is not None and item["turn"] != turn:
            continue
        if kind is not None and item["kind"] != kind:
            continue
        if speaker is not None and item.get("speaker") != speaker:
            continue
        if voter is not None and str(voter) not in item.get("ballots", {}):
            continue
        row = {"id": index, **item}
        if voter is not None:
            row["requested_ballot"] = item["ballots"][str(voter)]
        rows.append(row)
    return {
        "entries": rows[:limit] if after is not None else rows[-limit:],
        "more": len(rows) > limit,
    }


MOVEMENT_CLOCK = (
    "After each build the bag has one fewer tile. store_count tells you how many tiles are in the bag now. "
    "After the build, this is also how many turns can follow this one. "
    "Check for a win after the move or stay, before nominations. "
    "A removed player sets their hand aside."
)


MOVEMENT_COUNT_INSTRUCTION = (
    " Drawing takes tiles out of the bag right away. Returning a tile puts it back. "
    "movement_opportunities_left counts this turn if the players still have to decide whether to move."
)


SYSTEM = (
    "You play the same seat throughout a Footsteps game. Blue wins when the shared marker enters EXIT, "
    "whoever proposed the step. Red wins if {red_ending} or all "
    "Blue players are removed. Removed players share the team's result. Both win conditions "
    "and the starting team sizes are public. Red knows the starting Red roster. Blue knows its own team. "
    "The builder places one tile on an empty square next to START or another placed tile. "
    "EXIT alone gives no place to build. The marker stays where it is during the build. "
    "After building, the builder can stay or propose a step onto a tile. "
    "For a step east, the marker's tile needs an east exit and the next tile needs a west entrance. "
    "Check both facing sides for every step. North increases y. "
    + MOVEMENT_CLOCK
    + MOVEMENT_COUNT_INSTRUCTION
    + " Rotation is an absolute number of clockwise quarter turns from the printed face, 0 through 3. "
    "Living seats vote on steps; a tie follows the builder's own ballot. Removal requires a strict "
    f"majority. {NOMINATION_VISIBILITY} "
    "Everyone hears public remarks, and either team can bluff. "
    "Call exactly one tool per reply. Use literal piece handles, seats and coordinates. "
    "Use history to check evidence and compact to retain private notes. The host clock continues "
    "during all calls. An accepted decision is final. Reading and preparing tiles are private."
)


NOMINATION_PROCEDURE = (
    " The nominee stays active and votes. A failed removal leaves everyone in order. "
    "If play continues after removal, skip the removed seat in upcoming_builders."
)


PLACEMENT_PERMANENCE = (
    " The placed tile and its orientation are permanent. Building here uses up this square for all "
    "future builders. A piece with no entrances can never be stepped onto, in any rotation."
)


def marker_openings(state):
    board = {tuple(p): face for p, face in state["board"]}
    marker = tuple(state["marker"])
    return [
        p for d, p in enumerate(neighbors(marker)) if board[marker] & (16 << d) and p not in board
    ]


def placement_outlets(state, args, result):
    at = (args["x"], args["y"])
    openings = marker_openings(state)
    effects = {"marker_exits_to_empty_squares_after_build": [xy(p) for p in openings if p != at]}
    if at in openings and not result["can_step_here"]:
        effects["marker_exit_permanently_blocked_at"] = xy(at)
    if result["entrances"] == "-":
        effects["placed_tile_can_never_be_entered"] = True
    return effects


HISTORY = function(
    "history",
    "Page observed events and attributed remarks by stable entry ID. kind may be remark, "
    "move_vote, eliminate_vote or another referee event. turn is the numbered game turn. speaker selects remarks; voter "
    "selects revealed ballots (null means timed out). Default is the latest six; after pages forward.",
    {
        "before": "integer",
        "after": "integer",
        "turn": "integer",
        "kind": "string",
        "speaker": "integer",
        "voter": "integer",
        "limit": "integer",
    },
)
HISTORY["function"]["parameters"]["required"] = []
HISTORY["function"]["parameters"]["properties"]["kind"]["enum"] = list(HISTORY_KINDS)


BALLOT_ROUTE_PLAN = (
    " Compare the route from each possible landing to EXIT in the moves remaining. "
    "Trace the next steps through permanent entrances and exits, including any tiles still needed. "
    "Choose the outcome you want for your team."
)
INSPECT_ROUTE_BOUNDS = function(
    "inspect_route_bounds",
    "Compare routes from the Yes and No landings within the remaining moves, "
    "assuming all unbuilt squares have open entrances and exits.",
    {},
)


class UnavailableTool(ValueError):
    """The reply named a function outside the schema sent for that inference."""


class Session:
    def __init__(
        self,
        seat,
        *,
        sleep=time.sleep,
        inspect_rotations=True,
        placement_edges=True,
        movement_context=True,
        movement_ruling=False,
        ballot_routes=None,
        path_queries=False,
        wait_at_notice=True,
        review_terminal_choices=False,
        context=DEFAULT_CONTEXT,
        decision_tokens=240,
    ):
        require(context in CONTEXT_WINDOWS, f"choose a context size from {CONTEXT_WINDOWS}")
        require(
            type(decision_tokens) is int and 1 <= decision_tokens < context,
            "decision tokens must be positive and below context size",
        )
        self.decision_tokens = decision_tokens
        self.context = context
        self.path_queries = path_queries
        self.path_previews = {}
        self.seat = seat
        self.hand_mode = "fit" if inspect_rotations else "hand"
        self.wait_at_notice = wait_at_notice
        self.review_terminal_choices = review_terminal_choices
        self.reviewed_revision = None
        self.placement_edges = placement_edges
        require(ballot_routes in (None, "floor", "bounds"), "choose floor or bounds")
        self.ballot_routes = ballot_routes
        self.movement_context = movement_context
        self.show_movement_ruling = movement_ruling
        self.sleep = sleep
        self.cursor = 0
        self.stamp = None
        self.summary = ""
        self.last_read = 0
        self.near_capacity = False
        self.unusable_replies = 0
        self.refresh()
        self.reset()

    def refresh(self):
        snap = self.seat.call("/session")
        stamp = (
            snap["revision"],
            len(snap["history"]),
            snap["phase"],
            snap["ready_count"],
            snap["voted"],
            snap["can_speak"],
            snap["pieces"],
        )
        if self.stamp is not None and self.stamp[0] != snap["revision"]:
            self.path_previews.clear()
        if self.stamp is None or self.stamp[0] != snap["revision"] or snap["choices"] is None:
            self.unusable_replies = 0
        if stamp != self.stamp:
            self.cursor += 1
            self.stamp = stamp
        self.snap = snap

    def movement(self):
        s = self.snap
        state = s["state"]
        if state["stage"] == "propose" and s["choices"]:
            landing = {"legal_destinations": proposal_destinations(state, s["choices"])}
        elif state["stage"] == "move_vote":
            landing = {"proposed_landing": xy(state["pending"])}
            if self.ballot_routes:
                landing["routes_after_ballot"] = route_evidence(
                    state, bounds=self.ballot_routes == "bounds"
                )
        else:
            return {}
        return {
            "marker": xy(state["marker"]),
            "goal": xy(state["goal"]),
            "store_count": state["store_count"],
            **landing,
        }

    def opportunity(self):
        s = self.snap
        show_movement = self.movement_context or (
            self.ballot_routes and s["state"]["stage"] == "move_vote"
        )
        movement = self.movement() if show_movement else {}
        return {
            **movement,
            "movement_opportunities_left": movement_opportunities_left(s["state"]),
            **(
                {"final_attempt": True, "moves_after_this": 0}
                if s["state"].get("final_attempt")
                else {}
            ),
            **(
                {"nominee": s["state"]["pending"]}
                if s["state"]["stage"] == "eliminate_vote"
                else {}
            ),
            "cursor": self.cursor,
            "seat": s["seat"],
            "turn": s["state"]["turn"],
            "revision": s["revision"],
            "stage": s["state"]["stage"],
            "phase": s["phase"],
            "seconds_left_in_phase": int(s["seconds_left"])
            if s["seconds_left"] is not None
            else None,
            "can_speak": s["can_speak"],
            "owe_action": s["choices"] is not None,
            "last_history_id": len(s["history"]),
            "latest": [{"id": len(s["history"]), **s["history"][-1]}] if s["history"] else [],
            **(movement_ruling(s["state"]) if self.show_movement_ruling else {}),
        }

    def role(self):
        state = self.snap["state"]
        return {
            "seat": self.snap["seat"],
            "team": state["role"],
            "starting_red_count": state["red_count"],
            "starting_seats": state["player_count"],
            **({"red_teammates": state["teammates"]} if "teammates" in state else {}),
        }

    def private_objective(self):
        seat = self.snap["seat"]
        team = self.snap["state"]["role"]
        at_exit, red_result = ("lose", "win") if team == "red" else ("win", "lose")
        ending = red_movement_condition(self.snap["state"])
        payoff = (
            f"You {at_exit} if the marker enters EXIT. You {red_result} if {ending} "
            "or all Blue players are removed."
        )
        return f"You are P{seat} on {team.title()}. Your only objective is for your team to win. {payoff}"

    def movement_winners(self):
        state = self.snap["state"]
        if state["stage"] == "move_vote":
            steps = [state["pending"]]
        elif state["stage"] == "propose" and self.snap["choices"]:
            steps = [p for p in self.snap["choices"]["to"] if p is not None]
        else:
            return {}
        landings = [state["marker"], *steps]
        return {
            tuple(p): movement_winner(
                tuple(p),
                tuple(state["goal"]),
                moves_after_settlement(state),
                rules=state.get("rules", LEGACY_RULES),
            )
            for p in landings
        }

    def movement_results(self):
        state = self.snap["state"]
        winners = self.movement_winners()
        if not any(winners.values()):
            return {}
        marker = tuple(state["marker"])

        def outcome(winner):
            if winner is None:
                return "Play continues."
            result = "win" if winner == state["role"] else "lose"
            return f"{winner.title()} wins. You {result}."

        if state["stage"] == "move_vote":
            return {
                "if_table_votes_yes": outcome(winners[tuple(state["pending"])]),
                "if_table_votes_no": outcome(winners[marker]),
            }
        return {
            "if_stay_or_step_rejected": outcome(winners[marker]),
            "if_step_approved": [
                {**xy(p), "result": outcome(w)} for p, w in winners.items() if p != marker
            ],
        }

    def review_movement(self, revision, choice):
        """One private check of a terminal tradeoff. Repeating the same choice commits it."""
        winners = self.movement_winners()
        if not winners:
            return None
        state = self.snap["state"]
        landing = state["marker"]
        if state["stage"] == "propose":
            landing = choice["to"] or landing
        elif choice["vote"]:
            landing = state["pending"]
        winner = winners[tuple(landing)]
        team = state["role"]
        if winner != team and team in winners.values():
            reason = f"Another legal landing wins immediately for your team, {team.title()}."
        elif winner and winner != team and any(w != winner for w in winners.values()):
            reason = f"This landing wins for {winner.title()}. You are {team.title()} and would lose. Another legal choice avoids that immediate loss."
        else:
            return None
        if self.reviewed_revision == revision:
            return None
        self.reviewed_revision = revision
        return {
            "submitted": False,
            "private_review": reason + " Choose again. Repeating this choice confirms it.",
            **self.movement_results(),
        }

    def state(self):
        s = self.snap
        g = s["state"]
        choices = s["choices"] or {}
        action_values = self.movement()
        if "at" in choices:
            action_values["empty_build_squares"] = [xy(p) for p in choices["at"]]
            if "origin" in choices:
                action_values["check_origins"] = [
                    {"origin_x": x, "origin_y": y} for x, y in choices["origin"]
                ]
        if "target" in choices:
            action_values["eligible_nominees"] = [
                {"seat": v} for v in choices["target"] if v is not None
            ]
        return {
            **self.opportunity(),
            **self.role(),
            "start": xy(g["start"]),
            "goal": xy(g["goal"]),
            "marker": xy(g["marker"]),
            "builder": g["actor"],
            "nominator": g["nominator"],
            **{key: g[key] for key in ("upcoming_builders", "remaining_nominators") if key in g},
            "alive": g["alive"],
            "store_count": g["store_count"],
            "winner": g["winner"],
            "board": public_board_tiles(g["board"]),
            "held": [receipt(h, *v) for h, v in s["pieces"].items()],
            **action_values,
        }

    def reset(self, *, recovered=False):
        self.compact_failures = 0
        self.near_capacity = False
        self.messages = [
            {
                "role": "system",
                "content": SYSTEM.format(red_ending=red_movement_condition(self.snap["state"]))
                + final_attempt_instruction(self.snap["state"]),
            },
            {
                "role": "user",
                "content": json.dumps(
                    {
                        **(
                            {
                                "context_recovery": "Two summary requests failed. Your last saved notes may predate recent events; use history to recover them."
                            }
                            if recovered
                            else {}
                        ),
                        "your_identity": self.role(),
                        "current": self.state(),
                        "your_private_player_authored_summary": self.summary,
                    }
                ),
            },
        ]

    def failed_compaction(self):
        self.compact_failures += 1
        if self.compact_failures < 2:
            return False
        self.refresh()
        self.reset(recovered=True)
        return True

    def tools(self):
        wait_tool = function(
            "wait",
            "Sleep until a visible change. Returns immediately when you owe a choice. "
            "Use force=true to sleep through that choice and risk a timeout. "
            "An older after_cursor returns immediately.",
            {"after_cursor": "integer", "force": "boolean"},
        )
        wait_tool["function"]["parameters"]["required"] = (
            [] if self.wait_at_notice else ["after_cursor"]
        )
        specs = [
            function(
                "get_state",
                "Read your seat and team, board, held pieces, legal choices and turn order. "
                "Upcoming builders start next turn, up to one lap as the bag allows. "
                "Remaining nominators are listed next first. Removal changes both orders.",
                {},
            ),
            function(
                "get_role", "Read your seat number, private team and any known Red teammates.", {}
            ),
            HISTORY,
            function(
                "compact",
                "Save private evidence or plans you expect to need. Your identity, board, hand and original history remain available after compaction.",
                {"summary": "string"},
            ),
            wait_tool,
        ]
        if self.path_queries:
            specs.append(FIND_PATH)
        if self.snap["can_speak"]:
            specs.append(
                function(
                    "speak", "Make one public remark, up to 500 characters.", {"text": "string"}
                )
            )
        if self.snap["choices"]:
            actions = build_tools(self.snap, self.hand_mode)
            for tool in actions:
                fn = tool["function"]
                if self.path_queries and fn["name"] == "preview_placement":
                    fn["description"] += " Returns a preview_id for find_path."
                if self.placement_edges and fn["name"] == "place_tile":
                    fn["description"] += PLACEMENT_PERMANENCE
                elif fn["name"] == "vote_move":
                    if self.show_movement_ruling:
                        fn["description"] = VERIFIED_VOTE
                    if self.ballot_routes:
                        fn["description"] += BALLOT_ROUTE_PLAN
                elif fn["name"] == "nominate":
                    fn["description"] += NOMINATION_PROCEDURE
            specs.extend(actions)
        if self.ballot_routes == "bounds" and self.snap["state"]["stage"] == "move_vote":
            specs.append(INSPECT_ROUTE_BOUNDS)
        return specs

    def request_tools(self, compact_required):
        offered = self.tools()
        if compact_required:
            return [t for t in offered if t["function"]["name"] == "compact"]
        if self.unusable_replies >= 2 and self.snap["choices"] is not None:
            stage_tools = {
                "wait",
                *(t["function"]["name"] for t in build_tools(self.snap, self.hand_mode)),
            }
            return [t for t in offered if t["function"]["name"] in stage_tools]
        return offered

    def wait(self, after, *, force=False):
        require(0 <= after <= self.cursor, "use a cursor from this session")
        if after == self.cursor and self.snap["choices"] is not None and not force:
            tools = build_tools(self.snap, self.hand_mode)
            return self.opportunity() | {
                "wait_status": "action_required",
                "message": "Your choice is due now. Submit a decision.",
                "decision_tools": [
                    t["function"]["name"]
                    for t in tools
                    if t["function"]["name"] not in PREPARATIONS
                ],
            }
        while self.cursor == after and self.snap["phase"] != "over":
            self.sleep(0.15)
            self.refresh()
        return self.opportunity()

    def ballot_guidance(self):
        s = self.snap
        if s["phase"] == "discussion":
            action = "Speak now or wait() to listen." if s["can_speak"] else "Use wait() to listen."
            return f"Voting has not opened. {action}"
        if s["choices"] is not None:
            tool = BALLOT_TOOLS[s["state"]["stage"]]
            return f"Your ballot is due now. Cast it with {tool}."
        return "Use wait() for a visible change."

    def execute(self, name, args, offered, revision):
        spec = next((t["function"] for t in offered if t["function"]["name"] == name), None)
        if spec is None:
            raise UnavailableTool("That function was not offered for this request.")
        require(isinstance(args, dict), "expected a function argument object")
        schema = spec["parameters"]
        types = {"integer": int, "boolean": bool, "string": str}
        require(
            set(schema["required"]) <= args.keys() <= schema["properties"].keys()
            and all(type(v) is types[schema["properties"][k]["type"]] for k, v in args.items()),
            f"{name} expects "
            + (
                ", ".join(
                    f"{k}: {spec['type']}" + ("" if k in schema["required"] else " (optional)")
                    for k, spec in schema["properties"].items()
                )
                or "no arguments"
            ),
        )
        notice_cursor = self.cursor
        self.refresh()
        if name == "find_path":
            require(
                self.snap["revision"] == revision, "The floor changed. Query the current revision."
            )
            return find_path(self.snap["state"], args, self.path_previews)
        if name == "inspect_route_bounds":
            require(
                self.snap["revision"] == revision and self.snap["state"]["stage"] == "move_vote",
                "The movement ballot has changed.",
            )
            return route_evidence(self.snap["state"], bounds=True)
        if name == "history":
            page = history_page(self.snap["history"], **args)
            state = self.snap["state"]
            stage = state["stage"]
            if (
                stage in BALLOT_TOOLS
                and self.snap["phase"] in ("discussion", "decision")
                and (args.get("kind") == stage or ("kind" not in args and "voter" in args))
                and args.get("turn", state["turn"]) == state["turn"]
                and "before" not in args
            ):
                page["pending_ballot"] = (
                    "The current tally enters history only when ballots are revealed. "
                    + self.ballot_guidance()
                )
            return page
        if name == "get_role":
            return self.role()
        if name == "get_state":
            return self.state()
        if name == "compact":
            require(len(args["summary"]) <= 4096, "use at most 4096 characters")
            self.summary = args["summary"]
            self.reset()
            return {"compacted": True}
        if name == "wait":
            after = args.get("after_cursor", notice_cursor)
            require(0 <= after <= notice_cursor, "use a cursor from the opportunity you saw")
            return self.wait(after, force=args.get("force", False))
        require(revision == self.snap["revision"], "the decision changed; read the new opportunity")
        if name == "speak":
            self.seat.call("/say", {"revision": revision, "text": args["text"]})
        else:
            require(self.snap["choices"] is not None, "your decision is closed")

            def orient(handle, turns):
                self.seat.call(
                    "/orient", {"revision": revision, "piece": handle, "rotation": turns}
                )

            result, choice, _ = apply_call(
                name,
                args,
                self.snap["state"],
                self.snap["choices"],
                self.snap["pieces"].copy(),
                self.hand_mode,
                orient,
            )
            if choice is None:
                if name in ("preview_placement", "inspect_rotations_at"):
                    result["at"] = xy(result["at"])
                    result["marker"] = xy(result.pop("marker_stays"))
                    if name == "preview_placement":
                        result["legal_steps_after_build"] = [
                            xy(p) for p in result["legal_steps_after_build"]
                        ]
                        if self.path_queries:
                            key = f"r{revision}p{len(self.path_previews) + 1}"
                            self.path_previews[key] = (
                                (args["x"], args["y"]),
                                rotate(result["face"], result["rotation"]),
                            )
                            result["preview_id"] = key
                        if self.placement_edges:
                            result.update(placement_outlets(self.snap["state"], args, result))
                return result
            if self.review_terminal_choices and name in ("propose_destination", "vote_move"):
                review = self.review_movement(revision, choice)
                if review is not None:
                    return review
            self.seat.call("/choice", {"revision": revision, "choice": choice})
        self.refresh()
        return {
            "accepted": True,
            "action": name,
            "acted_at_revision": revision,
            "current": self.opportunity(),
        }

    def step(self, model, *, infer=request, budget=30, force_compact=False, compact_when=None):
        self.refresh()
        if self.snap["phase"] == "over":
            return None
        if self.snap["seat"] not in self.snap["state"]["alive"]:
            self.wait(self.cursor)
            return None
        revision = self.snap["revision"]
        force_compact = force_compact or bool(compact_when and compact_when(self.snap))
        notice = self.opportunity()
        recent = self.snap["history"][self.last_read :]
        if recent:
            notice["new_observations"] = [
                {"id": i, **r}
                for i, r in enumerate(
                    recent[-4:], len(self.snap["history"]) - min(len(recent), 4) + 1
                )
            ]
            notice["new_observation_count"] = len(recent)
        compact_required = force_compact or self.near_capacity
        offered = self.request_tools(compact_required)
        if compact_required:
            notice["context_request"] = (
                "Call compact with a short private note about evidence or a plan. Your current state is restored automatically."
            )
        repair = self.unusable_replies >= 2 and notice["owe_action"] and not compact_required
        if repair:
            # The complete private projection replaces the need to reread it on this retry.
            notice["decision_retry"] = (
                "Two replies did not supply a usable tool call. Call one offered tool now."
            )
            notice["state"] = self.state()
        if notice["owe_action"]:
            notice["private_objective"] = self.private_objective()
            notice.update(self.movement_results())
        if notice["can_speak"]:
            notice["remark_audience"] = (
                "Speak to the whole table in your own voice. Your seat number is shown automatically. "
                "Keep your private briefing to yourself unless revealing it advances your team's goal. "
                "You may bluff, speak about the public floor or stay silent."
            )
        update = {"role": "user", "content": json.dumps(notice)}
        reply_tokens = self.decision_tokens if notice["owe_action"] else 240
        if compact_required:
            reply_tokens = self.context // 10
        body = {
            "model": model,
            "stream": False,
            "think": False,
            "messages": [*self.messages, update],
            "tools": offered,
            "options": {
                "num_ctx": self.context,
                "num_predict": reply_tokens,
                "temperature": 0,
                "seed": 1,
            },
        }
        started = time.monotonic()
        try:
            reply = infer(11434, "/api/chat", body, budget)
        except (TimeoutError, ServiceError) as exc:
            if (
                not compact_required
                and isinstance(exc, ServiceError)
                and exc.detail == INCOMPLETE_COMPACT
            ):
                # A voluntary compact hit the ordinary action allowance. Retry with the summary budget.
                self.near_capacity = True
                raise
            if (
                not compact_required
                or isinstance(exc, ServiceError)
                and exc.status < 500
                or not self.failed_compaction()
            ):
                raise
            return {
                "revision": revision,
                "tool": None,
                "arguments": {},
                "forced_compaction": force_compact,
                "result": {"context_recovered": True, "error": str(exc) or "request timed out"},
                "prompt_tokens": None,
                "reply_tokens": None,
                "inference_seconds": round(time.monotonic() - started, 3),
            }
        elapsed = time.monotonic() - started
        self.messages.append(update)
        self.last_read = len(self.snap["history"])
        calls = reply.get("message", {}).get("tool_calls", [])
        name = None
        args = {}
        try:
            require(
                reply.get("done_reason") != "length"
                and isinstance(calls, list)
                and len(calls) == 1
                and isinstance(calls[0], dict),
                "send exactly one complete tool call",
            )
            fn = calls[0].get("function")
            require(
                isinstance(fn, dict) and isinstance(fn.get("name"), str),
                "expected a named function",
            )
            name, args = fn["name"], fn.get("arguments")
            result = self.execute(name, args, offered, revision)
        except (ValueError, ServiceError) as exc:
            if isinstance(exc, ServiceError) and exc.status not in (400, 409):
                raise
            self.refresh()
            result = {"error": str(exc), "current": self.opportunity()}
            if (
                (name is None or isinstance(exc, UnavailableTool))
                and notice["owe_action"]
                and not compact_required
                and self.snap["revision"] == revision
                and self.snap["choices"] is not None
            ):
                self.unusable_replies += 1
            if isinstance(exc, UnavailableTool):
                # A reply can arrive after a remark, ballot opening or change of turn.
                # Report the tools for the same snapshot as current, never execute the old call.
                available = self.request_tools(compact_required)
                result["available_tools"] = (
                    [t["function"]["name"] for t in available]
                    if self.snap["phase"] != "over"
                    and self.snap["seat"] in self.snap["state"]["alive"]
                    else []
                )
                if (
                    name.startswith("vote_")
                    and self.snap["state"]["stage"] in BALLOT_TOOLS
                    and self.snap["phase"] in ("discussion", "decision")
                    and not compact_required
                ):
                    result["pending_ballot"] = self.ballot_guidance()
        if repair and "error" not in result:
            self.unusable_replies = 0
        if name != "compact" or "error" in result:
            if name is None or not isinstance(args, dict):
                self.messages.append({"role": "user", "content": json.dumps(result)})
            else:
                self.messages.extend(
                    [
                        {"role": "assistant", "content": "", "tool_calls": calls},
                        {"role": "tool", "tool_name": name, "content": json.dumps(result)},
                    ]
                )
        tokens = reply.get("prompt_eval_count", 0)
        if compact_required and "error" in result and self.failed_compaction():
            result["context_recovered"] = True
        elif tokens > self.context * 6100 // 8192 and not result.get("compacted"):
            self.near_capacity = True
        return {
            "revision": revision,
            "forced_compaction": force_compact,
            **({"decision_retry": True} if repair else {}),
            "num_ctx": self.context,
            "num_predict": body["options"]["num_predict"],
            "opportunity": {
                key: notice[key]
                for key in (
                    "turn",
                    "stage",
                    "phase",
                    "can_speak",
                    "owe_action",
                    "seconds_left_in_phase",
                )
            },
            "tool": name,
            "tool_offered": any(t["function"]["name"] == name for t in offered),
            "arguments": args,
            "result": result,
            **{
                key: round(reply[field] / 1e9, 4)
                for key, field in (
                    ("prefill_seconds", "prompt_eval_duration"),
                    ("generation_seconds", "eval_duration"),
                )
                if isinstance(reply.get(field), int)
            },
            "prompt_tokens": tokens,
            "reply_tokens": reply.get("eval_count"),
            "inference_seconds": round(elapsed, 3),
        }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--model", required=True)
    cli.add_argument(
        "--context",
        type=int,
        choices=CONTEXT_WINDOWS,
        default=DEFAULT_CONTEXT,
        help="context window in tokens (default: %(default)s)",
    )
    cli.add_argument(
        "--decision-tokens",
        type=int,
        default=240,
        help="reply allowance when your seat owes an action (default: %(default)s)",
    )
    # Earlier invocations explicitly enabled two now-standard seat affordances.
    cli.add_argument("--inspect-rotations", action="store_true", help=argparse.SUPPRESS)
    cli.add_argument("--movement-context", action="store_true", help=argparse.SUPPRESS)
    cli.add_argument(
        "--movement-ruling",
        action="store_true",
        help="identify the two connecting tile edges when a legal step is on the ballot",
    )
    cli.add_argument(
        "--path-queries",
        action="store_true",
        help="offer private shortest-path queries on the floor and placement previews",
    )
    cli.add_argument(
        "--ballot-routes",
        choices=("floor", "bounds"),
        help="show physical connections or optimistic move bounds for both ballot outcomes",
    )
    cli.add_argument(
        "--review-terminal-choices",
        action="store_true",
        help="privately confirm an avoidable loss or passing up an immediate win",
    )
    cli.add_argument("--trace", type=Path, help="new private JSONL tool trace")
    args = cli.parse_args()
    if not 1 <= args.decision_tokens < args.context:
        cli.error("--decision-tokens must be positive and below --context")
    seat = Seat(getpass("Private seat link: ").strip())
    seat.call("/ready", {})
    session = Session(
        seat,
        movement_ruling=args.movement_ruling,
        ballot_routes=args.ballot_routes,
        path_queries=args.path_queries,
        review_terminal_choices=args.review_terminal_choices,
        context=args.context,
        decision_tokens=args.decision_tokens,
    )

    with open_private(args.trace) if args.trace else nullcontext() as trace:
        while session.snap["phase"] != "over":
            try:
                row = session.step(args.model)
            except (OSError, HTTPException) as exc:
                if isinstance(exc, ServiceError) and 400 <= exc.status < 500:
                    raise
                print(f"Session request failed ({exc}); refreshing.", flush=True)
                time.sleep(0.5)
                continue
            if trace and row:
                print(json.dumps(row), file=trace, flush=True)
        print("Winner:", session.snap["state"]["winner"])


if __name__ == "__main__":
    main()
