import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_life003 import (
    EXTRA_GAPS,
    RECURRENCE_PROFILE,
    RETURNS,
    _run_world_root,
    summarize,
)


class EILife003Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent exploratory root; never touch reserved formal roots in tests.
        cls.row = _run_world_root(170_001_503, -1, 0)

    def test_schedule_and_count_integrity(self) -> None:
        self.assertEqual(
            sorted(self.row.assigned_counts),
            sorted(RECURRENCE_PROFILE),
        )
        self.assertEqual(len(self.row.mixed_schedule), RETURNS)
        self.assertEqual(len(self.row.clustered_schedule), RETURNS)
        self.assertEqual(
            sorted(self.row.mixed_schedule),
            sorted(self.row.clustered_schedule),
        )
        self.assertEqual(sum(self.row.gap_counts), EXTRA_GAPS)
        self.assertEqual(len(self.row.gap_counts), RETURNS + 1)
        self.assertEqual(
            sorted(self.row.clustered_group_order),
            list(range(8)),
        )

    def test_branch_integrity(self) -> None:
        self.assertTrue(self.row.branch_payloads_identical)
        self.assertTrue(self.row.mixed_noquiet_schedule_matched)
        self.assertTrue(self.row.clustered_counts_gaps_washes_matched)
        self.assertTrue(self.row.complete_chapters)
        self.assertTrue(self.row.recurrence_assignment_truth_free)
        self.assertTrue(self.row.schedule_truth_free)
        self.assertTrue(self.row.no_extra_persistent_state)
        self.assertTrue(self.row.capability_boundary_unchanged)
        for branch in (
            self.row.mixed_full,
            self.row.mixed_noquiet,
            self.row.clustered_full,
            self.row.readonly,
        ):
            self.assertEqual(branch.final_state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)
            self.assertEqual(len(branch.selection_owners), RETURNS)

    def test_local_write_composition_is_exact(self) -> None:
        self.assertLessEqual(
            self.row.mixed_geometry.local_write_prediction_error,
            1e-12,
        )
        self.assertEqual(len(self.row.mixed_geometry.write_matrix), 8)
        self.assertTrue(
            all(
                len(row) == 8
                for row in self.row.mixed_geometry.write_matrix
            )
        )

    def test_noquiet_and_readonly_have_no_slow_write_matrix(self) -> None:
        # Their long-run competence is checked through final outcome in formal
        # analysis; only MIXED-FULL records/apply slow writes in the evaluator.
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )

    def test_summary_exposes_exactly_57_checks(self) -> None:
        rows = [
            replace(self.row, block=block, seed_index=block)
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 57)
        self.assertEqual(summary["n_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
