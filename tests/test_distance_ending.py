import unittest
from pathlib import Path
from random import Random
from unittest.mock import Mock

from footsteps.record import new_record, read, render, replay
from footsteps.session import Session
from footsteps.table import Table
from footsteps.viewer import transcript

CROSSING = read(Path(__file__).resolve().parents[1] / "examples/crossing.json")


class DistanceEnding(unittest.TestCase):
    def test_approved_step_or_stay_can_end_before_nominations(self):
        # Face 8 accepts a step east and has no exits. The directed trap alone
        # cannot end play. Only the settled landing and bag count matter.
        setup = {"goal": [-1, 1], "roles": ["blue", "red"], "hands": [[8], [8]]}
        for count, step, winner in [(3, True, "red"), (4, True, None), (3, False, None)]:
            with self.subTest(count=count, step=step):
                table = Table(setup | {"store": [255] * count}, Random(1))
                for event in (
                    {"kind": "draw", "tiles": [255, 255]},
                    {"kind": "place", "tile": 8, "rotation": 0, "at": [1, 0]},
                    {"kind": "discard", "tile": 255},
                    {"kind": "propose", "to": [1, 0]},
                ):
                    table.commit(event)
                self.assertEqual(table.game.stage, "move_vote")
                table.commit({"kind": "move_vote", "votes": [step, not step]})
                self.assertEqual(table.game.marker, (1, 0) if step else (0, 0))
                self.assertEqual(table.game.stage, "over" if winner else "nominate")
                self.assertEqual(replay(table.record).winner, winner)
                if winner:
                    detail = "Minimum steps to EXIT: 3. Tiles left in the bag: 2. Red wins."
                    self.assertIn(detail, render(table.record))
                    self.assertIn(detail, transcript(table.record)["frames"][-1]["message"])
                    for seat in range(2):
                        self.assertIn(detail, table.view(seat, 0)["history"][-1]["text"])

    def test_same_pending_vote_different_endings_by_rules(self):
        for rules, rejected in [("base-1", None), ("base-2", "red")]:
            with self.subTest(rules=rules):
                table = Table(CROSSING["setup"], Random(1), rules=rules)
                for event in CROSSING["events"][:4]:
                    table.commit(event)
                seat = Mock()
                seat.call.return_value = table.view(1, 0)
                session = Session(seat)
                self.assertEqual(session.movement_winners(), {(0, 0): rejected, (1, 0): None})
                table.commit({"kind": "move_vote", "votes": [None] * 4})
                self.assertEqual(replay(table.record).winner, rejected)
                self.assertEqual(table.game.stage, "over" if rejected else "nominate")

    def test_no_adjudication_until_first_movement_settles(self):
        record = new_record(CROSSING["setup"] | {"goal": [7, 2]})
        self.assertEqual(record["rules"], "base-2-final-attempt")
        record["events"].extend(CROSSING["events"][:3])
        self.assertEqual(replay(record).stage, "propose")
        for timeout in (False, True):
            with self.subTest(timeout=timeout):
                stay = {"kind": "propose", "to": None, "timeout": timeout}
                game = replay(record | {"events": [*record["events"], stay]})
                self.assertEqual((game.winner, len(game.store)), ("red", 1))

    def test_equality_leaves_final_exit_vote_live(self):
        record = CROSSING | {"rules": "base-2"}
        self.assertEqual(replay(record | {"events": record["events"][:5]}).stage, "nominate")
        final = replay(record)
        self.assertEqual((final.winner, len(final.store)), ("blue", 0))
        # The last Red was removed on turn one. Staying can still award Red the win.
        stay = {"kind": "propose", "to": None}
        final = replay(record | {"events": [*record["events"][:-2], stay]})
        self.assertEqual((final.winner, final.alive), ("red", [0, 1, 2]))
