import unittest

from folunar.ei003 import STATE_BYTES
from folunar.ei004 import (
    WASH_EVENTS,
    _run_branch,
    _wash,
    run_world,
)
from folunar.ei_bench001_v2 import EIBenchmarkV2World
from folunar.ei003 import AnisotropyGatedConsolidation


class EI004Tests(unittest.TestCase):
    def test_wash_is_completed_and_fast_isolating(self) -> None:
        world = EIBenchmarkV2World(26_000_223)
        state = AnisotropyGatedConsolidation()
        history = world.chapter_history("A", 1)
        features = {
            record.object_handle: record.features
            for record in world.objects
        }
        for event in history.events:
            state.update(
                features[event.object_handle],
                event.causal_delta,
            )
        state.quiet_ticks(256)
        norm = _wash(state, 26_000_225)
        self.assertEqual(WASH_EVENTS, 4096)
        self.assertLessEqual(norm, 1e-5)

    def test_two_worlds_have_disjoint_dormant_handles(self) -> None:
        a = EIBenchmarkV2World(26_000_223)
        b = EIBenchmarkV2World(26_000_224)
        handles_a = {record.object_handle for record in a.objects}
        handles_b = {record.object_handle for record in b.objects}
        self.assertFalse(handles_a & handles_b)

    def test_order_branches_are_symmetric_in_role_assignment(self) -> None:
        worlds = {
            "A": EIBenchmarkV2World(26_000_223),
            "B": EIBenchmarkV2World(26_000_224),
        }
        washes = (26_000_225, 26_000_226, 26_000_227)
        ab = _run_branch(
            order="AB",
            worlds=worlds,
            wash_seeds=washes,
        )
        ba = _run_branch(
            order="BA",
            worlds=worlds,
            wash_seeds=washes,
        )
        self.assertEqual(ab.first_label, "A")
        self.assertEqual(ab.second_label, "B")
        self.assertEqual(ba.first_label, "B")
        self.assertEqual(ba.second_label, "A")
        self.assertEqual(ab.state_bytes, STATE_BYTES)
        self.assertEqual(ba.state_bytes, STATE_BYTES)
        self.assertEqual(ab.retrieval_count, 0)
        self.assertEqual(ba.retrieval_count, 0)

    def test_one_world_preserves_integrity_flags(self) -> None:
        result = run_world(0)
        self.assertTrue(result.dormant_handles_disjoint)
        self.assertTrue(result.nuisance_handles_disjoint)
        self.assertTrue(result.nuisance_never_in_choice_sets)
        self.assertTrue(result.wash_microepisode_structure_valid)
        self.assertTrue(result.wash_microepisodes_evaluator_complete)
        self.assertFalse(result.current_prompt_target_leak)
        self.assertTrue(result.capability_boundary_unchanged)
        for branch in (result.branch_ab, result.branch_ba):
            self.assertLessEqual(
                branch.wash1_fast_anisotropy,
                1e-5,
            )
            self.assertLessEqual(
                branch.wash2_fast_anisotropy,
                1e-5,
            )
            self.assertLessEqual(
                branch.wash3_fast_anisotropy,
                1e-5,
            )
            self.assertEqual(branch.state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)


if __name__ == "__main__":
    unittest.main()
