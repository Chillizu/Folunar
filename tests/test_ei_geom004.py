import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_geom004 import _run_world_root, summarize


class EIGeom004Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = _run_world_root(164_001_443, -1, 0)

    def test_world_has_70_pairs_and_integrity(self) -> None:
        self.assertEqual(len(self.row.pairs), 70)
        self.assertEqual(self.row.state_bytes, STATE_BYTES)
        self.assertEqual(self.row.retrieval_count, 0)
        self.assertTrue(self.row.probe_truth_free)
        self.assertTrue(self.row.pair_selection_truth_free)
        self.assertTrue(self.row.shared_object_schedule)
        self.assertTrue(self.row.motif_integrity)
        self.assertTrue(self.row.events_per_object_integrity)
        self.assertTrue(self.row.capability_boundary_unchanged)

    def test_suffix_projector_and_correction_are_exact(self) -> None:
        for pair in self.row.pairs:
            for branch in (pair.positive, pair.negative):
                self.assertEqual(
                    branch.actual_rank,
                    branch.reconstructed_rank,
                )
                self.assertLessEqual(branch.projector_error, 1e-12)
                self.assertLessEqual(
                    branch.correction_reconstruction_error,
                    1e-12,
                )

    def test_bridge_decomposition_is_exact(self) -> None:
        for pair in self.row.pairs:
            self.assertLessEqual(pair.decomposition_error, 1e-11)
            if pair.same_projector:
                self.assertLessEqual(
                    pair.eligibility_term_norm,
                    1e-10,
                )
                self.assertLessEqual(
                    pair.direct_minus_fast_target_norm,
                    1e-10,
                )

    def test_recovered_full_span_matches_actual_projector(self) -> None:
        for pair in self.row.pairs:
            for branch in (pair.positive, pair.negative):
                if branch.recovered_full_span:
                    self.assertLessEqual(
                        branch.actual_full_projector_error,
                        1e-10,
                    )

    def test_summary_exposes_exactly_35_checks(self) -> None:
        rows = [
            replace(self.row, block=block, seed_index=block)
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 35)
        self.assertEqual(summary["n_worlds"], 4)
        self.assertEqual(summary["n_pairs"], 280)
        self.assertEqual(summary["n_branches"], 560)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
