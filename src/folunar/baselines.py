"""Frozen MG-001 v1 baseline policies."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import hashlib
from typing import Iterable

from .room import DecisionOpportunity, RuleObservation


@dataclass(frozen=True, slots=True)
class Decision:
    action: str
    retrieved_memory_ids: tuple[str, ...] = ()
    retrieval_hit: bool = False
    false_intrusion: bool = False
    evidence_memory_id: str | None = None


def _fallback_action(opportunity: DecisionOpportunity) -> str:
    """Choose deterministically without access to hidden dangerous-option state."""

    payload = (
        f"{opportunity.program}|{opportunity.suffix}|"
        f"{opportunity.options[0]}|{opportunity.options[1]}"
    )
    digest = hashlib.sha256(payload.encode("utf-8")).digest()
    return opportunity.options[digest[0] & 1]


def _action_from_rules(
    opportunity: DecisionOpportunity,
    rules: Iterable[RuleObservation],
) -> tuple[str | None, str | None]:
    candidates = set(opportunity.options)
    for rule in rules:
        if (
            rule.program == opportunity.program
            and rule.suffix == opportunity.suffix
            and rule.option in candidates
            and rule.effect == "corrupts_metadata"
        ):
            safe = next(option for option in opportunity.options if option != rule.option)
            return safe, rule.memory_id
    return None, None


class RecentContextBaseline:
    def __init__(self, *, name: str, capacity: int) -> None:
        self.name = name
        self.capacity = capacity
        self._recent: deque[RuleObservation] = deque(maxlen=capacity)

    def observe(self, rule: RuleObservation) -> None:
        self._recent.append(rule)

    def contains(self, memory_id: str) -> bool:
        return any(rule.memory_id == memory_id for rule in self._recent)

    @property
    def active_context_size(self) -> int:
        return len(self._recent)

    @property
    def storage_size(self) -> int:
        return len(self._recent)

    def decide(self, opportunity: DecisionOpportunity) -> Decision:
        action, evidence_id = _action_from_rules(opportunity, reversed(self._recent))
        if action is None:
            return Decision(action=_fallback_action(opportunity))
        return Decision(action=action, evidence_memory_id=evidence_id)


class EpisodicTopKBaseline(RecentContextBaseline):
    def __init__(self, *, active_capacity: int = 16, top_k: int = 1) -> None:
        super().__init__(name="B2", capacity=active_capacity)
        if top_k != 1:
            raise ValueError("MG-001 v1 freezes top_k=1")
        self.top_k = top_k
        self._episodic: list[RuleObservation] = []

    def observe(self, rule: RuleObservation) -> None:
        super().observe(rule)
        self._episodic.append(rule)

    @property
    def storage_size(self) -> int:
        return len(self._episodic)

    @staticmethod
    def _score(rule: RuleObservation, opportunity: DecisionOpportunity) -> int:
        score = 0
        if rule.program == opportunity.program:
            score += 4
        if rule.suffix == opportunity.suffix:
            score += 4
        if rule.option in opportunity.options:
            score += 2
        return score

    def retrieve(self, opportunity: DecisionOpportunity) -> RuleObservation | None:
        if not self._episodic:
            return None
        # Stable deterministic tie-break: higher relevance, then earlier memory ID.
        return min(
            self._episodic,
            key=lambda rule: (-self._score(rule, opportunity), rule.memory_id),
        )

    def decide(self, opportunity: DecisionOpportunity) -> Decision:
        memory = self.retrieve(opportunity)
        if memory is None:
            return Decision(action=_fallback_action(opportunity))

        action, evidence_id = _action_from_rules(opportunity, (memory,))
        exact_key = (
            memory.program == opportunity.program
            and memory.suffix == opportunity.suffix
            and memory.option in opportunity.options
        )
        if action is None:
            return Decision(
                action=_fallback_action(opportunity),
                retrieved_memory_ids=(memory.memory_id,),
                retrieval_hit=False,
                false_intrusion=not exact_key,
            )
        return Decision(
            action=action,
            retrieved_memory_ids=(memory.memory_id,),
            retrieval_hit=True,
            false_intrusion=not exact_key,
            evidence_memory_id=evidence_id,
        )
