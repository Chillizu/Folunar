import copy
import unittest

from folunar.ei_basin003_decision import classify


def base_summary() -> dict:
    return {
        "population": {"active": 100, "eligible": 75},
        "integrity": {
            "all_equal_gap": True,
            "all_only_s": True,
            "all_post_replay_q_clear": True,
            "all_post_replay_rank_clear": True,
            "all_retrieval_zero": True,
            "all_state_bytes_20000": True,
        },
        "same_gap_same_norm_divergence": {
            "mean_pair_capture_abs_diff": 0.05,
            "capture_diff_fraction": 0.02,
            "mean_pair_occupancy_abs_diff": 0.08,
            "occupancy_diff_fraction": 0.04,
            "first_owner_diff_fraction": 0.01,
            "next_same_diff_fraction": 0.004,
        },
        "by_block": {
            str(i): {"mean_pair_capture_abs_diff": 0.08}
            for i in range(4)
        },
        "by_environment": {
            str(i): {"mean_pair_capture_abs_diff": 0.08}
            for i in range(4)
        },
    }


class EIBasin003DecisionTests(unittest.TestCase):
    def test_band_a(self) -> None:
        self.assertEqual(classify(base_summary()).band, "A")

    def test_band_b(self) -> None:
        summary = base_summary()
        summary["same_gap_same_norm_divergence"][
            "mean_pair_capture_abs_diff"
        ] = 0.16
        decision = classify(summary)
        self.assertEqual(decision.band, "B")
        self.assertIn("mean_pair_capture_abs_diff", decision.failed_band_a)

    def test_band_c(self) -> None:
        summary = base_summary()
        summary["same_gap_same_norm_divergence"][
            "capture_diff_fraction"
        ] = 0.15
        decision = classify(summary)
        self.assertEqual(decision.band, "C")
        self.assertIn("capture_diff_fraction", decision.failed_band_b)

    def test_integrity_failure_is_not_interpreted(self) -> None:
        summary = base_summary()
        summary["integrity"]["all_only_s"] = False
        self.assertEqual(classify(summary).band, "INVALID")

    def test_geometry_boundary_is_separate(self) -> None:
        summary = base_summary()
        summary["population"]["eligible"] = 49
        self.assertEqual(classify(summary).band, "GEOMETRY_BOUNDARY")

    def test_band_a_block_robustness_is_enforced(self) -> None:
        summary = copy.deepcopy(base_summary())
        summary["by_block"]["2"]["mean_pair_capture_abs_diff"] = 0.30
        decision = classify(summary)
        self.assertEqual(decision.band, "B")
        self.assertIn(
            "block_mean_pair_capture_abs_diff",
            decision.failed_band_a,
        )


if __name__ == "__main__":
    unittest.main()
