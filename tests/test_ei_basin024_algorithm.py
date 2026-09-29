import unittest

import numpy as np

import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23
import ei_basin024_weighted_adaptive_transfer as e24


class EIBasin024AlgorithmTests(unittest.TestCase):
    def test_adaptive_subset_lexicographic_tie_break(self) -> None:
        fasts = np.zeros((16, 3), dtype=float)
        subset, error = e22._adaptive_subset(fasts)
        self.assertEqual(subset, tuple(range(8)))
        self.assertEqual(error, 0.0)

    def test_adaptive_subset_matches_global_fast_mean_objective(self) -> None:
        rng = np.random.default_rng(24022)
        fasts = rng.normal(size=(16, 5))
        subset, error = e22._adaptive_subset(fasts)

        target = np.mean(fasts, axis=0)
        means = e22.MASKS @ fasts
        d2 = np.sum((means - target) ** 2, axis=1)
        expected_index = int(np.argmin(d2))

        self.assertEqual(subset, tuple(int(x) for x in e22.COMBOS[expected_index]))
        self.assertAlmostEqual(error, float(np.sqrt(d2[expected_index])), delta=1e-12)
        self.assertEqual(len(subset), 8)
        self.assertEqual(len(set(subset)), 8)

    def test_convex_weights_are_deterministic_and_feasible(self) -> None:
        rng = np.random.default_rng(24023)
        selected = rng.normal(size=(8, 6))
        target = np.mean(selected, axis=0) + 0.05 * rng.normal(size=6)

        w1, r1 = e23._convex_weights(selected, target)
        w2, r2 = e23._convex_weights(selected, target)

        np.testing.assert_allclose(w1, w2, atol=1e-10, rtol=0.0)
        self.assertAlmostEqual(r1, r2, delta=1e-12)
        self.assertAlmostEqual(float(np.sum(w1)), 1.0, delta=1e-9)
        self.assertGreaterEqual(float(np.min(w1)), -1e-12)
        self.assertLessEqual(float(np.max(w1)), 1.0 + 1e-12)

    def test_convex_weights_do_not_worsen_uniform_barycenter(self) -> None:
        rng = np.random.default_rng(24024)
        selected = rng.normal(size=(8, 7))
        target = rng.normal(size=7)

        weights, residual = e23._convex_weights(selected, target)
        uniform = np.full(8, 1.0 / 8.0)
        uniform_residual = float(np.linalg.norm(selected.T @ uniform - target))

        self.assertLessEqual(residual, uniform_residual + 1e-10)
        self.assertAlmostEqual(float(np.sum(weights)), 1.0, delta=1e-9)

    def test_024_frozen_hash_and_seed_guards(self) -> None:
        hashes = e24._hash_guards()
        self.assertEqual(hashes[str(e24.MODEL_PATH)], e24.MODEL_SHA256)
        self.assertEqual(hashes[str(e24.PREREG_PATH)], e24.PREREG_SHA256)
        self.assertEqual(hashes[str(e24.E22_PATH)], e24.E22_SHA256)
        self.assertEqual(hashes[str(e24.E23_PATH)], e24.E23_SHA256)

        spaces = e24._seed_integrity()
        self.assertEqual(set(spaces), {"n6", "n8", "n10"})
        for regime in spaces:
            self.assertEqual(spaces[regime]["roots"], 256)
            self.assertEqual(spaces[regime]["discovery"], 32768)
            self.assertEqual(spaces[regime]["calibration"], 4096)
            self.assertEqual(spaces[regime]["outcome"], 16384)
            self.assertTrue(spaces[regime]["mutually_disjoint"])

    def test_024_population_gate_contract(self) -> None:
        passing = [
            {"regime": "n6", "primary_eligible": True, "block": block}
            for block in range(4)
            for _ in range(24)
        ]
        passing += [
            {"regime": "n6", "primary_eligible": True, "block": block}
            for block in range(4)
            for _ in range(8)
        ]
        gate = e24._population_gate(passing, "n6")
        self.assertTrue(gate["passed"])
        self.assertEqual(gate["primary_total"], 128)
        self.assertEqual(gate["primary_by_block"], {0: 32, 1: 32, 2: 32, 3: 32})

        failing = [row for row in passing if not (row["block"] == 0)][:120]
        gate = e24._population_gate(failing, "n6")
        self.assertFalse(gate["passed"])


if __name__ == "__main__":
    unittest.main()
