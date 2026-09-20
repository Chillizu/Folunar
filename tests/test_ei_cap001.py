import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_cap001 import (
    CHECKPOINTS,
    _ols,
    _run_track_a_root,
    _run_track_b_root,
    summarize,
)


class EICap001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent exploratory root. Reserved formal roots are never used here.
        cls.calibration = _run_track_a_root(
            191_001_619,
            -1,
            0,
        )
        cls.prediction = _run_track_b_root(
            191_001_619,
            -1,
            0,
        )

    def test_calibration_has_prior_records(self) -> None:
        self.assertEqual(self.calibration.total_steps, 31)
        self.assertGreater(self.calibration.gate_steps, 0)
        self.assertGreater(self.calibration.target_stats.n, 0)
        self.assertEqual(
            self.calibration.target_stats.n,
            self.calibration.erase_stats.n,
        )
        self.assertEqual(
            self.calibration.target_stats.n,
            self.calibration.delta_stats.n,
        )
        self.assertGreater(self.calibration.coverage_count, 0)

    def test_ols_sufficient_statistics_are_finite(self) -> None:
        for stats in (
            self.calibration.target_stats,
            self.calibration.erase_stats,
            self.calibration.delta_stats,
        ):
            result = _ols(stats)
            self.assertTrue(abs(result["slope"]) < 10.0)
            self.assertTrue(abs(result["intercept"]) < 10.0)

    def test_prediction_checkpoints_are_nested_and_readonly(self) -> None:
        self.assertEqual(
            tuple(checkpoint.k for checkpoint in self.prediction.checkpoints),
            CHECKPOINTS,
        )
        self.assertTrue(self.prediction.checkpoints_readonly)
        self.assertEqual(self.prediction.state_bytes, STATE_BYTES)
        self.assertEqual(self.prediction.retrieval_count, 0)

    def test_integrity_flags(self) -> None:
        for row in (self.calibration, self.prediction):
            self.assertTrue(row.complete_chapters)
            self.assertTrue(row.matched_washes)
            self.assertTrue(row.dormant_handles_disjoint)
            self.assertTrue(row.capability_boundary_unchanged)

    def test_summary_exposes_exactly_54_checks(self) -> None:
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
        self.assertEqual(len(summary["gate"]["checks"]), 54)
        self.assertEqual(summary["n_calibration_worlds"], 4)
        self.assertEqual(summary["n_prediction_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
