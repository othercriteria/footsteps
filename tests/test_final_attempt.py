import unittest
from itertools import product
from random import Random
from unittest.mock import Mock

from experiments.final_attempt import compare
from experiments.nomination_publicity import majority_witness
from footsteps.game import FINAL_ATTEMPT_RULES
from footsteps.record import render, replay
from footsteps.seat_tools import query
from footsteps.session import Session
from footsteps.table import Table
from footsteps.viewer import transcript


class FinalAttempt(unittest.TestCase):
    def opening(self, goal, seats=2):
        setup = {
            "roles": ["red"] + ["blue"] * (seats - 1),
            "hands": [[40] for _ in range(seats)],
            "store": [87],
            "goal": list(goal),
        }
        table = Table(setup, Random(3), rules=FINAL_ATTEMPT_RULES, seconds=2, discussion=1)
        for seat in range(seats):
            table.join(seat, 0)
        return table

    def test_one_tile_at_setup_draws_nothing_and_only_offers_exit(self):
        table = self.opening((1, 0))
        self.assertEqual(table.record["events"], [{"kind": "final_attempt"}])
        self.assertEqual(table.choices(0, 0), {"to": [None, (1, 0)]})
        self.assertEqual(table.game.hands, [[40], [40]])
        self.assertEqual(table.game.store, [87])
        self.assertFalse(table.game.placements)
        self.assertEqual(table.game.upcoming_builders(), [])
        table.submit(0, 1, {"to": [1, 0]}, 0)
        self.assertTrue(table.view(1, 0)["can_speak"])
        snap = table.view(1, 1)
        peer = Mock()
        peer.call.return_value = snap
        session = Session(peer, movement_context=True)
        self.assertEqual(session.state()["store_count"], 1)
        self.assertEqual(session.opportunity()["moves_after_this"], 0)
        self.assertEqual(session.movement_winners(), {(0, 0): "red", (1, 0): "blue"})
        comparison = query(snap, "compare_landings", {})
        self.assertEqual(comparison["moves_after_this"], 0)
        self.assertEqual([row["winner"] for row in comparison["landings"]], ["red", "blue"])
        table.tick(3)
        self.assertEqual(table.record["events"][-1]["votes"], [None, None])
        self.assertEqual(table.game.winner, "red")
        self.assertIsNone(table.floor_turns[-1]["tile_at"])
        self.assertIn("ended short of EXIT", render(table.record))
        frames = transcript(table.record)["frames"]
        self.assertEqual([f["store_count"] for f in frames], [1] * 4)
        self.assertNotIn("roles", frames[1])

    def test_last_ballot_outcomes_including_absent_builder_and_tied_vote(self):
        for seats in (2, 3):
            for ballots in product((True, False, None), repeat=seats):
                with self.subTest(ballots=ballots):
                    table = self.opening((0, 1), seats)
                    table.commit({"kind": "propose", "to": [0, 1]})
                    table.commit({"kind": "move_vote", "votes": list(ballots)})
                    yes = ballots.count(True)
                    approve = 2 * yes > seats or (2 * yes == seats and ballots[0] is True)
                    self.assertEqual(replay(table.record).winner, "blue" if approve else "red")

    def test_closed_exit_and_missed_or_declined_open_attempt(self):
        closed = self.opening((1, 1))
        self.assertEqual(closed.game.winner, "red")
        self.assertEqual(closed.record["events"], [{"kind": "final_attempt"}])
        self.assertIn("no legal step", render(closed.record))
        for timeout in (False, True):
            table = self.opening((1, 0))
            if timeout:
                table.tick(2)
            else:
                table.submit(0, table.revision, {"to": None}, 0)
            self.assertEqual(table.record["events"][-1].get("timeout", False), timeout)
            self.assertEqual(replay(table.record).winner, "red")

    def test_previous_turn_keeps_nominations_and_a_blocked_edge_ends_next_turn(self):
        setup = {"goal": [2, 0], "roles": ["blue", "red"], "hands": [[8], [1]], "store": [0, 0]}
        table = Table(setup, Random(0), rules=FINAL_ATTEMPT_RULES)
        for event in (
            {"kind": "draw", "tiles": [0, 0]},
            {"kind": "place", "at": [1, 0], "tile": 8, "rotation": 0},
            {"kind": "discard", "tile": 0},
            {"kind": "propose", "to": [1, 0]},
            {"kind": "move_vote", "votes": [True, True]},
        ):
            table.commit(event)
        self.assertEqual(table.game.stage, "nominate")
        for _ in range(2):
            table.commit({"kind": "nominate", "target": None})
        self.assertEqual(
            (table.game.actor, table.game.turn, table.game.stage), (1, 2, "final_attempt")
        )
        table.open_decision(0)
        self.assertEqual((table.game.winner, len(table.game.store)), ("red", 1))
        self.assertEqual(len(table.game.placements), 1)

    def test_no_final_build_and_no_step_back_even_when_the_edge_is_open(self):
        # Choose an all-open center in place of face 40 on the majority fork.
        r = majority_witness(True)
        r["setup"]["hands"][0] = [255]
        r["events"][1]["tile"] = 255
        final = r["events"][:9] + [{"kind": "final_attempt"}]
        r = r | {"rules": FINAL_ATTEMPT_RULES, "events": final}
        g = replay(r)
        self.assertEqual(g.proposal_steps(), [g.goal])
        for event in ({"kind": "propose", "to": [0, 0]}, {"kind": "draw", "tiles": [18]}):
            with self.assertRaises(ValueError):
                g.apply(event)
        for approve in (False, True):
            self.assertEqual(compare(majority_witness(approve))["blue" if approve else "red"], 1)
