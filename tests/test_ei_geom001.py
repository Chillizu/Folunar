import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_geom001 import (
    COVERAGES,
    _spearman,
    run_world,
    summarize,
)


class EIGeom001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = run_world(0, 0)

    def test_world_has_two_high_coverage_branches(self) -> None:
        self.assertEqual(
            tuple(branch.coverage for branch in self.row.branches),
            COVERAGES,
        )
        for branch in self.row.branches:
            self.assertEqual(branch.state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)
            self.assertTrue(branch.branch_payload_identical)
            self.assertTrue(branch.matched_final_wash)

    def test_competence_prediction_is_numerically_exact(self) -> None:
        for branch in self.row.branches:
            self.assertLessEqual(abs(branch.competence_error), 1e-10)

    def test_owner_gap_prediction_exact_when_argmax_does_not_switch(self) -> None:
        for branch in self.row.branches:
            if not branch.any_switch:
                self.assertLessEqual(abs(branch.owner_gap_error), 1e-10)

    def test_integrity_flags_are_true(self) -> None:
        self.assertTrue(self.row.pair_selection_truth_free)
        self.assertTrue(self.row.replay_order_preserved)
        self.assertTrue(self.row.replayed_histories_complete)
        self.assertTrue(self.row.dormant_handles_disjoint)
        self.assertTrue(self.row.nuisance_handles_disjoint)
        self.assertTrue(self.row.capability_boundary_unchanged)

    def test_spearman_handles_ties(self) -> None:
        self.assertAlmostEqual(
            _spearman([0, 1, 2, 3], [0, 1, 2, 3]),
            1.0,
            places=12,
        )
        self.assertAlmostEqual(
            _spearman([0, 1, 2, 3], [3, 2, 1, 0]),
            -1.0,
            places=12,
        )
        self.assertGreater(
            _spearman([0, 0, 1, 1], [0, 1, 2, 3]),
            0.0,
        )

    def test_summary_exposes_exactly_39_checks(self) -> None:
        rows = [
            replace(self.row, block=block, seed_index=block)
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 39)
        self.assertEqual(summary["integrity"]["state_bytes"], [STATE_BYTES])
        self.assertEqual(summary["integrity"]["retrieval_counts"], [0])

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
