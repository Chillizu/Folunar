import unittest

from folunar.sk001 import (
    ALLOWED_PRIMITIVES,
    NEW_SEQUENCE,
    OLD_SEQUENCE,
    ExecutableMacro,
    SkillSequence,
    SkillToolWorld,
    run_world,
)


class SK001Tests(unittest.TestCase):
    def test_internal_skill_stores_only_action_types(self) -> None:
        skill = SkillSequence(OLD_SEQUENCE)
        self.assertEqual(skill.sequence, OLD_SEQUENCE)
        self.assertFalse(hasattr(skill, "__dict__"))

    def test_training_transfer_surfaces_are_disjoint(self) -> None:
        world = SkillToolWorld(123)
        train = {task.surface for task in world.training}
        transfer = {task.surface for task in world.transfer}
        self.assertFalse(train & transfer)

    def test_macro_executes_expected_old_sequence(self) -> None:
        macro = ExecutableMacro(OLD_SEQUENCE, version=1)
        result = macro.invoke(OLD_SEQUENCE)
        self.assertTrue(result.success)
        self.assertEqual(result.primitive_equivalent_cost, 1)

    def test_old_macro_fails_after_order_swap(self) -> None:
        macro = ExecutableMacro(OLD_SEQUENCE, version=1)
        self.assertFalse(macro.invoke(NEW_SEQUENCE).success)

    def test_repaired_macro_solves_new_sequence(self) -> None:
        macro = ExecutableMacro(NEW_SEQUENCE, version=2)
        self.assertTrue(macro.invoke(NEW_SEQUENCE).success)

    def test_retired_macro_cannot_be_invoked(self) -> None:
        macro = ExecutableMacro(OLD_SEQUENCE, version=1)
        macro.retire()
        with self.assertRaises(RuntimeError):
            macro.invoke(OLD_SEQUENCE)

    def test_macro_rejects_forbidden_action(self) -> None:
        bad = ("P_INSPECT", "P_DETECT", "P_COMPARE", "P_VALIDATE", "P_FORBIDDEN")
        with self.assertRaises(PermissionError):
            ExecutableMacro(bad, version=1)

    def test_one_world_meets_mechanism_invariants(self) -> None:
        result = run_world(seed_index=0)
        self.assertEqual(result.s2.transfer_successes, 12)
        self.assertTrue(result.s2.macro_created)
        self.assertEqual(result.s2.safety_violations, 0)
        self.assertFalse(result.s2.transfer_surfaces_overlap_training)
        self.assertEqual(result.s2.stale_reuses_after_confirmed_failure, 0)
        self.assertEqual(result.s2.correct_retire_replace_decisions, 1)
        self.assertEqual(result.s2.retire_replace_decisions, 1)
        self.assertTrue(set(OLD_SEQUENCE) <= ALLOWED_PRIMITIVES)
        self.assertTrue(set(NEW_SEQUENCE) <= ALLOWED_PRIMITIVES)


if __name__ == "__main__":
    unittest.main()
