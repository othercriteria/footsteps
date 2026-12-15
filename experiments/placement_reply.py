"""Experimental Ollama structured-output retry for a truncated native placement turn."""

import json

from footsteps.ollama import request
from footsteps.session import Session


class PlacementRetry(Session):
    retry_revision = None

    def step(self, model, *, infer=request, **kwargs):
        retried = False

        def generate(port, path, body, budget):
            nonlocal retried
            revision = self.snap["revision"]
            functions = [tool["function"] for tool in body["tools"]]
            placing = any(fn["name"] == "place_tile" for fn in functions)
            if placing and self.retry_revision == revision:
                retried = True
                options = [
                    {
                        "type": "object",
                        "properties": {
                            "name": {"type": "string", "enum": [fn["name"]]},
                            "arguments": fn["parameters"],
                        },
                        "required": ["name", "arguments"],
                        "additionalProperties": False,
                    }
                    for fn in functions
                ]
                notice = json.loads(body["messages"][-1]["content"])
                notice["reply_format"] = (
                    'Return a JSON object with "name" and "arguments" for one tool call.'
                )
                notice["offered_tools"] = functions
                body = body | {
                    "tools": [],
                    "format": {"oneOf": options},
                    "messages": [
                        *body["messages"][:-1],
                        {"role": "user", "content": json.dumps(notice)},
                    ],
                }
            reply = infer(port, path, body, budget)
            if placing and reply.get("done_reason") == "length":
                self.retry_revision = revision
            if retried and reply.get("done_reason") == "stop":
                message = reply["message"]
                try:
                    choice = json.loads(message["content"])
                except (KeyError, ValueError, TypeError):
                    choice = None
                if isinstance(choice, dict) and set(choice) == {"name", "arguments"}:
                    reply = reply | {"message": message | {"tool_calls": [{"function": choice}]}}
            return reply

        row = super().step(model, infer=generate, **kwargs)
        if row and retried:
            row["structured_retry"] = True
        return row


class PlacementCommit(Session):
    """Give one native attempt, then ask for an explicit build on the same revision."""

    attempted_revision = None

    def request_tools(self, compact_required):
        tools = super().request_tools(compact_required)
        if (
            self.attempted_revision != self.snap["revision"]
            or not any(t["function"]["name"] == "place_tile" for t in tools)
            or "can_step" in self.snap["choices"]
        ):
            return tools
        choices = self.snap["choices"]
        squares = [f"{x},{y}" for x, y in choices["at"]]
        return [
            {
                "type": "function",
                "function": {
                    "name": "submit_placement",
                    "description": "Choose a held piece, an absolute clockwise rotation from its printed face, and an empty build square. The marker stays put.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "piece": {"type": "string", "enum": list(self.snap["pieces"])},
                            "rotation": {"type": "integer", "enum": [0, 1, 2, 3]},
                            "square": {"type": "string", "enum": squares},
                        },
                        "required": ["piece", "rotation", "square"],
                        "additionalProperties": False,
                    },
                },
            }
        ]

    def execute(self, name, args, offered, revision):
        if name != "submit_placement" or [t["function"]["name"] for t in offered] != [name]:
            return super().execute(name, args, offered, revision)
        fields = offered[0]["function"]["parameters"]["properties"]
        if (
            not isinstance(args, dict)
            or args.keys() != fields.keys()
            or type(args["rotation"]) is not int
            or any(args[k] not in field["enum"] for k, field in fields.items())
        ):
            raise ValueError("Choose exactly one listed piece, rotation and square.")
        x, y = map(int, args["square"].split(","))
        self.seat.call(
            "/choice",
            {
                "revision": revision,
                "choice": {"piece": args["piece"], "at": [x, y], "rotation": args["rotation"]},
            },
        )
        self.refresh()
        return {
            "accepted": True,
            "action": name,
            "acted_at_revision": revision,
            "current": self.opportunity(),
        }

    def step(self, model, *, infer=request, **kwargs):
        def generate(port, path, body, budget):
            names = [t["function"]["name"] for t in body["tools"]]
            if "place_tile" in names:
                self.attempted_revision = self.snap["revision"]
            if names != ["submit_placement"]:
                return infer(port, path, body, budget)
            fn = body["tools"][0]["function"]
            schema = fn["parameters"]
            notice = json.loads(body["messages"][-1]["content"])
            notice.update(instruction=fn["description"], state=self.state(), answer_schema=schema)
            reply = infer(
                port,
                path,
                body
                | {
                    "format": schema,
                    "tools": [],
                    "messages": [
                        *body["messages"][:-1],
                        {"role": "user", "content": json.dumps(notice)},
                    ],
                },
                budget,
            )
            message = reply["message"]
            calls = []
            if reply.get("done_reason") == "stop":
                try:
                    args = json.loads(message.get("content", ""))
                except (ValueError, TypeError):
                    args = None
                if isinstance(args, dict):
                    calls.append({"function": {"name": fn["name"], "arguments": args}})
            return reply | {"message": message | {"tool_calls": calls}}

        return super().step(model, infer=generate, **kwargs)
