import unittest

from folunar.mm001 import (
    FamiliaritySketch,
    MetamemoryWorld,
    SKETCH_COUNTERS,
    SKETCH_MAX,
    TOTAL_RETRIEVAL_BUDGET,
    diagnose,
    exhaustive_history_search,
    predict_m0,
    predict_m1,
    run_world,
)


def _case(world: MetamemoryWorld, category: str):
    return next(case for case in world.cases if case.category == category)


class MM001Tests(unittest.TestCase):
    def test_known_resolves_through_one_alias_hop(self) -> None:
        world = MetamemoryWorld(101)
        case = _case(world, "KNOWN")
        retrieval = world.store.spread(case.query)
        diagnostics = diagnose(case.query, retrieval)

        self.assertTrue(diagnostics.usable_rule)
        self.assertFalse(diagnostics.conflict)
        self.assertEqual(diagnostics.resolved_action, case.true_action)
        self.assertLessEqual(diagnostics.retrieval_count, TOTAL_RETRIEVAL_BUDGET)

    def test_forgotten_exists_but_normal_recall_fails(self) -> None:
        world = MetamemoryWorld(202)
        case = _case(world, "FORGOTTEN")
        retrieval = world.store.spread(case.query)
        diagnostics = diagnose(case.query, retrieval)

        self.assertTrue(case.historical_rule_ids)
        self.assertTrue(diagnostics.recall_failed)
        self.assertFalse(diagnostics.usable_rule)
        self.assertEqual(
            exhaustive_history_search(case.query, world.events),
            case.true_action,
        )

    def test_unknown_has_no_historical_rule_or_direct_exposure(self) -> None:
        world = MetamemoryWorld(303)
        case = _case(world, "UNKNOWN")
        self.assertEqual(case.historical_rule_ids, ())
        retrieval = world.store.spread(case.query)
        diagnostics = diagnose(case.query, retrieval)
        self.assertTrue(diagnostics.recall_failed)

    def test_conflicted_exposes_opposite_reliable_rules(self) -> None:
        world = MetamemoryWorld(404)
        case = _case(world, "CONFLICTED")
        diagnostics = diagnose(case.query, world.store.spread(case.query))
        self.assertTrue(diagnostics.conflict)
        self.assertFalse(diagnostics.usable_rule)

    def test_uncertain_exposes_low_reliability_trace(self) -> None:
        world = MetamemoryWorld(505)
        case = _case(world, "UNCERTAIN")
        diagnostics = diagnose(case.query, world.store.spread(case.query))
        self.assertFalse(diagnostics.usable_rule)
        self.assertFalse(diagnostics.conflict)
        self.assertAlmostEqual(diagnostics.trace_reliability, 0.40)

    def test_m0_cannot_emit_forgotten_but_m1_can(self) -> None:
        world = MetamemoryWorld(606)
        case = _case(world, "FORGOTTEN")
        diagnostics = diagnose(case.query, world.store.spread(case.query))
        familiarity = world.sketch.score(case.query.key)

        self.assertNotEqual(predict_m0(diagnostics).category, "FORGOTTEN")
        self.assertGreater(familiarity, 0)
        self.assertEqual(
            predict_m1(diagnostics, familiarity).category,
            "FORGOTTEN",
        )

    def test_familiarity_sketch_is_fixed_and_saturating(self) -> None:
        sketch = FamiliaritySketch()
        key = (1, 2, 3)
        for _ in range(30):
            sketch.observe(key)

        self.assertEqual(sketch.counter_count, SKETCH_COUNTERS)
        self.assertEqual(sketch.max_counter, SKETCH_MAX)
        self.assertEqual(sketch.logical_bytes, 512)
        self.assertFalse(hasattr(sketch, "__dict__"))

    def test_one_world_preserves_budget_and_forgotten_search(self) -> None:
        results = run_world(seed_index=0)
        self.assertEqual(len(results), 50)
        self.assertLessEqual(
            max(result.retrieval_count for result in results),
            TOTAL_RETRIEVAL_BUDGET,
        )
        forgotten = [r for r in results if r.true_category == "FORGOTTEN"]
        self.assertTrue(all(r.forgotten_search for r in forgotten))
        self.assertTrue(all(not r.forgotten_answer for r in forgotten))
        self.assertTrue(all(r.post_search_recovered for r in forgotten))


if __name__ == "__main__":
    unittest.main()
