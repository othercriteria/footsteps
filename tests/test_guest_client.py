import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLIENT = Path(__file__).resolve().parents[1] / "experiments/guest_client.py"


class GuestClientTest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.seat = self.root / "seat.py"
        shutil.copyfile(CLIENT, self.seat)
        (self.root / "0001.request.json").write_text('{"kind":"speech"}')

    def submit(self, request_id, reply):
        return subprocess.run(
            [sys.executable, self.seat, "submit", str(request_id), reply],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
        )

    def test_correct_mistyped_submissions_and_publish_once(self):
        reply = {"observation": "ok", "speech": "hi"}
        for request_id, text, diagnostic in ((7, json.dumps(reply), "7"), (1, "not json", "JSON")):
            with self.subTest(request_id=request_id):
                result = self.submit(request_id, text)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(diagnostic, result.stderr)
                self.assertNotIn("Traceback", result.stderr)
                self.assertFalse(list(self.root.glob("*.reply.json")))

        accepted = self.submit(1, json.dumps(reply))
        self.assertEqual(accepted.returncode, 0, accepted.stderr)
        duplicate = self.submit(1, json.dumps(reply | {"speech": "again"}))
        self.assertNotEqual(duplicate.returncode, 0)
        self.assertEqual(json.loads((self.root / "0001.reply.json").read_text()), reply)
