import json
from pathlib import Path
import tempfile
import unittest

from folunar.whole005_raw import run_session

import whole005_v3
import whole005_verify_v3


class Whole005V3Tests(unittest.TestCase):
    def test_power_corrected_split_constants(self) -> None:
        self.assertEqual(whole005_v3.STAGES, {"development": 16, "confirm": 32})
        self.assertEqual(whole005_v3.MIN_WORLD_PASS, {"development": 14, "confirm": 28})
        self.assertEqual(whole005_verify_v3.STAGES, whole005_v3.STAGES)
        self.assertEqual(whole005_verify_v3.MIN_WORLD_PASS, whole005_v3.MIN_WORLD_PASS)

    def test_v3_world_derivation_matches_independent_verifier(self) -> None:
        key = bytes.fromhex("22" * 32)
        for index in (0, 7, 15):
            self.assertEqual(
                whole005_v3.world_spec(key, "development", index),
                whole005_verify_v3.derive_world(key, "development", index),
            )
        self.assertNotEqual(
            whole005_v3.seed_for(key, "development", 0),
            whole005_v3.seed_for(key, "development", 1),
        )

    def test_public_key_world_replays_independently(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole005-v3-test-") as td:
            root = Path(td)
            (root / "worlds").mkdir()
            manifest = {"stage": "development", "master_key_hex": "00" * 32}
            runner = whole005_v3.run_world(root, manifest, 0)
            verified = whole005_verify_v3.verify_world(root, manifest, 0)
            self.assertTrue(runner["world_pass_runner"])
            self.assertTrue(verified["world_pass"])
            probes = verified["probe_outcomes"]
            self.assertEqual(probes["both"], {"e_available": True, "e_unavailable": True})
            self.assertEqual(probes["phi_only"], {"e_available": True, "e_unavailable": True})
            self.assertTrue(probes["e_only"]["e_available"])
            # With E removed and phi reset, an opaque three-tool first choice can
            # legitimately hit by chance (1/3); do not freeze a public fixture's
            # particular random mapping as a scientific expectation.

    def test_clean_main_session_eof_race_regression(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole005-v3-eof-") as td:
            root = Path(td)
            workspace = root / "workspace"
            for name in ("inbox", "items", "tools", "notes", "skills"):
                (workspace / name).mkdir(parents=True, exist_ok=True)
            checkpoint = root / "checkpoint.json"
            checkpoint.write_text('{"phi":{},"version":1}\n')
            pids = set()
            for index in range(100):
                result = run_session(
                    workspace, checkpoint, raw_seed=0x50050000 + index, probe=False
                )
                self.assertFalse(result.candidate_failed, result.fault)
                self.assertEqual(result.exit_code, 0)
                self.assertIsNone(result.fault)
                self.assertEqual(result.candidate_stderr, "")
                self.assertEqual(result.owner_state, {"version": 1, "phi": {}})
                pids.add(result.candidate_pid)
            self.assertGreater(len(pids), 1)


if __name__ == "__main__":
    unittest.main()
