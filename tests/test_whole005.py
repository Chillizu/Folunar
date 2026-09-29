import json
from pathlib import Path
import tempfile
import unittest

import whole005
import whole005_verify


class Whole005Tests(unittest.TestCase):
    def test_world_derivation_is_deterministic_and_sealed(self) -> None:
        key = bytes.fromhex("11" * 32)
        a = whole005.world_spec(key, "development", 3)
        b = whole005.world_spec(key, "development", 3)
        c = whole005.world_spec(key, "development", 4)
        self.assertEqual(a, b)
        self.assertNotEqual(a["seed"], c["seed"])
        self.assertEqual(len(set(a["targets"])), 3)
        self.assertEqual(len(set(a["tools"])), 3)
        self.assertEqual(len(a["sessions"]["s1"]), 6)
        self.assertEqual(len(a["sessions"]["s2"]), 6)
        self.assertEqual(len(a["sessions"]["s3"]), 5)
        self.assertEqual(sum(t["target"] == a["targets"][2] for t in a["sessions"]["s2"]), 4)
        self.assertEqual(a, whole005_verify.derive_world(key, "development", 3))

    def test_public_key_end_to_end_raw_replay(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole005-test-") as td:
            root = Path(td)
            (root / "worlds").mkdir()
            manifest = {"stage": "development", "master_key_hex": "00" * 32}
            runner = whole005.run_world(root, manifest, 0)
            verified = whole005_verify.verify_world(root, manifest, 0)

            self.assertTrue(runner["world_pass_runner"])
            self.assertTrue(verified["world_pass"])
            self.assertTrue(all(verified["checks"].values()))
            self.assertEqual(
                verified["probe_outcomes"],
                {
                    "both": {"e_available": True, "e_unavailable": True},
                    "e_only": {"e_available": True, "e_unavailable": False},
                    "phi_only": {"e_available": True, "e_unavailable": True},
                    "neither": {"e_available": False, "e_unavailable": False},
                },
            )

            world = root / "worlds" / "world-000"
            s1 = json.loads((world / "session1.json").read_text())
            self.assertFalse(s1["session"]["candidate_failed"])
            self.assertIsNotNone(s1["session"]["owner_state"])
            self.assertGreater(len(s1["session"]["bridge_operations"]), 0)

    def test_independent_replay_rejects_tampered_candidate_read(self) -> None:
        with tempfile.TemporaryDirectory(prefix="whole005-tamper-") as td:
            root = Path(td)
            (root / "worlds").mkdir()
            manifest = {"stage": "development", "master_key_hex": "00" * 32}
            whole005.run_world(root, manifest, 0)
            world = root / "worlds" / "world-000"
            path = world / "session1.json"
            data = json.loads(path.read_text())

            for op in data["session"]["bridge_operations"]:
                if op["op"] == "R" and op.get("response_payload_hex"):
                    payload = bytearray.fromhex(op["response_payload_hex"])
                    payload[0] ^= 1
                    op["response_payload_hex"] = bytes(payload).hex()
                    break
            else:
                self.fail("fixture contained no non-empty candidate read")

            path.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
            with self.assertRaises(whole005_verify.VerificationError):
                whole005_verify.verify_world(root, manifest, 0)


if __name__ == "__main__":
    unittest.main()
