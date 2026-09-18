import unittest

from folunar.pty001 import (
    ACTION_WINDOWS,
    MAX_PROBES,
    PTYWorld,
    RawAffordanceLearner,
    _attribute_with_model,
    probe_raw_affordances,
    run_world,
)


class PTY001Tests(unittest.TestCase):
    def test_world_surface_tokens_are_randomized(self) -> None:
        a = PTYWorld(111)
        b = PTYWorld(222)
        self.assertNotEqual(a.executable, b.executable)
        self.assertNotEqual(a.verbs, b.verbs)
        self.assertNotEqual(a.effects, b.effects)

    def test_raw_view_contains_no_schema_mapping(self) -> None:
        world = PTYWorld(333)
        raw = world.raw_view()
        self.assertFalse(hasattr(raw, "effect_to_verb"))
        self.assertFalse(hasattr(raw, "verb_to_effect"))
        self.assertFalse(hasattr(raw, "verb_to_latency"))

        schema = world.schema()
        self.assertEqual(schema.effect_to_verb, world.effect_to_verb)
        self.assertEqual(schema.verb_to_effect, world.verb_to_effect)
        self.assertEqual(schema.verb_to_latency, world.verb_to_latency)

    def test_raw_probe_maps_all_affordances_within_budget(self) -> None:
        world = PTYWorld(444)
        learner = probe_raw_affordances(world)
        self.assertTrue(learner.mapped_all(set(world.effects)))
        self.assertLessEqual(learner.probe_count, MAX_PROBES)

    def test_probe_learner_only_stores_observed_mapping_and_count(self) -> None:
        learner = RawAffordanceLearner()
        self.assertEqual(
            set(learner.__slots__),
            {"verb_to_effect", "verb_to_latency", "probe_count"},
        )
        self.assertFalse(hasattr(learner, "__dict__"))

    def test_probe_and_evaluation_arguments_are_disjoint(self) -> None:
        world = PTYWorld(555)
        self.assertFalse(set(world.probe_arguments) & set(world.eval_arguments))

    def test_background_contains_same_effect_at_wrong_tick(self) -> None:
        world = PTYWorld(666)
        goal = world.effects[0]
        verb = world.effect_to_verb[goal]
        window = world.make_action_window(
            index=0,
            verb=verb,
            argument="opaque-arg",
        )
        self_event = next(
            event for event in window.events
            if event.event_id == window.self_event_id
        )
        matches = [
            event for event in window.events
            if event.event_id != window.self_event_id
            and event.token == self_event.token
            and event.tick != self_event.tick
        ]
        self.assertTrue(matches)
        self.assertFalse(
            any(
                event.event_id != window.self_event_id
                and event.token == self_event.token
                and event.tick == self_event.tick
                for event in window.events
            )
        )

    def test_learned_effect_and_latency_identify_self_caused_event(self) -> None:
        world = PTYWorld(777)
        learner = probe_raw_affordances(world)
        goal = world.effects[1]
        verb = learner.verb_for_effect(goal)
        self.assertIsNotNone(verb)
        prediction = learner.predict(verb)
        self.assertIsNotNone(prediction)
        window = world.make_action_window(
            index=1,
            verb=verb,
            argument="fresh",
        )
        selected = _attribute_with_model(
            window,
            predicted_effect=prediction[0],
            predicted_latency=prediction[1],
        )
        self.assertEqual(selected, window.self_event_id)

    def test_no_action_window_has_background_but_no_self_event(self) -> None:
        world = PTYWorld(888)
        window = world.make_no_action_window(index=0)
        self.assertIsNone(window.self_event_id)
        self.assertEqual(len(window.background_ids), 2)
        self.assertEqual(len(window.events), 2)

    def test_one_world_has_no_raw_schema_leak_and_learns_affordance(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.b_mapped_all)
        self.assertLessEqual(result.b_probes, MAX_PROBES)
        self.assertTrue(result.probe_eval_args_disjoint)
        self.assertEqual(
            result.b_task_successes,
            32,
        )
        self.assertEqual(
            result.b_prediction_successes,
            32,
        )
        self.assertEqual(
            result.b_action_causality_successes,
            ACTION_WINDOWS,
        )
        self.assertEqual(result.b_protocol_errors, 0)


if __name__ == "__main__":
    unittest.main()
