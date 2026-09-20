import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    run_world,
    summarize,
)
from folunar.ei_life001 import _build_lifetime


class EIGeom002Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.row = run_world(0, 0)

    def test_cached_execution_is_byte_exact(self) -> None:
        audit = _cache_equivalence_audit()
        self.assertEqual(
            audit,
            {"wash": True, "chapter": True, "lifetime": True},
        )

    def test_cached_lifetime_matches_canonical(self) -> None:
        seed = 140_002_001
        canonical = _build_lifetime(seed)
        cached = _build_cached_lifetime(seed)
        self.assertEqual(
            canonical["state"].serialize(),
            cached["state"].serialize(),
        )

    def test_world_integrity_and_state_size(self) -> None:
        self.assertTrue(self.row.replay_order_preserved)
        self.assertTrue(self.row.dormant_handles_disjoint)
        self.assertTrue(self.row.nuisance_handles_disjoint)
        self.assertTrue(self.row.capability_boundary_unchanged)
        if self.row.metrics is not None:
            self.assertEqual(self.row.metrics.state_bytes, STATE_BYTES)
            self.assertEqual(self.row.metrics.retrieval_count, 0)
            self.assertTrue(self.row.metrics.replay_payload_identical)
            self.assertTrue(self.row.metrics.matched_final_wash)

    def test_replacement_identities_are_exact(self) -> None:
        self.assertIsNotNone(self.row.metrics)
        metrics = self.row.metrics
        assert metrics is not None
        self.assertLessEqual(abs(metrics.owner_identity_error), 1e-12)
        self.assertLessEqual(abs(metrics.competence_identity_error), 1e-12)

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
        self.assertEqual(
            summary["cache_equivalence"],
            {"wash": True, "chapter": True, "lifetime": True},
        )

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
