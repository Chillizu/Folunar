import unittest

from folunar.plasticity import (
    BoundedContextTracker,
    FastLinearState,
    PlasticityWorld,
)


class PlasticityMechanismTests(unittest.TestCase):
    def test_fast_state_checkpoint_round_trip_preserves_decision(self) -> None:
        world = PlasticityWorld(123)
        state = FastLinearState()
        for _ in range(5):
            state.update(world.label(world.sample("adapt")))

        probe = world.sample("heldout")
        before = state.decide(probe)
        restored = FastLinearState.restore(state.serialize())

        self.assertEqual(restored.decide(probe), before)
        self.assertEqual(restored.checkpoint_id(), state.checkpoint_id())

    def test_reset_removes_fast_state(self) -> None:
        world = PlasticityWorld(123)
        state = FastLinearState()
        for _ in range(5):
            state.update(world.label(world.sample("adapt")))

        self.assertNotEqual(state.weights, [0.0, 0.0])
        state.reset()
        self.assertEqual(state.weights, [0.0, 0.0])
        self.assertEqual(state.update_count, 0)

    def test_adaptation_ids_leave_bounded_context(self) -> None:
        world = PlasticityWorld(5)
        tracker = BoundedContextTracker(capacity=16)
        adaptation_ids = set()
        for _ in range(5):
            observation = world.sample("adapt")
            adaptation_ids.add(observation.sample_id)
            tracker.observe(observation.sample_id)
        for _ in range(64):
            tracker.observe(world.sample("distractor").sample_id)

        self.assertFalse(tracker.contains_any(adaptation_ids))

    def test_inverted_world_reverses_hidden_rule_for_same_feature(self) -> None:
        normal = PlasticityWorld(42)
        inverted = PlasticityWorld(42, inverted_rule=True)
        probe = normal.sample("probe")
        inverted_probe = inverted.sample("probe")

        self.assertEqual(probe.features, inverted_probe.features)
        self.assertNotEqual(normal.correct_index(probe), inverted.correct_index(inverted_probe))


if __name__ == "__main__":
    unittest.main()
