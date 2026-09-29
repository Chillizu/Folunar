import unittest

import numpy as np

import ei_basin028_nested_k8_prune_k7_dev as e28


class EIBasin028DevelopmentTests(unittest.TestCase):
    def test_frozen_gate(self) -> None:
        self.assertEqual(e28.K, 7)
        self.assertEqual(
            e28.GATE,
            {
                "worst_coordinate_nrmse_max": 0.132273,
                "mean_coordinate_nrmse_max": 0.127659,
                "worst_probability_cell_rmse_max": 0.038396,
                "mean_probability_cell_rmse_max": 0.029142,
            },
        )

    def test_zero_fasts_choose_lexicographic_child(self) -> None:
        fasts = np.zeros((16, 4), dtype=float)
        parent, child, dropped, weights, residual, _ = e28._nested_k7_from_k8(fasts)
        self.assertEqual(parent, tuple(range(8)))
        self.assertEqual(child, tuple(range(7)))
        self.assertEqual(dropped, 7)
        self.assertEqual(residual, 0.0)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)

    def test_child_is_best_of_parent8_children(self) -> None:
        rng = np.random.default_rng(28001)
        fasts = rng.normal(size=(16, 6))
        parent, child, dropped, weights, residual, _ = e28._nested_k7_from_k8(fasts)
        target = np.mean(fasts, axis=0)

        candidates = []
        for d in parent:
            c = tuple(x for x in parent if x != d)
            w, r = e28._convex_weights_k7(fasts[list(c)], target)
            candidates.append((r, c, d, w))
        expected = min(candidates, key=lambda item: (item[0], item[1]))

        self.assertEqual(child, expected[1])
        self.assertEqual(dropped, expected[2])
        self.assertAlmostEqual(residual, expected[0], delta=1e-12)
        np.testing.assert_allclose(weights, expected[3], atol=1e-10, rtol=0.0)
        self.assertTrue(set(child).issubset(set(parent)))
        self.assertEqual(len(child), 7)

    def test_weights_are_feasible(self) -> None:
        rng = np.random.default_rng(28002)
        fasts = rng.normal(size=(16, 8))
        _, _, _, weights, _, _ = e28._nested_k7_from_k8(fasts)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)
        self.assertGreaterEqual(float(np.min(weights)), -1e-12)
        self.assertLessEqual(float(np.max(weights)), 1.0 + 1e-12)


if __name__ == "__main__":
    unittest.main()
