import json
import unittest
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest.mock import patch

from experiments.ballot_legality import ballot_session
from experiments.dead_end_ballot import (
    CASES,
    HOLDOUTS,
    ROUTE,
    WANT,
    SquareBallotSession,
    position,
    trial,
)
from experiments.offsets import play_out
from footsteps.record import starting_game


class DeadEndBallotTests(unittest.TestCase):
    def test_timely_branch_has_a_complete_referee_witness_on_each_floor(self):
        for case in (*CASES, *HOLDOUTS):
            with self.subTest(case=case):
                record, frame, approve, _ = position(case)
                game = starting_game(record)
                for event in record["events"][:frame]:
                    game.apply(event)
                game.apply({"kind": "move_vote", "votes": [approve] * len(game.alive)})
                while game.stage == "nominate":
                    game.apply({"kind": "nominate", "target": None})
                play_out(game, {"events": []}, "route", Random(191), Random(191))
                self.assertEqual(game.winner, "blue")

    def test_coordinates_cast_the_corresponding_sealed_vote(self):
        record, revision, _, _ = position("trap")
        for approve, key in ((True, "pending"), (False, "marker")):
            with self.subTest(approve=approve):
                session = ballot_session(
                    record, revision, ["red", "blue", "blue"], SquareBallotSession
                )
                tools = session.request_tools(False)
                with self.assertRaises(ValueError):
                    session.execute("vote_move", {"x": 0, "y": 0}, tools, revision)
                self.assertEqual(session.seat.table.votes, {})
                x, y = session.snap["state"][key]
                session.execute("vote_move", {"x": x, "y": y}, tools, revision)
                self.assertEqual(session.seat.table.votes, {1: approve})

    def test_readings_fork_the_seat_before_its_vote(self):
        first = []

        def model(_port, _path, body, _timeout):
            first.extend(body["messages"])
            return {
                "message": {
                    "tool_calls": [
                        {"function": {"name": "vote_move", "arguments": {"approve": True}}}
                    ]
                },
                "done_reason": "stop",
                "eval_count": 10,
                "total_duration": 1000,
            }

        def question(messages, prompt, fields, **_):
            self.assertEqual(first, messages)
            self.assertFalse(any(m["role"] == "tool" for m in messages))
            return {field: False for field in fields}

        with (
            TemporaryDirectory() as root,
            patch("experiments.ballot_legality.request", model),
            patch("experiments.dead_end_ballot.question", side_effect=question) as probe,
        ):
            row = trial("trap", "test:model", False, Path(root))
        self.assertEqual([c.args[1] for c in probe.call_args_list], [ROUTE, WANT])
        self.assertIs(row["vote"], True)
        self.assertIs(row["prefer_approval"], False)
        self.assertEqual(row["route"], {"after_approval": False, "after_rejection": False})

    def test_private_reading_carries_only_the_same_voters_two_answers(self):
        row = {
            "arm": "neighbors",
            "case": "trap",
            "model": "test:model",
            "revision": 20,
            "role": "blue",
            "route": {"after_approval": True, "after_rejection": False},
            "team_wants_approval": False,
            "vote": False,
        }
        peer = row | {"role": "red", "route": {"after_approval": False, "after_rejection": True}}

        def observe(session, *_args, **_kwargs):
            note = json.loads(session.messages[-1]["content"])
            self.assertEqual(
                note, {"your_earlier_private_reading": {"question": ROUTE, "answer": row["route"]}}
            )
            return True, [], []

        with patch("experiments.dead_end_ballot.observe_ballot", side_effect=observe):
            trial(
                "trap",
                "test:model",
                False,
                Path("."),
                arm="self-read",
                votes_only=True,
                private_readings=[peer, row],
            )
