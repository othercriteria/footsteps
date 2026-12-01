import unittest
from collections import Counter
from copy import deepcopy

from experiments.rating_pilot import SEEDS, triplet
from experiments.rating_report import SHARED, effects, predict, score


class RatingPilot(unittest.TestCase):
    def test_schedule_balances_seats_on_both_sides(self):
        layouts = set()
        for seed in SEEDS:
            setup, arms = triplet(seed)
            seats = dict(arms)
            self.assertIsNone(seats["anchor"])
            self.assertEqual(arms, triplet(seed)[1])
            self.assertEqual(setup["roles"][seats["red"]], "red")
            self.assertEqual(setup["roles"][seats["blue"]], "blue")
            layouts.add((seats["red"], seats["blue"]))
        self.assertEqual(layouts, {(r, b) for r in range(3) for b in range(3) if r != b})

    def test_pooling_changes_dependence_and_preserves_both_marginals(self):
        for shared in (0, 2, 4):
            blue, red = Counter(), Counter()
            covariance = 0
            for (b, r), mass in effects(shared).items():
                blue[b] += mass
                red[r] += mass
                covariance += b * r * mass
            self.assertEqual(blue, red)
            self.assertEqual([blue[x] for x in range(-2, 3)], [n / 16 for n in (1, 4, 6, 4, 1)])
            self.assertEqual(covariance, shared / 4)

    def test_prediction_scores_red_games_from_the_correct_side(self):
        # Every candidate wins its own game. The fitted effects should favor its side.
        deals = [[True, True, False], [False, True, False]] * 2
        for shared in SHARED.values():
            anchor, blue, red = predict(deals, shared)
            self.assertAlmostEqual(anchor, 0.5)
            if shared is None:
                self.assertAlmostEqual(blue, red)
            else:
                self.assertGreater(blue, anchor)
                self.assertLess(red, anchor)

    def test_throwing_on_either_team_costs_one_paired_win(self):
        deals = {
            seed: {
                "anchor": {"winner": "blue" if i % 2 else "red"},
                "blue": {"winner": "blue"},
                "red": {"winner": "red"},
            }
            for i, seed in enumerate(SEEDS)
        }
        reference = score(deals)["flips"]
        for role, opponent in (("blue", "red"), ("red", "blue")):
            for seed in SEEDS:
                with self.subTest(seed=seed, role=role):
                    changed = deepcopy(deals)
                    changed[seed][role]["winner"] = opponent
                    after = score(changed)["flips"]
                    self.assertEqual(after[opponent], reference[opponent])
                    self.assertEqual(
                        after[role]["favorable"] - after[role]["unfavorable"],
                        reference[role]["favorable"] - reference[role]["unfavorable"] - 1,
                    )
