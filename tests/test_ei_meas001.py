import unittest
from pathlib import Path

from folunar.ei005 import HarmonicEligibilityConsolidation, harmonic_lift
from folunar.ei007 import OperatorWriteEligibilityConsolidation
from folunar.ei_bench001_v2 import EIBenchmarkV2World
from folunar.ei_meas001 import (
    BLOCK_BASES,
    WORLDS_PER_BLOCK,
    EI005_FREEZE,
    EI007_FREEZE,
    _candidate_file_unchanged,
    _pairwise_and_margin,
    run_world,
)


class EIMeas001Tests(unittest.TestCase):
    def test_block_plan_is_frozen_and_disjoint(self) -> None:
        self.assertEqual(len(BLOCK_BASES), 4)
        self.assertEqual(len(set(BLOCK_BASES)), 4)
        self.assertEqual(WORLDS_PER_BLOCK, 64)
        roots = {
            base + 10 * index
            for base in BLOCK_BASES
            for index in range(WORLDS_PER_BLOCK)
        }
        self.assertEqual(len(roots), 256)

    def test_candidate_files_match_freeze_commits(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        self.assertTrue(
            _candidate_file_unchanged(
                repo,
                EI005_FREEZE,
                "src/folunar/ei005.py",
            )
        )
        self.assertTrue(
            _candidate_file_unchanged(
                repo,
                EI007_FREEZE,
                "src/folunar/ei007.py",
            )
        )

    def test_metric_extraction_is_read_only_ei005(self) -> None:
        world = EIBenchmarkV2World(44_000_001)
        lifts = {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        state = HarmonicEligibilityConsolidation()
        history = world.chapter_history("A", 1)
        for event in history.events:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        state.quiet_tick()
        before = state.serialize()
        pair, margin = _pairwise_and_margin(
            state,
            world,
            history,
            lifts,
        )
        after = state.serialize()
        self.assertEqual(before, after)
        self.assertGreaterEqual(pair, 0.0)
        self.assertLessEqual(pair, 1.0)
        self.assertIsInstance(margin, float)

    def test_metric_extraction_is_read_only_ei007(self) -> None:
        world = EIBenchmarkV2World(44_000_002)
        lifts = {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        state = OperatorWriteEligibilityConsolidation()
        history = world.chapter_history("A", 1)
        for event in history.events:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        state.quiet_tick()
        before = state.serialize()
        pair, margin = _pairwise_and_margin(
            state,
            world,
            history,
            lifts,
        )
        after = state.serialize()
        self.assertEqual(before, after)
        self.assertGreaterEqual(pair, 0.0)
        self.assertLessEqual(pair, 1.0)
        self.assertIsInstance(margin, float)

    def test_one_world_has_paired_candidate_metrics(self) -> None:
        result = run_world(0, 0)
        self.assertEqual(result.block, 0)
        self.assertEqual(result.seed_index, 0)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertEqual(
                branch.ei005.pair_drop,
                branch.ei005.pair_before - branch.ei005.pair_after,
            )
            self.assertAlmostEqual(
                branch.ei005.margin_drop,
                branch.ei005.margin_before - branch.ei005.margin_after,
                places=12,
            )
            self.assertEqual(
                branch.ei007.pair_drop,
                branch.ei007.pair_before - branch.ei007.pair_after,
            )
            self.assertAlmostEqual(
                branch.ei007.margin_drop,
                branch.ei007.margin_before - branch.ei007.margin_after,
                places=12,
            )


if __name__ == "__main__":
    unittest.main()
