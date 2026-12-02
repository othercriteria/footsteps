import json
import unittest
from random import Random

from footsteps.session import Session, UnavailableTool
from footsteps.table import Table


class Seat:
    def __init__(self, table, seat):
        self.table, self.seat = table, seat

    def call(self, path):
        assert path == "/session"
        return json.loads(json.dumps(self.table.view(self.seat, 0, structured_history=True)))


class RouteViews(unittest.TestCase):
    def ballot(self, hidden_face):
        table = Table(
            {
                "roles": ["blue", "red", "blue"],
                "start": [-2, -1],
                "goal": [0, 0],
                "hands": [[74], [hidden_face], [1]],
                "store": [16, 0, hidden_face, 0, 0, 0],
            },
            Random(1),
            discussion=0,
        )
        for event in (
            {"kind": "draw", "tiles": [16, 0]},
            {"kind": "place", "tile": 74, "rotation": 1, "at": [-2, 0]},
            {"kind": "discard", "tile": 16},
            {"kind": "propose", "to": [-2, 0]},
        ):
            table.commit(event)
        for seat in range(3):
            table.join(seat, 0)
        return table

    def test_floor_view_distinguishes_a_possible_build_from_a_legal_step(self):
        peer = Seat(self.ballot(255), 0)
        plain, floor = Session(peer), Session(peer, ballot_routes="floor")
        self.assertNotIn("routes_after_ballot", plain.state())
        report = floor.opportunity()["routes_after_ballot"]
        self.assertEqual(floor.state()["routes_after_ballot"], report)
        self.assertEqual(report["moves_after_ballot"], 5)
        self.assertEqual(
            report["if_yes"],
            {
                "landing": (-2, 0),
                "entrances": "NS",
                "exits": "W",
                "next_steps_on_built_tiles": [],
                "exits_toward_empty_squares": [(-3, 0)],
            },
        )
        self.assertEqual(report["if_no"]["next_steps_on_built_tiles"], [(-2, 0)])
        with self.assertRaises(UnavailableTool):
            floor.execute("inspect_route_bounds", {}, floor.tools(), floor.snap["revision"])

    def test_same_bounds_through_reads_and_notices_regardless_of_hidden_state(self):
        expected = None
        for face in (0, 255):
            table = self.ballot(face)
            for seat in (0, 1):
                session = Session(Seat(table, seat), ballot_routes="bounds")
                before = list(table.record["events"])
                revision = session.snap["revision"]
                tools = session.tools()
                bounds = session.execute("inspect_route_bounds", {}, tools, revision)
                self.assertEqual(table.record["events"], before)
                self.assertEqual(session.opportunity()["routes_after_ballot"], bounds)
                self.assertIn("optimistic_route", bounds["if_yes"])
                self.assertEqual(bounds["if_no"]["optimistic_steps_to_exit"], 3)
                if expected is None:
                    expected = bounds
                self.assertEqual(bounds, expected)
                if seat == 0:
                    table.submit(2, revision, {"vote": bool(face)}, 0)
                with self.assertRaises(ValueError):
                    session.execute("inspect_route_bounds", {"seat": 2}, tools, revision)
            table.commit({"kind": "move_vote", "votes": [False, False, True]})
            with self.assertRaisesRegex(ValueError, "ballot has changed"):
                session.execute("inspect_route_bounds", {}, tools, revision)
            self.assertNotIn("routes_after_ballot", session.state())
            self.assertNotIn(
                "inspect_route_bounds", [t["function"]["name"] for t in session.tools()]
            )

    def test_final_ballot_has_zero_future_steps_on_either_branch(self):
        table = Table(
            {"roles": ["blue"], "hands": [[40]], "store": [87], "goal": [1, 0]}, Random(3)
        )
        table.join(0, 0)
        table.submit(0, table.revision, {"to": [1, 0]}, 0)
        evidence = Session(Seat(table, 0), ballot_routes="bounds").state()["routes_after_ballot"]
        self.assertEqual(evidence["moves_after_ballot"], 0)
        self.assertEqual(evidence["if_yes"]["optimistic_steps_to_exit"], 0)
        self.assertIn("optimistic_route", evidence["if_no"])

    def test_ruling_reports_only_the_accepted_edge_for_every_seat(self):
        for step, orientation in zip(
            ((0, 1), (1, 0), (0, -1), (-1, 0)), ("N/S", "E/W", "S/N", "W/E"), strict=True
        ):
            table = Table(
                {
                    "roles": ["blue", "red", "blue"],
                    "goal": [3, 0],
                    "hands": [[255], [42], [1]],
                    "store": [255] * 6,
                },
                Random(1),
                discussion=5,
            )
            for event in (
                {"kind": "draw", "tiles": [255, 255]},
                {"kind": "place", "tile": 255, "rotation": 0, "at": list(step)},
                {"kind": "discard", "tile": 255},
            ):
                table.commit(event)
            for i in range(3):
                table.join(i, 0)
            first = Session(Seat(table, 0), movement_ruling=True)
            self.assertNotIn("referee_ruling", first.opportunity())
            table.commit({"kind": "propose", "to": list(step)})
            table.open_decision(0)
            outgoing, incoming = orientation.split("/")
            for seat in range(3):
                session = Session(Seat(table, seat), movement_ruling=True)
                self.assertTrue(session.snap["can_speak"])
                ruling = session.opportunity()["referee_ruling"]
                self.assertIn("exit " + outgoing + ".", ruling)
                self.assertIn("entrance " + incoming + ".", ruling)
                self.assertEqual(ruling, session.state()["referee_ruling"])
                self.assertNotIn("referee_ruling", Session(Seat(table, seat)).opportunity())
            table.commit({"kind": "move_vote", "votes": [True] * 3})
            session.refresh()
            self.assertNotIn("referee_ruling", session.opportunity())

    def test_voting_tool_keeps_both_ruling_and_requested_route_plan(self):
        table = self.ballot(42)
        peer = Seat(table, 1)
        session = Session(peer, movement_ruling=True, ballot_routes="floor")
        vote = next(t["function"] for t in session.tools() if t["function"]["name"] == "vote_move")
        self.assertIn("already legal step", vote["description"])
        self.assertIn("Compare the route", vote["description"])
        self.assertEqual(vote["parameters"]["properties"], {"approve": {"type": "boolean"}})
