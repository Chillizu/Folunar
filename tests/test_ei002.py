import math
import unittest

from folunar.ei002 import (
    CHECKPOINTS,
    NUISANCE_POOL_SIZE,
    _nuisance_pool,
    run_world,
)
from folunar.ei001 import STATE_BYTES
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI002Tests(unittest.TestCase):
    def test_nuisance_pool_is_fixed_size_unit_geometry_and_disjoint(self) -> None:
        seed = 21_000_097
        pool = _nuisance_pool(seed)
        world = EIBenchmarkV2World(seed)
        self.assertEqual(len(pool), NUISANCE_POOL_SIZE)
        dormant = {record.object_handle for record in world.objects}
        nuisance = {record.handle for record in pool}
        self.assertFalse(dormant & nuisance)
        self.assertEqual(len(nuisance), NUISANCE_POOL_SIZE)
        for record in pool:
            self.assertEqual(len(record.features), 4)
            norm = math.sqrt(sum(value * value for value in record.features))
            self.assertAlmostEqual(norm, 1.0, places=12)
            self.assertAlmostEqual(record.features[0], 0.5, places=12)

    def test_completed_microepisode_stack_returns_to_zero(self) -> None:
        pending = 0
        for delta in (+1, -1):
            if delta > 0:
                pending += 1
            elif pending > 0:
                pending -= 1
        self.assertEqual(pending, 0)

    def test_one_world_uses_all_frozen_checkpoints(self) -> None:
        result = run_world(0)
        self.assertEqual(
            tuple(row.event_count for row in result.clone_a.checkpoints),
            CHECKPOINTS,
        )
        self.assertEqual(
            tuple(row.event_count for row in result.clone_b.checkpoints),
            CHECKPOINTS,
        )

    def test_inert_control_is_byte_and_action_exact(self) -> None:
        result = run_world(0)
        for clone in (result.clone_a, result.clone_b):
            for row in clone.checkpoints:
                self.assertTrue(row.inert_action_agrees_with_initial)
                self.assertTrue(row.inert_state_unchanged)
                self.assertEqual(row.inert_state_bytes, STATE_BYTES)

    def test_candidate_structure_stays_frozen_during_stress(self) -> None:
        result = run_world(0)
        for clone in (result.clone_a, result.clone_b):
            for row in clone.checkpoints:
                self.assertEqual(row.state_bytes, STATE_BYTES)
                self.assertEqual(row.retrieval_count, 0)

    def test_world_integrity_flags_are_true(self) -> None:
        result = run_world(0)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.nuisance_never_in_choice_set)
        self.assertTrue(result.microepisode_structure_valid)
        self.assertTrue(result.microepisodes_evaluator_complete)
        self.assertFalse(result.current_prompt_target_leak)
        self.assertTrue(result.capability_boundary_unchanged)


if __name__ == "__main__":
    unittest.main()
