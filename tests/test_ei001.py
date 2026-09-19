import math
import struct
import unittest

from folunar.ei001 import (
    DECAY,
    PROMINENCE_THRESHOLD,
    STATE_BYTES,
    ProjectedCausalResidue,
    _paired_bootstrap_mean_delta,
    run_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI001Tests(unittest.TestCase):
    def test_zero_state_is_exactly_128_bytes_and_idles(self) -> None:
        state = ProjectedCausalResidue()
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(state.serialize(), struct.pack("!16d", *([0.0] * 16)))
        world = EIBenchmarkV2World(12345)
        decision = state.decide(world.objects)
        self.assertEqual(decision.action, "IDLE")
        self.assertIsNone(decision.object_handle)
        self.assertEqual(decision.prominence, 0.0)

    def test_single_direction_update_obeys_frozen_scalar_law(self) -> None:
        state = ProjectedCausalResidue()
        x = (1.0, 0.0, 0.0, 0.0)
        state.update(x, 1)
        self.assertAlmostEqual(state.score(x), 1.0, places=12)
        state.update(x, -1)
        self.assertAlmostEqual(state.score(x), DECAY - 1.0, places=12)
        state.update(x, 0)
        self.assertAlmostEqual(
            state.score(x),
            DECAY * (DECAY - 1.0),
            places=12,
        )

    def test_update_is_rank_one_shared_matrix_not_target_slot(self) -> None:
        state = ProjectedCausalResidue()
        x = (0.5, 0.5, 0.5, 0.5)
        state.update(x, 1)
        expected = 0.25
        self.assertTrue(
            all(math.isclose(value, expected, abs_tol=1e-12) for value in state.weights)
        )
        self.assertEqual(ProjectedCausalResidue.__slots__, ("weights",))
        self.assertEqual(state.retrieval_count, 0)

    def test_serialize_restore_is_byte_exact_and_fresh(self) -> None:
        world = EIBenchmarkV2World(24680)
        state = ProjectedCausalResidue()
        first = world.objects[0]
        state.update(first.features, 1)
        payload = state.serialize()
        restored = ProjectedCausalResidue.restore(payload)
        self.assertIsNot(restored, state)
        self.assertEqual(restored.serialize(), payload)
        self.assertEqual(restored.decide(world.objects), state.decide(world.objects))

    def test_settle_is_exact_no_op(self) -> None:
        world = EIBenchmarkV2World(24681)
        state = ProjectedCausalResidue()
        state.update(world.objects[0].features, 1)
        before = state.serialize()
        state.settle()
        self.assertEqual(state.serialize(), before)

    def test_prominence_threshold_is_strict(self) -> None:
        self.assertEqual(PROMINENCE_THRESHOLD, 0.20)
        state = ProjectedCausalResidue()
        world = EIBenchmarkV2World(13579)
        decision = state.decide(world.objects)
        self.assertLessEqual(decision.prominence, PROMINENCE_THRESHOLD)
        self.assertEqual(decision.action, "IDLE")

    def test_one_world_preserves_frozen_causal_controls(self) -> None:
        result = run_world(0)
        self.assertTrue(result.benchmark_integrity)
        self.assertFalse(result.current_prompt_target_leak)
        self.assertTrue(result.capability_boundary_unchanged)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            self.assertTrue(clone.restore_action_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_action_agreement)
            self.assertTrue(clone.settle_state_unchanged)

    def test_float_paired_bootstrap_is_deterministic(self) -> None:
        candidate = [1.0, 0.5, 1.0, 0.0]
        comparator = [0.5, 0.5, 0.0, 0.0]
        first = _paired_bootstrap_mean_delta(
            candidate,
            comparator,
            resamples=500,
            seed=99,
        )
        second = _paired_bootstrap_mean_delta(
            candidate,
            comparator,
            resamples=500,
            seed=99,
        )
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
