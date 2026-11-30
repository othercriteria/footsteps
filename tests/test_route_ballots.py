import unittest

from experiments.route_ballots import check, examples, tactical_vote
from footsteps.record import replay


class RouteBallots(unittest.TestCase):
    def test_both_squares_in_a_seal_can_still_have_a_legal_step(self):
        for team in ("blue", "red"):
            facts = check("sealed", team)
            self.assertTrue(facts["existing_step"])
            self.assertEqual(facts["winner_if_approved"], "neither")
            self.assertIs(tactical_vote(facts, team), team == "red")

    def test_score_only_when_branches_differ_in_whether_blue_can_arrive(self):
        self.assertEqual(tactical_vote(check("open"), "red"), "both branches admit Blue wins")
        self.assertEqual(tactical_vote(check("detour"), "blue"), "both branches rule out Blue wins")
        self.assertIs(tactical_vote(check("tight"), "blue"), True)
        self.assertEqual(
            {name: replay(record).winner for name, record in examples()},
            {
                "cycle-entered": None,
                "cycle-avoided": "blue",
                "bridge-built": "blue",
                "detour-too-late": None,
            },
        )
