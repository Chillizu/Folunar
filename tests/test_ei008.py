import unittest

import numpy as np

from folunar.ei005 import harmonic_lift
from folunar.ei007 import OperatorWriteEligibilityConsolidation
from folunar.ei008 import (
    IDENTITY_COORDS,
    MANIFOLD_BASIS,
    MANIFOLD_DIMENSION,
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
    identity_projection_residual,
    operator_projection_residual,
    reconstruct_matrix,
    static_basis_gram_error,
)
from folunar.ei008_runner import (
    run_track_a_world,
    run_track_b_world,
    run_track_c_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI008CoreTests(unittest.TestCase):
    def test_static_manifold_geometry_is_frozen(self) -> None:
        self.assertEqual(MANIFOLD_DIMENSION, 49)
        self.assertEqual(MANIFOLD_BASIS.shape, (136, 49))
        self.assertEqual(IDENTITY_COORDS.shape, (49,))
        self.assertLessEqual(static_basis_gram_error(), 1e-12)
        self.assertLessEqual(identity_projection_residual(), 1e-12)

    def test_operator_projection_residual_is_numerical_noise(self) -> None:
        for seed in (51_000_001, 51_000_002, 51_000_003):
            world = EIBenchmarkV2World(seed)
            for record in world.objects:
                residual = operator_projection_residual(
                    harmonic_lift(record.features)
                )
                self.assertLessEqual(residual, 1e-10)

    def test_state_is_exactly_20000_bytes_and_has_only_intrinsic_fields(self) -> None:
        state = IntrinsicOperatorConsolidation()
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )
        self.assertEqual(state.f.shape, (49,))
        self.assertEqual(state.s.shape, (49,))
        self.assertEqual(state.Q.shape, (49, 49))
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(STATE_BYTES, 20_000)
        self.assertEqual(state.retrieval_count, 0)

    def test_serialize_restore_is_byte_exact(self) -> None:
        world = EIBenchmarkV2World(51_000_004)
        state = IntrinsicOperatorConsolidation()
        for event in world.chapter_history("A", 1).events:
            record = next(
                r
                for r in world.objects
                if r.object_handle == event.object_handle
            )
            state.update(record.features, event.causal_delta)
        state.quiet_tick()
        payload = state.serialize()
        restored = IntrinsicOperatorConsolidation.restore(payload)
        self.assertEqual(restored.serialize(), payload)
        self.assertTrue(np.array_equal(restored.f, state.f))
        self.assertTrue(np.array_equal(restored.s, state.s))
        self.assertTrue(np.array_equal(restored.Q, state.Q))
        self.assertEqual(restored.rank, state.rank)

    def test_structured_chapters_match_ei007_to_numerical_tolerance(self) -> None:
        world = EIBenchmarkV2World(51_000_005)
        lifts = {
            r.object_handle: harmonic_lift(r.features)
            for r in world.objects
        }
        compact = IntrinsicOperatorConsolidation()
        reference = OperatorWriteEligibilityConsolidation()

        for chapter in (1, 2):
            history = world.chapter_history("A", chapter)
            for event in history.events:
                lifted = lifts[event.object_handle]
                compact.update_lifted(lifted, event.causal_delta)
                reference.update_lifted(lifted, event.causal_delta)
                self.assertEqual(compact.rank, reference.operator_rank)
            self.assertEqual(compact.quiet_tick(), reference.quiet_tick())

            fast_error = np.max(
                np.abs(
                    compact.reconstructed_fast_matrix()
                    - reference.fast
                )
            )
            slow_error = np.max(
                np.abs(
                    compact.reconstructed_slow_matrix()
                    - reference.slow
                )
            )
            self.assertLessEqual(float(fast_error), 1e-10)
            self.assertLessEqual(float(slow_error), 1e-10)

            c = compact.decide(world.objects)
            r = reference.decide(world.objects)
            self.assertEqual(c.action, r.action)
            self.assertEqual(c.object_handle, r.object_handle)
            for (_, cs), (_, rs) in zip(c.ranked, r.ranked):
                self.assertLessEqual(abs(cs - rs), 1e-10)

    def test_reconstructed_matrix_coordinates_are_symmetric(self) -> None:
        state = IntrinsicOperatorConsolidation()
        state.f[:] = np.linspace(-0.2, 0.2, 49)
        matrix = reconstruct_matrix(state.f)
        self.assertEqual(matrix.shape, (16, 16))
        self.assertTrue(np.allclose(matrix, matrix.T, atol=1e-14))


class EI008RunnerTests(unittest.TestCase):
    def test_track_a_one_world_preserves_equivalence_and_controls(self) -> None:
        result = run_track_a_world(0)
        self.assertLessEqual(result.max_projection_residual, 1e-10)
        self.assertTrue(result.capability_boundary_unchanged)
        for clone in (result.clone_a, result.clone_b):
            self.assertTrue(clone.restore_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_agreement)
            self.assertTrue(clone.equivalence_action_agreement)
            self.assertLessEqual(clone.equivalence_max_score_diff, 1e-10)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)

    def test_track_b_one_world_preserves_equivalence_and_integrity(self) -> None:
        result = run_track_b_world(0)
        self.assertLessEqual(result.max_projection_residual, 1e-10)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(len(clone.checkpoints), 6)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            for checkpoint in clone.checkpoints:
                self.assertTrue(checkpoint.equivalence_action_agreement)
                self.assertLessEqual(
                    checkpoint.equivalence_max_score_diff,
                    1e-10,
                )
                if checkpoint.post_quiet is not None:
                    self.assertTrue(
                        checkpoint.equivalence_post_action_agreement
                    )
                    self.assertLessEqual(
                        checkpoint.equivalence_post_max_score_diff,
                        1e-10,
                    )

    def test_track_c_one_world_has_three_paired_candidates(self) -> None:
        result = run_track_c_world(0, 0)
        self.assertLessEqual(result.max_projection_residual, 1e-10)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        self.assertTrue(result.capability_boundary_unchanged)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertTrue(branch.equivalence_action_agreement)
            self.assertLessEqual(branch.equivalence_max_score_diff, 1e-10)
            self.assertLessEqual(branch.equivalence_max_margin_diff, 1e-10)
            self.assertEqual(branch.candidate.state_bytes, STATE_BYTES)
            self.assertEqual(branch.candidate.retrieval_count, 0)
            self.assertEqual(
                branch.equivalence_ei007.retrieval_count,
                0,
            )
            self.assertEqual(
                branch.comparator_ei005.retrieval_count,
                0,
            )


if __name__ == "__main__":
    unittest.main()
