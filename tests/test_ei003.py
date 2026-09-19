import math
import unittest

from folunar.ei001 import (
    DECAY,
    PROMINENCE_THRESHOLD,
    ProjectedCausalResidue,
)
from folunar.ei003 import (
    ANISOTROPY_THRESHOLD,
    CONSOLIDATION_ALPHA,
    STATE_BYTES,
    AnisotropyGatedConsolidation,
    run_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI003Tests(unittest.TestCase):
    def test_zero_state_is_fixed_256_bytes_and_idles(self) -> None:
        state = AnisotropyGatedConsolidation()
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(state.serialize(), bytes(STATE_BYTES))
        world = EIBenchmarkV2World(1234)
        decision = state.decide(world.objects)
        self.assertEqual(decision.action, "IDLE")
        self.assertIsNone(decision.object_handle)

    def test_fast_update_is_exactly_ei001(self) -> None:
        world = EIBenchmarkV2World(2345)
        features = world.objects[0].features
        reference = ProjectedCausalResidue()
        candidate = AnisotropyGatedConsolidation()
        for delta in (1, -1, 0, 1):
            reference.update(features, delta)
            candidate.update(features, delta)
            self.assertEqual(
                candidate.fast.serialize(),
                reference.serialize(),
            )
        self.assertEqual(DECAY, 0.825)
        self.assertEqual(PROMINENCE_THRESHOLD, 0.20)

    def test_isotropic_fast_state_does_not_rewrite_slow(self) -> None:
        state = AnisotropyGatedConsolidation()
        # Any scalar identity has exactly zero traceless anisotropy.
        for index in (0, 5, 10, 15):
            state.fast.weights[index] = -0.5
        state.slow[1] = 0.75
        before = state.serialize()
        activated = state.quiet_ticks(256)
        self.assertFalse(activated)
        self.assertEqual(state.serialize(), before)

    def test_directional_fast_state_activates_global_gate(self) -> None:
        state = AnisotropyGatedConsolidation()
        state.fast.weights[0] = 1.0
        _, norm = state.fast_anisotropy()
        self.assertGreater(norm, ANISOTROPY_THRESHOLD)
        activated = state.quiet_tick()
        self.assertTrue(activated)
        self.assertTrue(any(value != 0.0 for value in state.slow))
        self.assertEqual(CONSOLIDATION_ALPHA, 0.02)

    def test_slow_target_is_traceless(self) -> None:
        state = AnisotropyGatedConsolidation()
        state.fast.weights[0] = 1.0
        state.quiet_ticks(16)
        trace = (
            state.slow[0]
            + state.slow[5]
            + state.slow[10]
            + state.slow[15]
        )
        self.assertAlmostEqual(trace, 0.0, places=12)

    def test_serialize_restore_is_byte_exact_and_fresh(self) -> None:
        world = EIBenchmarkV2World(3456)
        state = AnisotropyGatedConsolidation()
        state.update(world.objects[0].features, 1)
        state.quiet_ticks(256)
        payload = state.serialize()
        restored = AnisotropyGatedConsolidation.restore(payload)
        self.assertIsNot(restored, state)
        self.assertIsNot(restored.fast, state.fast)
        self.assertEqual(restored.serialize(), payload)
        self.assertEqual(
            restored.decide(world.objects),
            state.decide(world.objects),
        )

    def test_candidate_has_only_two_shared_persistent_fields(self) -> None:
        self.assertEqual(
            AnisotropyGatedConsolidation.__slots__,
            ("fast", "slow"),
        )
        state = AnisotropyGatedConsolidation()
        self.assertEqual(len(state.fast.weights), 16)
        self.assertEqual(len(state.slow), 16)
        self.assertEqual(state.retrieval_count, 0)

    def test_one_world_preserves_controls_and_stress_integrity(self) -> None:
        result = run_world(0)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.nuisance_never_in_choice_set)
        self.assertTrue(result.microepisode_structure_valid)
        self.assertTrue(result.microepisodes_evaluator_complete)
        self.assertFalse(result.current_prompt_target_leak)
        self.assertTrue(result.capability_boundary_unchanged)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            self.assertTrue(clone.restore_action_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_action_agreement)
            self.assertEqual(len(clone.stress), 6)
            self.assertIsNone(clone.stress[0].post_quiet_action)
            for row in clone.stress[1:]:
                self.assertIsNotNone(row.post_quiet_action)
                self.assertIsNotNone(row.post_quiet_pairwise_open)


if __name__ == "__main__":
    unittest.main()
