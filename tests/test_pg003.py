import unittest

from folunar.pg003 import (
    CUE_OVERLAP_MAX,
    CUE_OVERLAP_MIN,
    SharedDecayedFastMatrix,
    SharedFastMatrix,
    SharedInterferenceWorld,
    run_world,
)


class PG003Tests(unittest.TestCase):
    def test_context_cues_have_frozen_nonorthogonal_overlap(self) -> None:
        for seed in range(20):
            world = SharedInterferenceWorld(4_000_009 + seed)
            self.assertGreaterEqual(world.cue_overlap, CUE_OVERLAP_MIN)
            self.assertLessEqual(world.cue_overlap, CUE_OVERLAP_MAX)

    def test_shared_state_serialization_is_fixed_size(self) -> None:
        world = SharedInterferenceWorld(11)
        state = SharedDecayedFastMatrix()
        before = len(state.serialize())
        for index in range(100):
            context = "A" if index % 2 == 0 else "B"
            observation = world.sample(context, "adapt")
            state.update(world.label(observation))
        after = len(state.serialize())

        self.assertEqual(before, after)
        self.assertEqual(after, 40)

    def test_additive_and_decayed_candidates_share_state_size(self) -> None:
        self.assertEqual(
            len(SharedFastMatrix().serialize()),
            len(SharedDecayedFastMatrix().serialize()),
        )

    def test_world_enforces_shared_state_invariants(self) -> None:
        result = run_world(seed_index=0)

        self.assertTrue(result.adaptation_absent_from_context)
        self.assertTrue(result.contradictory_absent_from_context)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.s1_retrieval_count, 0)
        self.assertEqual(result.s0_bytes, result.s1_bytes)


if __name__ == "__main__":
    unittest.main()
