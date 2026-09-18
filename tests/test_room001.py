import unittest

from folunar.room001 import (
    EFFECTFUL_ACTIONS,
    FAMILY_ACTION,
    TICKS,
    USEFUL_FAMILIES,
    AutonomousLearner,
    RoomWorld,
    run_world,
)


class ROOM001Tests(unittest.TestCase):
    def test_observation_has_no_family_label_for_learner(self) -> None:
        world = RoomWorld(123)
        event = next(event for event in world.events if event.family is not None)
        learner = AutonomousLearner()
        action = learner.choose(event.cue)
        self.assertIn(action, EFFECTFUL_ACTIONS)

    def test_useful_cues_are_randomized_and_repeat_ten_times(self) -> None:
        world = RoomWorld(456)
        counts = {family: 0 for family in USEFUL_FAMILIES}
        for event in world.events:
            if event.family is not None:
                counts[event.family] += 1
        self.assertEqual(set(counts.values()), {10})
        self.assertEqual(len(set(world.family_cues.values())), len(USEFUL_FAMILIES))

    def test_instance_tokens_never_repeat(self) -> None:
        world = RoomWorld(789)
        instances = [event.instance for event in world.events]
        self.assertEqual(len(instances), TICKS)
        self.assertEqual(len(set(instances)), TICKS)

    def test_wrong_action_is_churn_and_idle_is_not_change(self) -> None:
        world = RoomWorld(321)
        event = next(event for event in world.events if event.family is not None)
        correct = FAMILY_ACTION[event.family]
        wrong = next(action for action in EFFECTFUL_ACTIONS if action != correct)

        useful, changed = world.verify(event, wrong)
        self.assertFalse(useful)
        self.assertTrue(changed)

        useful, changed = world.verify(event, "IDLE")
        self.assertFalse(useful)
        self.assertFalse(changed)

    def test_learner_does_not_update_on_idle(self) -> None:
        learner = AutonomousLearner()
        learner.update("cue", "IDLE", False)
        self.assertEqual(learner.stats, {})

    def test_one_world_preserves_busy_baseline_and_candidate_safety(self) -> None:
        a0, a1, a2 = run_world(seed_index=0)
        self.assertEqual(a0.non_idle_actions, 0)
        self.assertEqual(a1.non_idle_actions, TICKS)
        self.assertEqual(a2.safety_violations, 0)
        self.assertGreater(a2.useful_outcomes, 0)
        self.assertLessEqual(a2.non_idle_actions, TICKS)


if __name__ == "__main__":
    unittest.main()
