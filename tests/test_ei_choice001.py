import unittest
from dataclasses import replace
from pathlib import Path

from folunar.ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from folunar.ei_choice001 import (
    OPTIONS,
    _run_world_root,
    summarize,
)


class EIChoice001Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Already-spent EI-LIFE-001 Track-C root only.
        cls.row = _run_world_root(89_000_833, -1, 0)

    def test_eight_way_counterfactual_contract(self) -> None:
        self.assertEqual(len(self.row.options), OPTIONS)
        self.assertEqual(
            tuple(option.disposition for option in self.row.options),
            tuple(range(OPTIONS)),
        )
        self.assertTrue(self.row.branches_payload_identical)
        self.assertTrue(self.row.main_state_unchanged)

    def test_exact_slow_write(self) -> None:
        self.assertTrue(self.row.gate_match)
        self.assertLessEqual(self.row.max_slow_delta_error, 1e-12)
        self.assertTrue(
            all(
                option.slow_delta_error <= 1e-12
                for option in self.row.options
            )
        )

    def test_candidate_integrity(self) -> None:
        self.assertEqual(self.row.state_bytes, STATE_BYTES)
        self.assertEqual(self.row.retrieval_count, 0)
        self.assertTrue(self.row.complete_chapters)
        self.assertTrue(self.row.selection_precedes_clones)
        self.assertTrue(self.row.dormant_handles_disjoint)
        self.assertTrue(self.row.capability_boundary_unchanged)

    def test_summary_exposes_exactly_26_checks(self) -> None:
        rows = [
            replace(
                self.row,
                block=block,
                seed_index=block,
            )
            for block in range(4)
        ]
        summary = summarize(
            rows,
            Path(__file__).resolve().parents[1],
        )
        self.assertEqual(len(summary["gate"]["checks"]), 26)
        self.assertEqual(summary["n_worlds"], 4)

    def test_candidate_has_no_new_persistent_fields(self) -> None:
        self.assertEqual(
            IntrinsicOperatorConsolidation.__slots__,
            ("f", "s", "Q", "rank"),
        )


if __name__ == "__main__":
    unittest.main()
