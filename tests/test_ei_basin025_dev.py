import unittest

import numpy as np

import ei_basin025_adaptive_weighted_k6_dev as e25


class EIBasin025DevelopmentTests(unittest.TestCase):
    def test_k6_selector_lexicographic_tie_break(self) -> None:
        fasts = np.zeros((16, 4), dtype=float)
        subset, error = e25._adaptive_subset_k6(fasts)
        self.assertEqual(subset, tuple(range(6)))
        self.assertEqual(error, 0.0)

    def test_k6_selector_matches_global_objective(self) -> None:
        rng = np.random.default_rng(25001)
        fasts = rng.normal(size=(16, 5))
        subset, error = e25._adaptive_subset_k6(fasts)

        target = np.mean(fasts, axis=0)
        means = e25.MASKS @ fasts
        d2 = np.sum((means - target) ** 2, axis=1)
        index = int(np.argmin(d2))

        self.assertEqual(subset, tuple(int(x) for x in e25.COMBOS[index]))
        self.assertAlmostEqual(error, float(np.sqrt(d2[index])), delta=1e-12)
        self.assertEqual(len(subset), 6)
        self.assertEqual(len(set(subset)), 6)

    def test_k6_convex_weights_are_feasible_and_deterministic(self) -> None:
        rng = np.random.default_rng(25002)
        selected = rng.normal(size=(6, 7))
        target = rng.normal(size=7)

        w1, r1 = e25._convex_weights_k6(selected, target)
        w2, r2 = e25._convex_weights_k6(selected, target)

        np.testing.assert_allclose(w1, w2, atol=1e-10, rtol=0.0)
        self.assertAlmostEqual(r1, r2, delta=1e-12)
        self.assertAlmostEqual(float(np.sum(w1)), 1.0, delta=1e-9)
        self.assertGreaterEqual(float(np.min(w1)), -1e-12)
        self.assertLessEqual(float(np.max(w1)), 1.0 + 1e-12)

    def test_k6_weighted_barycenter_not_worse_than_uniform(self) -> None:
        rng = np.random.default_rng(25003)
        selected = rng.normal(size=(6, 8))
        target = rng.normal(size=8)

        weights, residual = e25._convex_weights_k6(selected, target)
        uniform = np.full(6, 1.0 / 6.0)
        uniform_residual = float(np.linalg.norm(selected.T @ uniform - target))

        self.assertLessEqual(residual, uniform_residual + 1e-10)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)


if __name__ == "__main__":
    unittest.main()
