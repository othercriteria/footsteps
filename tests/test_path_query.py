import unittest
from copy import deepcopy
from random import Random

from experiments.persistent_proposals import FixtureSeat
from footsteps.action_tools import xy
from footsteps.path_query import find_path
from footsteps.session import Session
from footsteps.table import Table


class PathQueryTests(unittest.TestCase):
    def test_directed_edges_require_both_sides_and_stop_at_exit(self):
        state = {
            "board": [((0, 0), 32), ((1, 0), 40), ((2, 0), 255)],
            "marker": [0, 0],
            "goal": [1, 0],
        }

        def path(**args):
            return find_path(state, args, {})

        self.assertEqual(path()["path"], [xy((0, 0)), xy((1, 0))])
        self.assertEqual(path(to_x=2, to_y=0)["path"], [])
        self.assertEqual(path(from_x=1, from_y=0)["steps"], 0)
        state["goal"] = [2, 0]
        self.assertEqual(path(from_x=1, from_y=0, to_x=0, to_y=0)["path"], [])
        state["board"][1] = ((1, 0), 32)
        self.assertIsNone(path()["steps"])
        with self.assertRaisesRegex(ValueError, "both"):
            path(to_x=1)
        with self.assertRaisesRegex(ValueError, "no tile"):
            path(from_x=4, from_y=0)

    def test_tied_shortest_routes_and_empty_gap(self):
        state = {
            "board": [(p, 255) for p in [(0, 0), (1, 0), (0, 1), (1, 1)]],
            "marker": [0, 0],
            "goal": [1, 1],
        }
        self.assertEqual(find_path(state, {}, {})["path"], [xy((0, 0)), xy((0, 1)), xy((1, 1))])
        state["board"] = [((0, 0), 255), ((1, 1), 255)]
        self.assertIsNone(find_path(state, {}, {})["steps"])

    def test_shortcut_wins_over_a_longer_northern_detour(self):
        positions = [(0, 0), (0, 1), (1, 1), (2, 1), (2, 0), (1, 0)]
        state = {"board": [(p, 255) for p in positions], "marker": [0, 0], "goal": [2, 0]}
        direct = find_path(state, {}, {})
        self.assertEqual(direct["path"], [xy((0, 0)), xy((1, 0)), xy((2, 0))])
        state["board"].pop()
        detour = find_path(state, {}, {})
        self.assertEqual(detour["path"], [xy(p) for p in positions[:-1]])

    def test_private_previews_pin_rotation_and_expire_on_commit(self):
        table = Table(
            {
                "start": [-1, -1],
                "goal": [0, 0],
                "roles": ["blue", "red"],
                "hands": [[188], [16]],
                "store": [44, 45, 41],
            },
            Random(1),
        )
        peer = FixtureSeat(table)
        table.join(1, 0)
        basic = Session(peer)
        self.assertNotIn("find_path", [t["function"]["name"] for t in basic.tools()])
        s = Session(peer, path_queries=True)

        def call(name, **args):
            return s.execute(name, args, s.tools(), s.snap["revision"])

        args = {"piece": "H1", "x": -1, "y": 0}
        self.assertNotIn(
            "preview_id", basic.execute("preview_placement", args, basic.tools(), table.revision)
        )
        other = deepcopy(table.view(1, 0))
        record = deepcopy(table.record)
        good = call("preview_placement", **args)["preview_id"]
        call("orient_tile", piece="H1", rotation=3)
        bad = call("preview_placement", **args)["preview_id"]
        self.assertNotEqual(good, bad)
        self.assertEqual(call("find_path", preview_id=good)["steps"], 2)
        self.assertIsNone(call("find_path", preview_id=bad)["steps"])
        self.assertIsNone(call("find_path")["steps"])
        self.assertEqual(call("find_path", preview_id=bad, to_x=-1, to_y=0)["steps"], 1)
        self.assertEqual(table.view(1, 0), other)
        self.assertEqual(table.record, record)
        call("place_tile", **args)
        with self.assertRaisesRegex(ValueError, "current revision"):
            call("find_path", preview_id=good)
        self.assertIsNone(call("find_path")["steps"])
