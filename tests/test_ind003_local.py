"""Paired pre/post readaptation checks; all seeds are non-study fixtures."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from folunar import ind003, ind003_truth_reference as reference, room002

ROOT = Path(__file__).resolve().parents[1]


class PairedReadaptationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ind003-nonstudy-test-")
        cls.root = Path(cls.temp.name)
        cls.manifest = cls.root / "fixture-manifest.json"
        receipt = ind003.prepare("development", cls.manifest, ROOT, root=b"\x53" * 32)
        cls.manifest_sha = receipt["manifest_sha256"]
        cls.output = cls.root / "fixture-worlds"
        frozen = ind003.load_manifest(cls.manifest, cls.manifest_sha, "development", ROOT)
        cls.study_receipt = ind003.run_study(frozen, cls.output, cls.manifest_sha)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_common_gain_is_paired_on_all_four_identical_probe_sets(self) -> None:
        result = reference.replay(self.manifest, self.manifest_sha, self.output)
        self.assertEqual(result["paired_common_probes_per_phase"], 512)
        self.assertTrue(result["summary"]["checks"]["paired_pre_post_common"])
        record = json.loads((self.output / "study-record.json").read_bytes())
        for world in record["worlds"]:
            score = world["score"]
            self.assertEqual(score["a_improvement"], score["a_post_common"] - score["a_pre_common"])
            self.assertEqual(score["b_improvement"], score["b_post_common"] - score["b_pre_common"])
            for milestone in ("5", "10", "20", "40"):
                self.assertEqual([row["a_hash"] for row in world["pre_common"]],
                                 [row["a_hash"] for row in world["curves"][milestone]])
                self.assertEqual([row["b_hash"] for row in world["pre_common"]],
                                 [row["b_hash"] for row in world["curves"][milestone]])

    def test_unpaired_primary_grid_is_rejected_as_common_baseline(self) -> None:
        world = ind003.run_world("0000000000009230", 0)
        correct = world["score"]["a_pre_common"]
        self.assertNotEqual(correct, sum(row["a"] == row["label_common"] for row in world["primary"])/64)
        world["pre_common"] = world["primary"]
        score = ind003.paired_score(world)
        self.assertFalse(score["paired_probe_identity"])

    def test_rehashed_forged_pre_common_probe_is_rejected_by_reference(self) -> None:
        altered = self.root / "forged"
        shutil.copytree(self.output, altered)
        path = altered / "study-record.json"
        record = json.loads(path.read_bytes())
        record["worlds"][0]["pre_common"][0]["b_input"]["sample_id"] = "changed"
        path.write_bytes(room002.encoded(record) + b"\n")
        with self.assertRaisesRegex(AssertionError, "independently paired S3 replay mismatch"):
            reference.replay(self.manifest, self.manifest_sha, altered)


if __name__ == "__main__":
    unittest.main()
