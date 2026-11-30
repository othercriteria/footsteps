import unittest

from experiments.formal.route_audit import audit, opportunities
from footsteps.record import new_record, starting_game


class RouteAudit(unittest.TestCase):
    def final_record(self, exit_x):
        return new_record({"roles": ["blue"], "goal": [exit_x, 0], "hands": [[]], "store": [0]})

    def test_open_exit_has_one_opportunity_through_reveal(self):
        record = self.final_record(1)
        record["events"] = [
            {"kind": "final_attempt"},
            {"kind": "propose", "to": [1, 0]},
            {"kind": "move_vote", "votes": [True]},
        ]
        game = starting_game(record)
        for event in record["events"]:
            self.assertEqual(opportunities(game.view()), 1)
            game.apply(event)
        self.assertEqual(audit(record), ("blue", None))

    def test_blocked_opening_settles_without_player_decisions(self):
        record = self.final_record(2)
        record["events"] = [{"kind": "final_attempt"}]
        self.assertEqual(audit(record), ("red", (0, 1, "final_attempt", 1, "distance", 0, 0)))
