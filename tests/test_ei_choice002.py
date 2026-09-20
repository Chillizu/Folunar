import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_choice002 import (
    _run_world_root,
    summarize,
)


class EIChoice002Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent EI-CHOICE-001 root only; never touch reserved 220M-223M roots.
        cls.row = _run_world_root(
            216_001_739,
            -1,
            0,
        )

    def test_decomposition_contract(self) -> None:
        self.assertLessEqual(
            self.row.max_score_decomposition_error,
            1e-12,
        )
        self.assertLessEqual(
            self.row.prominence_decomposition_error,
            1e-12,
        )
        self.assertTrue(self.row.main_state_unchanged)
        self.assertTrue(self.row.branches_payload_identical)

    def test_candidate_integrity(self) -> None:
        self.assertEqual(self.row.state_bytes, STATE_BYTES)
        self.assertEqual(self.row.retrieval_count, 0)
        self.assertTrue(self.row.complete_chapters)
        self.assertTrue(self.row.dormant_handles_disjoint)
        self.assertTrue(self.row.capability_boundary_unchanged)

    def test_selected_rank_contract(self) -> None:
        self.assertGreaterEqual(self.row.selected_slow_rank, 1)
        self.assertLessEqual(self.row.selected_slow_rank, 64)
        self.assertGreaterEqual(self.row.selected_fast_rank, 1)
        self.assertLessEqual(self.row.selected_fast_rank, 64)
        self.assertGreaterEqual(self.row.slow_abs_share, 0.0)
        self.assertLessEqual(self.row.slow_abs_share, 1.0)

    def test_summary_exposes_exactly_37_checks(self) -> None:
        rows = [
            replace(
                self.row,
                block=block,
                seed_index=block,
            )
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 37)
        self.assertEqual(summary["n_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
