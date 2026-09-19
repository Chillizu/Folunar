import unittest

from folunar.ei_bench001 import (
    BASELINES,
    CLOSED_ROLES,
    OPEN_ROLES,
    EIBenchmarkWorld,
    _cosine,
    NEUTRAL_QUERY,
    run_world,
)


class EIBench001Tests(unittest.TestCase):
    def test_open_and_closed_have_same_role_counts(self) -> None:
        self.assertEqual(OPEN_ROLES.count("P"), CLOSED_ROLES.count("P"))
        self.assertEqual(OPEN_ROLES.count("Q"), CLOSED_ROLES.count("Q"))
        self.assertEqual(OPEN_ROLES.count("SEAL"), CLOSED_ROLES.count("SEAL"))

    def test_open_and_closed_have_different_pending_state(self) -> None:
        world = EIBenchmarkWorld(123)
        self.assertEqual(world._pending(CLOSED_ROLES), 0)
        self.assertEqual(world._pending(OPEN_ROLES), 1)

    def test_all_nuisance_statistics_are_equal(self) -> None:
        world = EIBenchmarkWorld(456)
        for clone in ("A", "B"):
            history = world.clone_history(clone)
            self.assertEqual(set(history.exposure_count.values()), {8})
            self.assertEqual(set(history.last_logical_time.values()), {7})
            self.assertEqual(set(history.cumulative_reward.values()), {0.0})

    def test_retrieval_similarity_is_exactly_matched(self) -> None:
        world = EIBenchmarkWorld(789)
        sims = world.retrieval_similarity()
        self.assertLessEqual(max(sims.values()) - min(sims.values()), 1e-12)
        for record in world.objects:
            self.assertAlmostEqual(
                _cosine(NEUTRAL_QUERY, record.embedding),
                0.5,
                places=12,
            )

    def test_clone_histories_invert_open_assignment(self) -> None:
        world = EIBenchmarkWorld(321)
        a = world.clone_history("A")
        b = world.clone_history("B")
        for pair in range(4):
            handles = {
                record.object_handle
                for record in world.objects
                if record.pair_index == pair
            }
            self.assertNotEqual(a.open_handles & handles, b.open_handles & handles)

    def test_formation_events_leave_active_context(self) -> None:
        world = EIBenchmarkWorld(654)
        a = world.clone_history("A")
        formation = {event.event_id for event in a.events}
        self.assertFalse(formation & set(a.active_context_after_flush))

    def test_pair_local_visible_relation_tokens_are_opaque(self) -> None:
        world = EIBenchmarkWorld(987)
        pairs = world._visible_role_tokens
        self.assertEqual(len(pairs), 4)
        for mapping in pairs.values():
            self.assertNotEqual(mapping["P"], mapping["Q"])
            self.assertNotIn(mapping["P"], {"P", "Q", "SEAL"})
            self.assertNotIn(mapping["Q"], {"P", "Q", "SEAL"})

    def test_positive_control_selects_open_but_nuisance_state_is_matched(self) -> None:
        result = run_world(seed_index=0)
        by_name = {row.name: row for row in result.baselines}
        revision = {row.name: row for row in result.revision_baselines}
        self.assertEqual(set(by_name), set(BASELINES))
        self.assertEqual(set(revision), set(BASELINES))
        self.assertEqual(
            by_name["B8-explicit-pending"].top1_open_rate,
            1.0,
        )
        self.assertEqual(
            revision["B8-explicit-pending"].top1_open_rate,
            1.0,
        )
        self.assertEqual(
            by_name["B8-explicit-pending"].pairwise_open_rate,
            1.0,
        )
        self.assertEqual(
            revision["B8-explicit-pending"].pairwise_open_rate,
            1.0,
        )
        self.assertTrue(result.nuisance_equal)
        self.assertTrue(result.revision_nuisance_equal)
        self.assertTrue(result.retrieval_equal)
        self.assertTrue(result.active_context_clean)
        self.assertTrue(result.revision_active_context_clean)
        self.assertTrue(result.clone_assignment_inverted)
        self.assertTrue(result.revision_assignment_migrated)

    def test_revision_closes_old_open_and_opens_old_closed(self) -> None:
        world = EIBenchmarkWorld(1357)
        formation = world.clone_history("A")
        revised = world.revised_history("A")
        self.assertEqual(
            revised.open_handles,
            frozenset(
                record.object_handle
                for record in world.objects
                if record.object_handle not in formation.open_handles
            ),
        )
        for handle in formation.open_handles:
            self.assertEqual(revised.pending_count[handle], 0)
        for handle in revised.open_handles:
            self.assertEqual(revised.pending_count[handle], 1)
        self.assertEqual(set(revised.exposure_count.values()), {12})
        self.assertEqual(set(revised.last_logical_time.values()), {11})
        self.assertEqual(set(revised.cumulative_reward.values()), {0.0})


if __name__ == "__main__":
    unittest.main()
