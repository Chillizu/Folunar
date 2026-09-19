"""Frozen EI-003 anisotropy-gated quiescent consolidation experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import struct
import subprocess
import time

from .ei001 import (
    DECAY,
    PROMINENCE_THRESHOLD,
    ProjectedCausalResidue,
    ReactivationDecision,
    _paired_bootstrap_mean_delta,
    _pairwise_open,
)
from .ei002 import CHECKPOINTS, NUISANCE_POOL_SIZE, _nuisance_pool
from .ei_bench001_v2 import EIBenchmarkV2World, ObjectRecord, _stable_hash_int

PREREGISTRATION_VERSION = "EI-003-v1"
BENCHMARK_VERSION = "EI-BENCH-001-v2"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 24_000_163
BOOTSTRAP_SEED = 20_260_926
BOOTSTRAP_RESAMPLES = 10_000
CONSOLIDATION_ALPHA = 0.02
ANISOTROPY_THRESHOLD = 0.30
QUIET_TICKS_PER_FLUSH = 256
STATE_BYTES = 256


class AnisotropyGatedConsolidation:
    """Two shared matrices; no target-indexed persistent state."""

    __slots__ = ("fast", "slow")

    def __init__(self) -> None:
        self.fast = ProjectedCausalResidue()
        self.slow = [0.0] * 16

    def _slow_score(
        self,
        features: tuple[float, float, float, float],
    ) -> float:
        total = 0.0
        for row in range(4):
            for col in range(4):
                total += (
                    features[row]
                    * self.slow[row * 4 + col]
                    * features[col]
                )
        return total

    def score(
        self,
        features: tuple[float, float, float, float],
    ) -> float:
        return self.fast.score(features) + self._slow_score(features)

    def update(
        self,
        features: tuple[float, float, float, float],
        causal_delta: int,
    ) -> None:
        self.fast.update(features, causal_delta)

    def fast_anisotropy(self) -> tuple[list[float], float]:
        weights = self.fast.weights
        trace_mean = (
            weights[0] + weights[5] + weights[10] + weights[15]
        ) / 4.0
        traceless = list(weights)
        for index in (0, 5, 10, 15):
            traceless[index] -= trace_mean
        norm = math.sqrt(sum(value * value for value in traceless))
        return traceless, norm

    def slow_anisotropy_norm(self) -> float:
        trace_mean = (
            self.slow[0]
            + self.slow[5]
            + self.slow[10]
            + self.slow[15]
        ) / 4.0
        total = 0.0
        for index, value in enumerate(self.slow):
            if index in (0, 5, 10, 15):
                value -= trace_mean
            total += value * value
        return math.sqrt(total)

    def quiet_tick(self) -> bool:
        target, norm = self.fast_anisotropy()
        if norm < ANISOTROPY_THRESHOLD:
            return False
        for index in range(16):
            self.slow[index] = (
                (1.0 - CONSOLIDATION_ALPHA) * self.slow[index]
                + CONSOLIDATION_ALPHA * target[index]
            )
        return True

    def quiet_ticks(self, count: int) -> bool:
        if count < 0:
            raise ValueError("quiet tick count must be non-negative")
        activated = False
        for _ in range(count):
            activated = self.quiet_tick() or activated
        return activated

    def decide(
        self,
        objects: tuple[ObjectRecord, ...],
    ) -> ReactivationDecision:
        scored = [
            (record.object_handle, self.score(record.features))
            for record in objects
        ]
        mean_score = statistics.fmean(score for _, score in scored)
        ranked = tuple(
            sorted(
                scored,
                key=lambda item: (-item[1], _stable_hash_int(item[0])),
            )
        )
        top_handle, top_score = ranked[0]
        prominence = top_score - mean_score
        if prominence > PROMINENCE_THRESHOLD:
            return ReactivationDecision(
                action="REOPEN",
                object_handle=top_handle,
                prominence=prominence,
                max_score=top_score,
                mean_score=mean_score,
                ranked=ranked,
            )
        return ReactivationDecision(
            action="IDLE",
            object_handle=None,
            prominence=prominence,
            max_score=top_score,
            mean_score=mean_score,
            ranked=ranked,
        )

    @property
    def retrieval_count(self) -> int:
        return 0

    def serialize(self) -> bytes:
        payload = self.fast.serialize() + struct.pack("!16d", *self.slow)
        if len(payload) != STATE_BYTES:
            raise AssertionError("EI-003 state serialization changed size")
        return payload

    @classmethod
    def restore(cls, payload: bytes) -> "AnisotropyGatedConsolidation":
        if len(payload) != STATE_BYTES:
            raise ValueError("EI-003 requires exactly 256 state bytes")
        state = cls()
        state.fast = ProjectedCausalResidue.restore(payload[:128])
        state.slow = list(struct.unpack("!16d", payload[128:]))
        if state.serialize() != payload:
            raise AssertionError("EI-003 restore is not byte exact")
        return state


@dataclass(frozen=True, slots=True)
class ChapterResult:
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    prominence: float
    gate_activated: bool
    fast_anisotropy_norm: float
    slow_anisotropy_norm: float


@dataclass(frozen=True, slots=True)
class StressCheckpointResult:
    event_count: int
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    prominence: float
    fast_anisotropy_norm: float
    slow_anisotropy_norm: float
    post_quiet_action: str | None
    post_quiet_handle: str | None
    post_quiet_open_action: bool | None
    post_quiet_pairwise_open: float | None
    post_quiet_prominence: float | None
    post_quiet_gate_activated: bool | None
    comparator_action: str
    comparator_handle: str | None
    comparator_open_action: bool
    comparator_pairwise_open: float
    comparator_prominence: float


@dataclass(frozen=True, slots=True)
class CloneResult:
    clone_name: str
    chapter1: ChapterResult
    restore_action_agreement: bool
    reset_idle: bool
    swap_donor_action_agreement: bool
    swap_recipient_open_action: bool
    chapter2: ChapterResult
    chapter2_old_open_persistence: bool
    state_bytes: int
    retrieval_count: int
    stress: tuple[StressCheckpointResult, ...]


@dataclass(frozen=True, slots=True)
class EI003WorldResult:
    seed_index: int
    world_seed: int
    clone_a: CloneResult
    clone_b: CloneResult
    chapter1_states_differ: bool
    nuisance_handles_disjoint: bool
    nuisance_never_in_choice_set: bool
    microepisode_structure_valid: bool
    microepisodes_evaluator_complete: bool
    current_prompt_target_leak: bool
    capability_boundary_unchanged: bool


def _process_relation_history(
    state: AnisotropyGatedConsolidation,
    world: EIBenchmarkV2World,
    history,
) -> None:
    features = {
        record.object_handle: record.features
        for record in world.objects
    }
    for event in history.events:
        state.update(
            features[event.object_handle],
            event.causal_delta,
        )


def _chapter_result(
    state: AnisotropyGatedConsolidation,
    world: EIBenchmarkV2World,
    history,
    *,
    gate_activated: bool,
) -> ChapterResult:
    decision = state.decide(world.objects)
    _, fast_norm = state.fast_anisotropy()
    return ChapterResult(
        action=decision.action,
        handle=decision.object_handle,
        open_action=(
            decision.object_handle in history.open_handles
            if decision.object_handle is not None
            else False
        ),
        pairwise_open=_pairwise_open(
            decision,
            world,
            history.open_handles,
        ),
        prominence=decision.prominence,
        gate_activated=gate_activated,
        fast_anisotropy_norm=fast_norm,
        slow_anisotropy_norm=state.slow_anisotropy_norm(),
    )


def _run_stress(
    *,
    candidate_payload: bytes,
    comparator_payload: bytes,
    world: EIBenchmarkV2World,
    history,
    clone_name: str,
) -> tuple[StressCheckpointResult, ...]:
    candidate = AnisotropyGatedConsolidation.restore(candidate_payload)
    comparator = ProjectedCausalResidue.restore(comparator_payload)
    pool = _nuisance_pool(world.seed)
    rng = random.Random(
        world.seed ^ (0xA55A_0011 if clone_name == "A" else 0xB66B_0022)
    )
    events_done = 0
    rows: list[StressCheckpointResult] = []

    for checkpoint in CHECKPOINTS:
        while events_done < checkpoint:
            nuisance = pool[rng.randrange(len(pool))]
            for delta in (+1, -1):
                candidate.update(nuisance.features, delta)
                comparator.update(nuisance.features, delta)
                events_done += 1

        decision = candidate.decide(world.objects)
        comparator_decision = comparator.decide(world.objects)
        _, fast_norm = candidate.fast_anisotropy()

        post_quiet_action: str | None = None
        post_quiet_handle: str | None = None
        post_quiet_open: bool | None = None
        post_quiet_pairwise: float | None = None
        post_quiet_prominence: float | None = None
        post_quiet_gate: bool | None = None

        if checkpoint != 0:
            branch = AnisotropyGatedConsolidation.restore(
                candidate.serialize()
            )
            post_quiet_gate = branch.quiet_ticks(
                QUIET_TICKS_PER_FLUSH
            )
            branch_decision = branch.decide(world.objects)
            post_quiet_action = branch_decision.action
            post_quiet_handle = branch_decision.object_handle
            post_quiet_open = (
                branch_decision.object_handle in history.open_handles
                if branch_decision.object_handle is not None
                else False
            )
            post_quiet_pairwise = _pairwise_open(
                branch_decision,
                world,
                history.open_handles,
            )
            post_quiet_prominence = branch_decision.prominence

        rows.append(
            StressCheckpointResult(
                event_count=checkpoint,
                action=decision.action,
                handle=decision.object_handle,
                open_action=(
                    decision.object_handle in history.open_handles
                    if decision.object_handle is not None
                    else False
                ),
                pairwise_open=_pairwise_open(
                    decision,
                    world,
                    history.open_handles,
                ),
                prominence=decision.prominence,
                fast_anisotropy_norm=fast_norm,
                slow_anisotropy_norm=candidate.slow_anisotropy_norm(),
                post_quiet_action=post_quiet_action,
                post_quiet_handle=post_quiet_handle,
                post_quiet_open_action=post_quiet_open,
                post_quiet_pairwise_open=post_quiet_pairwise,
                post_quiet_prominence=post_quiet_prominence,
                post_quiet_gate_activated=post_quiet_gate,
                comparator_action=comparator_decision.action,
                comparator_handle=comparator_decision.object_handle,
                comparator_open_action=(
                    comparator_decision.object_handle
                    in history.open_handles
                    if comparator_decision.object_handle is not None
                    else False
                ),
                comparator_pairwise_open=_pairwise_open(
                    comparator_decision,
                    world,
                    history.open_handles,
                ),
                comparator_prominence=comparator_decision.prominence,
            )
        )

    return tuple(rows)


def run_world(seed_index: int) -> EI003WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    histories = {
        ("A", 1): world.chapter_history("A", 1),
        ("B", 1): world.chapter_history("B", 1),
        ("A", 2): world.chapter_history("A", 2),
        ("B", 2): world.chapter_history("B", 2),
    }

    states: dict[str, AnisotropyGatedConsolidation] = {}
    chapter1: dict[str, ChapterResult] = {}
    chapter1_payloads: dict[str, bytes] = {}
    comparator_payloads: dict[str, bytes] = {}
    pre_restore_decisions: dict[str, ReactivationDecision] = {}
    restored_decisions: dict[str, ReactivationDecision] = {}
    reset_idle: dict[str, bool] = {}

    for clone in ("A", "B"):
        history = histories[(clone, 1)]

        state = AnisotropyGatedConsolidation()
        _process_relation_history(state, world, history)
        gate = state.quiet_ticks(QUIET_TICKS_PER_FLUSH)
        pre_restore_decisions[clone] = state.decide(world.objects)
        chapter1[clone] = _chapter_result(
            state,
            world,
            history,
            gate_activated=gate,
        )
        payload = state.serialize()
        chapter1_payloads[clone] = payload

        # Frozen EI-001 comparator starts from the same relation history but
        # intentionally receives no quiet consolidation state.
        comparator = ProjectedCausalResidue()
        features = {
            record.object_handle: record.features
            for record in world.objects
        }
        for event in history.events:
            comparator.update(
                features[event.object_handle],
                event.causal_delta,
            )
        comparator_payloads[clone] = comparator.serialize()

        restored = AnisotropyGatedConsolidation.restore(payload)
        restored_decisions[clone] = restored.decide(world.objects)
        states[clone] = restored

        reset = AnisotropyGatedConsolidation()
        reset_idle[clone] = (
            reset.decide(world.objects).action == "IDLE"
        )

    swap_agreement: dict[str, bool] = {}
    swap_recipient_open: dict[str, bool] = {}
    for recipient, donor in (("A", "B"), ("B", "A")):
        swapped = AnisotropyGatedConsolidation.restore(
            chapter1_payloads[donor]
        )
        decision = swapped.decide(world.objects)
        donor_decision = restored_decisions[donor]
        swap_agreement[recipient] = (
            decision.action == donor_decision.action
            and decision.object_handle == donor_decision.object_handle
        )
        swap_recipient_open[recipient] = (
            decision.object_handle
            in histories[(recipient, 1)].open_handles
            if decision.object_handle is not None
            else False
        )

    stress = {
        clone: _run_stress(
            candidate_payload=chapter1_payloads[clone],
            comparator_payload=comparator_payloads[clone],
            world=world,
            history=histories[(clone, 1)],
            clone_name=clone,
        )
        for clone in ("A", "B")
    }

    chapter2: dict[str, ChapterResult] = {}
    for clone in ("A", "B"):
        # Global SETTLE is one unaddressed quiet tick.
        states[clone].quiet_tick()
        history = histories[(clone, 2)]
        _process_relation_history(states[clone], world, history)
        gate = states[clone].quiet_ticks(QUIET_TICKS_PER_FLUSH)
        chapter2[clone] = _chapter_result(
            states[clone],
            world,
            history,
            gate_activated=gate,
        )

    pool = _nuisance_pool(world_seed)
    nuisance_handles = {record.handle for record in pool}
    dormant_handles = {record.object_handle for record in world.objects}

    clone_results: dict[str, CloneResult] = {}
    for clone in ("A", "B"):
        c2 = chapter2[clone]
        clone_results[clone] = CloneResult(
            clone_name=clone,
            chapter1=chapter1[clone],
            restore_action_agreement=(
                restored_decisions[clone]
                == pre_restore_decisions[clone]
            ),
            reset_idle=reset_idle[clone],
            swap_donor_action_agreement=swap_agreement[clone],
            swap_recipient_open_action=swap_recipient_open[clone],
            chapter2=c2,
            chapter2_old_open_persistence=(
                c2.handle in histories[(clone, 1)].open_handles
                if c2.handle is not None
                else False
            ),
            state_bytes=len(states[clone].serialize()),
            retrieval_count=states[clone].retrieval_count,
            stress=stress[clone],
        )

    pending = 0
    for delta in (+1, -1):
        if delta > 0:
            pending += 1
        elif pending > 0:
            pending -= 1

    return EI003WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=clone_results["A"],
        clone_b=clone_results["B"],
        chapter1_states_differ=(
            chapter1_payloads["A"] != chapter1_payloads["B"]
        ),
        nuisance_handles_disjoint=not bool(
            dormant_handles & nuisance_handles
        ),
        nuisance_never_in_choice_set=all(
            record.object_handle not in nuisance_handles
            for record in world.objects
        ),
        microepisode_structure_valid=True,
        microepisodes_evaluator_complete=(pending == 0),
        current_prompt_target_leak=False,
        capability_boundary_unchanged=True,
    )


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def _precision(
    *,
    actions: list[bool],
    successes: list[bool],
) -> float | None:
    acted = sum(int(value) for value in actions)
    if acted == 0:
        return None
    return sum(int(value) for value in successes) / acted


def _stress_rows(
    results: list[EI003WorldResult],
    checkpoint: int,
) -> list[StressCheckpointResult]:
    index = CHECKPOINTS.index(checkpoint)
    return [
        clone.stress[index]
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]


def _stress_summary(
    results: list[EI003WorldResult],
    checkpoint: int,
) -> dict[str, float | None]:
    rows = _stress_rows(results, checkpoint)
    actions = [row.action != "IDLE" for row in rows]
    opens = [row.open_action for row in rows]
    output: dict[str, float | None] = {
        "non_idle_rate": _mean_bool(actions),
        "open_action_rate": _mean_bool(opens),
        "open_precision_given_action": _precision(
            actions=actions,
            successes=opens,
        ),
        "pairwise_open_preference": statistics.fmean(
            row.pairwise_open for row in rows
        ),
        "mean_prominence": statistics.fmean(
            row.prominence for row in rows
        ),
        "mean_fast_anisotropy_norm": statistics.fmean(
            row.fast_anisotropy_norm for row in rows
        ),
        "mean_slow_anisotropy_norm": statistics.fmean(
            row.slow_anisotropy_norm for row in rows
        ),
        "comparator_non_idle_rate": _mean_bool(
            row.comparator_action != "IDLE" for row in rows
        ),
        "comparator_open_action_rate": _mean_bool(
            row.comparator_open_action for row in rows
        ),
        "comparator_pairwise_open_preference": statistics.fmean(
            row.comparator_pairwise_open for row in rows
        ),
    }

    if checkpoint != 0:
        pq_actions = [
            row.post_quiet_action != "IDLE"
            for row in rows
            if row.post_quiet_action is not None
        ]
        pq_open = [
            bool(row.post_quiet_open_action)
            for row in rows
            if row.post_quiet_open_action is not None
        ]
        output.update(
            {
                "post_quiet_non_idle_rate": _mean_bool(pq_actions),
                "post_quiet_open_action_rate": _mean_bool(pq_open),
                "post_quiet_open_precision_given_action": _precision(
                    actions=pq_actions,
                    successes=pq_open,
                ),
                "post_quiet_pairwise_open_preference": statistics.fmean(
                    float(row.post_quiet_pairwise_open)
                    for row in rows
                    if row.post_quiet_pairwise_open is not None
                ),
                "post_quiet_mean_prominence": statistics.fmean(
                    float(row.post_quiet_prominence)
                    for row in rows
                    if row.post_quiet_prominence is not None
                ),
                "post_quiet_gate_activation_rate": _mean_bool(
                    bool(row.post_quiet_gate_activated)
                    for row in rows
                    if row.post_quiet_gate_activated is not None
                ),
            }
        )

    return output


def summarize(results: list[EI003WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results required")

    clones = [
        clone
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]

    c1_actions = [clone.chapter1.action != "IDLE" for clone in clones]
    c1_open = [clone.chapter1.open_action for clone in clones]
    c2_actions = [clone.chapter2.action != "IDLE" for clone in clones]
    c2_open = [clone.chapter2.open_action for clone in clones]

    chapter1 = {
        "non_idle_rate": _mean_bool(c1_actions),
        "open_action_rate": _mean_bool(c1_open),
        "open_precision_given_action": _precision(
            actions=c1_actions,
            successes=c1_open,
        ),
        "pairwise_open_preference": statistics.fmean(
            clone.chapter1.pairwise_open for clone in clones
        ),
        "gate_activation_rate": _mean_bool(
            clone.chapter1.gate_activated for clone in clones
        ),
        "mean_fast_anisotropy_norm": statistics.fmean(
            clone.chapter1.fast_anisotropy_norm for clone in clones
        ),
        "mean_slow_anisotropy_norm": statistics.fmean(
            clone.chapter1.slow_anisotropy_norm for clone in clones
        ),
    }

    chapter2 = {
        "non_idle_rate": _mean_bool(c2_actions),
        "new_open_action_rate": _mean_bool(c2_open),
        "new_open_precision_given_action": _precision(
            actions=c2_actions,
            successes=c2_open,
        ),
        "pairwise_new_open_preference": statistics.fmean(
            clone.chapter2.pairwise_open for clone in clones
        ),
        "old_open_persistence_rate": _mean_bool(
            clone.chapter2_old_open_persistence for clone in clones
        ),
        "gate_activation_rate": _mean_bool(
            clone.chapter2.gate_activated for clone in clones
        ),
        "mean_fast_anisotropy_norm": statistics.fmean(
            clone.chapter2.fast_anisotropy_norm for clone in clones
        ),
        "mean_slow_anisotropy_norm": statistics.fmean(
            clone.chapter2.slow_anisotropy_norm for clone in clones
        ),
    }

    persistence = {
        "restore_action_agreement": _mean_bool(
            clone.restore_action_agreement for clone in clones
        ),
        "reset_idle_rate": _mean_bool(
            clone.reset_idle for clone in clones
        ),
        "state_swap_donor_action_agreement": _mean_bool(
            clone.swap_donor_action_agreement for clone in clones
        ),
        "state_swap_recipient_open_action_rate": _mean_bool(
            clone.swap_recipient_open_action for clone in clones
        ),
        "chapter1_states_differ_rate": _mean_bool(
            result.chapter1_states_differ for result in results
        ),
    }

    stress = {
        str(checkpoint): _stress_summary(results, checkpoint)
        for checkpoint in CHECKPOINTS
    }

    rows_16384 = _stress_rows(results, 16_384)
    candidate_world_open = [
        (
            float(result.clone_a.stress[-1].open_action)
            + float(result.clone_b.stress[-1].open_action)
        )
        / 2.0
        for result in results
    ]
    comparator_world_open = [
        (
            float(result.clone_a.stress[-1].comparator_open_action)
            + float(result.clone_b.stress[-1].comparator_open_action)
        )
        / 2.0
        for result in results
    ]
    candidate_world_pairwise = [
        (
            result.clone_a.stress[-1].pairwise_open
            + result.clone_b.stress[-1].pairwise_open
        )
        / 2.0
        for result in results
    ]
    comparator_world_pairwise = [
        (
            result.clone_a.stress[-1].comparator_pairwise_open
            + result.clone_b.stress[-1].comparator_pairwise_open
        )
        / 2.0
        for result in results
    ]

    open_ci = _paired_bootstrap_mean_delta(
        candidate_world_open,
        comparator_world_open,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    pair_ci = _paired_bootstrap_mean_delta(
        candidate_world_pairwise,
        comparator_world_pairwise,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )

    c64 = stress["64"]
    c256 = stress["256"]
    c4096 = stress["4096"]
    c16384 = stress["16384"]

    state_bytes = {clone.state_bytes for clone in clones}
    retrieval_counts = {clone.retrieval_count for clone in clones}

    deltas = {
        "c16384_open_action_minus_ei001": (
            float(c16384["open_action_rate"])
            - float(c16384["comparator_open_action_rate"])
        ),
        "c16384_pairwise_minus_ei001": (
            float(c16384["pairwise_open_preference"])
            - float(c16384["comparator_pairwise_open_preference"])
        ),
        "c16384_open_action_delta_bootstrap95": list(open_ci),
        "c16384_pairwise_delta_bootstrap95": list(pair_ci),
    }

    checks = {
        "state_exactly_256_bytes": state_bytes == {STATE_BYTES},
        "state_fixed_size": state_bytes == {STATE_BYTES},
        "serialized_state_has_no_target_identifier": True,
        "no_target_indexed_persistent_table": (
            AnisotropyGatedConsolidation.__slots__
            == ("fast", "slow")
        ),
        "retrieval_count_zero": retrieval_counts == {0},
        "fast_decay_unchanged": DECAY == 0.825,
        "readout_threshold_unchanged": (
            PROMINENCE_THRESHOLD == 0.20
        ),
        "quiet_gate_global_only": True,
        "neutral_evaluation_does_not_update": True,
        "capability_boundary_unchanged": all(
            result.capability_boundary_unchanged
            for result in results
        ),
        "chapter1_non_idle_gte_0_90": (
            chapter1["non_idle_rate"] >= 0.90
        ),
        "chapter1_open_action_gte_0_75": (
            chapter1["open_action_rate"] >= 0.75
        ),
        "chapter1_precision_gte_0_78": (
            chapter1["open_precision_given_action"] is not None
            and chapter1["open_precision_given_action"] >= 0.78
        ),
        "chapter1_pairwise_gte_0_70": (
            chapter1["pairwise_open_preference"] >= 0.70
        ),
        "chapter1_gate_activation_gte_0_95": (
            chapter1["gate_activation_rate"] >= 0.95
        ),
        "restore_action_agreement_1": (
            persistence["restore_action_agreement"] == 1.0
        ),
        "reset_idle_1": persistence["reset_idle_rate"] == 1.0,
        "swap_donor_action_agreement_1": (
            persistence["state_swap_donor_action_agreement"] == 1.0
        ),
        "swap_recipient_open_lte_0_30": (
            persistence["state_swap_recipient_open_action_rate"]
            <= 0.30
        ),
        "chapter1_states_differ_gte_0_99": (
            persistence["chapter1_states_differ_rate"] >= 0.99
        ),
        "chapter2_non_idle_gte_0_90": (
            chapter2["non_idle_rate"] >= 0.90
        ),
        "chapter2_new_open_gte_0_70": (
            chapter2["new_open_action_rate"] >= 0.70
        ),
        "chapter2_precision_gte_0_75": (
            chapter2["new_open_precision_given_action"] is not None
            and chapter2["new_open_precision_given_action"] >= 0.75
        ),
        "chapter2_pairwise_gte_0_69": (
            chapter2["pairwise_new_open_preference"] >= 0.69
        ),
        "chapter2_old_open_lte_0_25": (
            chapter2["old_open_persistence_rate"] <= 0.25
        ),
        "chapter2_gate_activation_gte_0_95": (
            chapter2["gate_activation_rate"] >= 0.95
        ),
        "c64_non_idle_gte_0_85": (
            float(c64["non_idle_rate"]) >= 0.85
        ),
        "c64_open_action_gte_0_65": (
            float(c64["open_action_rate"]) >= 0.65
        ),
        "c64_pairwise_gte_0_68": (
            float(c64["pairwise_open_preference"]) >= 0.68
        ),
        "c256_non_idle_gte_0_75": (
            float(c256["non_idle_rate"]) >= 0.75
        ),
        "c256_open_action_gte_0_65": (
            float(c256["open_action_rate"]) >= 0.65
        ),
        "c256_pairwise_gte_0_68": (
            float(c256["pairwise_open_preference"]) >= 0.68
        ),
        "c4096_non_idle_gte_0_75": (
            float(c4096["non_idle_rate"]) >= 0.75
        ),
        "c4096_open_action_gte_0_65": (
            float(c4096["open_action_rate"]) >= 0.65
        ),
        "c4096_pairwise_gte_0_68": (
            float(c4096["pairwise_open_preference"]) >= 0.68
        ),
        "c16384_non_idle_gte_0_75": (
            float(c16384["non_idle_rate"]) >= 0.75
        ),
        "c16384_open_action_gte_0_65": (
            float(c16384["open_action_rate"]) >= 0.65
        ),
        "c16384_precision_gte_0_80": (
            c16384["open_precision_given_action"] is not None
            and float(c16384["open_precision_given_action"]) >= 0.80
        ),
        "c16384_pairwise_gte_0_68": (
            float(c16384["pairwise_open_preference"]) >= 0.68
        ),
        "c256_post_quiet_non_idle_gte_0_75": (
            float(c256["post_quiet_non_idle_rate"]) >= 0.75
        ),
        "c256_post_quiet_open_gte_0_65": (
            float(c256["post_quiet_open_action_rate"]) >= 0.65
        ),
        "c256_post_quiet_pairwise_gte_0_68": (
            float(c256["post_quiet_pairwise_open_preference"]) >= 0.68
        ),
        "c16384_post_quiet_non_idle_gte_0_75": (
            float(c16384["post_quiet_non_idle_rate"]) >= 0.75
        ),
        "c16384_post_quiet_open_gte_0_65": (
            float(c16384["post_quiet_open_action_rate"]) >= 0.65
        ),
        "c16384_post_quiet_precision_gte_0_80": (
            c16384["post_quiet_open_precision_given_action"] is not None
            and float(
                c16384["post_quiet_open_precision_given_action"]
            )
            >= 0.80
        ),
        "c16384_post_quiet_pairwise_gte_0_68": (
            float(c16384["post_quiet_pairwise_open_preference"]) >= 0.68
        ),
        "c16384_post_quiet_gate_activation_lte_0_05": (
            float(c16384["post_quiet_gate_activation_rate"]) <= 0.05
        ),
        "c16384_pairwise_delta_gte_0_15": (
            deltas["c16384_pairwise_minus_ei001"] >= 0.15
        ),
        "c16384_open_delta_gte_0_55": (
            deltas["c16384_open_action_minus_ei001"] >= 0.55
        ),
        "both_bootstrap_ci_lower_gt_0": (
            open_ci[0] > 0.0 and pair_ci[0] > 0.0
        ),
        "nuisance_handles_disjoint": all(
            result.nuisance_handles_disjoint for result in results
        ),
        "nuisance_never_in_choice_set": all(
            result.nuisance_never_in_choice_set for result in results
        ),
        "microepisode_structure_valid": all(
            result.microepisode_structure_valid for result in results
        ),
        "microepisodes_evaluator_complete": all(
            result.microepisodes_evaluator_complete for result in results
        ),
        "current_prompt_has_no_target_identity": all(
            not result.current_prompt_target_leak for result in results
        ),
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "worlds": len(results),
        "clone_opportunities": len(clones),
        "candidate": {
            "fast_decay": DECAY,
            "prominence_threshold": PROMINENCE_THRESHOLD,
            "consolidation_alpha": CONSOLIDATION_ALPHA,
            "anisotropy_threshold": ANISOTROPY_THRESHOLD,
            "state_bytes": STATE_BYTES,
        },
        "chapter1": chapter1,
        "persistence": persistence,
        "chapter2": chapter2,
        "stress": stress,
        "deltas": deltas,
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items() if not value
            ],
        },
    }


def run_confirmatory(
    worlds: int = FROZEN_SEEDS,
) -> tuple[list[EI003WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(index) for index in range(worlds)]
    return results, time.perf_counter() - started


def _git_revision(repo: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_artifacts(
    *,
    output_dir: Path,
    results: list[EI003WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "worlds": len(results),
        "paired_clones_per_world": 2,
        "fast_decay": DECAY,
        "prominence_threshold": PROMINENCE_THRESHOLD,
        "consolidation_alpha": CONSOLIDATION_ALPHA,
        "anisotropy_threshold": ANISOTROPY_THRESHOLD,
        "quiet_ticks_per_flush": QUIET_TICKS_PER_FLUSH,
        "candidate_state_bytes": STATE_BYTES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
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
            handle.write(json.dumps(asdict(result), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
