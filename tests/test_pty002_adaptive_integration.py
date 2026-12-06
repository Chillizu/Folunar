from __future__ import annotations

from dataclasses import replace
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from folunar import pty002


class PTY002AdaptiveIntegrationTests(unittest.TestCase):

    def test_development_and_confirm_studies_fail_before_seed_derivation(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkpoint = root / "untrusted-model.json"
            for mode, status in (
                ("development", "AUTHORIZED"),
                ("confirm", "FROZEN"),
            ):
                manifest = root / f"{mode}-manifest.json"
                manifest.write_bytes(
                    pty002._canonical_json(
                        {
                            "mode": mode,
                            "status": status,
                            "frozen": True,
                            "reservation_id": f"caller-asserted-{mode}",
                        }
                    )
                )
                output = root / f"{mode}-study"
                with (
                    patch("folunar.pty002.derive_world_seeds") as derive_seeds,
                    self.assertRaises(pty002.FrozenManifestError),
                ):
                    pty002.run_study(
                        mode=mode,
                        manifest_path=manifest,
                        manifest_sha256=pty002._file_sha256(manifest),
                        protocol_sha256="a" * 64,
                        checkpoint_path=checkpoint,
                        output_dir=output,
                    )
                derive_seeds.assert_not_called()
                self.assertFalse(output.exists())

    def test_study_cli_rejects_caller_manifest_claims(self) -> None:
        root = Path(pty002.__file__).resolve().parents[2]
        source_root = str(Path(pty002.__file__).resolve().parents[1])
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join(
            part for part in (source_root, environment.get("PYTHONPATH", "")) if part
        )
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for mode, status in (
                ("development", "AUTHORIZED"),
                ("confirm", "FROZEN"),
            ):
                manifest = directory / f"{mode}-manifest.json"
                manifest.write_bytes(
                    pty002._canonical_json(
                        {"mode": mode, "status": status, "frozen": True}
                    )
                )
                output = directory / f"{mode}-study"
                result = subprocess.run(
                    [
                        sys.executable,
                        str(root / "experiments" / "pty002.py"),
                        "--mode",
                        mode,
                        "--manifest",
                        str(manifest),
                        "--manifest-sha256",
                        pty002._file_sha256(manifest),
                        "--protocol-sha256",
                        "a" * 64,
                        "--checkpoint",
                        str(directory / "untrusted-model.json"),
                        "--output",
                        str(output),
                    ],
                    cwd=root,
                    env=environment,
                    text=True,
                    capture_output=True,
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0, result.stderr)
                self.assertFalse(output.exists())

    def test_four_arm_bwrap_smoke_uses_temporary_two_world_checkpoint(self) -> None:
        root = Path(pty002.__file__).resolve().parents[2]
        trainer = pty002._trainer_artifact()
        source_root = str(Path(pty002.__file__).resolve().parents[1])
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join(
            part for part in (source_root, environment.get("PYTHONPATH", "")) if part
        )
        with tempfile.TemporaryDirectory() as temporary:
            checkpoint = Path(temporary) / "smoke-model.json"
            subprocess.run(
                [sys.executable, str(trainer), "--output", str(checkpoint), "--smoke"],
                cwd=root,
                env=environment,
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(checkpoint.read_text(encoding="utf-8"))
            self.assertEqual(payload["provenance"]["world_count"], 2)
            self.assertEqual(payload["provenance"]["example_count"], 128)
            self.assertEqual(payload["provenance"]["optimizer_iterations_completed"], 200)

            worlds = [
                pty002.run_adaptive_world(
                    0x505459A0 + index,
                    checkpoint_path=checkpoint,
                    seed_index=index,
                    allow_smoke=True,
                )
                for index in range(2)
            ]
            summary = pty002.summarize_worlds(worlds)

            self.assertTrue(
                all(
                    set(world.arms) == {"A", "B0", "B", "B-reset"}
                    for world in worlds
                )
            )
            self.assertTrue(all(world.paired_probe_writes_equal for world in worlds))
            self.assertTrue(all(world.paired_probe_responses_equal for world in worlds))
            self.assertTrue(
                all(
                    outcome.process_returncode == 0 and outcome.trace_complete
                    for world in worlds
                    for outcome in world.arms.values()
                )
            )
            self.assertEqual(summary["arms"]["B-reset"]["goal_opportunity_denominator"], 64)
            contrast = summary["exploratory_retention_contrast"]
            self.assertTrue(contrast["exploratory_only"])
            self.assertIsNone(contrast["go_threshold"])
            self.assertEqual(contrast["goal_opportunity_denominator_per_arm"], 64)
            self.assertEqual(contrast["status"], "valid")
            self.assertIsNotNone(contrast["B_minus_B_reset_task_success"])
            self.assertIsNotNone(contrast["paired_world_bootstrap_95"])
            mismatched_worlds = [
                replace(worlds[0], paired_probe_writes_equal=False),
                *worlds[1:],
            ]
            mismatched_summary = pty002.summarize_worlds(mismatched_worlds)
            mismatched_contrast = mismatched_summary["exploratory_retention_contrast"]
            self.assertEqual(mismatched_contrast["status"], "invalid_pairing")
            self.assertIsNone(mismatched_contrast["B_minus_B_reset_task_success"])
            self.assertIsNone(mismatched_contrast["paired_world_bootstrap_95"])
            self.assertEqual(mismatched_summary["criteria"], summary["criteria"])
            self.assertEqual(mismatched_summary["trace_status"], summary["trace_status"])
            self.assertNotIn("trace_valid", summary)
            self.assertNotEqual(summary["trace_status"], "valid_trace")
            self.assertEqual(summary["trace_status"], "bundle_self_consistency_unverified")
        self.assertFalse(checkpoint.exists())


if __name__ == "__main__":
    unittest.main()
