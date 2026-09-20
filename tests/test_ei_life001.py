import unittest
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_life001 import (
    DISPOSITIONS,
    OPPORTUNITIES,
    EI008_FREEZE,
    TRACK_B_BLOCK_BASES,
    TRACK_C_BLOCK_BASES,
    WORLDS_PER_BLOCK,
    _candidate_file_unchanged,
    _sequence_summary,
    run_track_b_world,
    run_track_c_world,
)


class EILife001Tests(unittest.TestCase):
    def test_formal_seed_plan_is_disjoint(self) -> None:
        self.assertEqual(DISPOSITIONS, 8)
        self.assertEqual(OPPORTUNITIES, 8)
        self.assertEqual(WORLDS_PER_BLOCK, 32)
        b = {
            base + 200 * index
            for base in TRACK_B_BLOCK_BASES
            for index in range(WORLDS_PER_BLOCK)
        }
        c = {
            base + 200 * index
            for base in TRACK_C_BLOCK_BASES
            for index in range(WORLDS_PER_BLOCK)
        }
        self.assertEqual(len(b), 128)
        self.assertEqual(len(c), 128)
        self.assertFalse(b & c)

    def test_ei008_source_matches_freeze(self) -> None:
        repo = Path(__file__).resolve().parents[1]
        self.assertTrue(
            _candidate_file_unchanged(
                repo,
                EI008_FREEZE,
                "src/folunar/ei008.py",
            )
        )

    def test_sequence_summary_ignores_idle_as_source(self) -> None:
        summary = _sequence_summary(
            [7, 7, None, 6, 6, 6, None, 5],
            [True, True, False, True, False, True, False, True],
        )
        self.assertAlmostEqual(summary.action_rate, 6 / 8)
        self.assertEqual(summary.unique_count, 3.0)
        self.assertGreater(summary.entropy_bits, 0.0)
        self.assertGreater(summary.max_share, 0.0)
        self.assertLessEqual(summary.max_share, 1.0)

    def test_track_b_one_world_has_three_byte_identical_branches(self) -> None:
        result = run_track_b_world(0, 0)
        self.assertEqual(len(result.age_probes), 8)
        self.assertTrue(result.branch_payloads_identical)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        self.assertTrue(result.capability_boundary_unchanged)
        for branch in (result.full, result.random, result.readonly):
            self.assertEqual(len(branch.selected_owners), 8)
            self.assertEqual(len(branch.selected_open), 8)
            self.assertEqual(len(branch.final_probes), 8)
            self.assertEqual(branch.final_state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)

    def test_track_c_one_world_uses_fixed_state_interventions(self) -> None:
        result = run_track_c_world(0, 0)
        self.assertTrue(result.common_pre_state)
        self.assertTrue(result.no_extra_persistent_state)
        self.assertEqual(result.intervention_state_bytes, STATE_BYTES)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.microepisodes_complete)
        self.assertTrue(result.capability_boundary_unchanged)
        for outcome in (
            result.readonly,
            result.fast_only,
            result.slow_only,
            result.full,
        ):
            self.assertIsInstance(outcome.same_owner, bool)
            self.assertIsInstance(outcome.same_handle, bool)
            self.assertIsInstance(outcome.action, bool)
            self.assertIsInstance(outcome.owner_gap, float)
            self.assertIsInstance(outcome.selected_world_margin, float)

    def test_candidate_state_surface_is_unchanged(self) -> None:
        state = IntrinsicOperatorConsolidation()
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )
        self.assertEqual(len(state.serialize()), STATE_BYTES)
        self.assertEqual(STATE_BYTES, 20_000)


if __name__ == "__main__":
    unittest.main()
