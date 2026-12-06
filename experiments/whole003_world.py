"""WHOLE-003 host-only world: public observations cannot reconstruct private rules.

The worker's pinned package does not contain this file, the private rule key or the
ID key. Separate independent keys ensure recovering the public PRNG cannot recover
truth; observation IDs disclose neither the public seed nor the private rule key.
"""
from __future__ import annotations

from dataclasses import asdict
import hashlib
import hmac
import math
import random

from folunar.pg003 import SharedObservation


class SeparatedRuleWorld:
    def __init__(self, public_seed_hex: str, rule_key_hex: str, id_key_hex: str) -> None:
        self.public_seed = bytes.fromhex(public_seed_hex)
        self.rule_key = bytes.fromhex(rule_key_hex)
        self.id_key = bytes.fromhex(id_key_hex)
        if any(len(key) != 32 for key in (self.public_seed, self.rule_key, self.id_key)):
            raise ValueError("all independent world keys must contain 256 bits")
        if len({self.public_seed, self.rule_key, self.id_key}) != 3:
            raise ValueError("public, private and ID keys must be distinct")
        self._rng = random.Random(int.from_bytes(self.public_seed, "big"))
        self._counter = 0
        self._tokens = {name: self._token("c") for name in ("A", "B")}
        cue_a = self._unit()
        cue_b = self._unit()
        while not .25 <= abs(sum(a * b for a, b in zip(cue_a, cue_b, strict=True))) <= .70:
            cue_b = self._unit()
        self._cues = {"A": cue_a, "B": cue_b}
        self._rules = {name: self._private_rule(name) for name in ("A", "B")}

    def _token(self, prefix: str) -> str:
        return f"{prefix}{self._rng.getrandbits(48):012x}"

    def _unit(self) -> tuple[float, float]:
        angle = self._rng.random() * (2. * math.pi)
        return math.cos(angle), math.sin(angle)

    def _private_rule(self, name: str) -> tuple[float, float]:
        value = int.from_bytes(hashlib.blake2b(name.encode(), key=self.rule_key, digest_size=8).digest(), "big")
        angle = value / (1 << 64) * (2. * math.pi)
        return math.cos(angle), math.sin(angle)

    def sample(self, context: str, role: str) -> SharedObservation:
        if context not in ("A", "B"):
            raise ValueError("unknown context")
        opaque_id = hmac.digest(self.id_key, f"{role}|{self._counter}".encode(), "sha256")[:16].hex()
        observation = SharedObservation(
            sample_id="id-" + opaque_id, context_name=context,
            context_token=self._tokens[context], context_cue=self._cues[context],
            features=self._unit(), options=("--" + self._token("a"), "--" + self._token("b")),
            surface_token=self._token("x"),
        )
        self._counter += 1
        return observation

    def correct_index(self, observation: SharedObservation) -> int:
        a, b = self._rules[observation.context_name]
        return int(a * observation.features[0] + b * observation.features[1] >= 0.)


def fixture_separation() -> None:
    """Pre-world fixture: same public surface/IDs, changed secret rule, changed truth."""
    public, ids = "22" * 32, "33" * 32
    world_a = SeparatedRuleWorld(public, "44" * 32, ids)
    world_b = SeparatedRuleWorld(public, "55" * 32, ids)
    differing_labels = 0
    for index in range(64):
        context = "A" if index % 2 == 0 else "B"
        a = world_a.sample(context, "fixture")
        b = world_b.sample(context, "fixture")
        if asdict(a) != asdict(b) or not a.sample_id.startswith("id-"):
            raise AssertionError("a private rule changed a public observation or leaked the seed")
        differing_labels += world_a.correct_index(a) != world_b.correct_index(b)
    if not differing_labels:
        raise AssertionError("fixture must detect private rule changes")
