import unittest

from folunar.pg003 import SharedDecayedFastMatrix, SharedExperience, SharedObservation
from folunar.pg004 import ProjectedDecayedFastMatrix, run_world


class PG004Tests(unittest.TestCase):
    def test_projected_decay_preserves_orthogonal_row(self) -> None:
        state = ProjectedDecayedFastMatrix()
        state.weights = [2.0, 3.0, 5.0, 7.0]
        observation = SharedObservation(
            sample_id="probe",
            context_name="A",
            context_token="ctx",
            context_cue=(1.0, 0.0),
            features=(0.0, 1.0),
            options=("--a", "--b"),
            surface_token="surface",
        )
        state.update(SharedExperience(observation=observation, correct_index=1))

        self.assertEqual(state.weights[2:], [5.0, 7.0])

    def test_projected_and_global_candidates_share_fixed_size(self) -> None:
        global_state = SharedDecayedFastMatrix()
        projected_state = ProjectedDecayedFastMatrix()
        self.assertEqual(len(global_state.serialize()), 40)
        self.assertEqual(len(projected_state.serialize()), 40)

    def test_world_enforces_projected_gate_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.adaptation_absent_from_context)
        self.assertTrue(result.contradictory_absent_from_context)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.s2_retrieval_count, 0)
        self.assertEqual(result.s1_bytes, result.s2_bytes)


if __name__ == "__main__":
    unittest.main()
