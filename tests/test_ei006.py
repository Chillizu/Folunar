import unittest

import numpy as np

from folunar.ei005 import (
    STATE_BYTES,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)
from folunar.ei006 import CoverageWeightedConsolidation
from folunar.ei006_runner import (
    run_track_a_world,
    run_track_b_world,
    run_track_c_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI006CoreTests(unittest.TestCase):
    def test_no_new_persistent_slots(self) -> None:
        self.assertEqual(CoverageWeightedConsolidation.__slots__, ())
        state = CoverageWeightedConsolidation()
        self.assertEqual(state.fast.shape, (16, 16))
        self.assertEqual(state.slow.shape, (16, 16))
        self.assertEqual(state.eligibility.shape, (16, 16))
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(state.retrieval_count, 0)

    def test_first_consolidation_matches_ei005_exactly(self) -> None:
        world = EIBenchmarkV2World(36000101)
        history = world.chapter_history("A", 1)
        lifts = {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        old = HarmonicEligibilityConsolidation()
        new = CoverageWeightedConsolidation()
        for event in history.events:
            v = lifts[event.object_handle]
            old.update_lifted(v, event.causal_delta)
            new.update_lifted(v, event.causal_delta)
        self.assertEqual(new.coverage_fraction(), 0.0)
        self.assertTrue(old.quiet_tick())
        self.assertTrue(new.quiet_tick())
        self.assertTrue(np.array_equal(new.fast, old.fast))
        self.assertTrue(np.allclose(new.slow, old.slow, atol=1e-12))
        self.assertTrue(np.array_equal(new.eligibility, old.eligibility))

    def test_coverage_fraction_is_bounded_and_nonmutating(self) -> None:
        world = EIBenchmarkV2World(36000102)
        state = CoverageWeightedConsolidation()
        history = world.chapter_history("A", 1)
        lifts = {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        for event in history.events:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        state.quiet_tick()

        # Rebuild eligibility by revisiting a few generic directions.
        for event in history.events[:4]:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        before = state.serialize()
        rho = state.coverage_fraction()
        after = state.serialize()
        self.assertGreaterEqual(rho, 0.0)
        self.assertLessEqual(rho, 1.0)
        self.assertEqual(before, after)

    def test_restore_remains_byte_exact_with_subclass(self) -> None:
        world = EIBenchmarkV2World(36000103)
        state = CoverageWeightedConsolidation()
        state.update(world.objects[0].features, +1)
        state.update(world.objects[1].features, -1)
        state.quiet_tick()
        payload = state.serialize()
        restored = CoverageWeightedConsolidation.restore(payload)
        self.assertIsInstance(restored, CoverageWeightedConsolidation)
        self.assertEqual(restored.serialize(), payload)
        self.assertEqual(len(payload), STATE_BYTES)


class EI006RunnerTests(unittest.TestCase):
    def test_track_a_mechanical_controls(self) -> None:
        result = run_track_a_world(0)
        self.assertTrue(result.capability_boundary_unchanged)
        for clone in (result.clone_a, result.clone_b):
            self.assertTrue(clone.restore_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_agreement)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)

    def test_track_b_integrity(self) -> None:
        result = run_track_b_world(0)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(len(clone.checkpoints), 6)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)

    def test_track_c_paired_comparator_integrity(self) -> None:
        result = run_track_c_world(0)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisode_structure_valid)
        self.assertTrue(result.microepisodes_complete)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertEqual(branch.candidate.state_bytes, STATE_BYTES)
            self.assertEqual(
                branch.comparator_ei005.state_bytes,
                STATE_BYTES,
            )
            self.assertEqual(branch.candidate.retrieval_count, 0)
            self.assertEqual(
                branch.comparator_ei005.retrieval_count,
                0,
            )


if __name__ == "__main__":
    unittest.main()
