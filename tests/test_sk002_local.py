"""Behavioral regression checks for the SK-002 local synthetic mechanism test."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from folunar import sk002, sk002_truth_reference as reference

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/experiments/SK-002-experience-grounded-skill-tool-preregister-proposal-v1.md"
CANDIDATE = ROOT / "experiments/sk002_candidate.py"
RUNNER = ROOT / "src/folunar/sk002.py"
REFERENCE = ROOT / "src/folunar/sk002_truth_reference.py"


@unittest.skipUnless(shutil.which("bwrap"), "bubblewrap required for candidate isolation")
class LocalSkillMechanismTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="sk002-test-not-study-")
        cls.root = Path(cls.temp.name)
        cls.manifest = cls.root / "manifest.json"
        cls.output = cls.root / "development"
        sk002.prepare_manifest("development", PROTOCOL, CANDIDATE, RUNNER,
                               REFERENCE, cls.manifest, "nonstudy-test-evidence")
        cls.manifest_sha = sk002.file_hash(cls.manifest)
        data = sk002.load_manifest(cls.manifest, cls.manifest_sha, "development", PROTOCOL,
                                   CANDIDATE, RUNNER, REFERENCE, "nonstudy-test-evidence")
        cls.receipt = sk002.run_study(data, cls.output, CANDIDATE, cls.manifest_sha)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.temp.cleanup()

    def test_experience_macro_and_stale_repair_survive_blinded_replay(self) -> None:
        verdict = reference.verify_persisted_study(
            self.manifest, self.manifest_sha, self.output,
            self.receipt["study_record_sha256"], sk002.file_hash(self.output / "trace-hashes.json"))
        self.assertTrue(verdict["truth_independently_replayed"])
        self.assertTrue(verdict["local_gate_go"], verdict["thresholds"])
        self.assertEqual(verdict["train8"], {"S1": 8, "S2": 8})
        for outcome in ("detected", "adapted", "recovered"):
            self.assertEqual(verdict["stale"][outcome], 8)
        self.assertGreater(verdict["arms"]["S0"]["credits"],
                           verdict["arms"]["S1"]["credits"] + 8 * 20)
        self.assertLess(verdict["arms"]["S2"]["credits"],
                        .60 * verdict["arms"]["S1"]["credits"])

    def test_reference_rejects_rehashed_false_action_effect(self) -> None:
        altered = self.root / "tampered"
        shutil.copytree(self.output, altered)
        world = json.loads((altered / "world-000-candidate.json").read_text())
        next(x for x in world["S1"] if x["observation"]["kind"] == "primitive")[
            "observation"]["changed"] ^= True
        target = altered / "world-000-candidate.json"
        target.write_bytes(sk002._json(world) + b"\n")
        hashes = json.loads((altered / "trace-hashes.json").read_text())
        hashes[0]["candidate_sha256"] = sk002.file_hash(target)
        (altered / "trace-hashes.json").write_bytes(sk002._json(hashes) + b"\n")
        record = json.loads((altered / "study-record.json").read_text())
        record["trace_hashes"] = hashes
        record["trace_root"] = sk002._sha(sk002._json(hashes))
        (altered / "study-record.json").write_bytes(sk002._json(record) + b"\n")
        with self.assertRaisesRegex(ValueError, "primitive state/observation"):
            reference.verify_persisted_study(
                self.manifest, self.manifest_sha, altered,
                sk002.file_hash(altered / "study-record.json"),
                sk002.file_hash(altered / "trace-hashes.json"))

    def test_manifest_rejects_changed_candidate_and_fails_before_run(self) -> None:
        changed = self.root / "changed_candidate.py"
        changed.write_bytes(CANDIDATE.read_bytes() + b"\n# not the frozen candidate\n")
        with self.assertRaisesRegex(ValueError, "candidate changed"):
            sk002.load_manifest(self.manifest, self.manifest_sha, "development", PROTOCOL,
                                changed, RUNNER, REFERENCE, "nonstudy-test-evidence")
        self.assertFalse((self.root / "new-study").exists())


if __name__ == "__main__":
    unittest.main()
