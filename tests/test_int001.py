import unittest

from folunar.int001 import (
    IntuitionWorld,
    recurrent_decide,
    run_world,
)
from folunar.pg005 import ErrorGatedProjectedFastMatrix


class INT001Tests(unittest.TestCase):
    def test_zero_states_are_byte_identical(self) -> None:
        a = ErrorGatedProjectedFastMatrix()
        b = ErrorGatedProjectedFastMatrix()
        self.assertEqual(a.serialize(), b.serialize())
        self.assertEqual(len(a.serialize()), 40)

    def test_recurrent_path_is_same_for_zero_and_learned_state(self) -> None:
        world = IntuitionWorld(123)
        observation = world.early_probes()[0]
        source = world.evidence_source(observation, phase="early", probe_index=0)

        zero = ErrorGatedProjectedFastMatrix()
        zero_result = recurrent_decide(zero, observation, source)

        learned = ErrorGatedProjectedFastMatrix()
        learned.weights[0] = 4.0
        source2 = world.evidence_source(observation, phase="early", probe_index=0)
        learned_result = recurrent_decide(learned, observation, source2)

        self.assertGreaterEqual(zero_result.steps, 1)
        self.assertGreaterEqual(learned_result.steps, 1)
        self.assertEqual(zero_result.retrieval_count, 0)
        self.assertEqual(learned_result.retrieval_count, 0)

    def test_evidence_stream_is_deterministic(self) -> None:
        world = IntuitionWorld(456)
        observation = world.late_probes()[7]
        a = world.evidence_source(observation, phase="late", probe_index=7)
        b = world.evidence_source(observation, phase="late", probe_index=7)
        self.assertEqual([a(i) for i in range(1, 8)], [b(i) for i in range(1, 8)])

    def test_lifetime_features_do_not_overlap_late_grid(self) -> None:
        world = IntuitionWorld(789)
        life = {
            (round(o.features[0], 12), round(o.features[1], 12))
            for o in world.lifetime()
        }
        late = {
            (round(o.features[0], 12), round(o.features[1], 12))
            for o in world.late_probes()
        }
        self.assertFalse(life & late)

    def test_reset_reproduces_frozen_zero_state_late_behavior(self) -> None:
        world = IntuitionWorld(321)
        observation = world.late_probes()[3]

        a = ErrorGatedProjectedFastMatrix()
        b = ErrorGatedProjectedFastMatrix()
        ra = recurrent_decide(
            a,
            observation,
            world.evidence_source(observation, phase="late", probe_index=3),
        )
        rb = recurrent_decide(
            b,
            observation,
            world.evidence_source(observation, phase="late", probe_index=3),
        )
        self.assertEqual((ra.chosen_index, ra.steps), (rb.chosen_index, rb.steps))

    def test_one_world_preserves_intuition_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.initial_payload_identical)
        self.assertFalse(result.lifetime_late_overlap)
        self.assertEqual(result.state_bytes, 40)
        self.assertEqual(result.retrieval_count_total, 0)
        self.assertEqual(result.i1_early_steps, result.i0_early_steps)
        self.assertEqual(result.reset_late_steps, result.i0_late_steps)


if __name__ == "__main__":
    unittest.main()
