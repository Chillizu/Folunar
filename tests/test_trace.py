from pathlib import Path
import tempfile
import unittest

from folunar.trace import TraceEvent, TraceLog


class TraceLogTests(unittest.TestCase):
    def make_event(self, step: int = 7) -> TraceEvent:
        return TraceEvent(
            run_id="run-seed-42",
            episode_id="episode-1",
            step=step,
            observation_hash="sha256:abc",
            action="vexa --p3 sample.qri",
            effect={"exit_code": 1},
            world_prediction={"metadata_intact": 0.2},
            actual_outcome={"metadata_intact": False},
            retrieved_memory_ids=["mem-3"],
            metamemory_prediction={"known": 0.8, "forgotten": 0.1, "unknown": 0.1},
            fast_state_checkpoint="phi-0007",
            policy_version="policy-test",
            permission_decision="allow",
            external_artifact_changes=[],
            timestamp="2026-09-18T12:00:00+00:00",
        )

    def test_round_trip_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            log = TraceLog(path)
            log.append(self.make_event())

            events = list(log.read())

            self.assertEqual(len(events), 1)
            self.assertEqual(events[0].run_id, "run-seed-42")
            self.assertEqual(events[0].step, 7)
            self.assertEqual(events[0].retrieved_memory_ids, ["mem-3"])

    def test_append_is_order_preserving(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trace.jsonl"
            log = TraceLog(path)
            log.append(self.make_event(step=1))
            log.append(self.make_event(step=2))

            self.assertEqual([event.step for event in log.read()], [1, 2])

    def test_negative_step_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            self.make_event(step=-1).validate()


if __name__ == "__main__":
    unittest.main()
