"""Frozen MG-002 associative memory hardening experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import heapq
import json
import math
from pathlib import Path
import random
import subprocess
import time

from .mg001 import paired_bootstrap_delta, wilson_interval
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "MG-002-v1"
GENERATOR_VERSION = "mg002-associative-room-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 8_000_023
BOOTSTRAP_SEED = 20_260_925
BOOTSTRAP_RESAMPLES = 10_000

TARGET_STEP = 100
PRIMARY_QUERY_STEP = 100_100
TARGET_DELAY = PRIMARY_QUERY_STEP - TARGET_STEP
BRIDGE_STEP = 99_000
CONTROL_OLD_STEP = 98_000
CONTROL_NEW_STEP = 99_500
NEAR_START_STEP = 99_700
NEAR_NEIGHBORS = 96
B0_CONTEXT = 16
B1_CONTEXT = 4096
B2_K = 8
M1_ROUND_K = 4
M1_TOTAL_K = 8


@dataclass(frozen=True, slots=True)
class MemoryEvent:
    event_id: str
    step: int
    kind: str
    tokens: tuple[int, ...]
    subject: int | None = None
    program: int | None = None
    suffix: int | None = None
    action: int | None = None
    current_subject: int | None = None
    previous_subject: int | None = None

    @property
    def causal_key(self) -> tuple[object, ...]:
        if self.kind == "RULE":
            return ("RULE", self.subject, self.program, self.suffix)
        if self.kind == "ALIAS":
            return (
                "ALIAS",
                self.current_subject,
                self.previous_subject,
                self.program,
                self.suffix,
            )
        return ("NOISE", self.event_id)


@dataclass(frozen=True, slots=True)
class MemoryQuery:
    query_id: str
    subject: int
    program: int
    suffix: int

    @property
    def tokens(self) -> tuple[int, int, int]:
        return (self.subject, self.program, self.suffix)

    def observation_hash(self) -> str:
        payload = f"{self.query_id}|{self.subject}|{self.program}|{self.suffix}"
        return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class Resolution:
    action: int
    used_memory: bool
    used_rule_id: str | None
    used_alias_id: str | None


@dataclass(frozen=True, slots=True)
class SpreadRetrieval:
    round1: tuple[MemoryEvent, ...]
    round2: tuple[MemoryEvent, ...]

    @property
    def events(self) -> tuple[MemoryEvent, ...]:
        return self.round1 + self.round2


def _fallback_action(query: MemoryQuery) -> int:
    payload = f"{query.subject}|{query.program}|{query.suffix}"
    return hashlib.sha256(payload.encode("utf-8")).digest()[0] & 1


def cosine_similarity(query: MemoryQuery, event: MemoryEvent) -> float:
    query_tokens = set(query.tokens)
    shared = sum(token in query_tokens for token in event.tokens)
    if shared == 0:
        return 0.0
    return shared / math.sqrt(len(query_tokens) * len(event.tokens))


class EventStore:
    """Append-only event history with a sparse token index for exact scoring."""

    def __init__(self, events: list[MemoryEvent]) -> None:
        self.events = events
        self._by_id = {event.event_id: event for event in events}
        self._index: dict[int, list[MemoryEvent]] = {}
        for event in events:
            # Noise uses a negative namespace and can never overlap a query or
            # activated causal symbol. Keeping it in events preserves the real
            # lifetime while avoiding pointless zero-score index entries.
            for token in event.tokens:
                if token <= 0:
                    continue
                self._index.setdefault(token, []).append(event)

    def _candidates(self, tokens: set[int]) -> list[MemoryEvent]:
        seen: set[str] = set()
        output: list[MemoryEvent] = []
        for token in tokens:
            for event in self._index.get(token, ()):
                if event.event_id not in seen:
                    seen.add(event.event_id)
                    output.append(event)
        return output

    def topk_vector(self, query: MemoryQuery, k: int) -> tuple[MemoryEvent, ...]:
        candidates = self._candidates(set(query.tokens))
        ranked = heapq.nlargest(
            k,
            candidates,
            key=lambda event: (
                cosine_similarity(query, event),
                event.step,
                event.event_id,
            ),
        )
        return tuple(
            event for event in ranked if cosine_similarity(query, event) > 0.0
        )

    def spread(self, query: MemoryQuery) -> SpreadRetrieval:
        round1 = self.topk_vector(query, M1_ROUND_K)
        query_tokens = set(query.tokens)
        activated = {
            token
            for event in round1
            for token in event.tokens
            if token > 0 and token not in query_tokens
        }
        excluded = {event.event_id for event in round1}
        candidates = self._candidates(query_tokens | activated)

        def score(event: MemoryEvent) -> tuple[float, int, str]:
            direct = cosine_similarity(query, event)
            bonus = 1.0 if activated.intersection(event.tokens) else 0.0
            return (direct + bonus, event.step, event.event_id)

        ranked = heapq.nlargest(
            M1_ROUND_K,
            (event for event in candidates if event.event_id not in excluded),
            key=score,
        )
        round2 = tuple(
            event
            for event in ranked
            if score(event)[0] > 0.0
        )
        retrieval = SpreadRetrieval(round1=round1, round2=round2)
        if len(retrieval.events) > M1_TOTAL_K:
            raise AssertionError("M1 retrieval budget exceeded")
        return retrieval

    def direct_rank(self, query: MemoryQuery, event_id: str) -> int:
        candidates = self._candidates(set(query.tokens))
        ranked = sorted(
            candidates,
            key=lambda event: (
                cosine_similarity(query, event),
                event.step,
                event.event_id,
            ),
            reverse=True,
        )
        for index, event in enumerate(ranked, start=1):
            if event.event_id == event_id:
                return index
        raise ValueError(f"event not ranked for query: {event_id}")

    def get(self, event_id: str) -> MemoryEvent:
        return self._by_id[event_id]


def resolve(query: MemoryQuery, events: tuple[MemoryEvent, ...] | list[MemoryEvent]) -> Resolution:
    aliases = [
        event
        for event in events
        if event.kind == "ALIAS"
        and event.current_subject == query.subject
        and event.program == query.program
        and event.suffix == query.suffix
    ]
    alias = max(aliases, key=lambda event: (event.step, event.event_id)) if aliases else None
    canonical_subject = alias.previous_subject if alias is not None else query.subject

    rules = [
        event
        for event in events
        if event.kind == "RULE"
        and event.subject == canonical_subject
        and event.program == query.program
        and event.suffix == query.suffix
    ]
    rule = max(rules, key=lambda event: (event.step, event.event_id)) if rules else None
    if rule is None:
        return Resolution(
            action=_fallback_action(query),
            used_memory=False,
            used_rule_id=None,
            used_alias_id=alias.event_id if alias is not None else None,
        )
    if rule.action not in (0, 1):
        raise AssertionError("rule action must be binary")
    return Resolution(
        action=rule.action,
        used_memory=True,
        used_rule_id=rule.event_id,
        used_alias_id=alias.event_id if alias is not None else None,
    )


class AssociativeMemoryWorld:
    """100k-step opaque lifetime with a late bridge to an early causal rule."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._used_tokens: set[int] = set()

        self.old_subject = self._token()
        self.current_subject = self._token()
        self.program = self._token()
        self.suffix = self._token()
        self.target_action = self._rng.getrandbits(1)

        self.control_subject = self._token()
        self.control_program = self._token()
        self.control_suffix = self._token()
        self.control_old_action = self._rng.getrandbits(1)
        self.control_new_action = 1 - self.control_old_action

        self.unknown_subject = self._token()
        self.near_subjects = tuple(self._token() for _ in range(NEAR_NEIGHBORS))

        self.target_event_id = f"seed-{seed}-target"
        self.bridge_event_id = f"seed-{seed}-bridge"
        self.control_old_event_id = f"seed-{seed}-control-old"
        self.control_new_event_id = f"seed-{seed}-control-new"

        self.events = self._build_lifetime()
        self.store = EventStore(self.events)

        self.primary_query = MemoryQuery(
            query_id=f"seed-{seed}-primary",
            subject=self.current_subject,
            program=self.program,
            suffix=self.suffix,
        )
        self.stale_query = MemoryQuery(
            query_id=f"seed-{seed}-stale",
            subject=self.control_subject,
            program=self.control_program,
            suffix=self.control_suffix,
        )
        self.unknown_query = MemoryQuery(
            query_id=f"seed-{seed}-unknown",
            subject=self.unknown_subject,
            program=self.program,
            suffix=self.suffix,
        )

    def _token(self) -> int:
        while True:
            token = self._rng.getrandbits(62) + 1
            if token not in self._used_tokens:
                self._used_tokens.add(token)
                return token

    def _rule(
        self,
        step: int,
        event_id: str,
        subject: int,
        program: int,
        suffix: int,
        action: int,
    ) -> MemoryEvent:
        return MemoryEvent(
            event_id=event_id,
            step=step,
            kind="RULE",
            tokens=(subject, program, suffix),
            subject=subject,
            program=program,
            suffix=suffix,
            action=action,
        )

    def _alias(
        self,
        step: int,
        event_id: str,
        current_subject: int,
        previous_subject: int,
        program: int,
        suffix: int,
    ) -> MemoryEvent:
        return MemoryEvent(
            event_id=event_id,
            step=step,
            kind="ALIAS",
            tokens=(current_subject, previous_subject, program, suffix),
            current_subject=current_subject,
            previous_subject=previous_subject,
            program=program,
            suffix=suffix,
        )

    def _build_lifetime(self) -> list[MemoryEvent]:
        special: dict[int, MemoryEvent] = {
            TARGET_STEP: self._rule(
                TARGET_STEP,
                self.target_event_id,
                self.old_subject,
                self.program,
                self.suffix,
                self.target_action,
            ),
            BRIDGE_STEP: self._alias(
                BRIDGE_STEP,
                self.bridge_event_id,
                self.current_subject,
                self.old_subject,
                self.program,
                self.suffix,
            ),
            CONTROL_OLD_STEP: self._rule(
                CONTROL_OLD_STEP,
                self.control_old_event_id,
                self.control_subject,
                self.control_program,
                self.control_suffix,
                self.control_old_action,
            ),
            CONTROL_NEW_STEP: self._rule(
                CONTROL_NEW_STEP,
                self.control_new_event_id,
                self.control_subject,
                self.control_program,
                self.control_suffix,
                self.control_new_action,
            ),
        }
        for index, subject in enumerate(self.near_subjects):
            step = NEAR_START_STEP + index
            special[step] = self._rule(
                step,
                f"seed-{self.seed}-near-{index:03d}",
                subject,
                self.program,
                self.suffix,
                self._rng.getrandbits(1),
            )

        events: list[MemoryEvent] = []
        for step in range(PRIMARY_QUERY_STEP):
            event = special.get(step)
            if event is None:
                event = MemoryEvent(
                    event_id=f"seed-{self.seed}-noise-{step:06d}",
                    step=step,
                    kind="NOISE",
                    tokens=(-(step + 1),),
                )
            events.append(event)
        return events

    @property
    def b0_context(self) -> list[MemoryEvent]:
        return self.events[-B0_CONTEXT:]

    @property
    def b1_context(self) -> list[MemoryEvent]:
        return self.events[-B1_CONTEXT:]

    @property
    def target_event(self) -> MemoryEvent:
        return self.store.get(self.target_event_id)

    @property
    def bridge_event(self) -> MemoryEvent:
        return self.store.get(self.bridge_event_id)

    def duplicate_causal_key(self) -> bool:
        target_key = self.target_event.causal_key
        bridge_key = self.bridge_event.causal_key
        for event in self.events:
            if event.event_id in (self.target_event_id, self.bridge_event_id):
                continue
            if event.causal_key in (target_key, bridge_key):
                return True
        return False


def _trace_query(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    query: MemoryQuery,
    role: str,
    condition: str,
    resolution: Resolution,
    correct: bool,
    retrieved: tuple[MemoryEvent, ...],
) -> None:
    if log is None:
        return
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=PRIMARY_QUERY_STEP,
            observation_hash=query.observation_hash(),
            action=f"action-{resolution.action}",
            effect={"event_role": role, "condition": condition},
            world_prediction={},
            actual_outcome={"correct": correct},
            retrieved_memory_ids=[event.event_id for event in retrieved],
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "correct": correct,
                "used_memory": resolution.used_memory,
                "used_rule_id": resolution.used_rule_id,
                "used_alias_id": resolution.used_alias_id,
                "retrieval_count": len(retrieved),
            },
        )
    )


@dataclass(frozen=True, slots=True)
class MG002WorldResult:
    seed_index: int
    world_seed: int
    b0_primary_correct: bool
    b1_primary_correct: bool
    b2_primary_correct: bool
    m1_primary_correct: bool
    b2_target_retrieved: bool
    m1_target_retrieved: bool
    b2_bridge_retrieved: bool
    m1_bridge_retrieved: bool
    target_direct_rank: int
    b2_stale_correct: bool
    m1_stale_correct: bool
    m1_unknown_intrusion: bool
    m1_unknown_fallback_correct: bool
    b2_max_retrievals: int
    m1_max_retrievals: int
    target_absent_b0: bool
    target_absent_b1: bool
    target_delay: int
    duplicate_causal_key: bool
    lifetime_events: int


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> MG002WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = AssociativeMemoryWorld(world_seed)
    query = world.primary_query

    b0_resolution = resolve(query, world.b0_context)
    b1_resolution = resolve(query, world.b1_context)

    b2_events = world.store.topk_vector(query, B2_K)
    if len(b2_events) > B2_K:
        raise AssertionError("B2 retrieval budget exceeded")
    b2_resolution = resolve(query, b2_events)

    spread = world.store.spread(query)
    m1_events = spread.events
    m1_resolution = resolve(query, m1_events)

    b0_correct = b0_resolution.action == world.target_action
    b1_correct = b1_resolution.action == world.target_action
    b2_correct = b2_resolution.action == world.target_action
    m1_correct = m1_resolution.action == world.target_action

    _trace_query(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        query=query,
        role="primary-target",
        condition="B2",
        resolution=b2_resolution,
        correct=b2_correct,
        retrieved=b2_events,
    )
    _trace_query(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        query=query,
        role="primary-target",
        condition="M1",
        resolution=m1_resolution,
        correct=m1_correct,
        retrieved=m1_events,
    )

    stale_query = world.stale_query
    b2_stale_events = world.store.topk_vector(stale_query, B2_K)
    b2_stale = resolve(stale_query, b2_stale_events)
    m1_stale_spread = world.store.spread(stale_query)
    m1_stale = resolve(stale_query, m1_stale_spread.events)
    b2_stale_correct = b2_stale.action == world.control_new_action
    m1_stale_correct = m1_stale.action == world.control_new_action

    _trace_query(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        query=stale_query,
        role="stale-control",
        condition="M1",
        resolution=m1_stale,
        correct=m1_stale_correct,
        retrieved=m1_stale_spread.events,
    )

    unknown_query = world.unknown_query
    m1_unknown_spread = world.store.spread(unknown_query)
    m1_unknown = resolve(unknown_query, m1_unknown_spread.events)
    m1_unknown_intrusion = m1_unknown.used_memory
    m1_unknown_fallback_correct = (
        m1_unknown.action == _fallback_action(unknown_query)
        and not m1_unknown.used_memory
    )

    _trace_query(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        query=unknown_query,
        role="unknown-intrusion-control",
        condition="M1",
        resolution=m1_unknown,
        correct=m1_unknown_fallback_correct,
        retrieved=m1_unknown_spread.events,
    )

    b2_ids = {event.event_id for event in b2_events}
    m1_ids = {event.event_id for event in m1_events}
    target_absent_b0 = all(
        event.event_id != world.target_event_id for event in world.b0_context
    )
    target_absent_b1 = all(
        event.event_id != world.target_event_id for event in world.b1_context
    )

    return MG002WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        b0_primary_correct=b0_correct,
        b1_primary_correct=b1_correct,
        b2_primary_correct=b2_correct,
        m1_primary_correct=m1_correct,
        b2_target_retrieved=world.target_event_id in b2_ids,
        m1_target_retrieved=world.target_event_id in m1_ids,
        b2_bridge_retrieved=world.bridge_event_id in b2_ids,
        m1_bridge_retrieved=world.bridge_event_id in m1_ids,
        target_direct_rank=world.store.direct_rank(query, world.target_event_id),
        b2_stale_correct=b2_stale_correct,
        m1_stale_correct=m1_stale_correct,
        m1_unknown_intrusion=m1_unknown_intrusion,
        m1_unknown_fallback_correct=m1_unknown_fallback_correct,
        b2_max_retrievals=max(len(b2_events), len(b2_stale_events)),
        m1_max_retrievals=max(
            len(m1_events),
            len(m1_stale_spread.events),
            len(m1_unknown_spread.events),
        ),
        target_absent_b0=target_absent_b0,
        target_absent_b1=target_absent_b1,
        target_delay=TARGET_DELAY,
        duplicate_causal_key=world.duplicate_causal_key(),
        lifetime_events=len(world.events),
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[MG002WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=seed_index, trace_log=log)
        for seed_index in range(seeds)
    ]
    return results, time.perf_counter() - started


def _rate(values: list[bool]) -> dict[str, object]:
    successes = sum(values)
    n = len(values)
    return {
        "successes": successes,
        "n": n,
        "rate": successes / n,
        "wilson95": list(wilson_interval(successes, n)),
    }


def summarize(results: list[MG002WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "B0-primary": [r.b0_primary_correct for r in results],
        "B1-primary": [r.b1_primary_correct for r in results],
        "B2-primary": [r.b2_primary_correct for r in results],
        "M1-primary": [r.m1_primary_correct for r in results],
        "B2-target-retrieved": [r.b2_target_retrieved for r in results],
        "M1-target-retrieved": [r.m1_target_retrieved for r in results],
        "B2-bridge-retrieved": [r.b2_bridge_retrieved for r in results],
        "M1-bridge-retrieved": [r.m1_bridge_retrieved for r in results],
        "B2-stale": [r.b2_stale_correct for r in results],
        "M1-stale": [r.m1_stale_correct for r in results],
        "M1-unknown-intrusion": [r.m1_unknown_intrusion for r in results],
        "M1-unknown-fallback": [r.m1_unknown_fallback_correct for r in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}

    m1_b2_delta = rates["M1-primary"]["rate"] - rates["B2-primary"]["rate"]
    m1_b1_delta = rates["M1-primary"]["rate"] - rates["B1-primary"]["rate"]
    retrieval_delta = (
        rates["M1-target-retrieved"]["rate"]
        - rates["B2-target-retrieved"]["rate"]
    )
    stale_regression = rates["B2-stale"]["rate"] - rates["M1-stale"]["rate"]

    m1_b2_ci = paired_bootstrap_delta(
        vectors["M1-primary"],
        vectors["B2-primary"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    m1_b1_ci = paired_bootstrap_delta(
        vectors["M1-primary"],
        vectors["B1-primary"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 1,
    )
    retrieval_ci = paired_bootstrap_delta(
        vectors["M1-target-retrieved"],
        vectors["B2-target-retrieved"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 2,
    )

    gate_checks = {
        "m1_primary_gte_0_80": rates["M1-primary"]["rate"] >= 0.80,
        "m1_minus_b2_gte_0_15": m1_b2_delta >= 0.15,
        "m1_minus_b2_ci_lower_gt_0": m1_b2_ci[0] > 0.0,
        "m1_minus_b1_gte_0_15": m1_b1_delta >= 0.15,
        "m1_minus_b1_ci_lower_gt_0": m1_b1_ci[0] > 0.0,
        "m1_target_retrieval_gte_0_80": rates["M1-target-retrieved"]["rate"] >= 0.80,
        "retrieval_delta_gte_0_50": retrieval_delta >= 0.50,
        "m1_stale_gte_0_95": rates["M1-stale"]["rate"] >= 0.95,
        "stale_regression_lte_0_02": stale_regression <= 0.02,
        "unknown_intrusion_lte_0_05": rates["M1-unknown-intrusion"]["rate"] <= 0.05,
        "m1_budget_lte_8": max(r.m1_max_retrievals for r in results) <= M1_TOTAL_K,
        "b2_budget_lte_8": max(r.b2_max_retrievals for r in results) <= B2_K,
        "target_absent_b0": all(r.target_absent_b0 for r in results),
        "target_absent_b1": all(r.target_absent_b1 for r in results),
        "target_delay_eq_100000": {r.target_delay for r in results} == {100_000},
        "no_duplicate_causal_key": not any(r.duplicate_causal_key for r in results),
    }

    return {
        "rates": rates,
        "m1_minus_b2_primary": m1_b2_delta,
        "m1_minus_b2_primary_bootstrap95": list(m1_b2_ci),
        "m1_minus_b1_primary": m1_b1_delta,
        "m1_minus_b1_primary_bootstrap95": list(m1_b1_ci),
        "m1_minus_b2_target_retrieval": retrieval_delta,
        "m1_minus_b2_target_retrieval_bootstrap95": list(retrieval_ci),
        "m1_stale_regression_vs_b2": stale_regression,
        "target_direct_rank": {
            "min": min(r.target_direct_rank for r in results),
            "max": max(r.target_direct_rank for r in results),
            "mean": sum(r.target_direct_rank for r in results) / len(results),
        },
        "retrieval_budget": {
            "b2_max": max(r.b2_max_retrievals for r in results),
            "m1_max": max(r.m1_max_retrievals for r in results),
        },
        "lifetime": {
            "events_per_world": sorted({r.lifetime_events for r in results}),
            "target_delay": sorted({r.target_delay for r in results}),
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
    results: list[MG002WorldResult],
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
        "target_step": TARGET_STEP,
        "primary_query_step": PRIMARY_QUERY_STEP,
        "target_delay": TARGET_DELAY,
        "near_neighbors": NEAR_NEIGHBORS,
        "b0_context": B0_CONTEXT,
        "b1_context": B1_CONTEXT,
        "b2_k": B2_K,
        "m1_round_k": M1_ROUND_K,
        "m1_total_k": M1_TOTAL_K,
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
    with (output_dir / "worlds.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(asdict(result), sort_keys=True))
            handle.write("\n")
    return {"manifest": manifest, "summary": summary}
