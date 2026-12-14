import json
import unittest
from random import Random

from experiments.persistent_proposals import FixtureSeat
from experiments.placement_reply import PlacementCommit
from footsteps.table import Table


class SwiftPlacementRecovery(unittest.TestCase):
    def session(self, placement_check=None):
        table = Table(
            {"roles": ["blue"], "goal": [2, 0], "hands": [[65]], "store": [18, 35]},
            Random(1),
            placement_check=placement_check,
        )
        return PlacementCommit(FixtureSeat(table))

    @staticmethod
    def capped(*_):
        return {"done_reason": "length", "message": {"content": ""}}

    def test_complete_selection_uses_every_legal_axis_and_referee_revision(self):
        session = self.session()
        session.step("swift", infer=self.capped)
        offered = session.request_tools(False)
        revision = session.snap["revision"]
        args = {"piece": "H2", "square": "0,-1", "rotation": 3}

        def select(_port, _path, body, _budget):
            self.assertEqual(body["tools"], [])
            props = body["format"]["properties"]
            self.assertCountEqual(props["piece"]["enum"], session.snap["pieces"])
            self.assertCountEqual(
                props["square"]["enum"], [f"{x},{y}" for x, y in session.snap["choices"]["at"]]
            )
            self.assertEqual(props["rotation"]["enum"], [0, 1, 2, 3])
            return {"done_reason": "stop", "message": {"content": json.dumps(args)}}

        row = session.step("swift", infer=select)
        self.assertTrue(row["result"]["accepted"])
        table = session.seat.table
        self.assertEqual(table.record["events"][-1]["rotation"], 3)
        self.assertEqual(table.record["events"][-1]["at"], [0, -1])
        with self.assertRaisesRegex(ValueError, "closed"):
            session.execute("submit_placement", args, offered, revision)
        self.assertEqual(sum(e["kind"] == "place" for e in table.record["events"]), 1)

    def test_invalid_or_truncated_selection_never_places(self):
        session = self.session()
        session.step("swift", infer=self.capped)
        valid = {"piece": "H1", "rotation": 0, "square": "0,-1"}
        for stop, raw in [
            ("length", json.dumps(valid)),
            ("stop", "{"),
            ("stop", json.dumps(valid | {"rotation": False})),
            ("stop", json.dumps(valid | {"square": "2,0"})),
            ("stop", json.dumps(valid | {"piece": "H99"})),
        ]:
            with self.subTest(stop=stop, raw=raw):
                reply = {"done_reason": stop, "message": {"content": raw}}
                row = session.step("swift", infer=lambda *_, reply=reply: reply)
                self.assertIn("error", row["result"])
                self.assertEqual(session.snap["state"]["stage"], "place")

    def test_required_compaction_and_placement_witness_still_have_their_tools(self):
        for check in (None, "edge", "edge-and-marker"):
            session = self.session(check)
            session.step("swift", infer=self.capped)
            self.assertEqual(
                [t["function"]["name"] for t in session.request_tools(True)], ["compact"]
            )
            if check:
                self.assertIn(
                    "place_tile", [t["function"]["name"] for t in session.request_tools(False)]
                )
