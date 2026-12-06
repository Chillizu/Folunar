from __future__ import annotations

import base64
import json
from pathlib import Path
import tempfile
import unittest

from folunar import pty002_attestation as attestation


class PTY002AttestationTests(unittest.TestCase):
    def test_preregistration_must_be_explicitly_frozen(self) -> None:
        with self.assertRaisesRegex(attestation.AttestationError, "not frozen"):
            attestation._require_frozen_protocol("Status: PROPOSED, NOT FROZEN\n")
        attestation._require_frozen_protocol("Status: FROZEN\n")

    def test_ledger_requires_both_phase_reservations(self) -> None:
        ledger = "\n".join(
            (
                "| Date | Iteration | Study / stage | Freeze and manifest | Raw root | Result / disposition |",
                "| 2026-09-25 | 12 | PTY-002 development | reserved preseed | pending | not run |",
                "| 2026-09-25 | 13 | PTY-002 confirmatory | reserved preseed | pending | not run |"
            )
        )
        self.assertEqual(
            attestation._parse_ledger_reservations(ledger),
            {
                "development": {"iteration_id": "iteration-12", "world_count": 16},
                "confirmatory": {"iteration_id": "iteration-13", "world_count": 48},
            },
        )
        with self.assertRaisesRegex(attestation.AttestationError, "reservation"):
            attestation._parse_ledger_reservations(ledger.replace("reserved preseed", "planned", 1))

    def test_training_receipt_cannot_claim_fewer_than_200_iterations(self) -> None:
        digest = "a" * 64
        manifest = {
            "schema": attestation.SCHEMA,
            "stage": "training_receipt",
            "study_id": "PTY-002",
            "repository": attestation.REPOSITORY,
            "ref": attestation.REF,
            "commit_sha": "b" * 40,
            "workflow_path": attestation.WORKFLOW_PATH,
            "precommit_manifest_sha256": digest,
            "preregistration_sha256": digest,
            "ledger_sha256": digest,
            "source_sha256": {path: digest for path in attestation.SOURCE_PATHS},
            "training": {
                "namespace": attestation.TRAINING_NAMESPACE,
                "world_count": 256,
                "rows_per_world": 64,
                "example_count": 16384,
                "optimizer_iterations_completed": 200,
                "seed_list_sha256": digest,
                "torch_version": "2.6.0+cpu",
            },
            "trainer": {
                "command": ["python3", attestation.SOURCE_PATHS[0], "--output", "attestation-output/pty002-theta.json"],
                "stdout": "{}",
                "stderr": "",
                "exit_code": 0,
                "wall_time_ns": 1,
                "cpu_user_ns": 1,
                "cpu_system_ns": 1,
                "max_rss_bytes": 1,
                "python_version": "3.12.8",
                "numpy_version": "2.2.2",
            },
            "checkpoint_sha256": digest,
            "checkpoint_bytes": 1,
        }
        attestation.validate_manifest(manifest, stage="training_receipt", expected_commit_sha="b" * 40)
        manifest["training"]["optimizer_iterations_completed"] = 199
        with self.assertRaisesRegex(attestation.AttestationError, "200 optimizer iterations"):
            attestation.validate_manifest(manifest, stage="training_receipt", expected_commit_sha="b" * 40)

    def test_rekor_inclusion_proof_must_cover_its_entry(self) -> None:
        bundle = {
            "mediaType": attestation.BUNDLE_MEDIA_TYPE,
            "verificationMaterial": {
                "certificate": {"rawBytes": base64.b64encode(b"certificate").decode("ascii")},
                "tlogEntries": [
                    {
                        "logId": {"keyId": "log-key-id"},
                        "logIndex": "8",
                        "integratedTime": "1700000000",
                        "inclusionPromise": {"signedEntryTimestamp": "signed-entry-timestamp"},
                        "inclusionProof": {
                            "hashes": ["c" * 64],
                            "rootHash": "d" * 64,
                            "treeSize": "8",
                            "checkpoint": {"envelope": "signed-checkpoint"},
                        },
                    }
                ],
            },
            "messageSignature": {
                "signature": "signature",
                "messageDigest": {"algorithm": "SHA2_256", "digest": "digest"},
            },
        }
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bundle.json"
            path.write_text(json.dumps(bundle), encoding="utf-8")
            with self.assertRaisesRegex(attestation.AttestationError, "does not contain"):
                attestation._parse_bundle(path)
            bundle["verificationMaterial"]["tlogEntries"][0]["inclusionProof"]["treeSize"] = "9"
            path.write_text(json.dumps(bundle), encoding="utf-8")
            parsed = attestation._parse_bundle(path)
        self.assertEqual(parsed["log_index"], 8)
        self.assertEqual(parsed["integrated_time"], 1700000000)


if __name__ == "__main__":
    unittest.main()
