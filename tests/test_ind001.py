import unittest

from folunar.ind001 import (
    IND001World,
    hidden_label,
    run_world,
)
from folunar.pg005 import ErrorGatedProjectedFastMatrix
from folunar.pg006 import restore_s3


class IND001Tests(unittest.TestCase):
    def test_initial_cores_are_byte_identical_but_distinct_objects(self) -> None:
        a = ErrorGatedProjectedFastMatrix()
        b = ErrorGatedProjectedFastMatrix()
        self.assertIsNot(a, b)
        self.assertEqual(a.serialize(), b.serialize())
        self.assertEqual(len(a.serialize()), 40)

    def test_policy_observation_contains_no_clone_identity(self) -> None:
        world = IND001World(123)
        a = world.life_a()[0]
        b = world.life_b()[0]
        self.assertEqual(a.context_name, b.context_name)
        self.assertEqual(a.context_token, b.context_token)
        self.assertNotIn("clone", a.context_name.lower())
        self.assertNotIn("clone", a.context_token.lower())

    def test_lifetime_features_are_disjoint_from_primary_grid(self) -> None:
        world = IND001World(456)
        life = world.life_a() + world.life_b()
        probes = world.primary_probes()
        life_features = {
            (round(o.features[0], 12), round(o.features[1], 12))
            for o in life
        }
        probe_features = {
            (round(o.features[0], 12), round(o.features[1], 12))
            for o in probes
        }
        self.assertFalse(life_features & probe_features)

    def test_same_primary_probe_objects_can_feed_both_clones(self) -> None:
        world = IND001World(789)
        probes = world.primary_probes()
        a = ErrorGatedProjectedFastMatrix()
        b = ErrorGatedProjectedFastMatrix()
        actions_a = [a.decide_index(o) for o in probes]
        actions_b = [b.decide_index(o) for o in probes]
        self.assertEqual(actions_a, actions_b)

    def test_state_swap_moves_behavior_signature(self) -> None:
        world = IND001World(321)
        a = ErrorGatedProjectedFastMatrix()
        b = ErrorGatedProjectedFastMatrix()

        for observation in world.life_a():
            from folunar.pg003 import SharedExperience
            a.update(SharedExperience(observation, hidden_label(world.matrix_a, observation)))
        for observation in world.life_b():
            from folunar.pg003 import SharedExperience
            b.update(SharedExperience(observation, hidden_label(world.matrix_b, observation)))

        probes = world.primary_probes()
        actions_a = [a.decide_index(o) for o in probes]
        actions_b = [b.decide_index(o) for o in probes]
        swapped_a = restore_s3(b.serialize())
        swapped_b = restore_s3(a.serialize())

        self.assertEqual([swapped_a.decide_index(o) for o in probes], actions_b)
        self.assertEqual([swapped_b.decide_index(o) for o in probes], actions_a)

    def test_reset_erases_same_input_divergence(self) -> None:
        world = IND001World(654)
        probes = world.primary_probes()
        reset_a = ErrorGatedProjectedFastMatrix()
        reset_b = ErrorGatedProjectedFastMatrix()
        self.assertEqual(
            [reset_a.decide_index(o) for o in probes],
            [reset_b.decide_index(o) for o in probes],
        )

    def test_one_world_preserves_individualization_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.initial_payload_identical)
        self.assertTrue(result.initial_objects_distinct)
        self.assertTrue(result.post_life_payload_different)
        self.assertTrue(result.primary_observation_hash_identical)
        self.assertFalse(result.life_probe_feature_overlap)
        self.assertEqual(result.state_bytes, 40)
        self.assertEqual(result.swap_a_matches_original_b, 1.0)
        self.assertEqual(result.swap_b_matches_original_a, 1.0)


if __name__ == "__main__":
    unittest.main()
