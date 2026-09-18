import unittest

from folunar.pg002 import run_world
from folunar.plasticity import FastDecayedLinearState, PlasticityWorld


class PG002Tests(unittest.TestCase):
    def test_decayed_state_checkpoint_round_trip(self) -> None:
        world = PlasticityWorld(9)
        state = FastDecayedLinearState(decay=0.5)
        for _ in range(5):
            state.update(world.label(world.sample("adapt")))
        restored = FastDecayedLinearState.restore(state.serialize())
        probe = world.sample("probe")
        self.assertEqual(restored.decide(probe), state.decide(probe))
        self.assertEqual(restored.decay, 0.5)

    def test_world_enforces_revision_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.contradictory_absent_from_context)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.u1_retrieval_count, 0)


if __name__ == "__main__":
    unittest.main()
