import unittest

from folunar.pg003 import SharedExperience, SharedObservation
from folunar.pg004 import ProjectedDecayedFastMatrix
from folunar.pg005 import ErrorGatedProjectedFastMatrix, run_world


def _observation() -> SharedObservation:
    return SharedObservation(
        sample_id="probe",
        context_name="A",
        context_token="ctx",
        context_cue=(1.0, 0.0),
        features=(1.0, 0.0),
        options=("--a", "--b"),
        surface_token="surface",
    )


class PG005Tests(unittest.TestCase):
    def test_correct_prediction_skips_decay_but_keeps_rank1_update(self) -> None:
        state = ErrorGatedProjectedFastMatrix()
        state.weights = [2.0, 0.0, 5.0, 7.0]
        experience = SharedExperience(observation=_observation(), correct_index=1)

        self.assertFalse(state.prediction_error(experience))
        state.update(experience)

        self.assertEqual(state.weights, [3.0, 0.0, 5.0, 7.0])

    def test_incorrect_prediction_triggers_projected_decay(self) -> None:
        state = ErrorGatedProjectedFastMatrix()
        state.weights = [2.0, 0.0, 5.0, 7.0]
        experience = SharedExperience(observation=_observation(), correct_index=0)

        self.assertTrue(state.prediction_error(experience))
        state.update(experience)

        self.assertEqual(state.weights, [0.0, 0.0, 5.0, 7.0])

    def test_s2_and_s3_share_fixed_state_size(self) -> None:
        self.assertEqual(len(ProjectedDecayedFastMatrix().serialize()), 40)
        self.assertEqual(len(ErrorGatedProjectedFastMatrix().serialize()), 40)

    def test_world_enforces_error_gated_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertTrue(result.adaptation_absent_from_context)
        self.assertTrue(result.contradictory_absent_from_context)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.s3_retrieval_count, 0)
        self.assertEqual(result.s2_bytes, result.s3_bytes)
        self.assertEqual(result.s3_update_count, 15)
        self.assertGreaterEqual(result.s3_initial_decay_triggers, 0)
        self.assertGreaterEqual(result.s3_contradictory_decay_triggers, 0)


if __name__ == "__main__":
    unittest.main()
