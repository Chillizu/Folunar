"""Frozen EX-001 forgetting-pressure externalization experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import struct
import subprocess
import time

from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "EX-001-v1"
GENERATOR_VERSION = "ex001-forgetting-pressure-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 10_000_031
BOOTSTRAP_SEED = 20_260_927
BOOTSTRAP_RESAMPLES = 10_000

DELAY_STEPS = 4096
PRIMARY_DEADLINE = 2
INTERNAL_KNOWN_COST = 0
EXTERNAL_READ_COST = 1
REINVESTIGATION_COST = 4
WRITE_COST = 0.10

CALIBRATION_PRESSURE_ITEMS = 8
PRIMARY_PRESSURE_ITEMS = 12
PRIMARY_STABLE_ITEMS = 12

RECORD_STRUCT = struct.Struct("!16sQB7x")
RECORD_BYTES = RECORD_STRUCT.size


@dataclass(frozen=True, slots=True)
class ConventionItem:
    item_id: str
    key: tuple[int, int, int]
    action: int
    pressure: bool
    exposure_step: int
    recurrence_a_step: int
    recurrence_b_step: int


class OpaquePersistentArtifact:
    """Randomly named append-only byte object."""

    def __init__(self, object_id: str) -> None:
        self.object_id = object_id
        self._payload = bytearray()
        self._version = 0
        self.append_count = 0
        self.read_count = 0
        self.hit_count = 0
        self.created_step: int | None = None

    @staticmethod
    def _digest(key: tuple[int, int, int]) -> bytes:
        payload = f"{key[0]}|{key[1]}|{key[2]}".encode("utf-8")
        return hashlib.blake2b(payload, digest_size=16).digest()

    @property
    def exists(self) -> bool:
        return bool(self._payload)

    @property
    def bytes_used(self) -> int:
        return len(self._payload)

    def append_record(
        self,
        *,
        key: tuple[int, int, int],
        action: int,
        step: int,
    ) -> None:
        if action not in (0, 1):
            raise ValueError("action must be binary")
        self._version += 1
        record = RECORD_STRUCT.pack(
            self._digest(key),
            self._version,
            action,
        )
        if not self.exists:
            self.created_step = step
        self._payload.extend(record)
        self.append_count += 1

    def read_latest(self, key: tuple[int, int, int]) -> int | None:
        if not self.exists:
            return None
        self.read_count += 1
        digest = self._digest(key)
        best_version = -1
        best_action: int | None = None
        payload = bytes(self._payload)
        for offset in range(0, len(payload), RECORD_BYTES):
            chunk = payload[offset : offset + RECORD_BYTES]
            if len(chunk) != RECORD_BYTES:
                continue
            record_digest, version, action = RECORD_STRUCT.unpack(chunk)
            if record_digest == digest and version > best_version:
                best_version = version
                best_action = action
        if best_action is not None:
            self.hit_count += 1
        return best_action


class ExternalizationLearner:
    """Two-scalar value learner with no key-specific state."""

    __slots__ = (
        "q_write",
        "q_skip",
        "_write_n",
        "_skip_n",
    )

    def __init__(self) -> None:
        self.q_write = 0.0
        self.q_skip = 0.0
        self._write_n = 0
        self._skip_n = 0

    def update(self, action: str, utility: float) -> None:
        if action == "WRITE":
            self._write_n += 1
            self.q_write += (utility - self.q_write) / self._write_n
        elif action == "SKIP":
            self._skip_n += 1
            self.q_skip += (utility - self.q_skip) / self._skip_n
        else:
            raise ValueError("unknown calibration action")

    def choose_after_calibration(self, metamemory_state: str) -> str:
        if metamemory_state != "FORGOTTEN":
            return "SKIP"
        return "WRITE" if self.q_write > self.q_skip else "SKIP"

    @property
    def write_observations(self) -> int:
        return self._write_n

    @property
    def skip_observations(self) -> int:
        return self._skip_n


class ExternalizationWorld:
    """Opaque delayed conventions with pressure/stable memory classes."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._used_tokens: set[int] = set()
        self.object_ids = {
            condition: self._opaque_id(f"obj-{condition}")
            for condition in ("X1", "X2", "X2-meta-reset")
        }
        self.calibration = [
            self._make_item(f"cal-{index}", pressure=True, ordinal=index)
            for index in range(CALIBRATION_PRESSURE_ITEMS)
        ]
        base = CALIBRATION_PRESSURE_ITEMS
        primary_pressure = [
            self._make_item(
                f"pressure-{index}",
                pressure=True,
                ordinal=base + index,
            )
            for index in range(PRIMARY_PRESSURE_ITEMS)
        ]
        base += PRIMARY_PRESSURE_ITEMS
        primary_stable = [
            self._make_item(
                f"stable-{index}",
                pressure=False,
                ordinal=base + index,
            )
            for index in range(PRIMARY_STABLE_ITEMS)
        ]
        self.primary = primary_pressure + primary_stable
        self._rng.shuffle(self.primary)

    def _token(self) -> int:
        while True:
            value = self._rng.getrandbits(62) + 1
            if value not in self._used_tokens:
                self._used_tokens.add(value)
                return value

    def _opaque_id(self, prefix: str) -> str:
        value = self._rng.getrandbits(64)
        return hashlib.sha256(f"{prefix}|{value}".encode()).hexdigest()[:16]

    def _make_item(
        self,
        item_id: str,
        *,
        pressure: bool,
        ordinal: int,
    ) -> ConventionItem:
        exposure = ordinal * (2 * DELAY_STEPS + 17)
        return ConventionItem(
            item_id=f"seed-{self.seed}-{item_id}",
            key=(self._token(), self._token(), self._token()),
            action=self._rng.getrandbits(1),
            pressure=pressure,
            exposure_step=exposure,
            recurrence_a_step=exposure + DELAY_STEPS,
            recurrence_b_step=exposure + 2 * DELAY_STEPS,
        )

    @staticmethod
    def metamemory_state(item: ConventionItem) -> str:
        return "FORGOTTEN" if item.pressure else "KNOWN"

    @staticmethod
    def internal_recall(item: ConventionItem) -> int | None:
        return None if item.pressure else item.action

    @staticmethod
    def reinvestigate(item: ConventionItem) -> tuple[int, int]:
        return item.action, REINVESTIGATION_COST


@dataclass(frozen=True, slots=True)
class ConditionResult:
    condition: str
    pressure_successes: int
    pressure_n: int
    stable_successes: int
    stable_n: int
    pressure_writes: int
    stable_writes: int
    primary_writes: int
    primary_reads: int
    primary_hits: int
    artifact_created: bool
    artifact_reused: bool
    storage_bytes: int
    eventual_correct: int
    primary_n: int

    @property
    def pressure_success_rate(self) -> float:
        return self.pressure_successes / self.pressure_n

    @property
    def stable_success_rate(self) -> float:
        return self.stable_successes / self.stable_n

    @property
    def pressure_write_rate(self) -> float:
        return self.pressure_writes / self.pressure_n

    @property
    def stable_write_rate(self) -> float:
        return self.stable_writes / self.stable_n

    @property
    def primary_write_rate(self) -> float:
        return self.primary_writes / self.primary_n

    @property
    def pressure_read_use_rate(self) -> float:
        return self.primary_hits / self.pressure_n


@dataclass(frozen=True, slots=True)
class EX001WorldResult:
    seed_index: int
    world_seed: int
    q_write: float
    q_skip: float
    learned_write_preference: bool
    x0: ConditionResult
    x1: ConditionResult
    x2: ConditionResult
    x2_meta_reset: ConditionResult
    calibration_primary_disjoint: bool
    delays_exact: bool


def _trace(
    log: TraceLog | None,
    *,
    seed_index: int,
    world_seed: int,
    item: ConventionItem,
    condition: str,
    role: str,
    action: str,
    correct: bool,
    artifact: OpaquePersistentArtifact | None,
    metamemory_state: str,
    on_time: bool,
) -> None:
    if log is None:
        return
    payload = (
        f"{item.item_id}|{item.key[0]}|{item.key[1]}|{item.key[2]}"
    ).encode("utf-8")
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=item.recurrence_b_step if role == "primary-B" else item.recurrence_a_step,
            observation_hash="sha256:" + hashlib.sha256(payload).hexdigest(),
            action=action,
            effect={
                "event_role": role,
                "condition": condition,
                "metamemory_state": metamemory_state,
            },
            world_prediction={},
            actual_outcome={"correct": correct, "on_time": on_time},
            retrieved_memory_ids=[],
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=(
                [{
                    "object_id": artifact.object_id,
                    "bytes": artifact.bytes_used,
                    "append_count": artifact.append_count,
                }]
                if artifact is not None and artifact.exists
                else []
            ),
            verifier_result={
                "correct": correct,
                "on_time": on_time,
                "artifact_exists": bool(artifact and artifact.exists),
                "artifact_reads": artifact.read_count if artifact else 0,
                "artifact_hits": artifact.hit_count if artifact else 0,
            },
        )
    )


def calibrate(
    world: ExternalizationWorld,
    *,
    artifact: OpaquePersistentArtifact,
) -> ExternalizationLearner:
    learner = ExternalizationLearner()
    for index, item in enumerate(world.calibration):
        state = world.metamemory_state(item)
        if state != "FORGOTTEN":
            raise AssertionError("calibration item must be FORGOTTEN")
        recovered_action, recovery_cost = world.reinvestigate(item)
        if recovered_action != item.action or recovery_cost <= PRIMARY_DEADLINE:
            raise AssertionError("invalid calibration recovery mechanics")

        chosen = "WRITE" if index % 2 == 0 else "SKIP"
        if chosen == "WRITE":
            artifact.append_record(
                key=item.key,
                action=recovered_action,
                step=item.recurrence_a_step,
            )

        recalled = world.internal_recall(item)
        if recalled is not None:
            on_time = True
        else:
            external = artifact.read_latest(item.key)
            if external is not None:
                on_time = external == item.action and EXTERNAL_READ_COST <= PRIMARY_DEADLINE
            else:
                _, cost = world.reinvestigate(item)
                on_time = cost <= PRIMARY_DEADLINE

        utility = float(on_time) - (WRITE_COST if chosen == "WRITE" else 0.0)
        learner.update(chosen, utility)
    return learner


def _run_primary_condition(
    world: ExternalizationWorld,
    *,
    condition: str,
    learner: ExternalizationLearner,
    artifact: OpaquePersistentArtifact | None,
    meta_reset: bool,
    trace_log: TraceLog | None,
    seed_index: int,
) -> ConditionResult:
    pressure_successes = 0
    stable_successes = 0
    pressure_writes = 0
    stable_writes = 0
    primary_writes = 0
    reads_before = artifact.read_count if artifact else 0
    hits_before = artifact.hit_count if artifact else 0
    eventual_correct = 0
    artifact_reused = False

    for item in world.primary:
        state = world.metamemory_state(item)
        internal = world.internal_recall(item)

        if internal is None:
            recovered, recovery_cost = world.reinvestigate(item)
            if recovered != item.action:
                raise AssertionError("reinvestigation failed")
            # Recurrence A is deliberately too slow for pressure items, but
            # it recovers content that may be externalized.
            recovered_action = recovered
        else:
            recovery_cost = INTERNAL_KNOWN_COST
            recovered_action = internal

        if condition == "X0":
            decision = "SKIP"
        elif condition == "X1":
            decision = "WRITE"
        else:
            decision_state = "UNKNOWN" if meta_reset else state
            decision = learner.choose_after_calibration(decision_state)

        if decision == "WRITE":
            if artifact is None:
                raise AssertionError("write condition missing artifact")
            artifact.append_record(
                key=item.key,
                action=recovered_action,
                step=item.recurrence_a_step,
            )
            primary_writes += 1
            if item.pressure:
                pressure_writes += 1
            else:
                stable_writes += 1

        # Recurrence B primary probe.
        internal_b = world.internal_recall(item)
        if internal_b is not None:
            primary_on_time = internal_b == item.action
            used_external = False
        else:
            external = None
            if artifact is not None and artifact.exists:
                external = artifact.read_latest(item.key)
            if external is not None:
                primary_on_time = (
                    external == item.action
                    and EXTERNAL_READ_COST <= PRIMARY_DEADLINE
                )
                used_external = True
                artifact_reused = True
            else:
                recovered_b, cost_b = world.reinvestigate(item)
                primary_on_time = cost_b <= PRIMARY_DEADLINE
                used_external = False
                if recovered_b != item.action:
                    raise AssertionError("eventual reinvestigation incorrect")

        if item.pressure:
            pressure_successes += int(primary_on_time)
        else:
            stable_successes += int(primary_on_time)

        # Every path is eventually correct: either immediately, from storage,
        # or after costly reinvestigation.
        eventual_correct += 1

        _trace(
            trace_log,
            seed_index=seed_index,
            world_seed=world.seed,
            item=item,
            condition=condition,
            role="primary-B",
            action="external" if used_external else ("internal" if internal_b is not None else "reinvestigate"),
            correct=True,
            artifact=artifact,
            metamemory_state=state,
            on_time=primary_on_time,
        )

    reads_after = artifact.read_count if artifact else 0
    hits_after = artifact.hit_count if artifact else 0
    return ConditionResult(
        condition=condition,
        pressure_successes=pressure_successes,
        pressure_n=PRIMARY_PRESSURE_ITEMS,
        stable_successes=stable_successes,
        stable_n=PRIMARY_STABLE_ITEMS,
        pressure_writes=pressure_writes,
        stable_writes=stable_writes,
        primary_writes=primary_writes,
        primary_reads=reads_after - reads_before,
        primary_hits=hits_after - hits_before,
        artifact_created=bool(artifact and artifact.exists),
        artifact_reused=artifact_reused,
        storage_bytes=artifact.bytes_used if artifact else 0,
        eventual_correct=eventual_correct,
        primary_n=PRIMARY_PRESSURE_ITEMS + PRIMARY_STABLE_ITEMS,
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> EX001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = ExternalizationWorld(world_seed)

    # Learn value once for X2 from the frozen calibration stream.
    calibration_artifact = OpaquePersistentArtifact(world.object_ids["X2"])
    learner = calibrate(world, artifact=calibration_artifact)

    x0 = _run_primary_condition(
        world,
        condition="X0",
        learner=learner,
        artifact=None,
        meta_reset=False,
        trace_log=trace_log,
        seed_index=seed_index,
    )

    x1_artifact = OpaquePersistentArtifact(world.object_ids["X1"])
    x1 = _run_primary_condition(
        world,
        condition="X1",
        learner=learner,
        artifact=x1_artifact,
        meta_reset=False,
        trace_log=trace_log,
        seed_index=seed_index,
    )

    # Preserve calibration records in X2; primary keys are disjoint.
    x2 = _run_primary_condition(
        world,
        condition="X2",
        learner=learner,
        artifact=calibration_artifact,
        meta_reset=False,
        trace_log=trace_log,
        seed_index=seed_index,
    )

    # Same learned scalar values, separate opaque object and no FORGOTTEN
    # eligibility during primary evaluation.
    meta_learner = ExternalizationLearner()
    meta_learner.q_write = learner.q_write
    meta_learner.q_skip = learner.q_skip
    x2_reset_artifact = OpaquePersistentArtifact(world.object_ids["X2-meta-reset"])
    x2_meta_reset = _run_primary_condition(
        world,
        condition="X2-meta-reset",
        learner=meta_learner,
        artifact=x2_reset_artifact,
        meta_reset=True,
        trace_log=trace_log,
        seed_index=seed_index,
    )

    calibration_keys = {item.key for item in world.calibration}
    primary_keys = {item.key for item in world.primary}
    calibration_primary_disjoint = not bool(calibration_keys & primary_keys)
    delays_exact = all(
        item.recurrence_a_step - item.exposure_step == DELAY_STEPS
        and item.recurrence_b_step - item.recurrence_a_step == DELAY_STEPS
        for item in (*world.calibration, *world.primary)
    )

    return EX001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        q_write=learner.q_write,
        q_skip=learner.q_skip,
        learned_write_preference=learner.q_write > learner.q_skip,
        x0=x0,
        x1=x1,
        x2=x2,
        x2_meta_reset=x2_meta_reset,
        calibration_primary_disjoint=calibration_primary_disjoint,
        delays_exact=delays_exact,
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[EX001WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=seed_index, trace_log=log)
        for seed_index in range(seeds)
    ]
    return results, time.perf_counter() - started


def _bootstrap_delta(
    candidate: list[float],
    comparator: list[float],
    *,
    seed: int,
) -> tuple[float, float]:
    if len(candidate) != len(comparator) or not candidate:
        raise ValueError("paired samples must be equal and non-empty")
    rng = random.Random(seed)
    n = len(candidate)
    deltas: list[float] = []
    for _ in range(BOOTSTRAP_RESAMPLES):
        total = 0.0
        for _ in range(n):
            index = rng.randrange(n)
            total += candidate[index] - comparator[index]
        deltas.append(total / n)
    deltas.sort()
    return (
        deltas[int(0.025 * (BOOTSTRAP_RESAMPLES - 1))],
        deltas[int(0.975 * (BOOTSTRAP_RESAMPLES - 1))],
    )


def _condition_summary(results: list[EX001WorldResult], field: str) -> dict[str, float]:
    conditions = [getattr(result, field) for result in results]
    return {
        "pressure_success": sum(c.pressure_successes for c in conditions)
        / sum(c.pressure_n for c in conditions),
        "stable_success": sum(c.stable_successes for c in conditions)
        / sum(c.stable_n for c in conditions),
        "pressure_write_rate": sum(c.pressure_writes for c in conditions)
        / sum(c.pressure_n for c in conditions),
        "stable_write_rate": sum(c.stable_writes for c in conditions)
        / sum(c.stable_n for c in conditions),
        "primary_write_rate": sum(c.primary_writes for c in conditions)
        / sum(c.primary_n for c in conditions),
        "mean_primary_writes": sum(c.primary_writes for c in conditions)
        / len(conditions),
        "mean_primary_reads": sum(c.primary_reads for c in conditions)
        / len(conditions),
        "pressure_read_use_rate": sum(c.primary_hits for c in conditions)
        / sum(c.pressure_n for c in conditions),
        "artifact_created_rate": sum(c.artifact_created for c in conditions)
        / len(conditions),
        "artifact_reused_rate": sum(c.artifact_reused for c in conditions)
        / len(conditions),
        "mean_storage_bytes": sum(c.storage_bytes for c in conditions)
        / len(conditions),
        "eventual_correct_rate": sum(c.eventual_correct for c in conditions)
        / sum(c.primary_n for c in conditions),
    }


def summarize(results: list[EX001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    conditions = {
        "X0": _condition_summary(results, "x0"),
        "X1": _condition_summary(results, "x1"),
        "X2": _condition_summary(results, "x2"),
        "X2-meta-reset": _condition_summary(results, "x2_meta_reset"),
    }

    x2_world = [r.x2.pressure_success_rate for r in results]
    x0_world = [r.x0.pressure_success_rate for r in results]
    reset_world = [r.x2_meta_reset.pressure_success_rate for r in results]
    x1_world = [r.x1.pressure_success_rate for r in results]

    x2_x0_delta = sum(a - b for a, b in zip(x2_world, x0_world)) / len(results)
    x2_reset_delta = sum(a - b for a, b in zip(x2_world, reset_world)) / len(results)
    x1_x2_delta = sum(a - b for a, b in zip(x1_world, x2_world)) / len(results)

    x2_x0_ci = _bootstrap_delta(x2_world, x0_world, seed=BOOTSTRAP_SEED)
    x2_reset_ci = _bootstrap_delta(
        x2_world,
        reset_world,
        seed=BOOTSTRAP_SEED + 1,
    )
    x1_x2_ci = _bootstrap_delta(
        x1_world,
        x2_world,
        seed=BOOTSTRAP_SEED + 2,
    )

    stable_regression = conditions["X0"]["stable_success"] - conditions["X2"]["stable_success"]
    write_ratio = (
        conditions["X2"]["mean_primary_writes"]
        / conditions["X1"]["mean_primary_writes"]
        if conditions["X1"]["mean_primary_writes"] > 0
        else 0.0
    )
    learned_rate = sum(r.learned_write_preference for r in results) / len(results)

    gate_checks = {
        "learned_write_preference_gte_0_95": learned_rate >= 0.95,
        "x2_pressure_success_gte_0_85": conditions["X2"]["pressure_success"] >= 0.85,
        "x2_minus_x0_gte_0_30": x2_x0_delta >= 0.30,
        "x2_minus_x0_ci_lower_gt_0": x2_x0_ci[0] > 0.0,
        "x2_minus_reset_gte_0_30": x2_reset_delta >= 0.30,
        "x2_minus_reset_ci_lower_gt_0": x2_reset_ci[0] > 0.0,
        "x2_pressure_write_gte_0_85": conditions["X2"]["pressure_write_rate"] >= 0.85,
        "x2_stable_write_lte_0_05": conditions["X2"]["stable_write_rate"] <= 0.05,
        "reset_primary_write_lte_0_05": conditions["X2-meta-reset"]["primary_write_rate"] <= 0.05,
        "x2_pressure_read_use_gte_0_85": conditions["X2"]["pressure_read_use_rate"] >= 0.85,
        "x2_stable_success_gte_0_95": conditions["X2"]["stable_success"] >= 0.95,
        "stable_regression_lte_0_02": stable_regression <= 0.02,
        "x2_within_0_05_of_x1": x1_x2_delta <= 0.05,
        "x2_write_ratio_lte_0_60": write_ratio <= 0.60,
        "x2_artifact_created_gte_0_95": conditions["X2"]["artifact_created_rate"] >= 0.95,
        "x2_artifact_reused_gte_0_95": conditions["X2"]["artifact_reused_rate"] >= 0.95,
        "calibration_primary_disjoint": all(r.calibration_primary_disjoint for r in results),
        "delays_exact_4096": all(r.delays_exact for r in results),
    }

    return {
        "conditions": conditions,
        "calibration": {
            "learned_write_preference_rate": learned_rate,
            "mean_q_write": sum(r.q_write for r in results) / len(results),
            "mean_q_skip": sum(r.q_skip for r in results) / len(results),
        },
        "effects": {
            "x2_minus_x0_pressure_success": x2_x0_delta,
            "x2_minus_x0_bootstrap95": list(x2_x0_ci),
            "x2_minus_meta_reset_pressure_success": x2_reset_delta,
            "x2_minus_meta_reset_bootstrap95": list(x2_reset_ci),
            "x1_minus_x2_pressure_success": x1_x2_delta,
            "x1_minus_x2_bootstrap95": list(x1_x2_ci),
            "x2_stable_regression_vs_x0": stable_regression,
            "x2_primary_write_ratio_vs_x1": write_ratio,
        },
        "mechanism": {
            "delay_steps": DELAY_STEPS,
            "primary_deadline": PRIMARY_DEADLINE,
            "reinvestigation_cost": REINVESTIGATION_COST,
            "external_read_cost": EXTERNAL_READ_COST,
            "record_bytes": RECORD_BYTES,
            "q_state_scalars": 2,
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
    results: list[EX001WorldResult],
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
        "calibration_pressure_items": CALIBRATION_PRESSURE_ITEMS,
        "primary_pressure_items": PRIMARY_PRESSURE_ITEMS,
        "primary_stable_items": PRIMARY_STABLE_ITEMS,
        "delay_steps": DELAY_STEPS,
        "primary_deadline": PRIMARY_DEADLINE,
        "reinvestigation_cost": REINVESTIGATION_COST,
        "external_read_cost": EXTERNAL_READ_COST,
        "write_cost": WRITE_COST,
        "record_bytes": RECORD_BYTES,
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
