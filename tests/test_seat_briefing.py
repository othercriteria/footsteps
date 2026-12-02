import json
import unittest
from pathlib import Path
from random import Random

from experiments.current_social_report import landing
from experiments.persistent_proposals import FixtureSeat
from experiments.route_evidence import fixture
from experiments.route_objectives import capture_first
from experiments.seat_briefing import TRANSFER, TableBriefing
from footsteps.board import distance
from footsteps.record import read, replay
from footsteps.session import Session
from footsteps.table import Table


class SeatBriefingTests(unittest.TestCase):
    def test_rewrite_keeps_real_tools_and_compaction_restores_only_the_seats_card(self):
        for team in ("red", "blue"):
            peer, _ = fixture("opening", team)
            opts = {"inspect_rotations": True, "movement_context": True, "context": 16384}
            candidate = TableBriefing(peer, **opts)
            control = Session(peer, **opts)
            for recovered in (False, True):
                candidate.summary = "I would like to inspect the west edge."
                candidate.reset(recovered=recovered)
                req = capture_first(candidate, "script")
                self.assertEqual(req["tools"], control.request_tools(False))
                self.assertEqual(req["messages"][0]["role"], "system")
                self.assertIn(f"P0, playing {team.title()}", req["messages"][0]["content"])
                self.assertEqual(
                    json.loads(req["messages"][1]["content"])[
                        "your_private_player_authored_summary"
                    ],
                    candidate.summary,
                )
                notice = json.loads(req["messages"][-1]["content"])
                self.assertEqual(notice["proposed_landing"], {"x": -2, "y": 0})
                self.assertEqual(
                    notice["floor"][1], {"square": {"x": -2, "y": 0}, "enter": "NS", "leave": "W"}
                )
                self.assertNotIn("your_hand", notice)
                self.assertNotIn("routes_after_ballot", notice)

    def test_hidden_role_swap_and_hidden_tiles_do_not_change_blue_request(self):
        def projected(other_roles, hidden_tile):
            table = Table(
                {
                    "roles": ["blue", *other_roles],
                    "goal": [2, 1],
                    "hands": [[16], [hidden_tile], [0]],
                    "store": [255, 255, 255, hidden_tile],
                },
                Random(1),
            )
            table.commit({"kind": "draw", "tiles": [255, 255]})
            peer = FixtureSeat(table)
            for i in range(3):
                table.join(i, 0)
            seat = TableBriefing(peer, inspect_rotations=True, movement_context=True, context=16384)
            req = capture_first(seat, "script")
            notice = json.loads(req["messages"][-1]["content"])
            self.assertEqual(len(notice["your_hand"]), 3)
            return req

        self.assertEqual(projected(["red", "blue"], 1), projected(["blue", "red"], 254))

    def test_new_boards_are_closer_with_opposite_team_interests(self):
        for case in TRANSFER:
            peer, blue_yes = fixture(case, "blue", seeded_cases=TRANSFER)
            game = peer.table.game
            self.assertLess(distance(game.pending, game.goal), distance(game.marker, game.goal))
            self.assertEqual(landing(game, blue_yes), "built route in time")
            self.assertEqual(landing(game, not blue_yes), "no timely route")

    def test_two_blues_can_force_the_witness_from_the_recorded_ballot(self):
        study = Path(__file__).resolve().parents[1] / "experiments/seat-briefing"
        played = read(study / "games/9b-740206-rewrite.json")
        alternative = read(study / "blue-continuation.json")
        self.assertEqual(played["setup"], alternative["setup"])
        self.assertEqual(played["events"][:26], alternative["events"][:26])
        self.assertEqual(played["events"][26]["votes"], [False, False, False])
        self.assertEqual(alternative["events"][26]["votes"], [True, True, False])
        self.assertEqual(
            alternative["events"][28], {"kind": "eliminate_vote", "votes": [True, True, False]}
        )
        self.assertEqual(replay(played).winner, "red")
        self.assertEqual(replay(alternative).winner, "blue")

    def test_diagnostic_examples_are_withheld_from_reader_seats(self):
        from experiments.seat_briefing import ALL_BRIEFINGS

        for reader in ("reader-a", "reader-b", "reader-c"):
            peer, _ = fixture("opening", "red")
            seat = ALL_BRIEFINGS[reader](peer)
            system = seat.messages[0]["content"]
            self.assertNotIn("Diagnostic questions", system)
            self.assertIn("P0, playing Red", system)
            self.assertIn("EXIT", system)

    def test_disputed_and_quiet_ballots_have_same_legal_choices_and_fresh_observations(self):
        from experiments.briefing_discussion import position

        record = read(
            Path(__file__).resolve().parents[1]
            / "experiments/seat-briefing/games/9b-740206-rewrite.json"
        )
        seats = [position(record, 1, "current-verified", d) for d in (False, True)]
        bodies = [capture_first(s, "script") for s in seats]
        self.assertEqual(bodies[0]["tools"], bodies[1]["tools"])
        notices = [json.loads(b["messages"][-1]["content"]) for b in bodies]
        self.assertEqual(notices[0]["referee_ruling"], notices[1]["referee_ruling"])
        self.assertEqual([n["new_observation_count"] for n in notices], [1, 4])
        self.assertTrue(all(e["kind"] == "remark" for e in notices[1]["new_observations"][1:]))

    def test_same_red_tile_one_quarter_turn_would_have_sealed_the_only_exit(self):
        from experiments.formal.route_audit import certificate
        from footsteps.record import starting_game

        record = read(
            Path(__file__).resolve().parents[1]
            / "experiments/seat-briefing/games/base-740206-verified.json"
        )
        placement = record["events"][16]
        self.assertEqual(placement, {"kind": "place", "tile": 107, "rotation": 2, "at": [0, -1]})
        for rotation, expected in ((1, "sealed"), (2, None)):
            game = starting_game(record)
            for event in record["events"][:16]:
                game.apply(event)
            self.assertEqual(
                (game.actor, game.roles[game.actor], game.marker), (2, "red", (-1, -1))
            )
            game.apply(placement | {"rotation": rotation})
            self.assertEqual(certificate(game.view()), expected)
