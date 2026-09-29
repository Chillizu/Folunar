import unittest

import numpy as np

import ei_basin027_adaptive_weighted_k7_dev as e27


class EIBasin027DevelopmentTests(unittest.TestCase):
    def test_frozen_budget_and_gate(self) -> None:
        self.assertEqual(e27.K, 7)
        self.assertEqual(len(e27.COMBOS), 11440)
        self.assertEqual(
            e27.GATE,
            {
                "worst_coordinate_nrmse_max": 0.132273,
                "mean_coordinate_nrmse_max": 0.127659,
                "worst_probability_cell_rmse_max": 0.038396,
                "mean_probability_cell_rmse_max": 0.029142,
            },
        )

    def test_k7_selector_lexicographic_tie_break(self) -> None:
        fasts = np.zeros((16, 4), dtype=float)
        subset, error = e27._adaptive_subset_k7(fasts)
        self.assertEqual(subset, tuple(range(7)))
        self.assertEqual(error, 0.0)

    def test_k7_selector_matches_global_objective(self) -> None:
        rng = np.random.default_rng(27001)
        fasts = rng.normal(size=(16, 5))
        subset, error = e27._adaptive_subset_k7(fasts)

        target = np.mean(fasts, axis=0)
        means = e27.MASKS @ fasts
        d2 = np.sum((means - target) ** 2, axis=1)
        index = int(np.argmin(d2))

        self.assertEqual(subset, tuple(int(x) for x in e27.COMBOS[index]))
        self.assertAlmostEqual(error, float(np.sqrt(d2[index])), delta=1e-12)
        self.assertEqual(len(subset), 7)
        self.assertEqual(len(set(subset)), 7)

    def test_k7_convex_weights_are_feasible_and_deterministic(self) -> None:
        rng = np.random.default_rng(27002)
        selected = rng.normal(size=(7, 8))
        target = rng.normal(size=8)

        w1, r1 = e27._convex_weights_k7(selected, target)
        w2, r2 = e27._convex_weights_k7(selected, target)

        np.testing.assert_allclose(w1, w2, atol=1e-10, rtol=0.0)
        self.assertAlmostEqual(r1, r2, delta=1e-12)
        self.assertAlmostEqual(float(np.sum(w1)), 1.0, delta=1e-9)
        self.assertGreaterEqual(float(np.min(w1)), -1e-12)
        self.assertLessEqual(float(np.max(w1)), 1.0 + 1e-12)

    def test_k7_weighted_barycenter_not_worse_than_uniform(self) -> None:
        rng = np.random.default_rng(27003)
        selected = rng.normal(size=(7, 9))
        target = rng.normal(size=9)

        weights, residual = e27._convex_weights_k7(selected, target)
        uniform = np.full(7, 1.0 / 7.0)
        uniform_residual = float(np.linalg.norm(selected.T @ uniform - target))

        self.assertLessEqual(residual, uniform_residual + 1e-10)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
