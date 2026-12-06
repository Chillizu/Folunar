"""Behavioral regression for identity-neutral lifetime state and matched probes."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from folunar import ind002, ind002_truth_reference as reference, room002

ROOT = Path(__file__).resolve().parents[1]


class IndividualizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="ind002-nonstudy-test-")
        cls.root = Path(cls.temp.name)
        cls.manifest = cls.root / "fixture-manifest.json"
        receipt = ind002.prepare("development", cls.manifest, ROOT, root=b"\x52" * 32)
        cls.manifest_sha = receipt["manifest_sha256"]
        cls.output = cls.root / "fixture-worlds"
        frozen = ind002.load_manifest(cls.manifest, cls.manifest_sha, "development", ROOT)
        cls.study_receipt = ind002.run_study(frozen, cls.output, cls.manifest_sha)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_same_life_replicates_state_different_lives_diverge_and_swap_follows_payload(self) -> None:
        replay = reference.replay(self.manifest, self.manifest_sha, self.output)
        self.assertEqual(replay["primary_probes"], 512)
        self.assertTrue(replay["summary"]["checks"]["same_life_replicate"])
        self.assertTrue(replay["summary"]["checks"]["separate_matched_probes"])
        self.assertEqual(replay["summary"]["metrics"]["swap_a_matches_b"], 1)
        self.assertEqual(replay["summary"]["metrics"]["swap_b_matches_a"], 1)
        self.assertGreater(replay["summary"]["metrics"]["disagreement"],
                           replay["summary"]["metrics"]["reset_disagreement"] + .3)
        self.assertEqual(replay["summary"]["metrics"]["state_bytes"], [40])

    def test_independent_replay_rejects_clone_specific_primary_probe(self) -> None:
        tampered = self.root / "forged-probe"
        shutil.copytree(self.output, tampered)
        target = tampered / "study-record.json"
        data = json.loads(target.read_bytes())
        data["worlds"][0]["primary"][0]["b_input"]["sample_id"] = "clone-B-leak"
        target.write_bytes(room002.encoded(data) + b"\n")
        with self.assertRaisesRegex(AssertionError, "independent S3/observation replay mismatch"):
            reference.replay(self.manifest, self.manifest_sha, tampered)


if __name__ == "__main__":
    unittest.main()
