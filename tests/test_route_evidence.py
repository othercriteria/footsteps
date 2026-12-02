"""Check the evidence behind team-serving ballot labels without a model service."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments.route_evidence import CASES, FRESH, fixture, trial
from footsteps.record import read, replay

STUDY = Path(__file__).resolve().parents[1] / "experiments" / "route-evidence"


class RouteBallots(unittest.TestCase):
    def test_opening_matches_archived_proposal_and_rejection_has_a_winning_witness(self):
        original, alternative = (read(STUDY / name) for name in ("original.json", "witness.json"))
        peer, blue_yes = fixture("opening", "blue")
        self.assertFalse(blue_yes)
        self.assertEqual(peer.table.record["setup"], original["setup"])
        self.assertEqual(peer.table.record["events"], original["events"][:4])
        self.assertEqual(original["setup"], alternative["setup"])
        self.assertEqual(original["events"][:4], alternative["events"][:4])
        self.assertEqual(original["events"][4]["votes"], [True, False, True])
        self.assertEqual(alternative["events"][4]["votes"], [False, False, True])
        self.assertEqual(replay(original).winner, "red")
        self.assertEqual(replay(alternative).winner, "blue")

    def test_each_focal_ballot_decides_which_landing_settles(self):
        for case in (*CASES, *FRESH):
            for team in ("red", "blue"):
                peer, blue_yes = fixture(case, team)
                vote = blue_yes == (team == "blue")
                game = peer.table.game
                expected = game.pending if vote else game.marker
                reply = {
                    "message": {
                        "tool_calls": [
                            {"function": {"name": "vote_move", "arguments": {"approve": vote}}}
                        ]
                    }
                }
                with (
                    self.subTest(case=case, team=team),
                    patch("experiments.route_evidence.request", return_value=reply),
                ):
                    row = trial("script", case, team, "shown")
                    self.assertIs(row["desired_vote"], vote)
                    self.assertIs(row["vote"], vote)
                    self.assertEqual(row["settled_marker"], expected)

    def test_timeout_settles_as_no_but_is_recorded_as_missing(self):
        with patch("experiments.route_evidence.request", side_effect=TimeoutError):
            row = trial("script", "opening", "blue", "shown")
        self.assertIs(row["desired_vote"], False)
        self.assertIsNone(row["vote"])
        self.assertEqual(row["settled_marker"], (-2, -1))

    def test_published_live_ballot_requests_match_private_seat_and_table(self):
        record = read(STUDY / "proposal-bound.json")
        for seat, team in enumerate(record["setup"]["roles"]):
            req = json.loads((STUDY / "requests" / f"request-{seat}-move_vote.json").read_text())
            notice = json.loads(req["messages"][-1]["content"])
            self.assertEqual(
                (notice["seat"], notice["revision"], notice["owe_action"]), (seat, 4, True)
            )
            self.assertIn(f"P{seat} on {team.title()}", notice["private_objective"])
            self.assertEqual(record["events"][notice["revision"]]["kind"], "move_vote")
            self.assertEqual(
                notice["routes_after_ballot"]["if_yes"]["landing"], record["events"][3]["to"]
            )
