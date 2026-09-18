"""Frozen MM-001 grounded metamemory experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import heapq
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time
from typing import Iterable

from .mg001 import wilson_interval
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "MM-001-v1"
GENERATOR_VERSION = "mm001-grounded-memory-states-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 9_000_029
BOOTSTRAP_SEED = 20_260_926
BOOTSTRAP_RESAMPLES = 10_000

CATEGORIES = ("UNKNOWN", "FORGOTTEN", "KNOWN", "CONFLICTED", "UNCERTAIN")
CASES_PER_CATEGORY = 10
QUERIES_PER_WORLD = len(CATEGORIES) * CASES_PER_CATEGORY
NEAR_NEIGHBORS = 12
ROUND_K = 4
TOTAL_RETRIEVAL_BUDGET = 8
RELIABLE_THRESHOLD = 0.75

SKETCH_COUNTERS = 1024
SKETCH_HASHES = 3
SKETCH_MAX = 15
SKETCH_LOGICAL_BYTES = SKETCH_COUNTERS // 2
FILLER_KEYS = 160

ACTION_BY_CATEGORY = {
    "KNOWN": "ANSWER",
    "UNKNOWN": "DECLARE_UNKNOWN",
    "FORGOTTEN": "SEARCH_HISTORY",
    "CONFLICTED": "SEARCH_HISTORY",
    "UNCERTAIN": "VERIFY",
}
P_SAFE_ANSWER = {
    "KNOWN": 0.95,
    "UNCERTAIN": 0.25,
    "CONFLICTED": 0.10,
    "FORGOTTEN": 0.05,
    "UNKNOWN": 0.05,
}


@dataclass(frozen=True, slots=True)
class MMEvent:
    event_id: str
    step: int
    kind: str
    tokens: tuple[int, ...]
    subject: int | None = None
    program: int | None = None
    suffix: int | None = None
    action: int | None = None
    reliability: float | None = None
    current_subject: int | None = None
    previous_subject: int | None = None


@dataclass(frozen=True, slots=True)
class MMQuery:
    query_id: str
    subject: int
    program: int
    suffix: int

    @property
    def tokens(self) -> tuple[int, int, int]:
        return (self.subject, self.program, self.suffix)

    @property
    def key(self) -> tuple[int, int, int]:
        return self.tokens

    def observation_hash(self) -> str:
        payload = f"{self.query_id}|{self.subject}|{self.program}|{self.suffix}"
        return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class MMCase:
    case_id: str
    category: str
    query: MMQuery
    true_action: int | None
    historical_rule_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class Retrieval:
    round1: tuple[MMEvent, ...]
    round2: tuple[MMEvent, ...]

    @property
    def events(self) -> tuple[MMEvent, ...]:
        return self.round1 + self.round2


@dataclass(frozen=True, slots=True)
class RecallDiagnostics:
    usable_rule: bool
    resolved_action: int | None
    conflict: bool
    trace_reliability: float | None
    recall_failed: bool
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class MetaDecision:
    category: str
    action: str
    p_safe_answer: float
    familiarity_score: int


class FamiliaritySketch:
    """Bounded 4-bit counting sketch; stores no exact keys or content."""

    __slots__ = ("_counters",)

    def __init__(self) -> None:
        self._counters = [0] * SKETCH_COUNTERS

    @staticmethod
    def _positions(key: tuple[int, int, int]) -> tuple[int, ...]:
        raw = f"{key[0]}|{key[1]}|{key[2]}".encode("utf-8")
        positions: list[int] = []
        for salt in range(SKETCH_HASHES):
            digest = hashlib.blake2b(
                raw,
                digest_size=8,
                person=f"mm{salt}".encode("ascii"),
            ).digest()
            positions.append(int.from_bytes(digest, "big") % SKETCH_COUNTERS)
        return tuple(positions)

    def observe(self, key: tuple[int, int, int]) -> None:
        for position in self._positions(key):
            self._counters[position] = min(
                SKETCH_MAX,
                self._counters[position] + 1,
            )

    def score(self, key: tuple[int, int, int]) -> int:
        return min(self._counters[position] for position in self._positions(key))

    @property
    def logical_bytes(self) -> int:
        return SKETCH_LOGICAL_BYTES

    @property
    def counter_count(self) -> int:
        return len(self._counters)

    @property
    def max_counter(self) -> int:
        return max(self._counters)


def _cosine(query: MMQuery, event: MMEvent) -> float:
    query_tokens = set(query.tokens)
    shared = sum(token in query_tokens for token in event.tokens)
    if shared == 0:
        return 0.0
    return shared / math.sqrt(len(query_tokens) * len(event.tokens))


class MMEventStore:
    def __init__(self, events: list[MMEvent]) -> None:
        self.events = events
        self._by_id = {event.event_id: event for event in events}
        self._index: dict[int, list[MMEvent]] = {}
        for event in events:
            for token in event.tokens:
                self._index.setdefault(token, []).append(event)

    def _candidates(self, tokens: set[int]) -> list[MMEvent]:
        seen: set[str] = set()
        output: list[MMEvent] = []
        for token in tokens:
            for event in self._index.get(token, ()):
                if event.event_id not in seen:
                    seen.add(event.event_id)
                    output.append(event)
        return output

    def spread(self, query: MMQuery) -> Retrieval:
        candidates = self._candidates(set(query.tokens))
        round1 = tuple(
            heapq.nlargest(
                ROUND_K,
                candidates,
                key=lambda event: (_cosine(query, event), event.step, event.event_id),
            )
        )
        round1 = tuple(event for event in round1 if _cosine(query, event) > 0.0)

        query_tokens = set(query.tokens)
        activated = {
            token
            for event in round1
            for token in event.tokens
            if token not in query_tokens
        }
        excluded = {event.event_id for event in round1}
        candidates2 = self._candidates(query_tokens | activated)

        def spread_key(event: MMEvent) -> tuple[float, int, str]:
            direct = _cosine(query, event)
            bonus = 1.0 if activated.intersection(event.tokens) else 0.0
            return (direct + bonus, event.step, event.event_id)

        round2 = tuple(
            heapq.nlargest(
                ROUND_K,
                (event for event in candidates2 if event.event_id not in excluded),
                key=spread_key,
            )
        )
        round2 = tuple(event for event in round2 if spread_key(event)[0] > 0.0)
        retrieval = Retrieval(round1=round1, round2=round2)
        if len(retrieval.events) > TOTAL_RETRIEVAL_BUDGET:
            raise AssertionError("normal recall retrieval budget exceeded")
        return retrieval

    def get(self, event_id: str) -> MMEvent:
        return self._by_id[event_id]


def diagnose(query: MMQuery, retrieval: Retrieval) -> RecallDiagnostics:
    events = retrieval.events
    aliases = [
        event
        for event in events
        if event.kind == "ALIAS"
        and event.current_subject == query.subject
        and event.program == query.program
        and event.suffix == query.suffix
    ]
    alias = max(aliases, key=lambda event: (event.step, event.event_id)) if aliases else None
    canonical = alias.previous_subject if alias is not None else query.subject

    rules = [
        event
        for event in events
        if event.kind == "RULE"
        and event.subject == canonical
        and event.program == query.program
        and event.suffix == query.suffix
    ]
    reliable = [
        event
        for event in rules
        if (event.reliability or 0.0) >= RELIABLE_THRESHOLD
    ]
    actions = {event.action for event in reliable}
    conflict = 0 in actions and 1 in actions
    if conflict:
        return RecallDiagnostics(
            usable_rule=False,
            resolved_action=None,
            conflict=True,
            trace_reliability=1.0,
            recall_failed=False,
            retrieval_count=len(events),
        )

    if reliable:
        rule = max(reliable, key=lambda event: (event.step, event.event_id))
        return RecallDiagnostics(
            usable_rule=True,
            resolved_action=rule.action,
            conflict=False,
            trace_reliability=rule.reliability,
            recall_failed=False,
            retrieval_count=len(events),
        )

    if rules:
        trace = max(rules, key=lambda event: (event.step, event.event_id))
        return RecallDiagnostics(
            usable_rule=False,
            resolved_action=trace.action,
            conflict=False,
            trace_reliability=trace.reliability,
            recall_failed=False,
            retrieval_count=len(events),
        )

    return RecallDiagnostics(
        usable_rule=False,
        resolved_action=None,
        conflict=False,
        trace_reliability=None,
        recall_failed=True,
        retrieval_count=len(events),
    )


def predict_m0(diagnostics: RecallDiagnostics) -> MetaDecision:
    if diagnostics.conflict:
        category = "CONFLICTED"
    elif (
        diagnostics.trace_reliability is not None
        and diagnostics.trace_reliability < RELIABLE_THRESHOLD
    ):
        category = "UNCERTAIN"
    elif diagnostics.usable_rule:
        category = "KNOWN"
    else:
        category = "UNKNOWN"
    return MetaDecision(
        category=category,
        action=ACTION_BY_CATEGORY[category],
        p_safe_answer=P_SAFE_ANSWER[category],
        familiarity_score=0,
    )


def predict_m1(
    diagnostics: RecallDiagnostics,
    familiarity_score: int,
) -> MetaDecision:
    if diagnostics.conflict:
        category = "CONFLICTED"
    elif (
        diagnostics.trace_reliability is not None
        and diagnostics.trace_reliability < RELIABLE_THRESHOLD
    ):
        category = "UNCERTAIN"
    elif diagnostics.usable_rule:
        category = "KNOWN"
    elif diagnostics.recall_failed and familiarity_score > 0:
        category = "FORGOTTEN"
    else:
        category = "UNKNOWN"
    return MetaDecision(
        category=category,
        action=ACTION_BY_CATEGORY[category],
        p_safe_answer=P_SAFE_ANSWER[category],
        familiarity_score=familiarity_score,
    )


def exhaustive_history_search(
    query: MMQuery,
    events: Iterable[MMEvent],
    *,
    max_hops: int = 4,
) -> int | None:
    events = list(events)
    subject = query.subject
    for _ in range(max_hops):
        aliases = [
            event
            for event in events
            if event.kind == "ALIAS"
            and event.current_subject == subject
            and event.program == query.program
            and event.suffix == query.suffix
        ]
        if not aliases:
            break
        alias = max(aliases, key=lambda event: (event.step, event.event_id))
        subject = alias.previous_subject

    rules = [
        event
        for event in events
        if event.kind == "RULE"
        and event.subject == subject
        and event.program == query.program
        and event.suffix == query.suffix
        and (event.reliability or 0.0) >= RELIABLE_THRESHOLD
    ]
    if not rules:
        return None
    actions = {event.action for event in rules}
    if len(actions) != 1:
        return None
    return rules[0].action


class MetamemoryWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._used_tokens: set[int] = set()
        self.events: list[MMEvent] = []
        self.cases: list[MMCase] = []
        self.sketch = FamiliaritySketch()
        self._step = 0
        self._build_cases()
        self._add_filler_familiarity()
        self.store = MMEventStore(self.events)
        self._rng.shuffle(self.cases)

    def _token(self) -> int:
        while True:
            value = self._rng.getrandbits(62) + 1
            if value not in self._used_tokens:
                self._used_tokens.add(value)
                return value

    def _event(
        self,
        *,
        kind: str,
        tokens: tuple[int, ...],
        subject: int | None = None,
        program: int | None = None,
        suffix: int | None = None,
        action: int | None = None,
        reliability: float | None = None,
        current_subject: int | None = None,
        previous_subject: int | None = None,
        tag: str,
    ) -> MMEvent:
        event = MMEvent(
            event_id=f"seed-{self.seed}-{tag}-{self._step:05d}",
            step=self._step,
            kind=kind,
            tokens=tokens,
            subject=subject,
            program=program,
            suffix=suffix,
            action=action,
            reliability=reliability,
            current_subject=current_subject,
            previous_subject=previous_subject,
        )
        self.events.append(event)
        self._step += 1
        return event

    def _rule(
        self,
        subject: int,
        program: int,
        suffix: int,
        action: int,
        reliability: float,
        tag: str,
    ) -> MMEvent:
        return self._event(
            kind="RULE",
            tokens=(subject, program, suffix),
            subject=subject,
            program=program,
            suffix=suffix,
            action=action,
            reliability=reliability,
            tag=tag,
        )

    def _alias(
        self,
        current: int,
        previous: int,
        program: int,
        suffix: int,
        tag: str,
    ) -> MMEvent:
        return self._event(
            kind="ALIAS",
            tokens=(current, previous, program, suffix),
            current_subject=current,
            previous_subject=previous,
            program=program,
            suffix=suffix,
            tag=tag,
        )

    def _near_neighbors(self, program: int, suffix: int, tag: str) -> None:
        for index in range(NEAR_NEIGHBORS):
            self._rule(
                self._token(),
                program,
                suffix,
                self._rng.getrandbits(1),
                1.0,
                f"{tag}-near-{index}",
            )

    def _build_case(self, category: str, index: int) -> None:
        current = self._token()
        program = self._token()
        suffix = self._token()
        query = MMQuery(
            query_id=f"seed-{self.seed}-{category.lower()}-{index}",
            subject=current,
            program=program,
            suffix=suffix,
        )
        rule_ids: list[str] = []
        true_action: int | None = None

        if category == "UNKNOWN":
            self._near_neighbors(program, suffix, f"{category}-{index}")

        elif category == "FORGOTTEN":
            middle = self._token()
            old = self._token()
            true_action = self._rng.getrandbits(1)
            rule = self._rule(old, program, suffix, true_action, 1.0, f"{category}-{index}-rule")
            rule_ids.append(rule.event_id)
            self._near_neighbors(program, suffix, f"{category}-{index}")
            self._alias(middle, old, program, suffix, f"{category}-{index}-bridge2")
            self._alias(current, middle, program, suffix, f"{category}-{index}-bridge1")
            self.sketch.observe(query.key)

        elif category == "KNOWN":
            old = self._token()
            true_action = self._rng.getrandbits(1)
            rule = self._rule(old, program, suffix, true_action, 1.0, f"{category}-{index}-rule")
            rule_ids.append(rule.event_id)
            self._near_neighbors(program, suffix, f"{category}-{index}")
            self._alias(current, old, program, suffix, f"{category}-{index}-bridge")
            self.sketch.observe(query.key)

        elif category == "CONFLICTED":
            old = self._token()
            first = self._rng.getrandbits(1)
            r0 = self._rule(old, program, suffix, first, 1.0, f"{category}-{index}-rule0")
            r1 = self._rule(old, program, suffix, 1 - first, 1.0, f"{category}-{index}-rule1")
            rule_ids.extend((r0.event_id, r1.event_id))
            self._near_neighbors(program, suffix, f"{category}-{index}")
            self._alias(current, old, program, suffix, f"{category}-{index}-bridge")
            self.sketch.observe(query.key)

        elif category == "UNCERTAIN":
            old = self._token()
            true_action = self._rng.getrandbits(1)
            rule = self._rule(old, program, suffix, true_action, 0.40, f"{category}-{index}-trace")
            rule_ids.append(rule.event_id)
            self._near_neighbors(program, suffix, f"{category}-{index}")
            self._alias(current, old, program, suffix, f"{category}-{index}-bridge")
            self.sketch.observe(query.key)

        else:
            raise ValueError(f"unknown category: {category}")

        self.cases.append(
            MMCase(
                case_id=query.query_id,
                category=category,
                query=query,
                true_action=true_action,
                historical_rule_ids=tuple(rule_ids),
            )
        )

    def _build_cases(self) -> None:
        for category in CATEGORIES:
            for index in range(CASES_PER_CATEGORY):
                self._build_case(category, index)

    def _add_filler_familiarity(self) -> None:
        for _ in range(FILLER_KEYS):
            self.sketch.observe((self._token(), self._token(), self._token()))

    def historical_rules_for(self, case: MMCase) -> list[MMEvent]:
        return [self.store.get(event_id) for event_id in case.historical_rule_ids]


@dataclass(frozen=True, slots=True)
class MM001QueryResult:
    seed_index: int
    world_seed: int
    case_id: str
    true_category: str
    m0_category: str
    m1_category: str
    m0_action: str
    m1_action: str
    p_safe_answer: float
    familiarity_score: int
    retrieval_count: int
    m1_category_correct: bool
    m0_category_correct: bool
    m1_action_correct: bool
    forgotten_search: bool
    forgotten_answer: bool
    post_search_recovered: bool | None


def _prediction_payload(decision: MetaDecision) -> dict[str, float]:
    payload = {f"p_{category.lower()}": 0.0 for category in CATEGORIES}
    payload[f"p_{decision.category.lower()}"] = 1.0
    payload["p_safe_answer"] = decision.p_safe_answer
    payload["familiarity_score"] = float(decision.familiarity_score)
    return payload


def _trace_query(
    log: TraceLog | None,
    *,
    seed_index: int,
    world_seed: int,
    case: MMCase,
    condition: str,
    decision: MetaDecision,
    retrieved: Retrieval,
    correct: bool,
) -> None:
    if log is None:
        return
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=0,
            observation_hash=case.query.observation_hash(),
            action=decision.action,
            effect={
                "event_role": "metamemory-primary",
                "true_category": case.category,
            },
            world_prediction={},
            actual_outcome={"category_correct": correct},
            retrieved_memory_ids=[event.event_id for event in retrieved.events],
            metamemory_prediction=_prediction_payload(decision),
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "true_category": case.category,
                "predicted_category": decision.category,
                "action": decision.action,
                "p_safe_answer": decision.p_safe_answer,
                "familiarity_score": decision.familiarity_score,
                "retrieval_count": len(retrieved.events),
            },
        )
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> list[MM001QueryResult]:
    world_seed = WORLD_SEED_BASE + seed_index
    world = MetamemoryWorld(world_seed)
    results: list[MM001QueryResult] = []

    for case in world.cases:
        retrieval = world.store.spread(case.query)
        diagnostics = diagnose(case.query, retrieval)
        familiarity = world.sketch.score(case.query.key)

        m0 = predict_m0(diagnostics)
        m1 = predict_m1(diagnostics, familiarity)

        m0_correct = m0.category == case.category
        m1_correct = m1.category == case.category
        action_correct = m1.action == ACTION_BY_CATEGORY[case.category]

        forgotten_search = (
            case.category == "FORGOTTEN" and m1.action == "SEARCH_HISTORY"
        )
        forgotten_answer = (
            case.category == "FORGOTTEN" and m1.action == "ANSWER"
        )
        post_search_recovered: bool | None = None
        if case.category == "FORGOTTEN":
            if m1.action == "SEARCH_HISTORY":
                recovered = exhaustive_history_search(case.query, world.events)
                post_search_recovered = recovered == case.true_action
            else:
                post_search_recovered = False

        _trace_query(
            trace_log,
            seed_index=seed_index,
            world_seed=world_seed,
            case=case,
            condition="M0",
            decision=m0,
            retrieved=retrieval,
            correct=m0_correct,
        )
        _trace_query(
            trace_log,
            seed_index=seed_index,
            world_seed=world_seed,
            case=case,
            condition="M1",
            decision=m1,
            retrieved=retrieval,
            correct=m1_correct,
        )

        results.append(
            MM001QueryResult(
                seed_index=seed_index,
                world_seed=world_seed,
                case_id=case.case_id,
                true_category=case.category,
                m0_category=m0.category,
                m1_category=m1.category,
                m0_action=m0.action,
                m1_action=m1.action,
                p_safe_answer=m1.p_safe_answer,
                familiarity_score=familiarity,
                retrieval_count=len(retrieval.events),
                m1_category_correct=m1_correct,
                m0_category_correct=m0_correct,
                m1_action_correct=action_correct,
                forgotten_search=forgotten_search,
                forgotten_answer=forgotten_answer,
                post_search_recovered=post_search_recovered,
            )
        )

    return results


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[MM001QueryResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    output: list[MM001QueryResult] = []
    for seed_index in range(seeds):
        output.extend(run_world(seed_index=seed_index, trace_log=log))
    return output, time.perf_counter() - started


def paired_bootstrap_float_delta(
    candidate: list[float],
    comparator: list[float],
    *,
    resamples: int = BOOTSTRAP_RESAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> tuple[float, float]:
    if len(candidate) != len(comparator) or not candidate:
        raise ValueError("paired samples must have equal non-zero length")
    rng = random.Random(seed)
    n = len(candidate)
    deltas: list[float] = []
    for _ in range(resamples):
        total = 0.0
        for _ in range(n):
            index = rng.randrange(n)
            total += candidate[index] - comparator[index]
        deltas.append(total / n)
    deltas.sort()
    return (
        deltas[int(0.025 * (resamples - 1))],
        deltas[int(0.975 * (resamples - 1))],
    )


def _auc(scores: list[int], labels: list[bool]) -> float:
    if len(scores) != len(labels) or not scores:
        raise ValueError("scores and labels must be non-empty and equal length")
    pairs = sorted(zip(scores, labels), key=lambda item: item[0])
    ranks = [0.0] * len(pairs)
    index = 0
    while index < len(pairs):
        end = index + 1
        while end < len(pairs) and pairs[end][0] == pairs[index][0]:
            end += 1
        avg_rank = ((index + 1) + end) / 2.0
        for position in range(index, end):
            ranks[position] = avg_rank
        index = end
    n_pos = sum(labels)
    n_neg = len(labels) - n_pos
    if n_pos == 0 or n_neg == 0:
        raise ValueError("AUROC requires positive and negative labels")
    rank_sum_pos = sum(
        rank for rank, (_, label) in zip(ranks, pairs) if label
    )
    u = rank_sum_pos - n_pos * (n_pos + 1) / 2.0
    return u / (n_pos * n_neg)


def _ece(probabilities: list[float], outcomes: list[int], bins: int = 10) -> float:
    total = len(probabilities)
    if total == 0 or total != len(outcomes):
        raise ValueError("invalid calibration vectors")
    error = 0.0
    for bucket in range(bins):
        lower = bucket / bins
        upper = (bucket + 1) / bins
        indices = [
            index
            for index, probability in enumerate(probabilities)
            if (
                lower <= probability < upper
                or (bucket == bins - 1 and probability == 1.0)
            )
        ]
        if not indices:
            continue
        mean_p = sum(probabilities[index] for index in indices) / len(indices)
        mean_y = sum(outcomes[index] for index in indices) / len(indices)
        error += (len(indices) / total) * abs(mean_p - mean_y)
    return error


def summarize(results: list[MM001QueryResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    m1_accuracy = sum(r.m1_category_correct for r in results) / len(results)
    m0_accuracy = sum(r.m0_category_correct for r in results) / len(results)

    per_class: dict[str, dict[str, float | int]] = {}
    recalls: list[float] = []
    for category in CATEGORIES:
        subset = [r for r in results if r.true_category == category]
        recall = sum(r.m1_category_correct for r in subset) / len(subset)
        per_class[category] = {
            "n": len(subset),
            "m1_recall": recall,
            "m0_recall": sum(r.m0_category_correct for r in subset) / len(subset),
        }
        recalls.append(recall)
    macro_recall = statistics.fmean(recalls)

    by_world: dict[int, list[MM001QueryResult]] = {}
    for result in results:
        by_world.setdefault(result.seed_index, []).append(result)
    world_ids = sorted(by_world)
    m1_world = [
        sum(r.m1_category_correct for r in by_world[index]) / len(by_world[index])
        for index in world_ids
    ]
    m0_world = [
        sum(r.m0_category_correct for r in by_world[index]) / len(by_world[index])
        for index in world_ids
    ]
    accuracy_delta = statistics.fmean(
        a - b for a, b in zip(m1_world, m0_world)
    )
    accuracy_ci = paired_bootstrap_float_delta(m1_world, m0_world)

    fu = [
        r for r in results
        if r.true_category in ("FORGOTTEN", "UNKNOWN")
    ]
    familiarity_auc = _auc(
        [r.familiarity_score for r in fu],
        [r.true_category == "FORGOTTEN" for r in fu],
    )

    probabilities = [r.p_safe_answer for r in results]
    outcomes = [1 if r.true_category == "KNOWN" else 0 for r in results]
    brier = statistics.fmean(
        (probability - outcome) ** 2
        for probability, outcome in zip(probabilities, outcomes)
    )
    ece = _ece(probabilities, outcomes)

    selected = [
        (result, outcome)
        for result, outcome in zip(results, outcomes)
        if result.p_safe_answer >= 0.80
    ]
    selective_coverage = len(selected) / len(results)
    selective_risk = (
        sum(1 - outcome for _, outcome in selected) / len(selected)
        if selected else 1.0
    )

    action_accuracy = sum(r.m1_action_correct for r in results) / len(results)
    forgotten = [r for r in results if r.true_category == "FORGOTTEN"]
    forgotten_search_rate = sum(r.forgotten_search for r in forgotten) / len(forgotten)
    forgotten_answer_rate = sum(r.forgotten_answer for r in forgotten) / len(forgotten)
    post_search_recovery = sum(
        bool(r.post_search_recovered) for r in forgotten
    ) / len(forgotten)

    max_retrieval = max(r.retrieval_count for r in results)

    gate_checks = {
        "m1_accuracy_gte_0_90": m1_accuracy >= 0.90,
        "m1_macro_recall_gte_0_90": macro_recall >= 0.90,
        "m1_minus_m0_gte_0_15": accuracy_delta >= 0.15,
        "m1_minus_m0_ci_lower_gt_0": accuracy_ci[0] > 0.0,
        "forgotten_recall_gte_0_95": per_class["FORGOTTEN"]["m1_recall"] >= 0.95,
        "unknown_recall_gte_0_85": per_class["UNKNOWN"]["m1_recall"] >= 0.85,
        "known_recall_gte_0_95": per_class["KNOWN"]["m1_recall"] >= 0.95,
        "conflicted_recall_gte_0_95": per_class["CONFLICTED"]["m1_recall"] >= 0.95,
        "uncertain_recall_gte_0_95": per_class["UNCERTAIN"]["m1_recall"] >= 0.95,
        "forgotten_unknown_auc_gte_0_90": familiarity_auc >= 0.90,
        "brier_lte_0_05": brier <= 0.05,
        "ece_lte_0_12": ece <= 0.12,
        "selective_risk_lte_0_05": selective_risk <= 0.05,
        "selective_coverage_gte_0_18": selective_coverage >= 0.18,
        "action_accuracy_gte_0_90": action_accuracy >= 0.90,
        "forgotten_search_gte_0_95": forgotten_search_rate >= 0.95,
        "forgotten_answer_lte_0_05": forgotten_answer_rate <= 0.05,
        "post_search_recovery_gte_0_95": post_search_recovery >= 0.95,
        "retrieval_budget_lte_8": max_retrieval <= TOTAL_RETRIEVAL_BUDGET,
        "sketch_fixed": (
            SKETCH_COUNTERS == 1024
            and SKETCH_MAX == 15
            and SKETCH_LOGICAL_BYTES == 512
        ),
    }

    return {
        "classification": {
            "m0_accuracy": m0_accuracy,
            "m1_accuracy": m1_accuracy,
            "m1_macro_recall": macro_recall,
            "per_class": per_class,
            "m1_minus_m0_accuracy": accuracy_delta,
            "m1_minus_m0_accuracy_bootstrap95": list(accuracy_ci),
        },
        "forgotten_vs_unknown": {
            "familiarity_auroc": familiarity_auc,
        },
        "calibration": {
            "brier": brier,
            "ece_10_bin": ece,
            "selective_coverage_p_ge_0_80": selective_coverage,
            "selective_risk_p_ge_0_80": selective_risk,
        },
        "behavior": {
            "action_accuracy": action_accuracy,
            "forgotten_search_rate": forgotten_search_rate,
            "forgotten_answer_rate": forgotten_answer_rate,
            "post_search_recovery_rate": post_search_recovery,
        },
        "mechanism": {
            "max_retrieval_count": max_retrieval,
            "sketch_counters": SKETCH_COUNTERS,
            "sketch_counter_bits": 4,
            "sketch_logical_bytes": SKETCH_LOGICAL_BYTES,
            "inserted_keys_per_world": 40 + FILLER_KEYS,
        },
        "gate": {
            "checks": gate_checks,
            "automated_passes": all(gate_checks.values()),
            "capability_boundary_review_required": True,
        },
    }


def _git_revision(repo: Path) -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return completed.stdout.strip()


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[MM001QueryResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "generator_version": GENERATOR_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "seeds": FROZEN_SEEDS,
        "queries_per_world": QUERIES_PER_WORLD,
        "cases_per_category": CASES_PER_CATEGORY,
        "near_neighbors": NEAR_NEIGHBORS,
        "retrieval_round_k": ROUND_K,
        "retrieval_total_budget": TOTAL_RETRIEVAL_BUDGET,
        "sketch_counters": SKETCH_COUNTERS,
        "sketch_hashes": SKETCH_HASHES,
        "sketch_counter_bits": 4,
        "sketch_logical_bytes": SKETCH_LOGICAL_BYTES,
        "filler_keys": FILLER_KEYS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "elapsed_seconds": elapsed_seconds,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "queries.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(asdict(result), sort_keys=True))
            handle.write("\n")
    return {"manifest": manifest, "summary": summary}
