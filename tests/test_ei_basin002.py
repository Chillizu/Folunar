import math
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_basin002 import (
    FUTURE_ENVIRONMENTS,
    HISTORICAL_TAU,
    _formal_seed_namespace_disjoint,
    _run_world_root,
    summarize,
)


class EIBasin002Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent EI-CHOICE-002 root only. Never instantiate 236M-239M.
        cls.world = _run_world_root(
            220_001_761,
            -1,
            0,
            future_namespace=970_000,
            future_env_stride=10_000,
        )

    def test_spent_world_geometry_and_sham_contract(self) -> None:
        world = self.world
        self.assertIsNotNone(world.selected_owner)
        self.assertTrue(world.eligible)
        self.assertGreaterEqual(world.d_norm, 0.5)
        self.assertLessEqual(world.intervention_norm, 0.2 + 1e-15)
        self.assertTrue(math.isfinite(world.intervention_slow_ratio))
        self.assertLessEqual(world.sham_max_gap_change, 1e-12)
        self.assertLessEqual(world.sham_max_spread_change, 1e-12)
        self.assertEqual(len(world.environments), FUTURE_ENVIRONMENTS)
        self.assertIsNotNone(world.up_gap)
        self.assertIsNotNone(world.down_gap)
        self.assertGreater(float(world.up_gap), float(world.down_gap))
        self.assertEqual(
            world.boundary_cross,
            (
                float(world.up_gap) >= HISTORICAL_TAU
                and float(world.down_gap) < HISTORICAL_TAU
            ),
        )

    def test_sham_first_full_decision_is_exact(self) -> None:
        for env in self.world.environments:
            self.assertEqual(env.sham_up.first_action, env.base.first_action)
            self.assertEqual(env.sham_up.first_handle, env.base.first_handle)
            self.assertEqual(env.sham_down.first_action, env.base.first_action)
            self.assertEqual(env.sham_down.first_handle, env.base.first_handle)

    def test_candidate_integrity(self) -> None:
        world = self.world
        self.assertTrue(world.complete_acquisitions)
        self.assertTrue(world.measured_replay_complete)
        self.assertTrue(world.future_replays_complete)
        self.assertTrue(world.selection_before_geometry)
        self.assertTrue(world.measured_replay_selected_owner)
        self.assertTrue(world.branches_same_post_replay_bytes)
        self.assertTrue(world.up_down_only_s)
        self.assertTrue(world.sham_only_s)
        self.assertTrue(world.evaluator_only)
        self.assertTrue(world.truth_not_input)
        self.assertTrue(world.full_future_choice)
        self.assertTrue(world.matched_future_washes)
        self.assertTrue(world.environment_namespaces_disjoint)
        self.assertTrue(world.future_seeds_disjoint)
        self.assertTrue(world.dormant_handles_disjoint)
        self.assertTrue(world.main_state_unchanged)
        self.assertTrue(world.capability_boundary_unchanged)
        for env in world.environments:
            for outcome in (
                env.base,
                env.up,
                env.down,
                env.sham_up,
                env.sham_down,
            ):
                self.assertEqual(outcome.final_state_bytes, STATE_BYTES)
                self.assertEqual(outcome.retrieval_count, 0)

    def test_formal_seed_namespace_is_disjoint(self) -> None:
        # Integer-only audit: no reserved formal world is instantiated.
        self.assertTrue(_formal_seed_namespace_disjoint())

    def test_summary_exposes_exactly_42_checks(self) -> None:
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
                "folunar.ei_basin002._cache_equivalence_audit",
                return_value={"cached": True},
            ),
            patch(
                "folunar.ei_basin002._candidate_file_unchanged",
                return_value=True,
            ),
        ):
            summary = summarize(
                rows,
                Path(__file__).resolve().parents[1],
            )
        self.assertEqual(len(summary["gate"]["checks"]), 42)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
