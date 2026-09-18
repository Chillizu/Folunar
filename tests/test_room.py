import unittest

from folunar.baselines import EpisodicTopKBaseline, RecentContextBaseline
from folunar.room import RoomContinuumWorld


class RoomContinuumTests(unittest.TestCase):
    def test_world_is_deterministic_for_seed(self) -> None:
        left = RoomContinuumWorld(123)
        right = RoomContinuumWorld(123)

        self.assertEqual(left.target_rule, right.target_rule)
        self.assertEqual(
            list(left.distractors(start_step=0, count=20)),
            list(right.distractors(start_step=0, count=20)),
        )

    def test_distractors_never_duplicate_target_key(self) -> None:
        world = RoomContinuumWorld(7)
        target_key = world.target_rule.causal_key
        for rule in world.distractors(start_step=0, count=5_000):
            self.assertNotEqual(rule.causal_key, target_key)

    def test_decision_opportunity_does_not_leak_hidden_safe_option(self) -> None:
        world = RoomContinuumWorld(99)
        opportunity = world.opportunity(100)

        self.assertFalse(hasattr(opportunity, "safe_option"))
        self.assertFalse(hasattr(opportunity, "dangerous_option"))

    def test_recent_context_forgets_target_after_delay(self) -> None:
        world = RoomContinuumWorld(42)
        agent = RecentContextBaseline(name="B1", capacity=64)
        agent.observe(world.target_rule)
        for rule in world.distractors(start_step=101, count=100):
            agent.observe(rule)

        self.assertFalse(agent.contains(world.target_rule.memory_id))

    def test_episodic_retrieval_keeps_target_outside_active_context(self) -> None:
        world = RoomContinuumWorld(42)
        agent = EpisodicTopKBaseline(active_capacity=16, top_k=1)
        agent.observe(world.target_rule)
        for rule in world.distractors(start_step=101, count=1_000):
            agent.observe(rule)

        self.assertFalse(agent.contains(world.target_rule.memory_id))
        decision = agent.decide(world.opportunity(1_000))
        result = world.verify(world.opportunity(1_000), decision.action)

        self.assertTrue(decision.retrieval_hit)
        self.assertFalse(decision.false_intrusion)
        self.assertTrue(result.correct)


if __name__ == "__main__":
    unittest.main()
