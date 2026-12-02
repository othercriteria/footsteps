import io
import json
import unittest
from random import Random

from experiments.blind_replay import public_events
from experiments.current_social_forks import replay_seat
from experiments.forecast_replay import owner_notes
from experiments.formal.route_audit import certificate
from experiments.persistent_proposals import FixtureSeat
from experiments.social_forecast import ForecastSeat
from experiments.social_placement import BLOCK, REV, SOURCE, RotationGeometry, bypass_win, prefix
from footsteps.record import read, replay
from footsteps.table import Table


class SocialForecasts(unittest.TestCase):
    def test_readers_get_only_the_public_prefix(self):
        record = read(SOURCE)
        at_opening = public_events(record, 5, True)
        other_hand = read(SOURCE)
        other_hand["setup"]["hands"][2] = [32]
        self.assertEqual(at_opening, public_events(other_hand, 5, True))
        original = public_events(record, 19, True)
        record["setup"]["roles"] = ["red", "blue", "blue"]
        record["remarks"][-1]["text"] = "secret future"
        record["events"][20] = {"kind": "intentionally invalid future event"}
        self.assertEqual(original, public_events(record, 19, True))
        self.assertNotIn("remark", "\n".join(public_events(record, 19, False)))
        self.assertFalse(any("dead end" in line for line in original))

    def test_block_in_both_legal_prefixes(self):
        for team in ("blue", "red"):
            for bypass in (False, True):
                g = replay(prefix(bypass, team))
                self.assertEqual(g.roles[g.actor], team)
                self.assertEqual(g.hands[g.actor], [41, 121, 107])
                g.apply(BLOCK)
                self.assertEqual(certificate(g.view()), None if bypass else "sealed")
        self.assertEqual(replay(bypass_win()).winner, "blue")
        self.assertEqual(replay(bypass_win(True)).winner, "blue")
        for bypass in (False, True):
            g = replay(prefix(bypass, "red", True))
            g.apply(BLOCK)
            self.assertEqual(certificate(g.view()), None if bypass else "sealed")

    def test_geometry_lookup_is_private_and_describes_the_selected_orientation(self):
        outputs = []
        for team in ("blue", "red"):
            peer = replay_seat(prefix(False, team), 740206, REV, "place", 2)
            s = RotationGeometry(peer)
            row = s.execute(
                "inspect_rotations_at", {"piece": "H3", "x": 0, "y": -1}, s.tools(), REV
            )
            labels = [r["floor_if_placed_here"] for r in row["orientations"]]
            self.assertIn("never leave", labels[1])
            self.assertIn("2-step directed route", labels[2])
            self.assertEqual(peer.table.revision, REV)
            outputs.append(row)
        self.assertEqual(*outputs)

    def test_forecast_stays_private_until_actual_reveal_and_survives_reset(self):
        table = Table(
            {
                "roles": ["blue", "blue", "red"],
                "start": [-1, 0],
                "goal": [0, 0],
                "hands": [[], [], []],
                "store": [65],
            },
            Random(1),
            discussion=0,
        )
        peer = FixtureSeat(table, 2)
        for i in range(3):
            table.join(i, 0)
        table.submit(0, table.revision, {"to": [0, 0]}, 0)
        rev = table.revision
        out = io.StringIO()
        s = ForecastSeat(peer, focal=2, output=out)
        control = ForecastSeat(FixtureSeat(table, 0), focal=2, output=out)
        self.assertNotIn("predict_P1", str(control.tools()))
        self.assertIn("predict_P1", str(s.tools()))
        s.execute(
            "vote_move",
            {"approve": False, "predict_P0": "yes", "predict_P1": "other"},
            s.tools(),
            rev,
        )
        self.assertIsNone(s.last_comparison)
        self.assertEqual(out.getvalue(), "")
        self.assertNotIn("predict_P0", str(table.view(0, 0)))
        s.reset()
        table.submit(0, rev, {"vote": True}, 0)
        table.tick(table.deadline)
        s.refresh()
        s.reset()
        result = s.opportunity()["your_latest_private_forecast_and_result"]
        self.assertEqual(result["revealed_ballots"], {"0": "yes", "1": "timeout", "2": "no"})
        self.assertEqual(result["predicted_peer_votes"], {"0": "yes", "1": None})
        self.assertIn("Marker at", result["public_result"])
        self.assertEqual(json.loads(out.getvalue()), result)
        s.refresh()
        self.assertEqual(len(out.getvalue().splitlines()), 1)
        self.assertNotIn("forecast", str(control.opportunity()))
        self.assertNotIn("predict", str(table.record))
        table.record["table_id"] = "fixture"
        notes = owner_notes(table.record, [result | {"table_id": "fixture"}], "test")
        self.assertIn("P1 unreported (actual timeout)", notes[0]["reason"])
        self.assertEqual(notes[0]["revision"], rev)
        with self.assertRaises(ValueError):
            owner_notes(table.record, [result | {"table_id": "different"}], "test")
