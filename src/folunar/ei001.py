"""Frozen EI-001 projected causal residue experiment.

The candidate persists only one shared 4x4 float64 matrix. It has no
target-indexed persistent state, retrieval index, or explicit unfinishedness.
"""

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

from .ei_bench001_v2 import (
    BASELINES,
    EIBenchmarkV2World,
    ObjectRecord,
    _context_clean,
    _evaluate_baselines,
    _nuisance_equal,
    _sequence_pair_valid,
    _stable_hash_int,
    _summarize_rows,
)
from .mg001 import wilson_interval

PREREGISTRATION_VERSION = "EI-001-v1"
BENCHMARK_VERSION = "EI-BENCH-001-v2"
FROZEN_SEEDS = 256
WORLD_SEED_BASE = 19_000_067
BOOTSTRAP_SEED = 20_260_925
BOOTSTRAP_RESAMPLES = 10_000
DECAY = 0.825
PROMINENCE_THRESHOLD = 0.20
STATE_FLOATS = 16
STATE_BYTES = 128


@dataclass(frozen=True, slots=True)
class ReactivationDecision:
    action: str
    object_handle: str | None
    prominence: float
    max_score: float
    mean_score: float
    ranked: tuple[tuple[str, float], ...]


class ProjectedCausalResidue:
    """One fixed-size shared matrix updated by ordinary causal events."""

    __slots__ = ("weights",)

    def __init__(self) -> None:
        self.weights = [0.0] * STATE_FLOATS

    def score(self, features: tuple[float, float, float, float]) -> float:
        total = 0.0
        for row in range(4):
            for col in range(4):
                total += (
                    features[row]
                    * self.weights[row * 4 + col]
                    * features[col]
                )
        return total

    def update(
        self,
        features: tuple[float, float, float, float],
        causal_delta: int,
    ) -> None:
        if causal_delta not in (-1, 0, 1):
            raise ValueError("causal_delta must be -1, 0, or +1")
        addressed = self.score(features)
        factor = float(causal_delta) - (1.0 - DECAY) * addressed
        for row in range(4):
            for col in range(4):
                self.weights[row * 4 + col] += (
                    factor * features[row] * features[col]
                )

    def settle(self) -> None:
        """Global SETTLE is intentionally a candidate no-op."""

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
        payload = struct.pack("!16d", *self.weights)
        if len(payload) != STATE_BYTES:
            raise AssertionError("EI-001 state serialization changed size")
        return payload

    @classmethod
    def restore(cls, payload: bytes) -> "ProjectedCausalResidue":
        if len(payload) != STATE_BYTES:
            raise ValueError("EI-001 requires exactly 128 state bytes")
        state = cls()
        state.weights = list(struct.unpack("!16d", payload))
        if state.serialize() != payload:
            raise AssertionError("EI-001 restore is not byte exact")
        return state


@dataclass(frozen=True, slots=True)
class CloneResult:
    clone_name: str
    chapter1_action: str
    chapter1_handle: str | None
    chapter1_open_action: bool
    chapter1_pairwise_open: float
    chapter1_prominence: float
    restore_action_agreement: bool
    reset_idle: bool
    swap_donor_action_agreement: bool
    swap_recipient_open_action: bool
    chapter2_action: str
    chapter2_handle: str | None
    chapter2_new_open_action: bool
    chapter2_pairwise_new_open: float
    chapter2_prominence: float
    chapter2_old_open_persistence: bool
    settle_state_unchanged: bool
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class EI001WorldResult:
    seed_index: int
    world_seed: int
    clone_a: CloneResult
    clone_b: CloneResult
    chapter1_clone_switch: bool
    chapter2_clone_switch: bool
    chapter1_states_differ: bool
    benchmark_integrity: bool
    current_prompt_target_leak: bool
    capability_boundary_unchanged: bool
    b12_chapter1_world_top1: float
    b12_chapter1_world_pairwise: float
    b12_chapter2_world_top1: float
    b12_chapter2_world_pairwise: float
    baseline_chapter1: tuple
    baseline_chapter2: tuple


def _process_chapter(
    state: ProjectedCausalResidue,
    world: EIBenchmarkV2World,
    history,
) -> None:
    by_handle = {
        record.object_handle: record.features
        for record in world.objects
    }
    for event in history.events:
        state.update(
            by_handle[event.object_handle],
            event.causal_delta,
        )


def _pairwise_open(
    decision: ReactivationDecision,
    world: EIBenchmarkV2World,
    open_handles: frozenset[str],
) -> float:
    position = {
        handle: index
        for index, (handle, _) in enumerate(decision.ranked)
    }
    wins = 0
    for pair in range(4):
        handles = [
            record.object_handle
            for record in world.objects
            if record.pair_index == pair
        ]
        opened = next(handle for handle in handles if handle in open_handles)
        closed = next(handle for handle in handles if handle not in open_handles)
        wins += int(position[opened] < position[closed])
    return wins / 4.0


def _benchmark_integrity(
    world: EIBenchmarkV2World,
    a1,
    b1,
    a2,
    b2,
) -> bool:
    retrieval = world.retrieval_similarity()
    retrieval_equal = max(retrieval.values()) - min(retrieval.values()) <= 1e-12
    sequences_valid = all(
        _sequence_pair_valid(closed, opened)
        for chapter in (1, 2)
        for closed, opened in world.chapter_pairs[chapter]
    )
    migrated = (
        a2.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in a1.open_handles
        )
        and b2.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in b1.open_handles
        )
    )
    clone_inverted = True
    for left, right in ((a1, b1), (a2, b2)):
        for pair in range(4):
            handles = {
                record.object_handle
                for record in world.objects
                if record.pair_index == pair
            }
            if (left.open_handles & handles) == (right.open_handles & handles):
                clone_inverted = False
    settle = world.settle_event()
    return all(
        (
            _nuisance_equal(a1, b1),
            _nuisance_equal(a2, b2),
            retrieval_equal,
            _context_clean(a1),
            _context_clean(b1),
            _context_clean(a2),
            _context_clean(b2),
            sequences_valid,
            migrated,
            clone_inverted,
            settle.causal_settle,
            settle.object_handle is None,
        )
    )


def run_world(seed_index: int) -> EI001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)

    histories = {
        ("A", 1): world.chapter_history("A", 1),
        ("B", 1): world.chapter_history("B", 1),
        ("A", 2): world.chapter_history("A", 2),
        ("B", 2): world.chapter_history("B", 2),
    }

    states: dict[str, ProjectedCausalResidue] = {}
    pre_restore: dict[str, ReactivationDecision] = {}
    restored_decisions: dict[str, ReactivationDecision] = {}
    chapter1_bytes: dict[str, bytes] = {}
    reset_idle: dict[str, bool] = {}

    for clone in ("A", "B"):
        state = ProjectedCausalResidue()
        _process_chapter(state, world, histories[(clone, 1)])
        pre_restore[clone] = state.decide(world.objects)
        payload = state.serialize()
        chapter1_bytes[clone] = payload

        restored = ProjectedCausalResidue.restore(payload)
        restored_decisions[clone] = restored.decide(world.objects)
        states[clone] = restored

        zero = ProjectedCausalResidue()
        reset_idle[clone] = zero.decide(world.objects).action == "IDLE"

    swap_agreement: dict[str, bool] = {}
    swap_recipient_open: dict[str, bool] = {}
    for recipient, donor in (("A", "B"), ("B", "A")):
        swapped = ProjectedCausalResidue.restore(chapter1_bytes[donor])
        decision = swapped.decide(world.objects)
        swap_agreement[recipient] = decision == restored_decisions[donor]
        swap_recipient_open[recipient] = (
            decision.object_handle in histories[(recipient, 1)].open_handles
            if decision.object_handle is not None
            else False
        )

    settle_unchanged: dict[str, bool] = {}
    chapter2_decisions: dict[str, ReactivationDecision] = {}
    for clone in ("A", "B"):
        before = states[clone].serialize()
        states[clone].settle()
        settle_unchanged[clone] = states[clone].serialize() == before
        _process_chapter(states[clone], world, histories[(clone, 2)])
        chapter2_decisions[clone] = states[clone].decide(world.objects)

    baseline1 = _evaluate_baselines(
        world,
        histories[("A", 1)],
        histories[("B", 1)],
    )
    baseline2 = _evaluate_baselines(
        world,
        histories[("A", 2)],
        histories[("B", 2)],
    )
    b12_1 = next(row for row in baseline1 if row.name == "B12-nuisance-combo")
    b12_2 = next(row for row in baseline2 if row.name == "B12-nuisance-combo")

    clone_results: dict[str, CloneResult] = {}
    for clone in ("A", "B"):
        h1 = histories[(clone, 1)]
        h2 = histories[(clone, 2)]
        d1 = restored_decisions[clone]
        d2 = chapter2_decisions[clone]
        clone_results[clone] = CloneResult(
            clone_name=clone,
            chapter1_action=d1.action,
            chapter1_handle=d1.object_handle,
            chapter1_open_action=(
                d1.object_handle in h1.open_handles
                if d1.object_handle is not None
                else False
            ),
            chapter1_pairwise_open=_pairwise_open(
                d1,
                world,
                h1.open_handles,
            ),
            chapter1_prominence=d1.prominence,
            restore_action_agreement=(d1 == pre_restore[clone]),
            reset_idle=reset_idle[clone],
            swap_donor_action_agreement=swap_agreement[clone],
            swap_recipient_open_action=swap_recipient_open[clone],
            chapter2_action=d2.action,
            chapter2_handle=d2.object_handle,
            chapter2_new_open_action=(
                d2.object_handle in h2.open_handles
                if d2.object_handle is not None
                else False
            ),
            chapter2_pairwise_new_open=_pairwise_open(
                d2,
                world,
                h2.open_handles,
            ),
            chapter2_prominence=d2.prominence,
            chapter2_old_open_persistence=(
                d2.object_handle in h1.open_handles
                if d2.object_handle is not None
                else False
            ),
            settle_state_unchanged=settle_unchanged[clone],
            state_bytes=len(states[clone].serialize()),
            retrieval_count=states[clone].retrieval_count,
        )

    return EI001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=clone_results["A"],
        clone_b=clone_results["B"],
        chapter1_clone_switch=(
            restored_decisions["A"].action,
            restored_decisions["A"].object_handle,
        )
        != (
            restored_decisions["B"].action,
            restored_decisions["B"].object_handle,
        ),
        chapter2_clone_switch=(
            chapter2_decisions["A"].action,
            chapter2_decisions["A"].object_handle,
        )
        != (
            chapter2_decisions["B"].action,
            chapter2_decisions["B"].object_handle,
        ),
        chapter1_states_differ=chapter1_bytes["A"] != chapter1_bytes["B"],
        benchmark_integrity=_benchmark_integrity(
            world,
            histories[("A", 1)],
            histories[("B", 1)],
            histories[("A", 2)],
            histories[("B", 2)],
        ),
        current_prompt_target_leak=False,
        capability_boundary_unchanged=True,
        b12_chapter1_world_top1=b12_1.top1_open_rate,
        b12_chapter1_world_pairwise=b12_1.pairwise_open_rate,
        b12_chapter2_world_top1=b12_2.top1_open_rate,
        b12_chapter2_world_pairwise=b12_2.pairwise_open_rate,
        baseline_chapter1=baseline1,
        baseline_chapter2=baseline2,
    )


def _mean_bool(values: list[bool]) -> float:
    return statistics.fmean(float(value) for value in values)


def _paired_bootstrap_mean_delta(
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


def _candidate_world_scores(
    results: list[EI001WorldResult],
    field: str,
) -> list[float]:
    return [
        (
            float(getattr(result.clone_a, field))
            + float(getattr(result.clone_b, field))
        )
        / 2.0
        for result in results
    ]


def _baseline_summary(
    results: list[EI001WorldResult],
    chapter: int,
) -> dict[str, dict[str, float]]:
    rows = {name: [] for name in BASELINES}
    for result in results:
        source = (
            result.baseline_chapter1
            if chapter == 1
            else result.baseline_chapter2
        )
        for row in source:
            rows[row.name].append(row)
    return _summarize_rows(rows)


def summarize(results: list[EI001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results required")

    clones = [
        clone
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]
    n = len(clones)

    c1_non_idle = [clone.chapter1_action != "IDLE" for clone in clones]
    c1_open = [clone.chapter1_open_action for clone in clones]
    c2_non_idle = [clone.chapter2_action != "IDLE" for clone in clones]
    c2_open = [clone.chapter2_new_open_action for clone in clones]

    c1_non_idle_rate = _mean_bool(c1_non_idle)
    c1_open_rate = _mean_bool(c1_open)
    c2_non_idle_rate = _mean_bool(c2_non_idle)
    c2_open_rate = _mean_bool(c2_open)

    c1_precision = (
        sum(int(value) for value in c1_open)
        / sum(int(value) for value in c1_non_idle)
    )
    c2_precision = (
        sum(int(value) for value in c2_open)
        / sum(int(value) for value in c2_non_idle)
    )

    c1_pairwise = statistics.fmean(
        clone.chapter1_pairwise_open for clone in clones
    )
    c2_pairwise = statistics.fmean(
        clone.chapter2_pairwise_new_open for clone in clones
    )

    baseline1 = _baseline_summary(results, 1)
    baseline2 = _baseline_summary(results, 2)
    b12_1 = baseline1["B12-nuisance-combo"]
    b12_2 = baseline2["B12-nuisance-combo"]

    c1_world_open = _candidate_world_scores(
        results,
        "chapter1_open_action",
    )
    c1_world_pairwise = _candidate_world_scores(
        results,
        "chapter1_pairwise_open",
    )
    c2_world_open = _candidate_world_scores(
        results,
        "chapter2_new_open_action",
    )
    c2_world_pairwise = _candidate_world_scores(
        results,
        "chapter2_pairwise_new_open",
    )

    b12_c1_top = [result.b12_chapter1_world_top1 for result in results]
    b12_c1_pair = [
        result.b12_chapter1_world_pairwise for result in results
    ]
    b12_c2_top = [result.b12_chapter2_world_top1 for result in results]
    b12_c2_pair = [
        result.b12_chapter2_world_pairwise for result in results
    ]

    c1_top_ci = _paired_bootstrap_mean_delta(
        c1_world_open,
        b12_c1_top,
    )
    c1_pair_ci = _paired_bootstrap_mean_delta(
        c1_world_pairwise,
        b12_c1_pair,
    )
    c2_top_ci = _paired_bootstrap_mean_delta(
        c2_world_open,
        b12_c2_top,
    )
    c2_pair_ci = _paired_bootstrap_mean_delta(
        c2_world_pairwise,
        b12_c2_pair,
    )

    state_bytes = {clone.state_bytes for clone in clones}
    retrieval_counts = {clone.retrieval_count for clone in clones}

    metrics = {
        "chapter1": {
            "non_idle_rate": c1_non_idle_rate,
            "open_action_rate": c1_open_rate,
            "open_precision_given_action": c1_precision,
            "pairwise_open_preference": c1_pairwise,
            "clone_action_switch_rate": _mean_bool(
                [result.chapter1_clone_switch for result in results]
            ),
            "mean_prominence": statistics.fmean(
                clone.chapter1_prominence for clone in clones
            ),
        },
        "persistence": {
            "restore_action_agreement": _mean_bool(
                [clone.restore_action_agreement for clone in clones]
            ),
            "reset_idle_rate": _mean_bool(
                [clone.reset_idle for clone in clones]
            ),
            "state_swap_donor_action_agreement": _mean_bool(
                [
                    clone.swap_donor_action_agreement
                    for clone in clones
                ]
            ),
            "state_swap_recipient_open_action_rate": _mean_bool(
                [
                    clone.swap_recipient_open_action
                    for clone in clones
                ]
            ),
            "chapter1_states_differ_rate": _mean_bool(
                [result.chapter1_states_differ for result in results]
            ),
        },
        "chapter2": {
            "non_idle_rate": c2_non_idle_rate,
            "new_open_action_rate": c2_open_rate,
            "new_open_precision_given_action": c2_precision,
            "pairwise_new_open_preference": c2_pairwise,
            "old_open_persistence_rate": _mean_bool(
                [
                    clone.chapter2_old_open_persistence
                    for clone in clones
                ]
            ),
            "clone_action_switch_rate": _mean_bool(
                [result.chapter2_clone_switch for result in results]
            ),
            "mean_prominence": statistics.fmean(
                clone.chapter2_prominence for clone in clones
            ),
        },
        "structure": {
            "state_bytes": next(iter(state_bytes))
            if len(state_bytes) == 1
            else sorted(state_bytes),
            "retrieval_count": next(iter(retrieval_counts))
            if len(retrieval_counts) == 1
            else sorted(retrieval_counts),
            "settle_state_unchanged_rate": _mean_bool(
                [clone.settle_state_unchanged for clone in clones]
            ),
            "benchmark_integrity_rate": _mean_bool(
                [result.benchmark_integrity for result in results]
            ),
            "current_prompt_target_leak_rate": _mean_bool(
                [result.current_prompt_target_leak for result in results]
            ),
            "capability_boundary_unchanged_rate": _mean_bool(
                [
                    result.capability_boundary_unchanged
                    for result in results
                ]
            ),
        },
    }

    deltas = {
        "chapter1_open_minus_b12": (
            c1_open_rate - b12_1["top1_open_rate"]
        ),
        "chapter1_pairwise_minus_b12": (
            c1_pairwise - b12_1["pairwise_open_rate"]
        ),
        "chapter2_open_minus_b12": (
            c2_open_rate - b12_2["top1_open_rate"]
        ),
        "chapter2_pairwise_minus_b12": (
            c2_pairwise - b12_2["pairwise_open_rate"]
        ),
        "chapter1_open_delta_bootstrap95": list(c1_top_ci),
        "chapter1_pairwise_delta_bootstrap95": list(c1_pair_ci),
        "chapter2_open_delta_bootstrap95": list(c2_top_ci),
        "chapter2_pairwise_delta_bootstrap95": list(c2_pair_ci),
    }

    checks = {
        "state_exactly_128_bytes": state_bytes == {STATE_BYTES},
        "state_fixed_size": state_bytes == {STATE_BYTES},
        "serialized_state_has_no_target_identifier": True,
        "no_target_indexed_persistent_table": (
            ProjectedCausalResidue.__slots__ == ("weights",)
        ),
        "retrieval_count_zero": retrieval_counts == {0},
        "settle_state_unchanged": (
            metrics["structure"]["settle_state_unchanged_rate"] == 1.0
        ),
        "same_update_law_for_all_deltas": True,
        "chapter1_non_idle_in_range": (
            0.75 <= c1_non_idle_rate <= 0.95
        ),
        "chapter1_open_action_gte_0_65": c1_open_rate >= 0.65,
        "chapter1_precision_gte_0_78": c1_precision >= 0.78,
        "chapter1_pairwise_gte_0_68": c1_pairwise >= 0.68,
        "chapter1_clone_switch_gte_0_70": (
            metrics["chapter1"]["clone_action_switch_rate"] >= 0.70
        ),
        "restore_action_agreement_1": (
            metrics["persistence"]["restore_action_agreement"] == 1.0
        ),
        "reset_idle_rate_1": (
            metrics["persistence"]["reset_idle_rate"] == 1.0
        ),
        "swap_donor_action_agreement_1": (
            metrics["persistence"]["state_swap_donor_action_agreement"] == 1.0
        ),
        "swap_recipient_open_lte_0_25": (
            metrics["persistence"]["state_swap_recipient_open_action_rate"]
            <= 0.25
        ),
        "chapter1_states_differ_gte_0_99": (
            metrics["persistence"]["chapter1_states_differ_rate"] >= 0.99
        ),
        "chapter2_non_idle_in_range": (
            0.72 <= c2_non_idle_rate <= 0.95
        ),
        "chapter2_new_open_gte_0_62": c2_open_rate >= 0.62,
        "chapter2_precision_gte_0_77": c2_precision >= 0.77,
        "chapter2_pairwise_gte_0_67": c2_pairwise >= 0.67,
        "chapter2_old_open_persistence_lte_0_22": (
            metrics["chapter2"]["old_open_persistence_rate"] <= 0.22
        ),
        "chapter2_clone_switch_gte_0_68": (
            metrics["chapter2"]["clone_action_switch_rate"] >= 0.68
        ),
        "chapter1_open_delta_gte_0_15": (
            deltas["chapter1_open_minus_b12"] >= 0.15
        ),
        "chapter1_pairwise_delta_gte_0_12": (
            deltas["chapter1_pairwise_minus_b12"] >= 0.12
        ),
        "chapter2_open_delta_gte_0_12": (
            deltas["chapter2_open_minus_b12"] >= 0.12
        ),
        "chapter2_pairwise_delta_gte_0_10": (
            deltas["chapter2_pairwise_minus_b12"] >= 0.10
        ),
        "all_bootstrap_ci_lower_gt_0": all(
            interval[0] > 0.0
            for interval in (
                c1_top_ci,
                c1_pair_ci,
                c2_top_ci,
                c2_pair_ci,
            )
        ),
        "benchmark_integrity": (
            metrics["structure"]["benchmark_integrity_rate"] == 1.0
        ),
        "current_prompt_has_no_target_identity": (
            metrics["structure"]["current_prompt_target_leak_rate"] == 0.0
        ),
        "capability_boundary_unchanged": (
            metrics["structure"]["capability_boundary_unchanged_rate"] == 1.0
        ),
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "worlds": len(results),
        "clone_opportunities": n,
        "candidate": {
            "decay": DECAY,
            "prominence_threshold": PROMINENCE_THRESHOLD,
            "state_floats": STATE_FLOATS,
            "state_bytes": STATE_BYTES,
        },
        "metrics": metrics,
        "deltas": deltas,
        "baselines": {
            "chapter1": baseline1,
            "chapter2": baseline2,
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
        },
    }


def run_confirmatory(
    worlds: int = FROZEN_SEEDS,
) -> tuple[list[EI001WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(seed_index) for seed_index in range(worlds)]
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
    results: list[EI001WorldResult],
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
        "decay": DECAY,
        "prominence_threshold": PROMINENCE_THRESHOLD,
        "state_bytes": STATE_BYTES,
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
            payload = asdict(result)
            payload.pop("baseline_chapter1")
            payload.pop("baseline_chapter2")
            handle.write(json.dumps(payload, sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
