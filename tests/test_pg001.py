import unittest

from folunar.pg001 import run_world


class PG001RunnerTests(unittest.TestCase):
    def test_one_world_enforces_cache_disproof_invariants(self) -> None:
        result = run_world(seed_index=0)

        self.assertTrue(result.adaptation_absent_from_context)
        self.assertFalse(result.surface_overlap)
        self.assertEqual(result.p2_retrieval_count, 0)
        self.assertEqual(result.phi_update_count, 5)
        self.assertTrue(result.restore_action_agreement)

    def test_fast_state_is_compact(self) -> None:
        result = run_world(seed_index=1)
        self.assertLess(result.phi_bytes, 256)


if __name__ == "__main__":
    unittest.main()
