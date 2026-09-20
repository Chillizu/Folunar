import unittest

import numpy as np

from folunar.ei005 import harmonic_lift
from folunar.ei007 import (
    GRAM_SCHMIDT_THRESHOLD,
    OPERATOR_DIMENSION,
    STATE_BYTES,
    OperatorWriteEligibilityConsolidation,
    symmetric_matrix,
    symmetric_vectorize,
)
from folunar.ei007_runner import (
    run_track_a_world,
    run_track_b_world,
    run_track_c_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EI007CoreTests(unittest.TestCase):
    def test_symmetric_vectorization_is_frobenius_isometry(self) -> None:
        rng = np.random.default_rng(7001)
        for _ in range(20):
            left = rng.normal(size=(16, 16))
            left = (left + left.T) / 2.0
            right = rng.normal(size=(16, 16))
            right = (right + right.T) / 2.0
            self.assertTrue(
                np.allclose(
                    symmetric_matrix(symmetric_vectorize(left)),
                    left,
                    atol=1e-12,
                )
            )
            self.assertAlmostEqual(
                float(np.sum(left * right)),
                float(
                    symmetric_vectorize(left)
                    @ symmetric_vectorize(right)
                ),
                places=10,
            )

    def test_fixed_dimensions_and_state_size(self) -> None:
        self.assertEqual(OPERATOR_DIMENSION, 136)
        self.assertEqual(GRAM_SCHMIDT_THRESHOLD, 1e-8)
        self.assertEqual(STATE_BYTES, 152_072)
        state = OperatorWriteEligibilityConsolidation()
        self.assertEqual(state.fast.shape, (16, 16))
        self.assertEqual(state.slow.shape, (16, 16))
        self.assertEqual(state.operator_basis.shape, (136, 136))
        self.assertEqual(state.operator_rank, 0)
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(state.retrieval_count, 0)

    def test_zero_state_idles(self) -> None:
        state = OperatorWriteEligibilityConsolidation()
        world = EIBenchmarkV2World(37001001)
        decision = state.decide(world.objects)
        self.assertEqual(decision.action, "IDLE")
        self.assertIsNone(decision.object_handle)

    def test_structured_history_builds_rank_eight_basis(self) -> None:
        state = OperatorWriteEligibilityConsolidation()
        world = EIBenchmarkV2World(37001002)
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
        self.assertEqual(state.operator_rank, 8)
        self.assertLessEqual(state.basis_gram_error(), 1e-12)
        self.assertTrue(state.quiet_tick())
        self.assertEqual(state.operator_rank, 0)
        self.assertEqual(state.basis_gram_error(), 0.0)

    def test_serialize_restore_is_byte_exact(self) -> None:
        state = OperatorWriteEligibilityConsolidation()
        world = EIBenchmarkV2World(37001003)
        lifts = {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        history = world.chapter_history("A", 1)
        for event in history.events[:5]:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        self.assertGreater(state.operator_rank, 0)
        payload = state.serialize()
        restored = OperatorWriteEligibilityConsolidation.restore(
            payload
        )
        self.assertEqual(restored.serialize(), payload)
        self.assertEqual(restored.operator_rank, state.operator_rank)
        self.assertTrue(np.array_equal(restored.fast, state.fast))
        self.assertTrue(np.array_equal(restored.slow, state.slow))
        self.assertTrue(
            np.array_equal(
                restored.operator_basis,
                state.operator_basis,
            )
        )

    def test_fixed_basis_matches_reference_list_basis(self) -> None:
        class Reference:
            def __init__(self) -> None:
                self.fast = np.zeros((16, 16))
                self.slow = np.zeros((16, 16))
                self.basis: list[np.ndarray] = []

            def update_lifted(
                self,
                lifted: np.ndarray,
                delta: int,
            ) -> None:
                addressed = float(
                    lifted @ self.fast @ lifted
                )
                self.fast += (
                    float(delta) - 0.175 * addressed
                ) * np.outer(lifted, lifted)
                trace = float(np.trace(self.fast)) / 16.0
                directional = self.fast - trace * np.eye(16)
                if float(np.linalg.norm(directional)) < 0.80:
                    self.basis = []
                    return
                operator = symmetric_vectorize(
                    np.outer(lifted, lifted)
                )
                for vector in self.basis:
                    operator -= vector * float(
                        vector @ operator
                    )
                # Reference mirrors the formal re-orth pass.
                for vector in self.basis:
                    operator -= vector * float(
                        vector @ operator
                    )
                norm = float(np.linalg.norm(operator))
                if norm > 1e-8:
                    self.basis.append(operator / norm)

            def quiet_tick(self) -> None:
                trace = float(np.trace(self.fast)) / 16.0
                directional = self.fast - trace * np.eye(16)
                if (
                    float(np.linalg.norm(directional)) < 0.80
                    or not self.basis
                ):
                    self.basis = []
                    return
                residual = symmetric_vectorize(
                    directional - self.slow
                )
                correction = np.zeros(136)
                for vector in self.basis:
                    correction += vector * float(
                        vector @ residual
                    )
                self.slow += symmetric_matrix(correction)
                self.basis = []

        for seed in range(37001100, 37001108):
            world = EIBenchmarkV2World(seed)
            lifts = {
                record.object_handle: harmonic_lift(record.features)
                for record in world.objects
            }
            formal = OperatorWriteEligibilityConsolidation()
            reference = Reference()
            for chapter in (1, 2):
                history = world.chapter_history("A", chapter)
                for event in history.events:
                    lifted = lifts[event.object_handle]
                    formal.update_lifted(
                        lifted,
                        event.causal_delta,
                    )
                    reference.update_lifted(
                        lifted,
                        event.causal_delta,
                    )
                self.assertEqual(
                    formal.operator_rank,
                    len(reference.basis),
                )
                formal.quiet_tick()
                reference.quiet_tick()
                self.assertTrue(
                    np.allclose(
                        formal.fast,
                        reference.fast,
                        atol=1e-12,
                    )
                )
                self.assertTrue(
                    np.allclose(
                        formal.slow,
                        reference.slow,
                        atol=1e-12,
                    )
                )


class EI007RunnerTests(unittest.TestCase):
    def test_track_a_mechanical_controls(self) -> None:
        result = run_track_a_world(0)
        self.assertTrue(result.capability_boundary_unchanged)
        for clone in (result.clone_a, result.clone_b):
            self.assertTrue(clone.restore_agreement)
            self.assertTrue(clone.reset_idle)
            self.assertTrue(clone.swap_donor_agreement)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            self.assertLessEqual(
                clone.chapter1_basis_gram_error,
                1e-8,
            )
            self.assertLessEqual(
                clone.chapter2_basis_gram_error,
                1e-8,
            )

    def test_track_b_integrity(self) -> None:
        result = run_track_b_world(0)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        for clone in (result.clone_a, result.clone_b):
            self.assertEqual(len(clone.checkpoints), 6)
            self.assertEqual(clone.state_bytes, STATE_BYTES)
            self.assertEqual(clone.retrieval_count, 0)
            for row in clone.checkpoints:
                self.assertGreaterEqual(row.operator_rank, 0)
                self.assertLessEqual(row.operator_rank, 136)
                self.assertLessEqual(row.basis_gram_error, 1e-8)

    def test_track_c_paired_comparator_integrity(self) -> None:
        result = run_track_c_world(0)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisode_structure_valid)
        self.assertTrue(result.microepisodes_complete)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertEqual(
                branch.candidate.state_bytes,
                STATE_BYTES,
            )
            self.assertEqual(branch.candidate.retrieval_count, 0)
            self.assertEqual(
                branch.comparator_ei005.retrieval_count,
                0,
            )
            self.assertLessEqual(
                branch.candidate.max_basis_gram_error,
                1e-8,
            )


if __name__ == "__main__":
    unittest.main()
