import math
import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_basin001 import (
    HORIZON,
    _fit_threshold,
    _formal_seed_namespace_disjoint,
    _linear_fit,
    _run_world_root,
    summarize,
)


class EIBasin001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent EI-CHOICE-002 roots only. Never instantiate 228M-235M.
        cls.world = _run_world_root(
            220_001_761,
            "spent",
            -1,
            0,
        )
        cls.second = _run_world_root(
            221_001_769,
            "spent",
            -1,
            1,
        )

    def test_exact_gap_and_write_contract(self) -> None:
        self.assertIsNotNone(self.world.selected_owner)
        self.assertIsNotNone(self.world.reconstructed_gap)
        self.assertIsNotNone(self.world.direct_slow_gap)
        self.assertLessEqual(
            self.world.gap_reconstruction_error,
            1e-12,
        )
        self.assertLessEqual(
            self.world.slow_write_reconstruction_error,
            1e-12,
        )
        self.assertGreaterEqual(self.world.capture_duration, 0)
        self.assertLessEqual(
            self.world.capture_duration,
            HORIZON,
        )
        self.assertTrue(
            math.isfinite(
                float(self.world.reconstructed_gap)
            )
        )

    def test_candidate_integrity(self) -> None:
        self.assertEqual(
            self.world.final_state_bytes,
            STATE_BYTES,
        )
        self.assertEqual(self.world.retrieval_count, 0)
        self.assertTrue(self.world.complete_acquisitions)
        self.assertTrue(self.world.measured_replay_complete)
        self.assertTrue(self.world.future_replays_complete)
        self.assertTrue(self.world.selection_before_measurement)
        self.assertTrue(
            self.world.measured_replay_selected_owner
        )
        self.assertTrue(self.world.evaluator_only)
        self.assertTrue(self.world.truth_not_input)
        self.assertTrue(self.world.future_order_exact)
        self.assertTrue(self.world.future_washes_deterministic)
        self.assertTrue(self.world.future_seeds_disjoint)
        self.assertTrue(self.world.dormant_handles_disjoint)
        self.assertTrue(self.world.main_state_unchanged)
        self.assertTrue(self.world.capability_boundary_unchanged)

    def test_fit_uses_only_supplied_rows(self) -> None:
        base = self.world
        rows = [
            replace(
                base,
                reconstructed_gap=-0.2,
                capture_duration=0,
                next_same=False,
            ),
            replace(
                base,
                reconstructed_gap=-0.1,
                capture_duration=1,
                next_same=False,
            ),
            replace(
                base,
                reconstructed_gap=0.1,
                capture_duration=6,
                next_same=True,
            ),
            replace(
                base,
                reconstructed_gap=0.2,
                capture_duration=8,
                next_same=True,
            ),
        ]
        alpha, beta = _linear_fit(rows)
        self.assertGreater(beta, 0.0)
        threshold, metrics = _fit_threshold(rows)
        self.assertGreater(threshold, -0.1)
        self.assertLess(threshold, 0.1)
        self.assertEqual(
            metrics["balanced_accuracy"],
            1.0,
        )
        self.assertTrue(math.isfinite(alpha))

    def test_formal_seed_namespace_is_disjoint(self) -> None:
        # Integer-only audit: no reserved formal world is instantiated.
        self.assertTrue(_formal_seed_namespace_disjoint())

    def test_summary_exposes_exactly_39_checks(self) -> None:
        calibration = [
            replace(
                self.world,
                track="calibration",
                block=index % 4,
                seed_index=index,
                seed_root=220_001_761 + 1_000 * index,
                reconstructed_gap=-0.3 + 0.1 * index,
                direct_slow_gap=-0.3 + 0.1 * index,
                capture_duration=index,
                next_same=index >= 2,
            )
            for index in range(8)
        ]
        holdout = [
            replace(
                self.second,
                track="holdout",
                block=index % 4,
                seed_index=index,
                seed_root=221_001_769 + 1_000 * index,
                reconstructed_gap=-0.3 + 0.1 * index,
                direct_slow_gap=-0.3 + 0.1 * index,
                capture_duration=index,
                next_same=index >= 2,
            )
            for index in range(8)
        ]
        summary = summarize(
            calibration,
            holdout,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(
            len(summary["gate"]["checks"]),
            39,
        )

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
