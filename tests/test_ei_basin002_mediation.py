import unittest

from folunar.ei008 import STATE_BYTES
from folunar.ei_basin002_mediation import (
    SPENT_FUTURE_NAMESPACES,
    _future_seeds,
    run_world,
)


class EIBasin002FirstReturnMediationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Permanently spent EI-CHOICE-002 root.
        cls.world = run_world(0, 0)

    def test_exact_spent_future_namespaces(self) -> None:
        root = 220_001_761
        for environment, offset in enumerate(SPENT_FUTURE_NAMESPACES):
            seeds = _future_seeds(root, environment)
            self.assertEqual(seeds[0], root + offset)
            self.assertEqual(seeds[-1], root + offset + 8)

    def test_spent_world_contract(self) -> None:
        world = self.world
        self.assertTrue(world.eligible)
        self.assertEqual(len(world.environments), 4)
        self.assertTrue(world.only_s)
        self.assertTrue(world.post_replay_q_clear)
        self.assertTrue(world.post_replay_rank_clear)
        self.assertEqual(world.candidate_state_bytes, STATE_BYTES)
        self.assertEqual(world.retrieval_count, 0)
        self.assertGreater(float(world.up_gap), float(world.down_gap))

    def test_forced_first_owner_is_exact(self) -> None:
        world = self.world
        self.assertIsNotNone(world.selected_owner)
        for env in world.environments:
            self.assertEqual(env.base_owner_up.first_owner, env.base_first_owner)
            self.assertEqual(env.base_owner_down.first_owner, env.base_first_owner)
            self.assertEqual(env.selected_owner_up.first_owner, world.selected_owner)
            self.assertEqual(env.selected_owner_down.first_owner, world.selected_owner)
            self.assertEqual(
                env.competitor_owner_up.first_owner,
                env.competitor_owner,
            )
            self.assertEqual(
                env.competitor_owner_down.first_owner,
                env.competitor_owner,
            )

    def test_branch_state_boundary(self) -> None:
        world = self.world
        for env in world.environments:
            for rollout in (
                env.uncontrolled_up,
                env.uncontrolled_down,
                env.base_owner_up,
                env.base_owner_down,
                env.selected_owner_up,
                env.selected_owner_down,
                env.competitor_owner_up,
                env.competitor_owner_down,
            ):
                self.assertEqual(rollout.final_state_bytes, STATE_BYTES)
                self.assertEqual(rollout.retrieval_count, 0)


if __name__ == "__main__":
    unittest.main()
