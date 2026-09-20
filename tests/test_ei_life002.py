import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_life002 import (
    COVERAGES,
    GAPS,
    RECURRENCE_PROFILES,
    _pair_order,
    _spearman,
    run_track_a_world,
    run_track_b_world,
    summarize_all,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World


class EILife002HelperTests(unittest.TestCase):
    def test_pair_order_is_deterministic_and_complete(self) -> None:
        world = EIBenchmarkV2World(118_000_001)
        first = _pair_order(world)
        second = _pair_order(world)
        self.assertEqual(first, second)
        self.assertEqual(sorted(first), [0, 1, 2, 3])

    def test_tie_aware_spearman(self) -> None:
        self.assertAlmostEqual(
            _spearman([0, 1, 2, 3], [0, 1, 2, 3]),
            1.0,
            places=12,
        )
        self.assertAlmostEqual(
            _spearman([0, 1, 2, 3], [3, 2, 1, 0]),
            -1.0,
            places=12,
        )
        value = _spearman([0, 0, 1, 1], [0, 1, 2, 3])
        self.assertGreater(value, 0.0)
        self.assertLessEqual(value, 1.0)


class EILife002RunnerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.track_a = run_track_a_world(0, 0)
        cls.track_b = run_track_b_world(0, 0)

    def test_track_a_mechanical_integrity(self) -> None:
        row = self.track_a
        self.assertEqual(row.state_bytes, STATE_BYTES)
        self.assertEqual(row.retrieval_count, 0)
        self.assertEqual(
            tuple(cp.gap for cp in row.checkpoints),
            GAPS,
        )
        expected = {
            0.25: 32,
            0.50: 64,
            0.75: 96,
            1.00: 128,
        }
        for checkpoint in row.checkpoints:
            self.assertTrue(checkpoint.branch_payloads_identical)
            self.assertTrue(checkpoint.matched_final_wash)
            self.assertEqual(
                tuple(r.coverage for r in checkpoint.coverage_results),
                COVERAGES,
            )
            if checkpoint.selected_owner is not None:
                for result in checkpoint.coverage_results:
                    self.assertEqual(
                        result.replay_events,
                        expected[result.coverage],
                    )
                    self.assertEqual(
                        result.state_bytes,
                        STATE_BYTES,
                    )
                    self.assertEqual(result.retrieval_count, 0)
        self.assertTrue(row.pair_selection_truth_free)
        self.assertTrue(row.replay_order_preserved)
        self.assertTrue(row.replayed_histories_complete)
        self.assertTrue(row.dormant_handles_disjoint)
        self.assertTrue(row.nuisance_handles_disjoint)

    def test_track_b_profiles_and_schedules(self) -> None:
        row = self.track_b
        self.assertTrue(row.branch_payloads_identical)
        self.assertTrue(row.assignment_age_independent)
        self.assertTrue(row.matched_recurrence_washes)
        self.assertTrue(row.final_washes_applied)
        for name in ("mild", "heavy"):
            branch = getattr(row, name)
            self.assertEqual(
                sorted(branch.assigned_counts),
                sorted(RECURRENCE_PROFILES[name]),
            )
            self.assertEqual(len(branch.schedule), 16)
            self.assertTrue(branch.count_multiset_valid)
            self.assertTrue(branch.schedule_valid)
            self.assertEqual(branch.state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)
            self.assertEqual(len(branch.dispositions), 8)

    def test_summary_exposes_exactly_45_checks(self) -> None:
        # Reuse deterministic mechanical worlds across four synthetic block
        # labels; this is plumbing-only and is not formal evidence.
        track_a = [
            replace(self.track_a, block=block, seed_index=block)
            for block in range(4)
        ]
        track_b = [
            replace(self.track_b, block=block, seed_index=block)
            for block in range(4)
        ]
        summary = summarize_all(
            track_a,
            track_b,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 45)
        self.assertEqual(summary["integrity"]["track_a_worlds"], 4)
        self.assertEqual(summary["integrity"]["track_b_worlds"], 4)
        self.assertEqual(
            summary["integrity"]["state_bytes"],
            [STATE_BYTES],
        )
        self.assertEqual(
            summary["integrity"]["retrieval_counts"],
            [0],
        )

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
