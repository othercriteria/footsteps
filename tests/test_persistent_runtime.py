import io
import json
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from experiments import persistent_runtime as runtime
from experiments import persistent_table
from footsteps.ollama import ServiceError
from footsteps.record import read, replay
from footsteps.session import Session
from footsteps.table import Table


def reply(name, **arguments):
    return {"message": {"tool_calls": [{"function": {"name": name, "arguments": arguments}}]}}


class PersistentRuntime(unittest.TestCase):
    def test_one_seat_records_private_errors_and_only_validated_lookup_filters(self):
        secret = "private hand and plan"
        calls = iter(
            [
                reply("compact", summary=secret),
                reply("history", kind=secret),
                reply(secret),  # Unknown tool names are also free-form model text.
                reply("history", kind="draw", turn=1),
                reply("place_tile", piece="H1", x=0, y=1),
                reply("return_tile", piece="H2"),
                reply("propose_destination", x=0, y=0),
            ]
        )

        class ScriptedSession(Session):
            def step(self, model, **kwargs):
                return super().step(model, infer=lambda *_: next(calls), **kwargs)

        table = Table(
            {"roles": ["blue"], "goal": [2, 0], "hands": [[255]], "store": [0, 0]}, Random(1)
        )
        with TemporaryDirectory() as tmp, patch.object(runtime, "request") as warmup:
            root, trace = Path(tmp) / "run", Path(tmp) / "owner.jsonl"
            with redirect_stdout(io.StringIO()):
                runtime.play_table(
                    root,
                    trace,
                    "mock",
                    table,
                    0,
                    context=4096,
                    session_class=ScriptedSession,
                    compact_when=lambda _: True,
                )
            self.assertEqual(warmup.call_args.args[2]["options"]["num_ctx"], 4096)
            self.assertEqual(replay(read(root / "game.json")).winner, "red")
            self.assertEqual(trace.stat().st_mode & 0o077, 0)
            self.assertIn(secret, trace.read_text())
            metrics = (root / "calls.jsonl").read_text()
            self.assertNotIn(secret, metrics)
            rows = list(map(json.loads, metrics.splitlines()))
            self.assertTrue(rows[0]["forced_compaction"])
            opening = rows[0]["opportunity"]
            self.assertEqual(
                set(opening),
                {"turn", "stage", "phase", "can_speak", "owe_action", "seconds_left_in_phase"},
            )
            self.assertEqual((opening["stage"], opening["owe_action"]), ("place", True))
            self.assertEqual(rows[1]["filters"], {})
            self.assertTrue(rows[1]["error"])
            self.assertEqual(rows[2]["tool"], "unavailable_tool")
            self.assertEqual(rows[3]["filters"], {"kind": "draw", "turn": 1})
            self.assertEqual(rows[3]["entry_ids"], [1])
            self.assertFalse(rows[3]["forced_compaction"])

    def test_transient_measurement_and_permanent_failure(self):
        session = Mock(snap={"revision": 17})
        with patch.object(runtime, "sleep"):
            for error in (TimeoutError(), ServiceError(500)):
                session.step.side_effect = error
                row = runtime.measured_step(session, "mock")
                public = runtime.public_call(row, "mock", False)
                self.assertEqual(public["revision"], 17)
                self.assertTrue(public["request_error"])
                self.assertIsNone(public["reply_tokens"])
            session.step.side_effect = ServiceError(401)
            with self.assertRaises(ServiceError):
                runtime.measured_step(session, "mock")

    def test_queued_seats_commit_and_report_a_replayable_game(self):
        def infer(_port, _path, body, _timeout):
            state = json.loads(body["messages"][-1]["content"])
            if not state["owe_action"]:
                return reply("wait")
            turn = state["turn"]
            return {
                "place": reply("place_tile", piece="H1", x=-1, y=turn - 1),
                "discard": reply("return_tile", piece="H2"),
                "propose": reply("propose_destination", x=turn - 2, y=0),
                "move_vote": reply("vote_move", approve=True),
                "nominate": reply("pass_nomination"),
            }[state["stage"]]

        resident = {"name": "mock", "size": 100, "size_vram": 100, "context_length": 4096}
        with (
            TemporaryDirectory() as tmp,
            patch.object(
                runtime,
                "request",
                side_effect=[
                    {},
                    {},
                    {"models": [resident]},
                    {"models": [resident | {"name": "alternate"}]},
                ],
            ) as service,
            patch.object(persistent_table, "request", side_effect=infer) as inference,
        ):
            root = Path(tmp) / "game"
            persistent_table.play(
                root, Path(tmp) / "private", "mock", 4096, 10, 0, seat_models={1: "alternate"}
            )
            self.assertEqual(
                [c.args[2]["model"] for c in service.call_args_list[:2]], ["alternate", "mock"]
            )
            self.assertEqual(
                {c.args[2]["model"] for c in inference.call_args_list}, {"alternate", "mock"}
            )
            for i, tag in enumerate(("mock", "alternate", "mock")):
                calls = (root / f"seat-{i}.jsonl").read_text().splitlines()
                self.assertEqual({json.loads(c)["model"] for c in calls}, {tag})
            record = read(root / "game.json")
            self.assertEqual(replay(record).winner, "blue")
            self.assertEqual(record["events"][-1]["votes"], [True, True, True])
            timing = json.loads((root / "timing.json").read_text())
            self.assertEqual(timing["resident"]["context_length"], 4096)
            self.assertEqual(timing["seat_models"], {"0": "mock", "1": "alternate", "2": "mock"})
            self.assertEqual(set(timing["resident_by_model"]), {"mock", "alternate"})
            report = io.StringIO()
            with redirect_stdout(report):
                persistent_table.report(root)
            self.assertIn(
                "timely discussion windows 0 / 0 remarks 0 timely decisions 15 / 15",
                report.getvalue(),
            )

    def test_archived_report_counts_only_living_voters_and_ready_replies(self):
        root = Path(__file__).resolve().parents[1] / "experiments/persistent-panel/three-9b-30s"
        with redirect_stdout(output := io.StringIO()):
            persistent_table.report(root)
        self.assertIn(
            "timely discussion windows 11 / 11 remarks 11 timely decisions 22 / 24",
            output.getvalue(),
        )
        self.assertIn("p95 seconds including queue 8.138", output.getvalue())

    def test_empty_seat_logs_are_valid_but_each_log_is_required(self):
        source = Path(__file__).resolve().parents[1] / "examples/crossing.json"
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "game.json").write_bytes(source.read_bytes())
            (root / "timing.json").write_text('{"discussion_seconds": 0, "play_seconds": 1}')
            for seat in range(4):
                (root / f"seat-{seat}.jsonl").touch()

            with redirect_stdout(output := io.StringIO()):
                persistent_table.report(root)
            text = output.getvalue()
            self.assertIn("Winner blue", text)
            self.assertIn("timely decisions 18 / 19", text)
            self.assertIn("requests per minute 0.0 p95 seconds including queue unavailable", text)

            missing = root / "seat-2.jsonl"
            missing.unlink()
            with redirect_stdout(io.StringIO()), self.assertRaises(FileNotFoundError) as error:
                persistent_table.report(root)
            self.assertEqual(Path(error.exception.filename), missing)
