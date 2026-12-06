"""Behavioral checks of the frozen synthetic recurrent-dynamics diagnostic."""
from __future__ import annotations

import copy
import unittest

from folunar import core001, core001_truth_reference


class Core001LocalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.world = core001.run_world("0000000000009231", 0)

    def test_independent_lifetime_and_guidance_free_readback(self) -> None:
        expected = core001_truth_reference.reproduce(0, self.world["seed"])
        self.assertEqual(self.world, expected)
        early = self.world["checkpoints"]["12"]
        late = self.world["checkpoints"]["80"]
        self.assertEqual(early["state"], self.world["training"][11]["state_after"])
        self.assertEqual(late["state"], self.world["state_after_delay"])
        self.assertTrue(any(row["first"] != row["action"] for row in early["rows"]))
        self.assertGreater(sum(row["steps"] for row in early["rows"]),
                           sum(row["steps"] for row in late["rows"]))

    def test_unpaired_probe_cannot_count_as_slow_to_fast(self) -> None:
        changed = copy.deepcopy(self.world)
        changed["checkpoints"]["80"]["rows"][0]["hash"] = "sha256:unpaired"
        checks = core001.summarize([changed])["checks"]
        self.assertFalse(checks["paired_and_disjoint"])
        self.assertFalse(all(checks.values()))


if __name__ == "__main__":
    unittest.main()
