"""Host-only EX-003 generator; private rule changes are independent of public items."""
from __future__ import annotations

import hashlib
import hmac
import random


def mac(key: bytes, label: str) -> bytes:
    return hmac.digest(key, label.encode("ascii"), "sha256")


class World:
    def __init__(self, public_hex: str, private_hex: str, id_hex: str) -> None:
        self.public = bytes.fromhex(public_hex)
        self.private = bytes.fromhex(private_hex)
        self.ids = bytes.fromhex(id_hex)
        if any(len(key) != 32 for key in (self.public, self.private, self.ids)):
            raise ValueError("three independent 256-bit keys required")
        if len({self.public, self.private, self.ids}) != 3:
            raise ValueError("keys must differ")
        self.clock = 0
        rng = random.Random(int.from_bytes(self.public, "big"))
        used = set()
        items = []
        for index in range(32):
            token = rng.getrandbits(128).to_bytes(16, "big").hex()
            if token in used:
                raise ValueError("public key collision")
            used.add(token)
            items.append({"key": token, "id": mac(self.ids, f"item-{index}")[:16].hex(),
                          "memory_state": "FORGOTTEN" if index < 24 else "KNOWN"})
        self.calibration = items[:8]
        self.primary = items[8:]
        rng.shuffle(self.primary)
        pressure = [x for x in self.primary if x["memory_state"] == "FORGOTTEN"]
        self.changed = {x["key"] for x in sorted(
            pressure, key=lambda x: mac(self.private, "change:" + x["key"]))[:8]}

    def advance_to(self, target: int) -> tuple[int, int]:
        """Advance synthetic time without actions or outcome feedback."""
        if target < self.clock:
            raise ValueError("world clock cannot run backwards")
        start = self.clock
        self.clock = target
        return start, target - start

    def memory_state(self, item: dict, since: int) -> str:
        if item["memory_state"] == "KNOWN":
            return "KNOWN"
        return "FORGOTTEN" if self.clock - since >= 4096 else "KNOWN"

    def initial_action(self, key: str) -> int:
        return mac(self.private, "action:" + key)[0] & 1

    def late_action(self, key: str) -> int:
        return self.initial_action(key) ^ int(key in self.changed)


def fixture_separation() -> None:
    first = World("21" * 32, "32" * 32, "43" * 32)
    second = World("21" * 32, "54" * 32, "43" * 32)
    if first.primary != second.primary or first.calibration != second.calibration:
        raise AssertionError("a private rule altered public observations")
    different_initial = sum(first.initial_action(x["key"]) != second.initial_action(x["key"])
                            for x in first.primary)
    different_changes = len(first.changed ^ second.changed)
    if not different_initial or not different_changes:
        raise AssertionError("secret rule/updates must be private yet causally relevant")
    if any(len(x["id"]) != 32 for x in first.primary):
        raise AssertionError("opaque IDs must be 128-bit")
