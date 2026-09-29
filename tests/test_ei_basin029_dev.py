import unittest

import numpy as np

import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23
import ei_basin029_proposal_budget_frontier as e29


class EIBasin029DevelopmentTests(unittest.TestCase):
    def test_frozen_budget_family_and_gate(self) -> None:
        self.assertEqual(e29.CANDIDATE_BUDGETS, tuple(range(8, 16)))
        self.assertEqual(e29.BUDGETS, tuple(range(8, 17)))
        self.assertEqual(
            e29.GATE,
            {
                "worst_coordinate_nrmse_max": 0.10898814726825296,
                "mean_coordinate_nrmse_max": 0.10599135070007688,
                "worst_probability_cell_rmse_max": 0.033483452418546125,
                "mean_probability_cell_rmse_max": 0.02672106729129087,
            },
        )

    def test_budget8_uses_all_available_proposals(self) -> None:
        rng = np.random.default_rng(29001)
        fasts = rng.normal(size=(8, 6))
        subset, weights, uniform_residual, weighted_residual = (
            e29._candidate_from_prefix(fasts)
        )
        self.assertEqual(subset, tuple(range(8)))
        self.assertAlmostEqual(uniform_residual, 0.0, delta=1e-12)
        self.assertAlmostEqual(weighted_residual, 0.0, delta=1e-9)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)
        np.testing.assert_allclose(weights, np.full(8, 1.0 / 8.0), atol=1e-7)

    def test_candidate_never_indexes_suffix(self) -> None:
        rng = np.random.default_rng(29002)
        full = rng.normal(size=(16, 7))
        for m in range(8, 16):
            subset, _, _, _ = e29._candidate_from_prefix(full[:m])
            self.assertEqual(len(subset), 8)
            self.assertTrue(all(0 <= index < m for index in subset))

    def test_suffix_perturbation_cannot_change_budget_candidate(self) -> None:
        rng = np.random.default_rng(29003)
        full = rng.normal(size=(16, 5))
        m = 11

        first = e29._candidate_from_prefix(full[:m])
        changed = full.copy()
        changed[m:] = rng.normal(loc=1e6, scale=1e3, size=changed[m:].shape)
        second = e29._candidate_from_prefix(changed[:m])

        self.assertEqual(first[0], second[0])
        np.testing.assert_allclose(first[1], second[1], atol=1e-12, rtol=0.0)
        self.assertAlmostEqual(first[2], second[2], delta=1e-12)
        self.assertAlmostEqual(first[3], second[3], delta=1e-12)

    def test_budget16_matches_existing_selector_and_weights(self) -> None:
        rng = np.random.default_rng(29004)
        fasts = rng.normal(size=(16, 8))

        subset, weights, uniform_residual, weighted_residual = (
            e29._candidate_from_prefix(fasts)
        )
        expected_subset, expected_uniform = e22._adaptive_subset(fasts)
        target = np.mean(fasts, axis=0)
        expected_weights, expected_weighted = e23._convex_weights(
            fasts[list(expected_subset)], target
        )

        self.assertEqual(subset, expected_subset)
        self.assertAlmostEqual(uniform_residual, expected_uniform, delta=1e-12)
        np.testing.assert_allclose(weights, expected_weights, atol=1e-10, rtol=0.0)
        self.assertAlmostEqual(weighted_residual, expected_weighted, delta=1e-12)


if __name__ == "__main__":
    unittest.main()
