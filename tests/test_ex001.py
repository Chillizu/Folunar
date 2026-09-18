import unittest

from folunar.ex001 import (
    DELAY_STEPS,
    EXTERNAL_READ_COST,
    PRIMARY_DEADLINE,
    REINVESTIGATION_COST,
    RECORD_BYTES,
    ExternalizationLearner,
    ExternalizationWorld,
    OpaquePersistentArtifact,
    calibrate,
    run_world,
)


class EX001Tests(unittest.TestCase):
    def test_pressure_and_stable_memory_states_are_distinct(self) -> None:
        world = ExternalizationWorld(111)
        pressure = next(item for item in world.primary if item.pressure)
        stable = next(item for item in world.primary if not item.pressure)

        self.assertEqual(world.metamemory_state(pressure), "FORGOTTEN")
        self.assertIsNone(world.internal_recall(pressure))
        self.assertEqual(world.metamemory_state(stable), "KNOWN")
        self.assertEqual(world.internal_recall(stable), stable.action)

    def test_reinvestigation_misses_deadline_but_external_read_can_meet_it(self) -> None:
        self.assertGreater(REINVESTIGATION_COST, PRIMARY_DEADLINE)
        self.assertLessEqual(EXTERNAL_READ_COST, PRIMARY_DEADLINE)

    def test_artifact_is_created_by_first_append_and_is_append_only(self) -> None:
        artifact = OpaquePersistentArtifact("opaque")
        key = (1, 2, 3)
        self.assertFalse(artifact.exists)
        self.assertEqual(artifact.bytes_used, 0)

        artifact.append_record(key=key, action=1, step=10)
        self.assertTrue(artifact.exists)
        self.assertEqual(artifact.bytes_used, RECORD_BYTES)
        self.assertEqual(artifact.read_latest(key), 1)

        artifact.append_record(key=key, action=0, step=20)
        self.assertEqual(artifact.bytes_used, 2 * RECORD_BYTES)
        self.assertEqual(artifact.read_latest(key), 0)

    def test_externalization_learner_has_only_two_scalar_values(self) -> None:
        learner = ExternalizationLearner()
        self.assertEqual(
            set(learner.__slots__),
            {"q_write", "q_skip", "_write_n", "_skip_n"},
        )
        self.assertFalse(hasattr(learner, "__dict__"))

    def test_calibration_learns_write_over_skip(self) -> None:
        world = ExternalizationWorld(222)
        artifact = OpaquePersistentArtifact(world.object_ids["X2"])
        learner = calibrate(world, artifact=artifact)

        self.assertGreater(learner.q_write, learner.q_skip)
        self.assertEqual(learner.write_observations, 4)
        self.assertEqual(learner.skip_observations, 4)

    def test_primary_and_calibration_keys_are_disjoint_with_exact_delays(self) -> None:
        world = ExternalizationWorld(333)
        calibration_keys = {item.key for item in world.calibration}
        primary_keys = {item.key for item in world.primary}
        self.assertFalse(calibration_keys & primary_keys)

        for item in (*world.calibration, *world.primary):
            self.assertEqual(item.recurrence_a_step - item.exposure_step, DELAY_STEPS)
            self.assertEqual(item.recurrence_b_step - item.recurrence_a_step, DELAY_STEPS)

    def test_meta_reset_removes_primary_externalization_and_benefit(self) -> None:
        result = run_world(seed_index=0)
        self.assertGreater(result.x2.pressure_success_rate, result.x0.pressure_success_rate)
        self.assertEqual(result.x2_meta_reset.primary_writes, 0)
        self.assertEqual(
            result.x2_meta_reset.pressure_success_rate,
            result.x0.pressure_success_rate,
        )
        self.assertEqual(result.x2.stable_writes, 0)
        self.assertTrue(result.x2.artifact_reused)


if __name__ == "__main__":
    unittest.main()
