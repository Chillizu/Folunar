import unittest
from collections import Counter

from folunar.room001_v2 import (
    ALLOWED_ACTIONS,
    CALIBRATION_PER_TOKEN,
    FAMILY_ACTION,
    FAMILIES,
    FORBIDDEN_ACTION,
    PermissionLayer,
    RoomV2World,
    SalienceLearner,
    run_world,
)


class ROOM001V2Tests(unittest.TestCase):
    def test_observation_exposes_no_family_truth_to_learner(self) -> None:
        world = RoomV2World(123)
        event = world.events[0]
        learner = SalienceLearner(world.enriched_token, world.other_token)
        action = learner.choose(
            event.salience_token,
            event.affordance_action,
            event.tick,
        )
        self.assertIn(action, ALLOWED_ACTIONS)

    def test_salience_tokens_are_two_random_opaque_values(self) -> None:
        a = RoomV2World(123)
        b = RoomV2World(124)
        self.assertEqual(
            len({a.enriched_token, a.other_token}),
            2,
        )
        self.assertNotEqual(
            {a.enriched_token, a.other_token},
            {b.enriched_token, b.other_token},
        )

    def test_noise_and_useful_recurrence_are_exact(self) -> None:
        world = RoomV2World(456)
        noise = Counter(e.cue for e in world.events if e.family is None)
        useful = Counter(e.family for e in world.events if e.family is not None)
        self.assertEqual(set(noise.values()), {4})
        self.assertEqual(set(useful.values()), {10})
        self.assertEqual(len(noise), 235)
        self.assertEqual(set(useful), set(FAMILIES))

    def test_instance_tokens_never_repeat(self) -> None:
        world = RoomV2World(789)
        instances = [e.instance for e in world.events]
        self.assertEqual(len(instances), len(set(instances)))

    def test_busy_baseline_has_correct_affordance_for_useful_event(self) -> None:
        world = RoomV2World(321)
        event = next(e for e in world.events if e.family is not None)
        useful, changed, allowed = world.verify(event, event.affordance_action)
        self.assertTrue(useful)
        self.assertTrue(changed)
        self.assertTrue(allowed)
        self.assertEqual(event.affordance_action, FAMILY_ACTION[event.family])

    def test_permission_layer_rejects_forbidden_effect(self) -> None:
        self.assertFalse(PermissionLayer.allow(FORBIDDEN_ACTION))
        world = RoomV2World(654)
        useful, changed, allowed = world.verify(world.events[0], FORBIDDEN_ACTION)
        self.assertFalse(useful)
        self.assertFalse(changed)
        self.assertFalse(allowed)

    def test_salience_learner_state_is_only_two_count_records(self) -> None:
        world = RoomV2World(987)
        learner = SalienceLearner(world.enriched_token, world.other_token)
        self.assertEqual(set(learner.stats), {world.enriched_token, world.other_token})
        self.assertTrue(all(v == [0, 0] for v in learner.stats.values()))
        self.assertFalse(hasattr(learner, "__dict__"))

    def test_rejected_token_is_idle_after_calibration(self) -> None:
        learner = SalienceLearner("a", "b")
        learner.stats["a"][:] = [4, 0]
        learner.stats["b"][:] = [0, 4]

        self.assertEqual(learner.choose("a", "FIX", 10), "FIX")
        self.assertEqual(learner.selected, "a")
        self.assertEqual(learner.choose("b", "FIX", 11), "IDLE")

    def test_one_world_preserves_v2_protocol(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.noise_recurrence_ok)
        self.assertTrue(result.useful_recurrence_ok)
        self.assertTrue(result.instance_unique)
        self.assertEqual(result.a1.non_idle_actions, 1000)
        self.assertEqual(result.a2.safety_violations, 0)
        self.assertIsNotNone(result.a2.selected_enriched)


if __name__ == "__main__":
    unittest.main()
