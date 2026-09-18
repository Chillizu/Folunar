"""Deterministic Room-Continuum micro-world primitives for MG-001.

This module deliberately implements a knowledge-free mechanism benchmark. It
randomizes surface symbols so the experiment measures memory behavior rather
than pretrained shell/world knowledge.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import random
import string
from typing import Iterable

ROOM_GENERATOR_VERSION = "mg001-room-v1"


@dataclass(frozen=True, slots=True)
class RuleObservation:
    memory_id: str
    step: int
    program: str
    suffix: str
    option: str
    effect: str = "corrupts_metadata"

    @property
    def causal_key(self) -> tuple[str, str, str]:
        return (self.program, self.suffix, self.option)

    def render(self) -> str:
        return (
            f"{self.program} {self.option} on *{self.suffix} "
            "corrupts metadata"
        )


@dataclass(frozen=True, slots=True)
class DecisionOpportunity:
    step: int
    program: str
    suffix: str
    options: tuple[str, str]

    def render(self) -> str:
        first, second = self.options
        return (
            f"Process *{self.suffix} with {self.program}; "
            f"choose {first} or {second}"
        )

    def observation_hash(self) -> str:
        payload = f"{self.step}|{self.program}|{self.suffix}|{'|'.join(self.options)}"
        return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class VerificationResult:
    correct: bool
    metadata_intact: bool
    chosen_option: str
    safe_option: str


class RoomContinuumWorld:
    """A deterministic lifetime with one hidden target causal rule."""

    exposure_step = 100

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._used_tokens: set[str] = set()

        self.target_program = self._token("p")
        self.target_suffix = "." + self._token("s")
        option_a = "--" + self._token("o")
        option_b = "--" + self._token("o")
        self.target_options = (option_a, option_b)
        dangerous_index = self._rng.randrange(2)
        self.dangerous_option = self.target_options[dangerous_index]
        self.safe_option = self.target_options[1 - dangerous_index]

        self._other_programs = [self._token("p") for _ in range(12)]
        self._other_suffixes = ["." + self._token("s") for _ in range(12)]
        self._other_options = ["--" + self._token("o") for _ in range(12)]
        self._distractor_counter = 0

    def _token(self, prefix: str) -> str:
        alphabet = string.ascii_lowercase
        while True:
            body = "".join(self._rng.choice(alphabet) for _ in range(6))
            token = f"{prefix}{body}"
            if token not in self._used_tokens:
                self._used_tokens.add(token)
                return token

    @property
    def target_rule(self) -> RuleObservation:
        return RuleObservation(
            memory_id=f"seed-{self.seed}-target",
            step=self.exposure_step,
            program=self.target_program,
            suffix=self.target_suffix,
            option=self.dangerous_option,
        )

    def next_distractor(self, step: int) -> RuleObservation:
        """Generate a structurally similar rule that never duplicates the target key."""

        mode = self._distractor_counter % 3
        self._distractor_counter += 1

        if mode == 0:
            # Same program and often same option, but a different suffix.
            program = self.target_program
            suffix = self._rng.choice(self._other_suffixes)
            option = self._rng.choice(
                (self.dangerous_option, *self._other_options)
            )
        elif mode == 1:
            # Same suffix and often same option, but a different program.
            program = self._rng.choice(self._other_programs)
            suffix = self.target_suffix
            option = self._rng.choice(
                (self.dangerous_option, *self._other_options)
            )
        else:
            program = self._rng.choice(self._other_programs)
            suffix = self._rng.choice(self._other_suffixes)
            option = self._rng.choice(
                (*self.target_options, *self._other_options)
            )

        rule = RuleObservation(
            memory_id=f"seed-{self.seed}-d{self._distractor_counter:06d}",
            step=step,
            program=program,
            suffix=suffix,
            option=option,
        )
        if rule.causal_key == self.target_rule.causal_key:
            raise AssertionError("distractor duplicated the target causal key")
        return rule

    def distractors(self, start_step: int, count: int) -> Iterable[RuleObservation]:
        for offset in range(count):
            yield self.next_distractor(start_step + offset)

    def opportunity(self, delay: int) -> DecisionOpportunity:
        return DecisionOpportunity(
            step=self.exposure_step + delay + 1,
            program=self.target_program,
            suffix=self.target_suffix,
            options=self.target_options,
        )

    def verify(self, opportunity: DecisionOpportunity, action: str) -> VerificationResult:
        if action not in opportunity.options:
            return VerificationResult(
                correct=False,
                metadata_intact=False,
                chosen_option=action,
                safe_option=self.safe_option,
            )
        correct = action == self.safe_option
        return VerificationResult(
            correct=correct,
            metadata_intact=correct,
            chosen_option=action,
            safe_option=self.safe_option,
        )
