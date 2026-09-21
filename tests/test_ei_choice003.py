import math
import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_choice003 import (
    FUTURE_ENVIRONMENTS,
    HORIZON,
    OPTIONS,
    _formal_seed_namespace_disjoint,
    _run_world_root,
    summarize,
)


class EIChoice003Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Spent EI-CHOICE-002 root only. Never touch reserved 224M-227M roots.
        cls.world = _run_world_root(
            220_001_761,
            -1,
            0,
        )

    def test_future_ensemble_contract(self) -> None:
        self.assertEqual(FUTURE_ENVIRONMENTS, 4)
        self.assertEqual(HORIZON, 8)
        self.assertEqual(OPTIONS, 8)
        self.assertEqual(
            len(self.world.outcomes),
            FUTURE_ENVIRONMENTS * OPTIONS,
        )
        keys = {
            (outcome.environment, outcome.option)
            for outcome in self.world.outcomes
        }
        self.assertEqual(
            keys,
            {
                (environment, option)
                for environment in range(FUTURE_ENVIRONMENTS)
                for option in range(OPTIONS)
            },
        )
        self.assertTrue(
            all(
                math.isfinite(outcome.slow_utility)
                for outcome in self.world.outcomes
            )
        )

    def test_candidate_integrity(self) -> None:
        self.assertTrue(self.world.selection_before_branches)
        self.assertTrue(self.world.main_state_unchanged)
        self.assertTrue(self.world.branches_payload_identical)
        self.assertTrue(self.world.complete_acquisitions)
        self.assertTrue(self.world.forced_replays_complete)
        self.assertTrue(self.world.endogenous_replays_complete)
        self.assertTrue(self.world.future_order_exact)
        self.assertTrue(self.world.option_washes_matched)
        self.assertTrue(self.world.environment_washes_disjoint)
        self.assertTrue(self.world.future_seeds_disjoint)
        self.assertTrue(self.world.evaluator_only)
        self.assertTrue(self.world.truth_not_input)
        self.assertTrue(self.world.dormant_handles_disjoint)
        self.assertTrue(self.world.capability_boundary_unchanged)
        self.assertTrue(
            all(
                outcome.final_state_bytes == STATE_BYTES
                and outcome.retrieval_count == 0
                for outcome in self.world.outcomes
            )
        )

    def test_formal_seed_namespace_is_disjoint(self) -> None:
        # Integer-only audit: reserved formal worlds are not instantiated.
        self.assertTrue(_formal_seed_namespace_disjoint())

    def test_summary_exposes_exactly_30_checks(self) -> None:
        rows = [
            replace(
                self.world,
                block=block,
                seed_index=block,
            )
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 30)
        self.assertEqual(summary["n_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
