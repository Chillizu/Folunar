import json
from pathlib import Path
import tempfile
import unittest

import long001
import long001_verify as verify


class Long001Tests(unittest.TestCase):
    def test_independent_life_derivation_matches(self) -> None:
        key = bytes(range(32))
        for index in (0, 1, 7, 15):
            self.assertEqual(
                long001.life_spec(key, index),
                verify.life_spec(key, index),
            )

    def test_intervention_maps_match(self) -> None:
        key = bytes(reversed(range(32)))
        spec_a = long001.life_spec(key, 3)
        spec_b = verify.life_spec(key, 3)
        for k in range(long001.WINDOW_COUNT):
            self.assertEqual(
                long001.mapping_for_window(spec_a, k),
                verify.mapping_for_window(spec_b, k),
            )

    def test_due_state_uses_real_window_bounds(self) -> None:
        t0 = 1_000_000_000_000
        clock = {
            "t0_utc_ns": t0,
            "executed_windows": [],
            "missed_windows": [],
        }
        self.assertEqual(long001.due_state(clock, t0)["due"], [0])
        after0 = t0 + long001.WINDOW_OPEN_NS + 1
        state = long001.due_state(clock, after0)
        self.assertIn(0, state["newly_missed"])
        self.assertNotIn(1, state["due"])
        at1 = t0 + long001.WINDOW_SPACING_NS
        self.assertEqual(long001.due_state(clock, at1)["due"], [1])

    def test_checkpoint_skips_one_missed_window(self) -> None:
        with tempfile.TemporaryDirectory(prefix="long001-cp-") as td:
            ld = Path(td)
            long001.checkpoint_empty(ld / "phi-00.json")
            long001.write_json(ld / "phi-after-00.json", {"version": 1, "phi": {"x": {}}})
            # Window 1 is missing; window 2 must inherit latest completed phi.
            self.assertEqual(
                long001.checkpoint_for_window(ld, 2).name,
                "phi-after-00.json",
            )

    def test_public_one_window_raw_replay(self) -> None:
        with tempfile.TemporaryDirectory(prefix="long001-window-") as td:
            run_dir = Path(td)
            (run_dir / "lives").mkdir()
            key = bytes([23]) * 32
            spec = long001.life_spec(key, 0)
            ld = long001.life_dir(run_dir, 0)
            ld.mkdir()
            long001.write_json(ld / "life-spec.json", spec)
            long001.init_workspace(ld / "workspace")
            long001.checkpoint_empty(ld / "phi-00.json")
            manifest = {"master_key_hex": key.hex()}

            record = long001.run_window_for_life(run_dir, manifest, spec, 0)
            initial_sha = long001.file_sha(ld / "phi-00.json")
            _state, clean = verify.verify_window_record(
                record, verify.life_spec(key, 0), 0, initial_sha
            )
            self.assertTrue(clean)
            self.assertFalse(record["session"]["candidate_failed"])
            self.assertEqual(record["session"]["exit_code"], 0)

    def test_public_clock_cannot_finalize_early(self) -> None:
        with tempfile.TemporaryDirectory(prefix="long001-clock-") as td:
            root = Path(td)
            manifest_path = root / "manifest.json"
            # prepare requires both frozen runner/verifier files and does not start T0.
            prepared = long001.prepare_manifest(manifest_path)
            self.assertFalse(prepared["clock_started"])
            self.assertFalse((root / "clock.json").exists())
            long001.start_clock(manifest_path)
            self.assertTrue((root / "clock.json").exists())
            with self.assertRaisesRegex(RuntimeError, "seven real days have not elapsed"):
                long001.run_final(manifest_path)


if __name__ == "__main__":
    unittest.main()
