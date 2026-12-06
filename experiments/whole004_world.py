"""WHOLE-004 host-only distinct-rule population; private keys never reach workers."""
from __future__ import annotations

from dataclasses import asdict
import hashlib
import math

from whole003_world import SeparatedRuleWorld


class NovelRuleWorld(SeparatedRuleWorld):
    def __init__(self, public_seed_hex: str, rule_key_hex: str, id_key_hex: str) -> None:
        super().__init__(public_seed_hex, rule_key_hex, id_key_hex)
        a = self._rules["A"]
        for nonce in range(1 << 64):
            payload = b"B-novel|" + nonce.to_bytes(8, "big")
            value = int.from_bytes(hashlib.blake2b(payload, key=self.rule_key, digest_size=8).digest(), "big")
            angle = value / (1 << 64) * (2. * math.pi)
            b = math.cos(angle), math.sin(angle)
            if abs(a[0] * b[0] + a[1] * b[1]) <= .35:
                self._rules["B"] = b
                break
        else:
            raise ValueError("private key yielded no distinct B rule")


def fixture_separation() -> None:
    """Neither public observation nor IDs change when only the private rules do."""
    public, ids = "22" * 32, "33" * 32
    left = NovelRuleWorld(public, "44" * 32, ids)
    right = NovelRuleWorld(public, "55" * 32, ids)
    changed = 0
    for i in range(64):
        context = "A" if i % 2 == 0 else "B"
        a, b = left.sample(context, "fixture"), right.sample(context, "fixture")
        if asdict(a) != asdict(b) or not a.sample_id.startswith("id-"):
            raise AssertionError("private rule changed public observations or disclosed keys")
        changed += left.correct_index(a) != right.correct_index(b)
    if not changed:
        raise AssertionError("private-rule fixture must change truth")
    for world in (left, right):
        a, b = world._rules["A"], world._rules["B"]
        if abs(a[0] * b[0] + a[1] * b[1]) > .35:
            raise AssertionError("B rule did not satisfy preregistered novelty")
