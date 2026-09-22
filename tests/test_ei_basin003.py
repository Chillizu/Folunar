import math
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_basin003 import (
    HELD_OUT_DIRECTION_INDICES,
    ORTHO_BASIS_COUNT,
    _deterministic_orthobasis,
    _formal_deltas,
    _formal_seed_namespace_disjoint,
    _run_world_root,
    summarize,
)


class EIBasin003FormalTests(unittest.TestCase):
    def test_formal_namespace_is_disjoint_without_instantiation(self) -> None:
        self.assertTrue(_formal_seed_namespace_disjoint())

    def test_held_out_basis_indices_are_not_exploratory(self) -> None:
        self.assertEqual(HELD_OUT_DIRECTION_INDICES, (3, 4, 5, 6, 7, 8))
        self.assertTrue(set(HELD_OUT_DIRECTION_INDICES).isdisjoint({0, 1, 2}))
        self.assertGreaterEqual(ORTHO_BASIS_COUNT, 9)

    def test_formal_deltas_are_equal_norm_and_equal_gap_direction(self) -> None:
        d = np.arange(1, 50, dtype=float)
        deltas = dict(_formal_deltas(d))
        along = deltas["along"]
        target_projection = float(along @ d)
        self.assertAlmostEqual(target_projection, 0.03, delta=1e-12)
        for direction in HELD_OUT_DIRECTION_INDICES:
            plus = deltas[f"orth{direction}_plus"]
            minus = deltas[f"orth{direction}_minus"]
            self.assertAlmostEqual(float(plus @ d), 0.03, delta=1e-12)
            self.assertAlmostEqual(float(minus @ d), 0.03, delta=1e-12)
            self.assertAlmostEqual(
                float(np.linalg.norm(plus)),
                float(np.linalg.norm(minus)),
                delta=1e-12,
            )
            orth_plus = plus - along
            orth_minus = minus - along
            self.assertAlmostEqual(float(orth_plus @ d), 0.0, delta=1e-10)
            self.assertAlmostEqual(float(orth_minus @ d), 0.0, delta=1e-10)

    @classmethod
    def setUpClass(cls) -> None:
        # Permanently spent EI-CHOICE-002 root only.
        # Never instantiate 240M-243M in unit tests.
        cls.world = _run_world_root(220_001_761, -1, 0)

    def test_spent_world_integrity(self) -> None:
        world = self.world
        self.assertIsNotNone(world.selected_owner)
        self.assertTrue(world.eligible)
        self.assertEqual(world.candidate_state_bytes, STATE_BYTES)
        self.assertEqual(world.retrieval_count, 0)
        self.assertTrue(world.only_s)
        self.assertTrue(world.post_replay_q_clear)
        self.assertTrue(world.post_replay_rank_clear)
        self.assertTrue(world.main_state_unchanged)
        self.assertEqual(len(world.environments), 4)
        self.assertEqual(len(world.geometry_branches), 13)
        for env in world.environments:
            self.assertEqual(len(env.outcomes), 13)
            for outcome in env.outcomes:
                self.assertEqual(outcome.final_state_bytes, STATE_BYTES)
                self.assertEqual(outcome.retrieval_count, 0)

    def test_summary_exposes_exactly_40_checks(self) -> None:
        rows = [
            replace(
                self.world,
                block=block,
                seed_index=block,
                seed_root=220_001_761 + 1_000 * block,
            )
            for block in range(4)
        ]
        with (
            patch(
                "folunar.ei_basin003._cache_equivalence_audit",
                return_value={"cached": True},
            ),
            patch(
                "folunar.ei_basin003._candidate_file_unchanged",
                return_value=True,
            ),
        ):
            summary = summarize(rows, Path(__file__).resolve().parents[1])
        self.assertEqual(len(summary["gate"]["checks"]), 40)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
