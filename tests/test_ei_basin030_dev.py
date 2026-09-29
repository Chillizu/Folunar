import unittest

import numpy as np

import ei_basin030_backward_elimination_search as e30


class EIBasin030DevelopmentTests(unittest.TestCase):
    def test_frozen_search_cost_and_gate(self) -> None:
        self.assertEqual(e30.SEARCH_EVALUATIONS, 100)
        self.assertEqual(e30.EXHAUSTIVE_COMBINATIONS, 12870)
        self.assertAlmostEqual(
            e30.SEARCH_EVALUATIONS / e30.EXHAUSTIVE_COMBINATIONS,
            0.00777000777000777,
        )
        self.assertEqual(
            e30.GATE,
            {
                "worst_coordinate_nrmse_max": 0.10358617672190355,
                "mean_coordinate_nrmse_max": 0.10038142084009227,
                "worst_probability_cell_rmse_max": 0.03228994290225535,
                "mean_probability_cell_rmse_max": 0.025404480749549048,
            },
        )

    def test_zero_fasts_choose_lexicographic_final_support(self) -> None:
        fasts = np.zeros((16, 5), dtype=float)
        subset, trajectory, evaluations = e30._backward_elimination_subset(fasts)
        self.assertEqual(subset, tuple(range(8)))
        self.assertEqual(evaluations, 100)
        self.assertEqual(len(trajectory), 8)
        self.assertTrue(all(step["unweighted_residual"] == 0.0 for step in trajectory))

    def test_each_step_is_best_child(self) -> None:
        rng = np.random.default_rng(30001)
        fasts = rng.normal(size=(16, 7))
        target = np.mean(fasts, axis=0)

        subset, trajectory, evaluations = e30._backward_elimination_subset(fasts)
        self.assertEqual(evaluations, 100)

        active = tuple(range(16))
        for step in trajectory:
            candidates = []
            for dropped in active:
                child = tuple(i for i in active if i != dropped)
                residual = float(np.linalg.norm(np.mean(fasts[list(child)], axis=0) - target))
                candidates.append((residual, child, dropped))
            expected = min(candidates, key=lambda item: (item[0], item[1]))
            self.assertEqual(tuple(step["child"]), expected[1])
            self.assertEqual(step["dropped"], expected[2])
            self.assertAlmostEqual(step["unweighted_residual"], expected[0], delta=1e-12)
            active = expected[1]

        self.assertEqual(subset, active)
        self.assertEqual(len(subset), 8)

    def test_candidate_weights_are_feasible(self) -> None:
        rng = np.random.default_rng(30002)
        fasts = rng.normal(size=(16, 8))
        subset, weights, _, _, _, evaluations = e30._candidate(fasts)
        self.assertEqual(len(subset), 8)
        self.assertEqual(evaluations, 100)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)
        self.assertGreaterEqual(float(np.min(weights)), -1e-12)
        self.assertLessEqual(float(np.max(weights)), 1.0 + 1e-12)


if __name__ == "__main__":
    unittest.main()
