import math
import unittest

import numpy as np

from folunar.ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    EIGENVALUE_THRESHOLD,
    PROMINENCE_THRESHOLD,
    STATE_BYTES,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)
from folunar.ei005_runner import (
    run_track_a_world,
    run_track_b_world,
    run_track_c_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI005CoreTests(unittest.TestCase):
    def test_harmonic_lift_is_deterministic_unit_norm(self) -> None:
        world = EIBenchmarkV2World(12345)
        features = world.objects[0].features
        left = harmonic_lift(features)
        right = harmonic_lift(features)
        self.assertEqual(left.shape, (DIMENSION,))
        self.assertTrue(np.array_equal(left, right))
        self.assertAlmostEqual(float(np.linalg.norm(left)), 1.0, places=12)

    def test_harmonic_lift_is_smooth_for_nearby_inputs(self) -> None:
        radius = math.sqrt(0.75)
        a = (0.5, radius, 0.0, 0.0)
        angle = math.radians(10.0)
        b = (
            0.5,
            radius * math.cos(angle),
            radius * math.sin(angle),
            0.0,
        )
        cosine = float(harmonic_lift(a) @ harmonic_lift(b))
        self.assertGreater(cosine, 0.90)
        self.assertLess(cosine, 0.99)

    def test_frozen_constants(self) -> None:
        self.assertEqual(DIMENSION, 16)
        self.assertEqual(DECAY, 0.825)
        self.assertEqual(ANISOTROPY_THRESHOLD, 0.80)
        self.assertEqual(PROMINENCE_THRESHOLD, 0.20)
        self.assertEqual(EIGENVALUE_THRESHOLD, 1e-8)
        self.assertEqual(STATE_BYTES, 6144)

    def test_zero_state_is_fixed_size_and_idles(self) -> None:
        state = HarmonicEligibilityConsolidation()
        payload = state.serialize()
        self.assertEqual(len(payload), STATE_BYTES)
        self.assertEqual(payload, bytes(STATE_BYTES))
        world = EIBenchmarkV2World(23456)
        decision = state.decide(world.objects)
        self.assertEqual(decision.action, "IDLE")
        self.assertIsNone(decision.object_handle)
        self.assertEqual(state.retrieval_count, 0)

    def test_candidate_has_only_three_shared_matrices(self) -> None:
        self.assertEqual(
            HarmonicEligibilityConsolidation.__slots__,
            ("fast", "slow", "eligibility"),
        )
        state = HarmonicEligibilityConsolidation()
        self.assertEqual(state.fast.shape, (16, 16))
        self.assertEqual(state.slow.shape, (16, 16))
        self.assertEqual(state.eligibility.shape, (16, 16))

    def test_structured_update_builds_eligibility_and_quiet_clears_it(self) -> None:
        world = EIBenchmarkV2World(34567)
        state = HarmonicEligibilityConsolidation()
        history = world.chapter_history("A", 1)
        by_handle = {
            record.object_handle: record.features
            for record in world.objects
        }
        for event in history.events:
            state.update(
                by_handle[event.object_handle],
                event.causal_delta,
            )
        self.assertGreater(state.eligibility_norm(), 0.0)
        self.assertTrue(state.quiet_tick())
        self.assertEqual(state.eligibility_norm(), 0.0)
        slow_after = state.slow.copy()
        self.assertFalse(state.quiet_tick())
        self.assertTrue(np.array_equal(state.slow, slow_after))

    def test_low_anisotropy_quiet_clears_eligibility_without_slow_write(self) -> None:
        state = HarmonicEligibilityConsolidation()
        state.eligibility[0, 0] = 1.0
        slow_before = state.slow.copy()
        self.assertFalse(state.quiet_tick())
        self.assertTrue(np.array_equal(state.slow, slow_before))
        self.assertEqual(state.eligibility_norm(), 0.0)

    def test_serialize_restore_is_byte_exact(self) -> None:
        world = EIBenchmarkV2World(45678)
        state = HarmonicEligibilityConsolidation()
        state.update(world.objects[0].features, +1)
        state.update(world.objects[1].features, -1)
        state.quiet_tick()
        payload = state.serialize()
        restored = HarmonicEligibilityConsolidation.restore(payload)
        self.assertIsNot(restored, state)
        self.assertEqual(restored.serialize(), payload)
        self.assertTrue(np.array_equal(restored.fast, state.fast))
        self.assertTrue(np.array_equal(restored.slow, state.slow))
        self.assertTrue(np.array_equal(restored.eligibility, state.eligibility))

    def test_slow_only_readout_ignores_fast(self) -> None:
        world = EIBenchmarkV2World(56789)
        state = HarmonicEligibilityConsolidation()
        lifted = harmonic_lift(world.objects[0].features)
        state.fast += 10.0 * np.outer(lifted, lifted)
        full = state.decide(world.objects)
        slow_only = state.decide(world.objects, slow_only=True)
        self.assertEqual(full.action, "REOPEN")
        self.assertEqual(full.object_handle, world.objects[0].object_handle)
        self.assertEqual(slow_only.action, "IDLE")


class EI005RunnerMechanicalTests(unittest.TestCase):
    def test_track_a_one_world_controls(self) -> None:
        result = run_track_a_world(0)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            self.assertTrue(clone.restore_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_agreement)
        self.assertTrue(result.capability_boundary_unchanged)

    def test_track_b_one_world_integrity(self) -> None:
        result = run_track_b_world(0)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            self.assertEqual(len(clone.checkpoints), 6)
            self.assertIsNone(clone.checkpoints[0].post_quiet)
            self.assertIsNone(clone.checkpoints[0].post_quiet_gate)
            self.assertIsNotNone(clone.checkpoints[-1].post_quiet)

    def test_track_c_one_world_integrity(self) -> None:
        result = run_track_c_world(0)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisode_structure_valid)
        self.assertTrue(result.microepisodes_complete)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertEqual(branch.state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)
            self.assertGreaterEqual(branch.older_slow_pairwise, 0.0)
            self.assertLessEqual(branch.older_slow_pairwise, 1.0)
            self.assertGreaterEqual(branch.untouched_slow_pairwise, 0.0)
            self.assertLessEqual(branch.untouched_slow_pairwise, 1.0)


if __name__ == "__main__":
    unittest.main()
