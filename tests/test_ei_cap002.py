import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_cap002 import (
    CHECKPOINTS,
    WASHED_CLONE_WASHES,
    _formal_clone_wash_seeds_disjoint,
    _run_track_b_root,
    summarize,
)
from folunar.ei_cap001 import _run_track_a_root


class EICap002Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent exploratory roots only; never touch reserved formal roots.
        cls.calibration = _run_track_a_root(
            195_001_701,
            -1,
            0,
        )
        cls.prediction = _run_track_b_root(
            196_001_709,
            -1,
            0,
        )

    def test_checkpoint_contract(self) -> None:
        self.assertEqual(
            tuple(checkpoint.k for checkpoint in self.prediction.checkpoints),
            CHECKPOINTS,
        )
        self.assertEqual(WASHED_CLONE_WASHES, 4)
        self.assertTrue(self.prediction.checkpoints_readonly)
        self.assertTrue(self.prediction.wash_seed_disjoint)

    def test_formal_clone_wash_namespace_is_disjoint(self) -> None:
        # Integer-only audit: this does not instantiate any reserved world.
        self.assertTrue(_formal_clone_wash_seeds_disjoint())

    def test_candidate_integrity(self) -> None:
        self.assertEqual(self.prediction.state_bytes, STATE_BYTES)
        self.assertEqual(self.prediction.retrieval_count, 0)
        self.assertTrue(self.prediction.complete_chapters)
        self.assertTrue(self.prediction.matched_washes)
        self.assertTrue(self.prediction.dormant_handles_disjoint)
        self.assertTrue(self.prediction.capability_boundary_unchanged)

    def test_clone_measurement_does_not_modify_main_state(self) -> None:
        self.assertTrue(
            all(
                checkpoint.main_state_unchanged
                for checkpoint in self.prediction.checkpoints
            )
        )

    def test_washed_behavior_is_close_to_slow_projection(self) -> None:
        for checkpoint in self.prediction.checkpoints:
            self.assertLessEqual(
                abs(
                    checkpoint.washed_first4_margin
                    - checkpoint.first4_slow
                ),
                0.03,
            )
            self.assertLessEqual(
                abs(
                    checkpoint.washed_latest4_margin
                    - checkpoint.latest4_slow
                ),
                0.03,
            )

    def test_summary_exposes_exactly_62_checks(self) -> None:
        calibration_rows = [
            replace(
                self.calibration,
                block=block,
                seed_index=block,
            )
            for block in range(4)
        ]
        prediction_rows = [
            replace(
                self.prediction,
                block=block,
                seed_index=block,
            )
            for block in range(4)
        ]
        summary = summarize(
            calibration_rows,
            prediction_rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 62)
        self.assertEqual(summary["n_calibration_worlds"], 4)
        self.assertEqual(summary["n_prediction_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
