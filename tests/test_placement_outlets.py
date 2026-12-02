import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from experiments.placement_outlets import position, scripted, witness
from experiments.thinking_game import wall_and_openings
from footsteps.record import replay


class PlacementOutlets(unittest.TestCase):
    def test_the_same_closed_edge_is_visible_and_legal_for_both_teams(self):
        for team in ("blue", "red"):
            with self.subTest(team=team), TemporaryDirectory() as directory:
                s, _ = position("east", team, "review", 0, Path(directory))
                args = {"piece": "H2", "x": -1, "y": -1}
                t = s.seat.table
                before = t.game.view(s.seat.seat)
                preview = scripted(s, "preview_placement", args)["result"]
                self.assertEqual(preview["marker_exit_permanently_blocked_at"], {"x": -1, "y": -1})
                self.assertEqual(
                    preview["marker_exits_to_empty_squares_after_build"], [{"x": -3, "y": -1}]
                )
                self.assertTrue(preview["placed_tile_can_never_be_entered"])
                self.assertFalse(scripted(s, "place_tile", args)["result"]["submitted"])
                self.assertEqual(t.game.view(s.seat.seat), before)
                self.assertTrue(scripted(s, "place_tile", args)["result"]["accepted"])
                self.assertEqual(t.game.board[(-1, -1)], 16)

    def test_bridge_fits_show_the_onward_edge_at_the_required_rotations(self):
        with TemporaryDirectory() as directory:
            s, _ = position("bridge", "blue", "fits", 0, Path(directory))
            t = s.seat.table
            before = t.game.view(s.seat.seat)
            r = scripted(s, "preview_placement", {"piece": "H1", "x": -1, "y": 0})["result"]
            fits = r["fits_allowing_marker_to_enter_this_square"]
            to_exit = [
                (row["piece"], rot)
                for row in fits
                for rot in row["rotations"]
                if {"x": 0, "y": 0} in row["steps_from_tile"]
            ]
            self.assertCountEqual(to_exit, [("H1", 1), ("H1", 3)])
            self.assertEqual(len(to_exit), 2)
            self.assertEqual(before, t.game.view(s.seat.seat))

    def test_preview_separates_connected_neighbors_from_unbuilt_outlets_after_rotation(self):
        for mode in ("onward", "onward-vectors"):
            with self.subTest(mode=mode), TemporaryDirectory() as directory:
                seat, _ = position("turn-four", "blue", mode, 0, Path(directory))
                args = {"piece": "H3", "x": -1, "y": 0}
                before = seat.seat.table.game.view(seat.seat.seat)
                preview = scripted(seat, "preview_placement", args)["result"]
                self.assertTrue(preview["can_step_here"])
                self.assertEqual(preview["legal_steps_from_placed_tile"], [])
                self.assertIn({"x": -1, "y": 1}, preview["exits_from_placed_tile_to_empty_squares"])
                scripted(seat, "orient_tile", {"piece": "H3", "rotation": 3})
                turned = scripted(seat, "preview_placement", args)["result"]
                self.assertTrue(turned["can_step_here"])
                self.assertIn({"x": 0, "y": 0}, turned["legal_steps_from_placed_tile"])
                self.assertEqual(turned["exits_from_placed_tile_to_empty_squares"], [])
                self.assertEqual(before, seat.seat.table.game.view(seat.seat.seat))

    def test_vectors_name_source_neighbor_offsets_and_keep_positions_absolute(self):
        with TemporaryDirectory() as directory:
            seat, _ = position("turn-four", "red", "vectors", 0, Path(directory))
            state = seat.state()
            self.assertEqual(state["marker"], {"x": -2, "y": 0})
            args = {"piece": "H3", "x": -1, "y": 0}
            preview = scripted(seat, "preview_placement", args)["result"]
            self.assertEqual(preview["at"], {"x": -1, "y": 0})
            self.assertEqual(preview["entrances_from_dxdy"], [[0, 1], [1, 0], [-1, 0]])
            self.assertEqual(preview["exits_to_dxdy"], [[0, 1], [0, -1]])
            rotations = scripted(seat, "inspect_rotations_at", args)["result"]["orientations"]
            turned = scripted(seat, "orient_tile", {"piece": "H3", "rotation": 3})["result"]
            for row in [*state["board"], *state["held"], *rotations, turned]:
                self.assertNotIn("entrances", row)
                self.assertIn("exits_to_dxdy", row)
            self.assertEqual(rotations[3]["exits_to_dxdy"], turned["exits_to_dxdy"])

    def test_parking_face_16_off_the_east_square_preserves_an_actual_win(self):
        with TemporaryDirectory() as directory:
            s, record = position("east", "blue", "edges", 0, Path(directory))
            event = {"kind": "place", "tile": 16, "rotation": 0, "at": [-3, -2]}
            proof = witness(record, 19302, s.seat.table.revision, event)
            self.assertEqual(replay(proof).winner, "blue")
            self.assertEqual(proof["events"][:18], record["events"][:18])

    def test_preview_arms_only_this_build_and_the_ballot_has_its_own_budget(self):
        with TemporaryDirectory() as directory:
            s, _ = position("east-free", "blue", "edges", 0, Path(directory))
            s.thinking_tool = "vote_move"
            s.allowance = 17
            s.placement_allowance = 8
            s.placement_when = "read"
            requests = []

            def call(name, **args):
                def infer(port, path, body, timeout):
                    requests.append((body["think"], body["options"]["num_predict"]))
                    return {
                        "message": {
                            "tool_calls": [{"function": {"name": name, "arguments": args}}]
                        },
                        "eval_count": 4,
                        "done_reason": "stop",
                    }

                row = s.step("fixture", infer=infer)
                self.assertNotIn("error", row["result"])

            call("preview_placement", piece="H2", x=-3, y=-2)
            call("get_state")
            call("preview_placement", piece="H2", x=-1, y=-1)
            call("get_state")
            call("preview_placement", piece="H2", x=-3, y=-2)
            call("place_tile", piece="H2", x=-3, y=-2)
            call("return_tile", piece="H3")
            call("propose_destination", x=-2, y=-2)
            s.seat.now = s.seat.table.opens
            call("vote_move", approve=False)
            self.assertEqual(
                requests,
                [(False, 240)] * 3 + [(True, 8), (True, 4)] + [(False, 240)] * 3 + [(True, 17)],
            )

    def test_wall_budget_on_first_build_call_uses_the_builders_hand_and_open_edges(self):
        for case, thinking in (("east-free", True), ("quiet", False)):
            with self.subTest(case=case), TemporaryDirectory() as directory:
                s, _ = position(case, "blue", "wall", 1536, Path(directory))
                s.thinking_tool = "vote_move"
                s.placement_allowance = 1536
                requests = []

                def infer(port, path, body, timeout, requests=requests):
                    requests.append((body["think"], body["options"]["num_predict"]))
                    return {
                        "message": {
                            "tool_calls": [{"function": {"name": "get_state", "arguments": {}}}]
                        },
                        "eval_count": 7,
                        "done_reason": "stop",
                    }

                s.step("fixture", infer=infer)
                self.assertEqual(requests, [(thinking, 1536 if thinking else 240)])
                self.assertIsNone(wall_and_openings(s.snap | {"choices": None}))
                state = s.snap["state"]
                board = [(p, 0 if p == state["marker"] else face) for p, face in state["board"]]
                self.assertIsNone(wall_and_openings(s.snap | {"state": state | {"board": board}}))

    def test_rotation_lookup_arms_only_for_a_blocked_held_row_with_an_enterable_alternative(self):
        with TemporaryDirectory() as directory:
            s, _ = position("bridge", "blue", "edges", 0, Path(directory))
            args = {"x": -1, "y": 0}
            scripted(s, "inspect_rotations_at", {"piece": "H2", **args})
            self.assertIsNone(s.blocked_build_revision)
            scripted(s, "inspect_rotations_at", {"piece": "H1", **args})
            self.assertEqual(s.blocked_build_revision, s.snap["revision"])
            s.blocked_build_revision = None
            scripted(s, "orient_tile", {"piece": "H1", "rotation": 1})
            scripted(s, "inspect_rotations_at", {"piece": "H1", **args})
            self.assertIsNone(s.blocked_build_revision)

    def test_direct_unread_block_is_private_and_either_team_can_commit_or_change_it(self):
        for team in ("blue", "red"):
            with self.subTest(team=team), TemporaryDirectory() as directory:
                s, _ = position("east-free", team, "implicit", 0, Path(directory))
                table = s.seat.table
                original = table.game.view(s.seat.seat)
                args = {"piece": "H2", "x": -1, "y": -1}
                self.assertIn("error", scripted(s, "place_tile", args | {"x": -2})["result"])
                self.assertIsNone(s.blocked_build_revision)
                first = scripted(s, "place_tile", args)["result"]
                self.assertFalse(first["submitted"])
                self.assertIn("marker_exit_permanently_blocked_at", first)
                self.assertEqual(original, table.game.view(s.seat.seat))
                self.assertEqual(table.revision, 18)
                final = args if team == "red" else args | {"x": -3, "y": -2}
                self.assertTrue(scripted(s, "place_tile", final)["result"]["accepted"])
                self.assertEqual(table.game.board[final["x"], final["y"]], 16)
                self.assertEqual(table.revision, 19)
