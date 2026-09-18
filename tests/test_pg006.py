import math
import unittest

from folunar.pg003 import DECAY, SharedExperience
from folunar.pg005 import ErrorGatedProjectedFastMatrix
from folunar.pg006 import (
    BilinearTransferWorld,
    CONTEXT_CUES,
    E0_FEATURE_GRID,
    E1_FEATURE_GRID,
    ExactContextDispositionCache,
    feature_grids_overlap,
    restore_s3,
    run_world,
)


class PG006Tests(unittest.TestCase):
    def test_environment_feature_grids_are_disjoint(self) -> None:
        self.assertFalse(feature_grids_overlap())
        self.assertEqual(len(E0_FEATURE_GRID), 16)
        self.assertEqual(len(E1_FEATURE_GRID), 16)

    def test_c_is_absent_from_adaptation(self) -> None:
        world = BilinearTransferWorld(123)
        observations = world.training_observations()
        self.assertEqual({obs.context_name for obs in observations}, {"A", "B"})
        self.assertEqual(len(observations), 10)

    def test_exact_context_cache_falls_back_on_unseen_c(self) -> None:
        world = BilinearTransferWorld(456)
        cache = ExactContextDispositionCache()
        for observation in world.training_observations():
            cache.update(world.label(observation))

        before = dict(cache.slots)
        c_probe = world.sample("E1", "C", 0, "cache-c")
        zero = ErrorGatedProjectedFastMatrix()
        self.assertEqual(cache.decide_index(c_probe), zero.decide_index(c_probe))
        self.assertEqual(cache.slots, before)
        self.assertNotIn(CONTEXT_CUES["C"], cache.slots)

    def test_s3_restore_is_fresh_and_byte_identical(self) -> None:
        world = BilinearTransferWorld(789)
        state = ErrorGatedProjectedFastMatrix()
        for observation in world.training_observations():
            state.update(world.label(observation))

        payload = state.serialize()
        restored = restore_s3(payload)

        self.assertIsNot(state, restored)
        self.assertEqual(restored.serialize(), payload)
        self.assertEqual(len(payload), 40)

        probes = world.transfer_observations()
        for context in ("A", "B", "C"):
            for observation in probes[context]:
                self.assertEqual(
                    state.decide(observation),
                    restored.decide(observation),
                )

    def test_pg006_uses_unchanged_pg005_s3_and_decay(self) -> None:
        state = ErrorGatedProjectedFastMatrix()
        self.assertEqual(state.__class__.__module__, "folunar.pg005")
        self.assertEqual(DECAY, 0.5)

    def test_one_world_enforces_closure_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.adaptation_absent_from_context)
        self.assertFalse(result.feature_overlap)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.c_adaptation_count, 0)
        self.assertEqual(result.s3_state_bytes, 40)
        self.assertEqual(result.s3_update_count, 10)
        self.assertEqual(result.s3_retrieval_count, 0)
        self.assertTrue(result.restore_payload_identical)
        self.assertEqual(
            result.restore_action_agreements,
            result.restore_action_opportunities,
        )


if __name__ == "__main__":
    unittest.main()
