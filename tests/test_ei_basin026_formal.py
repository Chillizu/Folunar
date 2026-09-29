import unittest

import ei_basin026_weighted_adaptive_k6_transfer as e26


class EIBasin026FormalTests(unittest.TestCase):
    def test_hash_guards(self) -> None:
        hashes = e26._hash_guards()
        self.assertEqual(hashes[str(e26.MODEL_PATH)], e26.MODEL_SHA256)
        self.assertEqual(hashes[str(e26.PREREG_PATH)], e26.PREREG_SHA256)
        self.assertEqual(hashes[str(e26.E25_PATH)], e26.E25_SHA256)

    def test_seed_integrity(self) -> None:
        spaces = e26._seed_integrity()
        self.assertEqual(set(spaces), {"n6", "n8", "n10"})
        for regime in spaces:
            self.assertEqual(spaces[regime]["roots"], 256)
            self.assertEqual(spaces[regime]["discovery"], 32768)
            self.assertEqual(spaces[regime]["calibration"], 4096)
            self.assertEqual(spaces[regime]["outcome"], 16384)
            self.assertTrue(spaces[regime]["mutually_disjoint"])

    def test_population_gate_exact_threshold(self) -> None:
        rows = [
            {"regime": "n6", "primary_eligible": True, "block": block}
            for block in range(4)
            for _ in range(32)
        ]
        gate = e26._population_gate(rows, "n6")
        self.assertTrue(gate["passed"])
        self.assertEqual(gate["primary_total"], 128)

    def test_population_gate_fails_block_minimum(self) -> None:
        rows = []
        for block, n in enumerate((23, 35, 35, 35)):
            rows.extend(
                {"regime": "n6", "primary_eligible": True, "block": block}
                for _ in range(n)
            )
        gate = e26._population_gate(rows, "n6")
        self.assertEqual(gate["primary_total"], 128)
        self.assertFalse(gate["passed"])

    def test_gate_normalization_round_trip(self) -> None:
        gate = {
            "primary_total": 128,
            "primary_by_block": {"0": 32, "1": 32, "2": 32, "3": 32},
            "passed": True,
        }
        self.assertEqual(
            e26._normalize_gate(gate),
            {
                "primary_total": 128,
                "primary_by_block": {0: 32, 1: 32, 2: 32, 3: 32},
                "passed": True,
            },
        )

    def test_frozen_contract_constants(self) -> None:
        self.assertEqual(e26.WORLDS_PER_BLOCK, 64)
        self.assertEqual(e26.PRIMARY_MIN_STATES, 128)
        self.assertEqual(e26.PRIMARY_MIN_PER_BLOCK, 24)
        self.assertEqual(e26.FUTURE_ENVIRONMENTS, 16)
        self.assertEqual(e26.FUTURE_HORIZON, 4)
        self.assertEqual(e26.BOOTSTRAP_REPS, 100_000)
        self.assertEqual(e26.NONINFERIORITY_MARGIN, 0.01)


if __name__ == "__main__":
    unittest.main()
