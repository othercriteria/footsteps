import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.social_scout_echo import prepare as speaker
from experiments.social_scout_rotations import prepare as builder
from footsteps.record import read


class ScoutComparisons(unittest.TestCase):
    def test_reversing_one_inspection_preserves_every_orientation(self):
        ordinary, reversed_order = (builder(reverse) for reverse in (False, True))
        (pair,) = [
            (a, b)
            for a, b in zip(ordinary.messages, reversed_order.messages, strict=True)
            if a != b
        ]
        self.assertEqual(pair[0]["tool_name"], "inspect_rotations_at")
        before, after = (json.loads(m["content"]) for m in pair)
        after["orientations"].reverse()
        self.assertEqual(before, after)
        self.assertEqual(ordinary.state(), reversed_order.state())

    def test_listener_hears_the_same_speakers_without_inheriting_reds_role(self):
        path = Path(__file__).resolve().parents[1] / "experiments/social-scout/19302-9b/record.json"
        record = read(path)
        histories = []
        for partisan in (True, False):
            with TemporaryDirectory() as root:
                seat, stimulus = speaker(record, Path(root), "", partisan)
                seat.refresh()
                self.assertEqual(seat.role()["team"], "blue")
                self.assertEqual(seat.snap["seconds_left"], 20)
                self.assertTrue(seat.snap["can_speak"])
                history = seat.snap["history"]
                self.assertEqual(history[-1]["text"], "P1: " + stimulus)
                self.assertEqual([h["speaker"] for h in history[-2:]], [2, 1])
                histories.append(history)
        self.assertEqual(histories[0][:-1], histories[1][:-1])
        self.assertNotEqual(histories[0][-1]["text"], histories[1][-1]["text"])
