import unittest

from folunar.mg002 import (
    AssociativeMemoryWorld,
    B1_CONTEXT,
    B2_K,
    M1_TOTAL_K,
    cosine_similarity,
    resolve,
    run_world,
)


class MG002Tests(unittest.TestCase):
    def test_direct_similarity_geometry_is_frozen(self) -> None:
        world = AssociativeMemoryWorld(123)
        query = world.primary_query
        target = world.target_event
        bridge = world.bridge_event
        near = next(event for event in world.events if event.kind == "RULE" and event.event_id.endswith("near-000"))

        self.assertGreater(
            cosine_similarity(query, bridge),
            cosine_similarity(query, target),
        )
        self.assertAlmostEqual(
            cosine_similarity(query, target),
            cosine_similarity(query, near),
        )

    def test_recency_crowd_pushes_target_out_of_top8(self) -> None:
        world = AssociativeMemoryWorld(456)
        query = world.primary_query
        retrieved = world.store.topk_vector(query, B2_K)
        ids = {event.event_id for event in retrieved}

        self.assertIn(world.bridge_event_id, ids)
        self.assertNotIn(world.target_event_id, ids)
        self.assertEqual(world.store.direct_rank(query, world.target_event_id), 98)
        self.assertLessEqual(len(retrieved), B2_K)

    def test_spreading_activation_promotes_old_target(self) -> None:
        world = AssociativeMemoryWorld(789)
        spread = world.store.spread(world.primary_query)
        ids = {event.event_id for event in spread.events}

        self.assertIn(world.bridge_event_id, ids)
        self.assertIn(world.target_event_id, ids)
        self.assertLessEqual(len(spread.events), M1_TOTAL_K)

    def test_long_context_has_bridge_but_not_target(self) -> None:
        world = AssociativeMemoryWorld(321)
        ids = {event.event_id for event in world.b1_context}

        self.assertEqual(len(world.b1_context), B1_CONTEXT)
        self.assertIn(world.bridge_event_id, ids)
        self.assertNotIn(world.target_event_id, ids)

    def test_stale_resolution_prefers_newer_exact_rule(self) -> None:
        world = AssociativeMemoryWorld(654)
        events = world.store.topk_vector(world.stale_query, B2_K)
        resolution = resolve(world.stale_query, events)

        self.assertTrue(resolution.used_memory)
        self.assertEqual(resolution.used_rule_id, world.control_new_event_id)
        self.assertEqual(resolution.action, world.control_new_action)

    def test_unknown_query_cannot_use_other_subject_rule(self) -> None:
        world = AssociativeMemoryWorld(987)
        spread = world.store.spread(world.unknown_query)
        resolution = resolve(world.unknown_query, spread.events)

        self.assertFalse(resolution.used_memory)
        self.assertIsNone(resolution.used_rule_id)

    def test_one_world_enforces_frozen_invariants(self) -> None:
        result = run_world(seed_index=0)

        self.assertTrue(result.target_absent_b0)
        self.assertTrue(result.target_absent_b1)
        self.assertEqual(result.target_delay, 100_000)
        self.assertFalse(result.duplicate_causal_key)
        self.assertLessEqual(result.b2_max_retrievals, 8)
        self.assertLessEqual(result.m1_max_retrievals, 8)
        self.assertTrue(result.m1_target_retrieved)
        self.assertFalse(result.b2_target_retrieved)
        self.assertTrue(result.m1_stale_correct)
        self.assertFalse(result.m1_unknown_intrusion)


if __name__ == "__main__":
    unittest.main()
