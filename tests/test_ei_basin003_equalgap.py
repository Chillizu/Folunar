import math
import unittest

import folunar.ei_basin003_equalgap as probe
from folunar.ei008 import STATE_BYTES


class EIBasin003EqualGapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # Permanently spent EI-CHOICE-002 root. Never instantiate fresh formal
        # BASIN roots from this exploratory test.
        cls.geometry = probe.run_geometry_world(0, 0)
        cls.world = probe.run_equalgap_world(0, 0)

    def test_spent_root_and_future_namespaces(self) -> None:
        self.assertEqual(self.world.seed_root, 220_001_761)
        for environment, offset in enumerate(probe.SPENT_FUTURE_NAMESPACES):
            seeds = probe._future_seeds(self.world.seed_root, environment)
            self.assertEqual(seeds[0], self.world.seed_root + offset)
            self.assertEqual(
                seeds[-1],
                self.world.seed_root + offset + probe.HORIZON,
            )

    def test_equal_gap_geometry_contract(self) -> None:
        world = self.geometry
        self.assertTrue(world.eligible)
        self.assertIsNotNone(world.target_gap)
        self.assertGreaterEqual(world.d_norm, 0.5)
        self.assertEqual(len(world.branches), 1 + 2 * probe.ORTHOGONAL_DIRECTIONS)

        target = float(world.target_gap)
        by_name = {branch.name: branch for branch in world.branches}
        for branch in world.branches:
            self.assertAlmostEqual(branch.gap, target, delta=probe.G_TOL)
            self.assertLessEqual(abs(branch.orthogonal_dot), 1e-12)
            self.assertEqual(branch.state_bytes, STATE_BYTES)
            self.assertEqual(branch.retrieval_count, 0)

        for direction in range(probe.ORTHOGONAL_DIRECTIONS):
            plus = by_name[f"orth{direction}_plus"]
            minus = by_name[f"orth{direction}_minus"]
            self.assertTrue(math.isfinite(plus.perturbation_norm))
            self.assertAlmostEqual(
                plus.perturbation_norm,
                minus.perturbation_norm,
                delta=1e-12,
            )
            self.assertEqual(plus.owner_handle, minus.owner_handle)
            self.assertEqual(plus.other_handle, minus.other_handle)

    def test_rollout_integrity_contract(self) -> None:
        world = self.world
        self.assertTrue(world.eligible)
        self.assertTrue(world.only_s)
        self.assertTrue(world.post_replay_q_clear)
        self.assertTrue(world.post_replay_rank_clear)
        self.assertEqual(world.candidate_state_bytes, STATE_BYTES)
        self.assertEqual(world.retrieval_count, 0)
        self.assertEqual(len(world.environments), probe.FUTURE_ENVIRONMENTS)

        for env in world.environments:
            self.assertEqual(
                len(env.outcomes),
                1 + 2 * probe.ORTHOGONAL_DIRECTIONS,
            )
            for outcome in env.outcomes:
                self.assertEqual(outcome.final_state_bytes, STATE_BYTES)
                self.assertEqual(outcome.retrieval_count, 0)
                self.assertEqual(len(outcome.owners), probe.HORIZON)
                self.assertAlmostEqual(
                    outcome.gap,
                    float(world.target_gap),
                    delta=probe.G_TOL,
                )

    def test_summary_preserves_integrity(self) -> None:
        summary = probe.summarize_equalgap([self.world])
        self.assertEqual(summary["status"], "EXPLORATORY_SPENT_ROOTS_ONLY")
        integrity = summary["integrity"]
        self.assertTrue(integrity["all_state_bytes_20000"])
        self.assertTrue(integrity["all_retrieval_zero"])
        self.assertTrue(integrity["all_only_s"])
        self.assertTrue(integrity["all_post_replay_q_clear"])
        self.assertTrue(integrity["all_post_replay_rank_clear"])
        self.assertTrue(integrity["all_equal_gap"])


if __name__ == "__main__":
    unittest.main()
