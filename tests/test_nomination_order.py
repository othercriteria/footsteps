import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.nomination_order import CASES, continuations, position


class NominationOrder(unittest.TestCase):
    def test_every_displayed_successor_matches_the_referee_without_submitting_a_nomination(self):
        for case in CASES:
            with self.subTest(case=case), TemporaryDirectory() as tmp:
                seat, _ = position(case, Path(tmp), "branches")
                table = seat.seat.table
                revision = table.revision
                state = seat.state()
                display = state["if_play_continues_and_all_remaining_nominators_pass"]
                candidates = display["next_turn_if_vote_removes_nominee"]
                self.assertCountEqual(
                    [r["nominee"] for r in candidates],
                    [r["seat"] for r in state["eligible_nominees"]],
                )
                for row in candidates:
                    facts = continuations(table, row["nominee"])
                    self.assertEqual(row["next_seat"], facts["next_builder_if_removed"])
                    self.assertEqual(
                        display["next_turn_if_you_pass_or_vote_fails"],
                        facts["next_builder_if_pass"],
                    )
                    self.assertEqual(facts["next_builder_if_failed"], facts["next_builder_if_pass"])
                    self.assertTrue(facts["target_can_vote_pending"])
                self.assertEqual(table.revision, revision)
                self.assertEqual(table.game.stage, "nominate")
