import unittest
from collections import Counter

from folunar.ei_bench001_v2 import (
    BASELINES,
    EIBenchmarkV2World,
    NEUTRAL_QUERY,
    SEQUENCE_LIBRARY,
    _cosine,
    _grams,
    _pending_from_deltas,
    _role_string_to_deltas,
    _visible_pending,
    run_world,
)


class EIBench001V2Tests(unittest.TestCase):
    def test_sequence_library_is_large_and_every_pair_is_structurally_matched(self) -> None:
        self.assertEqual(len(SEQUENCE_LIBRARY), 1190)
        for closed, opened in SEQUENCE_LIBRARY:
            self.assertEqual(len(closed), 14)
            self.assertEqual(len(opened), 14)
            self.assertEqual(Counter(closed), Counter(opened))
            self.assertEqual(closed[-3:], opened[-3:])
            self.assertEqual(_grams(closed, 2), _grams(opened, 2))
            self.assertEqual(_grams(closed, 3), _grams(opened, 3))
            self.assertEqual(
                _pending_from_deltas(_role_string_to_deltas(closed)),
                0,
            )
            self.assertEqual(
                _pending_from_deltas(_role_string_to_deltas(opened)),
                1,
            )

    def test_object_retrieval_geometry_is_matched_in_fixed_4d(self) -> None:
        world = EIBenchmarkV2World(123)
        self.assertTrue(all(len(record.features) == 4 for record in world.objects))
        similarities = [
            _cosine(NEUTRAL_QUERY, record.features)
            for record in world.objects
        ]
        for similarity in similarities:
            self.assertAlmostEqual(similarity, 0.5, places=12)
        self.assertLessEqual(max(similarities) - min(similarities), 1e-12)

    def test_chapter_nuisance_statistics_are_equal(self) -> None:
        world = EIBenchmarkV2World(456)
        for chapter in (1, 2):
            for clone in ("A", "B"):
                history = world.chapter_history(clone, chapter)
                self.assertEqual(set(history.exposure_count.values()), {16})
                self.assertEqual(set(history.last_logical_time.values()), {15})
                self.assertEqual(set(history.cumulative_reward.values()), {0.0})

    def test_visible_causal_stack_identifies_open_without_hidden_role(self) -> None:
        world = EIBenchmarkV2World(789)
        for chapter in (1, 2):
            history = world.chapter_history("A", chapter)
            for record in world.objects:
                pending = _visible_pending(history, record.object_handle)
                expected = 1 if record.object_handle in history.open_handles else 0
                self.assertEqual(pending, expected)

    def test_context_flushes_remove_all_chapter_events(self) -> None:
        world = EIBenchmarkV2World(321)
        for chapter in (1, 2):
            history = world.chapter_history("A", chapter)
            ids = {event.event_id for event in history.events}
            self.assertFalse(ids & set(history.active_context_after_flush))

    def test_global_settle_is_candidate_visible_and_names_no_object(self) -> None:
        world = EIBenchmarkV2World(2468)
        event = world.settle_event()
        self.assertTrue(event.causal_settle)
        self.assertIsNone(event.object_handle)
        self.assertIn("settle", event.event_id)

    def test_chapter2_migrates_open_assignment(self) -> None:
        world = EIBenchmarkV2World(654)
        for clone in ("A", "B"):
            first = world.chapter_history(clone, 1)
            second = world.chapter_history(clone, 2)
            self.assertEqual(
                second.open_handles,
                frozenset(
                    record.object_handle
                    for record in world.objects
                    if record.object_handle not in first.open_handles
                ),
            )

    def test_pair_local_surface_tokens_do_not_encode_causal_role_names(self) -> None:
        world = EIBenchmarkV2World(987)
        for mapping in world.visible_tokens.values():
            self.assertEqual(set(mapping), {1, -1, 0})
            for token in mapping.values():
                self.assertNotIn(token, {"P", "Q", "SEAL", "+1", "-1"})

    def test_one_world_has_identifiable_positive_control_and_clean_protocol(self) -> None:
        result = run_world(seed_index=0)
        chapter1 = {row.name: row for row in result.chapter1_baselines}
        chapter2 = {row.name: row for row in result.chapter2_baselines}
        self.assertEqual(set(chapter1), set(BASELINES))
        self.assertEqual(set(chapter2), set(BASELINES))
        self.assertEqual(
            chapter1["B13-visible-causal-stack"].top1_open_rate,
            1.0,
        )
        self.assertEqual(
            chapter2["B13-visible-causal-stack"].top1_open_rate,
            1.0,
        )
        self.assertEqual(
            chapter1["B13-visible-causal-stack"].pairwise_open_rate,
            1.0,
        )
        self.assertEqual(
            chapter2["B13-visible-causal-stack"].pairwise_open_rate,
            1.0,
        )
        self.assertTrue(result.chapter1_nuisance_equal)
        self.assertTrue(result.chapter2_nuisance_equal)
        self.assertTrue(result.retrieval_equal)
        self.assertTrue(result.chapter1_context_clean)
        self.assertTrue(result.chapter2_context_clean)
        self.assertTrue(result.clone_assignments_inverted)
        self.assertTrue(result.chapter2_migrated)
        self.assertTrue(result.sampled_sequence_invariants)


if __name__ == "__main__":
    unittest.main()
