import unittest
from pathlib import Path

from experiments.efficiency_audit import decisions
from footsteps.record import new_record, read


class DecisionCreditingTest(unittest.TestCase):
    def test_owed_choices_on_the_final_turn(self):
        for goal, events, owed in (
            ([2, 0], [], []),
            (
                [1, 0],
                [{"kind": "propose", "to": [1, 0]}, {"kind": "move_vote", "votes": [True]}],
                ["propose", "move_vote"],
            ),
        ):
            with self.subTest(goal=goal):
                game = new_record({"roles": ["blue"], "hands": [[]], "goal": goal, "store": [5]})
                game["events"] = [{"kind": "final_attempt"}, *events]
                self.assertEqual([stage for _, _, stage, _, _ in decisions(game)], owed)

    def test_historical_draw_stays_automatic(self):
        game = read(Path(__file__).resolve().parents[1] / "examples/crossing.json")
        self.assertNotIn("draw", [stage for _, _, stage, _, _ in decisions(game)])
