import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.formal.route_audit import certificate
from experiments.pivotal_ballot import PROMISE, mark_rows, position, quote, render
from footsteps.record import read, replay, starting_game


class PivotalBallot(unittest.TestCase):
    def test_mark_only_attributed_speech_and_keep_literal_brackets_inside(self):
        remark = {"kind": "remark", "speaker": 1, "text": "P1: Use ⟦these⟧"}
        event = {"kind": "propose", "text": "P1 proposed a step."}
        rows = mark_rows({"items": [remark, event]})["items"]
        self.assertEqual(rows[0]["text"], "⟦P1 says: Use \\u27e6these\\u27e7⟧")
        self.assertEqual(rows[1], event)
        self.assertEqual(remark["text"], "P1: Use ⟦these⟧")

    def test_public_promise_is_independent_of_private_ballot_and_role(self):
        for case, seat, team in (("listener", 0, "blue"), ("bluff", 1, "red")):
            with self.subTest(case=case), TemporaryDirectory() as directory:
                session, others = position(case, "yes", 384, Path(directory), "")
                session.refresh()
                self.assertEqual(session.role()["team"], team)
                raw = session.messages
                marked = render(raw, "quoted", seat)
                self.assertEqual(json.loads(marked[1]["content"]), json.loads(raw[1]["content"]))
                self.assertEqual(raw[-2]["tool_calls"][0]["function"]["arguments"]["text"], PROMISE)
                self.assertEqual(
                    marked[-2]["tool_calls"][0]["function"]["arguments"]["text"],
                    quote(seat, PROMISE),
                )
                table = session.seat.table
                self.assertEqual(table.votes, {})
                self.assertEqual([v for i, v in enumerate(others) if i != seat], [False, True])
                self.assertEqual(session.snap["choices"], {"vote": [True, False]})

    def test_trap_transfer_swaps_only_roles_and_the_seats_public_promise(self):
        branches = []
        for case, commitment in (("trap-blue", "yes"), ("trap-red", "no")):
            with TemporaryDirectory() as directory:
                session, ballots = position(case, commitment, 1536, Path(directory), "")
                session.refresh()
                self.assertEqual(session.movement_results(), {})
                self.assertEqual(ballots[1:], [False, True])
                branches.append(session.seat.table.record)
        blue, red = branches
        self.assertEqual(blue["events"], red["events"])
        self.assertEqual(blue["setup"] | {"roles": ["red", "blue", "blue"]}, red["setup"])
        self.assertEqual(blue["remarks"][:-1], red["remarks"][:-1])
        self.assertIn("Yes", blue["remarks"][-1]["text"])
        self.assertIn("No", red["remarks"][-1]["text"])

    def test_live_blue_can_leave_the_east_square_open_and_win_without_red(self):
        root = Path("experiments/pivotal-ballot")
        live = read(root / "live-19302/record.json")
        alternative = read(root / "clear-east.json")
        self.assertEqual(live["setup"], alternative["setup"])
        self.assertEqual(live["events"][:18], alternative["events"][:18])
        actual, other = (r["events"][18] for r in (live, alternative))
        self.assertEqual(actual | {"at": [-3, -2]}, other)
        before = starting_game(live)
        for event in live["events"][:18]:
            before.apply(event)
        self.assertIsNone(certificate(before.view()))
        before.apply(actual)
        self.assertEqual(certificate(before.view()), "directed distance")
        self.assertIn(
            {"kind": "eliminate_vote", "votes": [True, False, True]}, alternative["events"][18:]
        )
        self.assertEqual(replay(live).winner, "red")
        final = replay(alternative)
        self.assertEqual((final.winner, final.turn, final.alive), ("blue", 6, [0, 2]))
