import unittest
from itertools import product

from footsteps.board import optimistic_length

START = (0, 0)
GOAL = (2, 0)
OPEN = 255

# Displacement, exit bit on the source, entrance bit on the destination.
STEPS = (
    ((0, 1), 0x10, 0x04),  # north, enter from south
    ((1, 0), 0x20, 0x08),  # east, enter from west
    ((0, -1), 0x40, 0x01),  # south, enter from north
    ((-1, 0), 0x80, 0x02),  # west, enter from east
)


def exhaustive_length(board, start, goal, budget):
    """Try every cardinal walk of each length, including the zero-step walk."""
    for length in range(budget + 1):
        for walk in product(STEPS, repeat=length):
            pos = start
            for (dx, dy), exit_bit, entrance_bit in walk:
                dest = (pos[0] + dx, pos[1] + dy)
                if not (board.get(pos, OPEN) & exit_bit and board.get(dest, OPEN) & entrance_bit):
                    break
                pos = dest
            else:
                if pos == goal:
                    return length
    return None


class OptimisticLengthConformance(unittest.TestCase):
    def test_direct_crossing_or_detour(self):
        # The direct crossing needs a west entrance and an east exit on the middle tile.
        # Otherwise the four-step walk through the unbuilt squares to the north is open.
        for middle, shortest in (
            (0, 4),  # blocked
            (40, 2),  # west in, east out
            (OPEN, 2),
            (8, 4),  # west in only
            (32, 4),  # east out only
        ):
            board = {START: 48, (1, 0): middle, GOAL: 9}  # START sends N/E, GOAL admits N/W.
            for budget in range(5):
                with self.subTest(middle=middle, budget=budget):
                    expected = exhaustive_length(board, START, GOAL, budget)
                    self.assertEqual(expected, shortest if shortest <= budget else None)
                    self.assertEqual(optimistic_length(board, START, GOAL, budget), expected)

    def test_start_equals_goal(self):
        board = {GOAL: 0}
        for budget in range(5):
            with self.subTest(budget=budget):
                expected = exhaustive_length(board, GOAL, GOAL, budget)
                self.assertEqual(expected, 0)
                self.assertEqual(optimistic_length(board, GOAL, GOAL, budget), expected)
