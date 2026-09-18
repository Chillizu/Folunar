"""Frozen PG-006 plasticity closure experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import struct
import subprocess
import time
from typing import Iterable

from .mg001 import wilson_interval
from .pg003 import (
    ACTIVE_CONTEXT_CAPACITY,
    CONTEXT_FLUSH_COUNT,
    DECAY,
    SharedExperience,
    SharedFastMatrix,
    SharedObservation,
    SharedVerification,
)
from .pg005 import ErrorGatedProjectedFastMatrix
from .plasticity import BoundedContextTracker
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-006-v1"
GENERATOR_VERSION = "pg006-bilinear-transfer-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 7_000_019
BOOTSTRAP_SEED = 20_260_924
BOOTSTRAP_RESAMPLES = 10_000
GRID_SIZE = 16
TRAIN_PER_CONTEXT = 5
EVAL_PER_CONTEXT = GRID_SIZE
CONTEXTS = ("A", "B", "C")
TRAIN_CONTEXTS = ("A", "B")

SQRT_HALF = 1.0 / math.sqrt(2.0)
CONTEXT_CUES: dict[str, tuple[float, float]] = {
    "A": (1.0, 0.0),
    "B": (0.0, 1.0),
    "C": (SQRT_HALF, SQRT_HALF),
}


def _unit(angle: float) -> tuple[float, float]:
    return (math.cos(angle), math.sin(angle))


E0_FEATURE_GRID: tuple[tuple[float, float], ...] = tuple(
    _unit(2.0 * math.pi * index / GRID_SIZE) for index in range(GRID_SIZE)
)
E1_FEATURE_GRID: tuple[tuple[float, float], ...] = tuple(
    _unit(2.0 * math.pi * (index + 0.5) / GRID_SIZE)
    for index in range(GRID_SIZE)
)


def _rounded_feature(value: tuple[float, float]) -> tuple[float, float]:
    return (round(value[0], 12), round(value[1], 12))


def feature_grids_overlap() -> bool:
    e0 = {_rounded_feature(value) for value in E0_FEATURE_GRID}
    e1 = {_rounded_feature(value) for value in E1_FEATURE_GRID}
    return bool(e0 & e1)


def _fallback_index(observation: SharedObservation) -> int:
    # Keep the exact visible-surface fallback semantics inherited by zero S3.
    return SharedFastMatrix().decide_index(observation)


class BilinearTransferWorld:
    """Shared hidden bilinear relation with disjoint E0/E1 observation grids."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        hidden_rng = random.Random(seed ^ 0xA6B4_31D2)
        angle = hidden_rng.random() * 2.0 * math.pi
        reflection = -1.0 if hidden_rng.getrandbits(1) else 1.0
        ca, sa = math.cos(angle), math.sin(angle)
        # Rotation followed by an optional reflection. Always orthogonal.
        self.hidden_matrix = (
            ca,
            -reflection * sa,
            sa,
            reflection * ca,
        )

        self._rngs = {
            "E0": random.Random(seed ^ 0xE001_5A17),
            "E1": random.Random(seed ^ 0xE101_9C2B),
        }
        self._counters = {"E0": 0, "E1": 0}
        self._context_tokens = {
            env: {
                context: self._token(env, f"c{context.lower()}")
                for context in CONTEXTS
            }
            for env in ("E0", "E1")
        }

        self._train_indices: dict[str, tuple[int, ...]] = {}
        for context in TRAIN_CONTEXTS:
            indices = list(range(GRID_SIZE))
            self._rngs["E0"].shuffle(indices)
            self._train_indices[context] = tuple(indices[:TRAIN_PER_CONTEXT])

    def _token(self, env: str, prefix: str) -> str:
        return f"{env.lower()}-{prefix}-{self._rngs[env].getrandbits(48):012x}"

    @property
    def train_indices(self) -> dict[str, tuple[int, ...]]:
        return dict(self._train_indices)

    def context_cue(self, context_name: str) -> tuple[float, float]:
        return CONTEXT_CUES[context_name]

    def feature(self, env: str, grid_index: int) -> tuple[float, float]:
        grid = E0_FEATURE_GRID if env == "E0" else E1_FEATURE_GRID
        return grid[grid_index]

    def sample(
        self,
        env: str,
        context_name: str,
        grid_index: int,
        role: str,
    ) -> SharedObservation:
        if env not in ("E0", "E1"):
            raise ValueError("env must be E0 or E1")
        if context_name not in CONTEXTS:
            raise ValueError("unknown context")
        if not 0 <= grid_index < GRID_SIZE:
            raise ValueError("grid_index out of range")

        counter = self._counters[env]
        self._counters[env] += 1
        return SharedObservation(
            sample_id=f"{env.lower()}-{self.seed}-{role}-{counter:05d}",
            context_name=context_name,
            context_token=self._context_tokens[env][context_name],
            context_cue=CONTEXT_CUES[context_name],
            features=self.feature(env, grid_index),
            options=(
                "--" + self._token(env, "a"),
                "--" + self._token(env, "b"),
            ),
            surface_token=self._token(env, "x"),
        )

    def training_observations(self) -> list[SharedObservation]:
        observations: list[SharedObservation] = []
        for index in range(TRAIN_PER_CONTEXT):
            for context in TRAIN_CONTEXTS:
                observations.append(
                    self.sample(
                        "E0",
                        context,
                        self._train_indices[context][index],
                        f"adapt-{index}-{context}",
                    )
                )
        return observations

    def transfer_observations(self) -> dict[str, list[SharedObservation]]:
        return {
            context: [
                self.sample("E1", context, index, f"transfer-{context}-{index}")
                for index in range(GRID_SIZE)
            ]
            for context in CONTEXTS
        }

    def distractor_observation(self, index: int) -> SharedObservation:
        context = TRAIN_CONTEXTS[index % len(TRAIN_CONTEXTS)]
        return self.sample(
            "E0",
            context,
            index % GRID_SIZE,
            f"flush-{index}",
        )

    def correct_index(self, observation: SharedObservation) -> int:
        c0, c1 = observation.context_cue
        x0, x1 = observation.features
        m00, m01, m10, m11 = self.hidden_matrix
        score = c0 * (m00 * x0 + m01 * x1) + c1 * (m10 * x0 + m11 * x1)
        return 1 if score >= 0.0 else 0

    def label(self, observation: SharedObservation) -> SharedExperience:
        return SharedExperience(
            observation=observation,
            correct_index=self.correct_index(observation),
        )

    def verify(
        self,
        observation: SharedObservation,
        action: str,
    ) -> SharedVerification:
        try:
            chosen_index = observation.options.index(action)
        except ValueError:
            chosen_index = -1
        correct_index = self.correct_index(observation)
        return SharedVerification(
            correct=chosen_index == correct_index,
            correct_index=correct_index,
            chosen_index=chosen_index,
        )


class ExactContextDispositionCache:
    """Cache-like reference with separate additive dispositions for seen cues."""

    name = "K0"

    def __init__(self) -> None:
        self.slots: dict[tuple[float, float], list[float]] = {}

    def update(self, experience: SharedExperience) -> None:
        cue = experience.observation.context_cue
        slot = self.slots.setdefault(cue, [0.0, 0.0])
        sign = 1.0 if experience.correct_index == 1 else -1.0
        x0, x1 = experience.observation.features
        slot[0] += sign * x0
        slot[1] += sign * x1

    def decide_index(self, observation: SharedObservation) -> int:
        slot = self.slots.get(observation.context_cue)
        if slot is None:
            return _fallback_index(observation)
        x0, x1 = observation.features
        score = slot[0] * x0 + slot[1] * x1
        if score == 0.0:
            return _fallback_index(observation)
        return 1 if score >= 0.0 else 0

    def decide(self, observation: SharedObservation) -> str:
        return observation.options[self.decide_index(observation)]


def restore_s3(payload: bytes) -> ErrorGatedProjectedFastMatrix:
    """Restore the final S3 state into a fresh object without changing its law."""

    if len(payload) != 40:
        raise ValueError("PG-006 requires the frozen 40-byte S3 payload")
    w00, w01, w10, w11, update_count = struct.unpack("!4dQ", payload)
    state = ErrorGatedProjectedFastMatrix()
    state.weights = [w00, w01, w10, w11]
    state.update_count = update_count
    if state.serialize() != payload:
        raise AssertionError("S3 restore round-trip changed serialized state")
    return state


def _trace(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    step: int,
    role: str,
    condition: str,
    observation: SharedObservation,
    action: str,
    correct: bool,
    checkpoint: str,
    environment: str,
    update_magnitude: float | None = None,
    decay_applied: bool | None = None,
) -> None:
    if log is None:
        return
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=step,
            observation_hash=observation.observation_hash(),
            action=action,
            effect={
                "event_role": role,
                "context": observation.context_name,
                "environment": environment,
            },
            world_prediction={},
            actual_outcome={"correct": correct},
            retrieved_memory_ids=[],
            fast_state_checkpoint=checkpoint,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "correct": correct,
                "event_role": role,
                "condition": condition,
                "context": observation.context_name,
                "environment": environment,
                "update_magnitude": update_magnitude,
                "decay_applied": decay_applied,
                "active_context_budget": ACTIVE_CONTEXT_CAPACITY,
            },
        )
    )


def _results(
    world: BilinearTransferWorld,
    policy: object,
    observations: Iterable[SharedObservation],
) -> list[bool]:
    output: list[bool] = []
    decide = getattr(policy, "decide")
    for observation in observations:
        output.append(world.verify(observation, decide(observation)).correct)
    return output


@dataclass(frozen=True, slots=True)
class PG006WorldResult:
    seed_index: int
    world_seed: int
    z0_a_successes: int
    z0_b_successes: int
    z0_c_successes: int
    k0_a_successes: int
    k0_b_successes: int
    k0_c_successes: int
    s3_a_successes: int
    s3_b_successes: int
    s3_c_successes: int
    restored_a_successes: int
    restored_b_successes: int
    restored_c_successes: int
    restore_action_agreements: int
    restore_action_opportunities: int
    restore_payload_identical: bool
    adaptation_absent_from_context: bool
    feature_overlap: bool
    surface_overlap: bool
    c_adaptation_count: int
    s3_state_bytes: int
    s3_update_count: int
    s3_retrieval_count: int
    s3_error_triggers: int

    @property
    def z0_c_rate(self) -> float:
        return self.z0_c_successes / EVAL_PER_CONTEXT

    @property
    def k0_c_rate(self) -> float:
        return self.k0_c_successes / EVAL_PER_CONTEXT

    @property
    def s3_c_rate(self) -> float:
        return self.s3_c_successes / EVAL_PER_CONTEXT


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> PG006WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = BilinearTransferWorld(world_seed)
    s3 = ErrorGatedProjectedFastMatrix()
    z0 = ErrorGatedProjectedFastMatrix()
    k0 = ExactContextDispositionCache()
    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    adaptation_ids: set[str] = set()
    adaptation_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    adaptation_features: set[tuple[float, float]] = set()
    c_adaptation_count = 0
    s3_error_triggers = 0
    step = 0

    for observation in world.training_observations():
        if observation.context_name == "C":
            c_adaptation_count += 1
        experience = world.label(observation)
        adaptation_ids.add(observation.sample_id)
        adaptation_surfaces.add(observation.surface_tuple)
        adaptation_features.add(_rounded_feature(observation.features))
        tracker.observe(observation.sample_id)

        action = s3.decide(observation)
        correct = world.verify(observation, action).correct
        error = not correct
        if error:
            s3_error_triggers += 1
        magnitude = s3.update(experience)
        k0.update(experience)
        _trace(
            trace_log,
            world_seed=world_seed,
            seed_index=seed_index,
            step=step,
            role="e0-adaptation",
            condition="S3",
            observation=observation,
            action=action,
            correct=correct,
            checkpoint=s3.checkpoint_id(),
            environment="E0",
            update_magnitude=magnitude,
            decay_applied=error,
        )
        step += 1

    for flush_index in range(CONTEXT_FLUSH_COUNT):
        distractor = world.distractor_observation(flush_index)
        tracker.observe(distractor.sample_id)
        step += 1

    adaptation_absent = not tracker.contains_any(adaptation_ids)
    if not adaptation_absent:
        raise AssertionError("PG-006 adaptation IDs leaked into active context")

    payload = s3.serialize()
    restored = restore_s3(payload)
    restore_payload_identical = restored.serialize() == payload

    probes = world.transfer_observations()
    evaluation_surfaces = {
        observation.surface_tuple
        for context in CONTEXTS
        for observation in probes[context]
    }
    evaluation_features = {
        _rounded_feature(observation.features)
        for context in CONTEXTS
        for observation in probes[context]
    }
    surface_overlap = bool(adaptation_surfaces & evaluation_surfaces)
    feature_overlap = bool(adaptation_features & evaluation_features)
    if surface_overlap:
        raise AssertionError("PG-006 E0/E1 surface overlap")
    if feature_overlap:
        raise AssertionError("PG-006 E0/E1 feature overlap")

    vectors: dict[str, dict[str, list[bool]]] = {
        "Z0": {},
        "K0": {},
        "S3": {},
        "R3": {},
    }
    for context in CONTEXTS:
        vectors["Z0"][context] = _results(world, z0, probes[context])
        vectors["K0"][context] = _results(world, k0, probes[context])
        vectors["S3"][context] = _results(world, s3, probes[context])
        vectors["R3"][context] = _results(world, restored, probes[context])

    restore_agreements = 0
    restore_opportunities = 0
    for context in CONTEXTS:
        for observation, s3_correct, restored_correct in zip(
            probes[context],
            vectors["S3"][context],
            vectors["R3"][context],
        ):
            s3_action = s3.decide(observation)
            restored_action = restored.decide(observation)
            restore_agreements += int(s3_action == restored_action)
            restore_opportunities += 1
            _trace(
                trace_log,
                world_seed=world_seed,
                seed_index=seed_index,
                step=step,
                role="e1-transfer-primary",
                condition="S3",
                observation=observation,
                action=s3_action,
                correct=s3_correct,
                checkpoint=s3.checkpoint_id(),
                environment="E1",
            )
            step += 1
            if s3_correct != restored_correct:
                raise AssertionError("restored S3 correctness diverged")

    def count(condition: str, context: str) -> int:
        return sum(vectors[condition][context])

    return PG006WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        z0_a_successes=count("Z0", "A"),
        z0_b_successes=count("Z0", "B"),
        z0_c_successes=count("Z0", "C"),
        k0_a_successes=count("K0", "A"),
        k0_b_successes=count("K0", "B"),
        k0_c_successes=count("K0", "C"),
        s3_a_successes=count("S3", "A"),
        s3_b_successes=count("S3", "B"),
        s3_c_successes=count("S3", "C"),
        restored_a_successes=count("R3", "A"),
        restored_b_successes=count("R3", "B"),
        restored_c_successes=count("R3", "C"),
        restore_action_agreements=restore_agreements,
        restore_action_opportunities=restore_opportunities,
        restore_payload_identical=restore_payload_identical,
        adaptation_absent_from_context=adaptation_absent,
        feature_overlap=feature_overlap,
        surface_overlap=surface_overlap,
        c_adaptation_count=c_adaptation_count,
        s3_state_bytes=len(payload),
        s3_update_count=s3.update_count,
        s3_retrieval_count=0,
        s3_error_triggers=s3_error_triggers,
    )


def paired_bootstrap_rate_delta(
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


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PG006WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=seed_index, trace_log=log)
        for seed_index in range(seeds)
    ]
    return results, time.perf_counter() - started


def _pooled_rate(
    results: list[PG006WorldResult],
    field: str,
) -> dict[str, object]:
    successes = sum(getattr(result, field) for result in results)
    n = len(results) * EVAL_PER_CONTEXT
    return {
        "successes": successes,
        "n": n,
        "rate": successes / n,
        "wilson95_secondary": list(wilson_interval(successes, n)),
    }


def summarize(results: list[PG006WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    rates = {
        "Z0-A": _pooled_rate(results, "z0_a_successes"),
        "Z0-B": _pooled_rate(results, "z0_b_successes"),
        "Z0-C": _pooled_rate(results, "z0_c_successes"),
        "K0-A": _pooled_rate(results, "k0_a_successes"),
        "K0-B": _pooled_rate(results, "k0_b_successes"),
        "K0-C": _pooled_rate(results, "k0_c_successes"),
        "S3-A": _pooled_rate(results, "s3_a_successes"),
        "S3-B": _pooled_rate(results, "s3_b_successes"),
        "S3-C": _pooled_rate(results, "s3_c_successes"),
        "R3-A": _pooled_rate(results, "restored_a_successes"),
        "R3-B": _pooled_rate(results, "restored_b_successes"),
        "R3-C": _pooled_rate(results, "restored_c_successes"),
    }

    s3_c_world = [result.s3_c_rate for result in results]
    z0_c_world = [result.z0_c_rate for result in results]
    k0_c_world = [result.k0_c_rate for result in results]
    s3_z0_delta = statistics.fmean(
        a - b for a, b in zip(s3_c_world, z0_c_world)
    )
    s3_k0_delta = statistics.fmean(
        a - b for a, b in zip(s3_c_world, k0_c_world)
    )
    s3_z0_ci = paired_bootstrap_rate_delta(
        s3_c_world,
        z0_c_world,
        seed=BOOTSTRAP_SEED,
    )
    s3_k0_ci = paired_bootstrap_rate_delta(
        s3_c_world,
        k0_c_world,
        seed=BOOTSTRAP_SEED + 1,
    )

    agreement_successes = sum(r.restore_action_agreements for r in results)
    agreement_n = sum(r.restore_action_opportunities for r in results)
    restore_agreement = agreement_successes / agreement_n
    restored_c_delta = rates["R3-C"]["rate"] - rates["S3-C"]["rate"]

    gate_checks = {
        "s3_e1_a_gte_0_75": rates["S3-A"]["rate"] >= 0.75,
        "s3_e1_b_gte_0_75": rates["S3-B"]["rate"] >= 0.75,
        "s3_e1_c_gte_0_70": rates["S3-C"]["rate"] >= 0.70,
        "s3_minus_z0_c_gte_0_15": s3_z0_delta >= 0.15,
        "s3_minus_z0_ci_lower_gt_0": s3_z0_ci[0] > 0.0,
        "s3_minus_k0_c_gte_0_15": s3_k0_delta >= 0.15,
        "s3_minus_k0_ci_lower_gt_0": s3_k0_ci[0] > 0.0,
        "restore_action_agreement_eq_1": restore_agreement == 1.0,
        "restored_c_delta_eq_0": restored_c_delta == 0.0,
        "restore_payload_identical": all(
            r.restore_payload_identical for r in results
        ),
        "s3_retrieval_count_eq_0": sum(r.s3_retrieval_count for r in results) == 0,
        "adaptation_absent": all(r.adaptation_absent_from_context for r in results),
        "feature_overlap_eq_0": not any(r.feature_overlap for r in results),
        "surface_overlap_eq_0": not any(r.surface_overlap for r in results),
        "c_adaptation_count_eq_0": sum(r.c_adaptation_count for r in results) == 0,
        "s3_state_fixed_40": {r.s3_state_bytes for r in results} == {40},
    }

    return {
        "rates": rates,
        "world_mean_c_accuracy": {
            "Z0": statistics.fmean(z0_c_world),
            "K0": statistics.fmean(k0_c_world),
            "S3": statistics.fmean(s3_c_world),
        },
        "s3_minus_z0_c": s3_z0_delta,
        "s3_minus_z0_c_bootstrap95": list(s3_z0_ci),
        "s3_minus_k0_c": s3_k0_delta,
        "s3_minus_k0_c_bootstrap95": list(s3_k0_ci),
        "restore": {
            "action_agreements": agreement_successes,
            "action_opportunities": agreement_n,
            "action_agreement_rate": restore_agreement,
            "restored_c_minus_original_c": restored_c_delta,
            "payload_identical_all_worlds": all(
                r.restore_payload_identical for r in results
            ),
        },
        "mechanism": {
            "state_bytes": sorted({r.s3_state_bytes for r in results}),
            "mean_update_count": statistics.fmean(r.s3_update_count for r in results),
            "total_error_triggers": sum(r.s3_error_triggers for r in results),
            "error_trigger_fraction": sum(r.s3_error_triggers for r in results)
            / sum(r.s3_update_count for r in results),
            "retrieval_count": sum(r.s3_retrieval_count for r in results),
        },
        "invariants": {
            "adaptation_absent_all_worlds": all(
                r.adaptation_absent_from_context for r in results
            ),
            "feature_overlap_any": any(r.feature_overlap for r in results),
            "surface_overlap_any": any(r.surface_overlap for r in results),
            "c_adaptation_count": sum(r.c_adaptation_count for r in results),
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
    results: list[PG006WorldResult],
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
        "train_contexts": list(TRAIN_CONTEXTS),
        "held_out_context": "C",
        "train_per_context": TRAIN_PER_CONTEXT,
        "e0_grid_size": GRID_SIZE,
        "e1_grid_size": GRID_SIZE,
        "e1_grid_offset": 0.5,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "context_flush_count": CONTEXT_FLUSH_COUNT,
        "decay": DECAY,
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
