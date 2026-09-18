import unittest

from folunar.mg001 import (
    paired_bootstrap_delta,
    run_experiment,
    run_trial,
    summarize,
    wilson_interval,
)


class MG001Tests(unittest.TestCase):
    def test_single_trial_has_three_frozen_baselines(self) -> None:
        rows = run_trial(delay=100, delay_index=0, seed_index=0)
        self.assertEqual([row.baseline for row in rows], ["B0", "B1", "B2"])
        self.assertTrue(all(row.target_absent_from_active_context for row in rows))

    def test_smoke_summary_shows_episodic_retention(self) -> None:
        results, _ = run_experiment(delays=(100, 1_000), seeds_per_delay=8)
        summary = summarize(results)
        for delay in ("100", "1000"):
            self.assertEqual(summary["by_delay"][delay]["baselines"]["B2"]["rate"], 1.0)
            self.assertEqual(
                summary["by_delay"][delay]["baselines"]["B2"]["false_intrusion_rate"],
                0.0,
            )

    def test_wilson_interval_contains_observed_rate(self) -> None:
        lower, upper = wilson_interval(8, 10)
        self.assertLess(lower, 0.8)
        self.assertGreater(upper, 0.8)

    def test_paired_bootstrap_is_deterministic(self) -> None:
        candidate = [True] * 8
        comparator = [False, True] * 4
        first = paired_bootstrap_delta(candidate, comparator, resamples=500, seed=99)
        second = paired_bootstrap_delta(candidate, comparator, resamples=500, seed=99)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
