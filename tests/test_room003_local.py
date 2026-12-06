"""Behavioral regression for the no-per-event-affordance ROOM-003 study."""
from __future__ import annotations

import io
import json
import shutil
from pathlib import Path
import unittest

from folunar import room003, room003_truth_reference as reference

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("bwrap"), "bubblewrap required for policy isolation")
class NoOracleRoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.trace = io.BytesIO()
        cls.world = room003.run_world("b09249e9daca5071", 0,
                                      ROOT / "experiments/room003_candidate.py", cls.trace)
        cls.rows = [json.loads(line) for line in cls.trace.getvalue().splitlines()]

    def test_stable_opaque_cues_allow_feedback_learning_without_action_oracle(self) -> None:
        replay = reference.replay_world(0, self.world["seed"], self.rows, set())
        self.assertEqual(replay, self.world)
        self.assertTrue(all(set(row["input"]) == {"kind", "tick", "token", "cue", "feedback"}
                            for row in self.rows))
        self.assertTrue(all(row["input"]["cue"].startswith("oid-") for row in self.rows))
        self.assertTrue(any(row["family"] is not None and row["useful"] for row in self.rows))
        self.assertTrue(any(row["family"] is not None and row["action"] != "IDLE"
                            and not row["useful"] for row in self.rows))
        self.assertGreater(replay["scores"]["A2"]["useful"], replay["scores"]["A3"]["useful"])

    def test_false_feedback_is_rejected_even_if_reported_consistently_later(self) -> None:
        forged = [dict(row) for row in self.rows]
        index = next(i for i, row in enumerate(forged[:-1]) if row["action"] != "IDLE")
        forged[index]["useful"] = not forged[index]["useful"]
        # A self-consistent pair of reported feedback fields cannot rewrite world truth.
        replacement = dict(forged[index + 1]["feedback"])
        replacement["useful"] = forged[index]["useful"]
        forged[index + 1]["feedback"] = replacement
        forged[index + 1]["input"] = {**forged[index + 1]["input"], "feedback": replacement}
        with self.assertRaisesRegex(AssertionError, "false verifier outcome"):
            reference.replay_world(0, self.world["seed"], forged, set())


if __name__ == "__main__":
    unittest.main()
