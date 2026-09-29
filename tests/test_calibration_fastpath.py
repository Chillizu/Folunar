import random
import unittest

import numpy as np

from folunar.calibration_fastpath import calibration_wash_fast_vector
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors


class CalibrationFastpathTests(unittest.TestCase):
    def test_matches_full_wash_fast_vector_on_real_cached_vectors(self) -> None:
        rng = np.random.default_rng(31001)
        for seed in (31001001, 31001007, 31001019):
            state = IntrinsicOperatorConsolidation()
            state.f[:] = rng.normal(scale=0.1, size=state.f.shape)
            state.s[:] = rng.normal(scale=0.1, size=state.s.shape)
            initial_f = state.f.copy()
            vectors = _cached_wash_vectors(seed)

            baseline = IntrinsicOperatorConsolidation.restore(state.serialize())
            _cached_wash(baseline, vectors, seed)
            fast = calibration_wash_fast_vector(initial_f, vectors, seed)

            self.assertTrue(np.array_equal(baseline.f, fast))

    def test_does_not_mutate_input_fast(self) -> None:
        seed = 31002001
        initial = np.linspace(-0.2, 0.2, 49)
        before = initial.copy()
        _ = calibration_wash_fast_vector(
            initial,
            _cached_wash_vectors(seed),
            seed,
        )
        self.assertTrue(np.array_equal(initial, before))

    def test_result_is_independent_of_unobserved_q_rank(self) -> None:
        seed = 31003001
        vectors = _cached_wash_vectors(seed)
        initial = np.linspace(-0.1, 0.1, 49)

        a = IntrinsicOperatorConsolidation()
        a.f[:] = initial
        b = IntrinsicOperatorConsolidation()
        b.f[:] = initial
        rng = np.random.default_rng(31003)
        b.Q[:, :3] = rng.normal(size=(49, 3))
        b.rank = 3

        _cached_wash(a, vectors, seed)
        _cached_wash(b, vectors, seed)
        self.assertTrue(np.array_equal(a.f, b.f))

        fast = calibration_wash_fast_vector(initial, vectors, seed)
        self.assertTrue(np.array_equal(a.f, fast))
        self.assertTrue(np.array_equal(b.f, fast))


if __name__ == "__main__":
    unittest.main()
