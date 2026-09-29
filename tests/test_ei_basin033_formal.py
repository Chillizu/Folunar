import unittest

import ei_basin033_large_pool_k8_transfer as e33


class EIBasin033FormalTests(unittest.TestCase):
    def test_frozen_regimes(self) -> None:
        self.assertEqual(tuple(e33.REGIMES), ("n12", "n16"))
        self.assertEqual(e33.REGIMES["n12"]["owner_count"], 12)
        self.assertEqual(e33.REGIMES["n16"]["owner_count"], 16)
        self.assertEqual(e33.WORLDS_PER_BLOCK, 64)
        self.assertEqual(e33.PRIMARY_MIN_STATES, 128)
        self.assertEqual(e33.PRIMARY_MIN_PER_BLOCK, 24)
        self.assertEqual(e33.NONINFERIORITY_MARGIN, 0.01)

    def test_hash_guards(self) -> None:
        actual = e33._hash_guards()
        self.assertEqual(actual[str(e33.MODEL_PATH)], e33.MODEL_SHA256)
        self.assertEqual(actual[str(e33.PREREG_PATH)], e33.PREREG_SHA256)
        self.assertEqual(actual[str(e33.E22_PATH)], e33.E22_SHA256)
        self.assertEqual(actual[str(e33.E23_PATH)], e33.E23_SHA256)
        self.assertEqual(actual[str(e33.FASTPATH_PATH)], e33.FASTPATH_SHA256)

    def test_seed_integrity(self) -> None:
        report = e33._seed_integrity()
        self.assertEqual(report["n12"]["roots"], 256)
        self.assertEqual(report["n16"]["roots"], 256)
        self.assertEqual(report["n12"]["discovery"], 32768)
        self.assertEqual(report["n16"]["discovery"], 32768)
        self.assertEqual(report["n12"]["calibration"], 4096)
        self.assertEqual(report["n16"]["calibration"], 4096)
        self.assertEqual(report["n12"]["outcome"], 16384)
        self.assertEqual(report["n16"]["outcome"], 16384)
        self.assertGreater(
            report["n12"]["generated_seed_range"][0],
            e33.PRIOR_GENERATED_SEED_UPPER,
        )
        self.assertGreater(
            report["n16"]["generated_seed_range"][0],
            e33.PRIOR_GENERATED_SEED_UPPER,
        )

    def test_population_gate_exact_threshold(self) -> None:
        rows = []
        for block in range(4):
            for index in range(32):
                rows.append({
                    "regime": "n12",
                    "block": block,
                    "primary_eligible": True,
                })
        gate = e33._population_gate(rows, "n12")
        self.assertEqual(gate["primary_total"], 128)
        self.assertEqual(
            gate["primary_by_block"],
            {0: 32, 1: 32, 2: 32, 3: 32},
        )
        self.assertTrue(gate["passed"])

    def test_population_gate_fails_block_minimum(self) -> None:
        rows = []
        counts = {0: 23, 1: 35, 2: 35, 3: 35}
        for block, count in counts.items():
            for _ in range(count):
                rows.append({
                    "regime": "n16",
                    "block": block,
                    "primary_eligible": True,
                })
        gate = e33._population_gate(rows, "n16")
        self.assertEqual(gate["primary_total"], 128)
        self.assertFalse(gate["passed"])

    def test_gate_normalization_roundtrip(self) -> None:
        gate = {
            "primary_total": 150,
            "primary_by_block": {"0": 37, "1": 38, "2": 37, "3": 38},
            "passed": True,
        }
        self.assertEqual(
            e33._normalize_gate(gate),
            {
                "primary_total": 150,
                "primary_by_block": {0: 37, 1: 38, 2: 37, 3: 38},
                "passed": True,
            },
        )

    def test_expected_job_count(self) -> None:
        for regime in e33.REGIMES:
            jobs = e33._expected_jobs(regime)
            self.assertEqual(len(jobs), 256)
            self.assertEqual(jobs[0], (regime, 0, 0))
            self.assertEqual(jobs[-1], (regime, 3, 63))


if __name__ == "__main__":
    unittest.main()
