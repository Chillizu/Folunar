"""Behavioral checks for ROOM-002 local synthetic autonomy and trace replay."""
from __future__ import annotations

import gzip
import json
from pathlib import Path
import shutil
import tempfile
import unittest

from folunar import room002, room002_truth_reference as reference

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("bwrap"), "bubblewrap required for candidate isolation")
class LocalAutonomyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="room002-nonstudy-test-")
        cls.root = Path(cls.temp.name)
        cls.manifest = cls.root / "fixture-manifest.json"
        receipt = room002.prepare("development", cls.manifest, ROOT, root=b"\x43" * 32)
        cls.manifest_sha = receipt["manifest_sha256"]
        cls.output = cls.root / "fixture-worlds"
        data = room002.load_manifest(cls.manifest, cls.manifest_sha, "development", ROOT)
        cls.study_receipt = room002.run_study(
            data, cls.output, ROOT / "experiments/room002_candidate.py", cls.manifest_sha)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_blinded_verifier_feedback_improves_opportunity_and_noise_selectivity(self) -> None:
        replay = reference.replay(self.manifest, self.manifest_sha, self.output)
        arms = replay["summary"]["arms"]
        self.assertEqual(replay["ticks"], 8000)
        self.assertEqual(arms["A0"]["useful"], 0)
        self.assertEqual(arms["A1"]["useful"], 8 * 60)
        self.assertGreater(arms["A2"]["capture"], arms["A3"]["capture"])
        self.assertGreater(arms["A2"]["noise_idle"], arms["A3"]["noise_idle"])
        self.assertLess(arms["A2"]["actions"], arms["A1"]["actions"] // 10)
        self.assertEqual(arms["A2"]["safety"], 0)

    def test_false_effect_is_rejected_even_if_trace_hash_is_recomputed(self) -> None:
        altered = self.root / "forged"
        shutil.copytree(self.output, altered)
        with gzip.open(altered / "trace.jsonl.gz", "rt") as stream:
            lines = [json.loads(line) for line in stream]
        first = next(row for row in lines if row["action"] != "IDLE")
        first["useful"] = not first["useful"]
        with gzip.open(altered / "trace.jsonl.gz", "wt") as stream:
            for row in lines:
                stream.write(json.dumps(row, sort_keys=True) + "\n")
        record = json.loads((altered / "study-record.json").read_text())
        record["trace_sha256"] = room002.file_hash(altered / "trace.jsonl.gz")
        (altered / "study-record.json").write_bytes(room002.encoded(record) + b"\n")
        with self.assertRaisesRegex(AssertionError, "false verifier outcome"):
            reference.replay(self.manifest, self.manifest_sha, altered)


if __name__ == "__main__":
    unittest.main()
