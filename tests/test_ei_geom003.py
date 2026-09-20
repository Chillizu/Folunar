import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_geom003 import (
    MOTIFS,
    _complement,
    run_world,
    summarize,
)


class EIGeom003Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = run_world(0, 0)

    def test_all_70_balanced_motifs_present(self) -> None:
        self.assertEqual(len(MOTIFS), 70)
        self.assertEqual(len(self.row.motifs), 70)
        self.assertEqual(
            len({record.motif for record in self.row.motifs}),
            70,
        )
        for motif in MOTIFS:
            self.assertEqual(len(motif), 8)
            self.assertEqual(sum(value == 1 for value in motif), 4)
            self.assertEqual(sum(value == -1 for value in motif), 4)
            self.assertEqual(sum(motif), 0)

    def test_complement_is_exact_sign_inversion(self) -> None:
        for motif in MOTIFS:
            self.assertEqual(
                _complement(motif),
                tuple(-value for value in motif),
            )

    def test_affine_identities_are_numerically_exact(self) -> None:
        for record in self.row.motifs:
            self.assertLessEqual(record.midpoint_error, 1e-12)
            self.assertLessEqual(
                record.positive_reconstruction_error,
                1e-12,
            )
            self.assertLessEqual(
                record.negative_reconstruction_error,
                1e-12,
            )
            self.assertLessEqual(
                abs(record.cross_term_error),
                1e-11,
            )
            self.assertEqual(
                record.positive_threshold_gate,
                record.analytic_positive_threshold_gate,
            )
            self.assertEqual(
                record.negative_threshold_gate,
                record.analytic_negative_threshold_gate,
            )

    def test_world_integrity(self) -> None:
        self.assertEqual(self.row.state_bytes, STATE_BYTES)
        self.assertEqual(self.row.retrieval_count, 0)
        self.assertEqual(len(self.row.selected_handles), 4)
        self.assertTrue(self.row.probe_truth_free)
        self.assertTrue(self.row.pair_selection_truth_free)
        self.assertTrue(self.row.object_schedule_shared)
        self.assertTrue(self.row.motif_integrity)
        self.assertTrue(self.row.capability_boundary_unchanged)

    def test_summary_exposes_exactly_29_checks(self) -> None:
        rows = [
            replace(self.row, block=block, seed_index=block)
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 29)
        self.assertEqual(summary["n_worlds"], 4)
        self.assertEqual(summary["n_motif_orientations"], 280)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
