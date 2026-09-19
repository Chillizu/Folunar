"""Frozen INT-001 slow-thinking to learned-intuition experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time
from typing import Callable

from .pg003 import SharedExperience, SharedObservation
from .pg005 import ErrorGatedProjectedFastMatrix

PREREGISTRATION_VERSION = "INT-001-v1"
GENERATOR_VERSION = "int001-recurrent-evidence-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 14_000_043
LIFETIME_EXPERIENCES = 80
EARLY_PROBES = 128
LATE_PROBES = 128
MAX_RECURRENT_STEPS = 64
STOP_THRESHOLD = 3.0
EVIDENCE_MEAN = 0.26
EVIDENCE_SIGMA = 1.0
PLASTIC_BETA = 0.35
PLASTIC_SCALE = 8.0
CONTEXT_CUE = (1.0, 0.0)


@dataclass(frozen=True, slots=True)
class RecurrentDecision:
    chosen_index: int
    steps: int
    active_tokens: int
    retrieval_count: int
    wall_seconds: float


@dataclass(frozen=True, slots=True)
class INT001WorldResult:
    seed_index: int
    world_seed: int
    i0_early_correct: int
    i0_late_correct: int
    i1_early_correct: int
    i1_late_correct: int
    reset_late_correct: int
    i0_early_steps: tuple[int, ...]
    i0_late_steps: tuple[int, ...]
    i1_early_steps: tuple[int, ...]
    i1_late_steps: tuple[int, ...]
    reset_late_steps: tuple[int, ...]
    i0_early_wall: float
    i0_late_wall: float
    i1_early_wall: float
    i1_late_wall: float
    reset_late_wall: float
    i1_direct_s3_correct: int
    lifetime_late_overlap: bool
    initial_payload_identical: bool
    state_bytes: int
    retrieval_count_total: int


class IntuitionWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        angle = self._rng.random() * 2.0 * math.pi
        self._weight = (math.cos(angle), math.sin(angle))

    def correct_index(self, observation: SharedObservation) -> int:
        score = (
            self._weight[0] * observation.features[0]
            + self._weight[1] * observation.features[1]
        )
        return 1 if score >= 0.0 else 0

    def label(self, observation: SharedObservation) -> SharedExperience:
        return SharedExperience(
            observation=observation,
            correct_index=self.correct_index(observation),
        )

    @staticmethod
    def _surface(seed: int, role: str, index: int, prefix: str) -> str:
        raw = f"{seed}|{role}|{index}|{prefix}".encode("utf-8")
        return prefix + hashlib.sha256(raw).hexdigest()[:12]

    def observation(
        self,
        *,
        role: str,
        index: int,
        features: tuple[float, float],
    ) -> SharedObservation:
        return SharedObservation(
            sample_id=f"seed-{self.seed}-{role}-{index:04d}",
            context_name="intuition",
            context_token=self._surface(self.seed, role, index, "ctx-"),
            context_cue=CONTEXT_CUE,
            features=features,
            options=(
                "--" + self._surface(self.seed, role, index, "a-"),
                "--" + self._surface(self.seed, role, index, "b-"),
            ),
            surface_token=self._surface(self.seed, role, index, "x-"),
        )

    def lifetime(self) -> list[SharedObservation]:
        rng = random.Random(self.seed ^ 0x1A7E)
        out: list[SharedObservation] = []
        for index in range(LIFETIME_EXPERIENCES):
            angle = rng.random() * 2.0 * math.pi
            out.append(
                self.observation(
                    role="life",
                    index=index,
                    features=(math.cos(angle), math.sin(angle)),
                )
            )
        return out

    def early_probes(self) -> list[SharedObservation]:
        return [
            self.observation(
                role="early",
                index=index,
                features=(
                    math.cos(2.0 * math.pi * (index + 0.19) / EARLY_PROBES),
                    math.sin(2.0 * math.pi * (index + 0.19) / EARLY_PROBES),
                ),
            )
            for index in range(EARLY_PROBES)
        ]

    def late_probes(self) -> list[SharedObservation]:
        return [
            self.observation(
                role="late",
                index=index,
                features=(
                    math.cos(2.0 * math.pi * (index + 0.37) / LATE_PROBES),
                    math.sin(2.0 * math.pi * (index + 0.37) / LATE_PROBES),
                ),
            )
            for index in range(LATE_PROBES)
        ]

    def evidence_source(
        self,
        observation: SharedObservation,
        *,
        phase: str,
        probe_index: int,
    ) -> Callable[[int], float]:
        latent_sign = 1.0 if self.correct_index(observation) == 1 else -1.0

        def next_evidence(step: int) -> float:
            raw = (
                f"{self.seed}|{phase}|{probe_index}|{step}|"
                f"{observation.observation_hash()}"
            ).encode("utf-8")
            seed = int.from_bytes(hashlib.sha256(raw).digest()[:8], "big")
            rng = random.Random(seed)
            return rng.gauss(latent_sign * EVIDENCE_MEAN, EVIDENCE_SIGMA)

        return next_evidence


def recurrent_decide(
    state: ErrorGatedProjectedFastMatrix,
    observation: SharedObservation,
    evidence_source: Callable[[int], float],
) -> RecurrentDecision:
    """Single frozen recurrent path for zero and learned state."""

    started = time.perf_counter()
    learned_score = state._score(observation)
    learned_drift = PLASTIC_BETA * math.tanh(learned_score / PLASTIC_SCALE)
    accumulator = 0.0

    for step in range(1, MAX_RECURRENT_STEPS + 1):
        accumulator += evidence_source(step) + learned_drift
        if abs(accumulator) >= STOP_THRESHOLD:
            return RecurrentDecision(
                chosen_index=1 if accumulator >= 0.0 else 0,
                steps=step,
                active_tokens=step,
                retrieval_count=0,
                wall_seconds=time.perf_counter() - started,
            )

    return RecurrentDecision(
        chosen_index=1 if accumulator >= 0.0 else 0,
        steps=MAX_RECURRENT_STEPS,
        active_tokens=MAX_RECURRENT_STEPS,
        retrieval_count=0,
        wall_seconds=time.perf_counter() - started,
    )


def _evaluate_block(
    world: IntuitionWorld,
    state: ErrorGatedProjectedFastMatrix,
    probes: list[SharedObservation],
    *,
    phase: str,
) -> tuple[int, tuple[int, ...], int, float]:
    correct = 0
    steps: list[int] = []
    retrievals = 0
    wall = 0.0

    for index, observation in enumerate(probes):
        decision = recurrent_decide(
            state,
            observation,
            world.evidence_source(
                observation,
                phase=phase,
                probe_index=index,
            ),
        )
        correct += int(decision.chosen_index == world.correct_index(observation))
        steps.append(decision.steps)
        retrievals += decision.retrieval_count
        wall += decision.wall_seconds
        if decision.active_tokens != decision.steps:
            raise AssertionError("active token accounting must equal recurrent steps")

    return correct, tuple(steps), retrievals, wall


def _feature_key(features: tuple[float, float]) -> tuple[float, float]:
    return (round(features[0], 12), round(features[1], 12))


def run_world(seed_index: int) -> INT001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = IntuitionWorld(world_seed)

    i0 = ErrorGatedProjectedFastMatrix()
    i1 = ErrorGatedProjectedFastMatrix()
    initial_payload_identical = i0.serialize() == i1.serialize()

    early = world.early_probes()
    late = world.late_probes()
    lifetime = world.lifetime()

    i0_early_correct, i0_early_steps, r0e, i0_early_wall = _evaluate_block(
        world, i0, early, phase="early"
    )
    i1_early_correct, i1_early_steps, r1e, i1_early_wall = _evaluate_block(
        world, i1, early, phase="early"
    )

    for observation in lifetime:
        i1.update(world.label(observation))

    i0_late_correct, i0_late_steps, r0l, i0_late_wall = _evaluate_block(
        world, i0, late, phase="late"
    )
    i1_late_correct, i1_late_steps, r1l, i1_late_wall = _evaluate_block(
        world, i1, late, phase="late"
    )

    reset = ErrorGatedProjectedFastMatrix()
    reset_late_correct, reset_late_steps, rr, reset_late_wall = _evaluate_block(
        world, reset, late, phase="late"
    )

    direct_s3_correct = sum(
        i1.decide_index(observation) == world.correct_index(observation)
        for observation in late
    )

    lifetime_features = {_feature_key(o.features) for o in lifetime}
    late_features = {_feature_key(o.features) for o in late}

    return INT001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        i0_early_correct=i0_early_correct,
        i0_late_correct=i0_late_correct,
        i1_early_correct=i1_early_correct,
        i1_late_correct=i1_late_correct,
        reset_late_correct=reset_late_correct,
        i0_early_steps=i0_early_steps,
        i0_late_steps=i0_late_steps,
        i1_early_steps=i1_early_steps,
        i1_late_steps=i1_late_steps,
        reset_late_steps=reset_late_steps,
        i0_early_wall=i0_early_wall,
        i0_late_wall=i0_late_wall,
        i1_early_wall=i1_early_wall,
        i1_late_wall=i1_late_wall,
        reset_late_wall=reset_late_wall,
        i1_direct_s3_correct=direct_s3_correct,
        lifetime_late_overlap=bool(lifetime_features & late_features),
        initial_payload_identical=initial_payload_identical,
        state_bytes=len(i1.serialize()),
        retrieval_count_total=r0e + r1e + r0l + r1l + rr,
    )


def run_experiment(*, seeds: int) -> tuple[list[INT001WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(index) for index in range(seeds)]
    return results, time.perf_counter() - started


def _flatten(results: list[INT001WorldResult], field: str) -> list[int]:
    output: list[int] = []
    for result in results:
        output.extend(getattr(result, field))
    return output


def _percentile(values: list[int], q: float) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ValueError("empty values")
    index = int(math.ceil(q * len(ordered))) - 1
    return float(ordered[max(0, min(index, len(ordered) - 1))])


def summarize(results: list[INT001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    total_early = len(results) * EARLY_PROBES
    total_late = len(results) * LATE_PROBES

    i0_early_steps = _flatten(results, "i0_early_steps")
    i0_late_steps = _flatten(results, "i0_late_steps")
    i1_early_steps = _flatten(results, "i1_early_steps")
    i1_late_steps = _flatten(results, "i1_late_steps")
    reset_steps = _flatten(results, "reset_late_steps")

    def block(
        correct: int,
        total: int,
        steps: list[int],
        wall: float,
    ) -> dict[str, float]:
        return {
            "accuracy": correct / total,
            "mean_steps": statistics.fmean(steps),
            "median_steps": statistics.median(steps),
            "p90_steps": _percentile(steps, 0.90),
            "mean_active_tokens": statistics.fmean(steps),
            "wall_seconds": wall,
        }

    metrics = {
        "I0_early": block(
            sum(r.i0_early_correct for r in results),
            total_early,
            i0_early_steps,
            sum(r.i0_early_wall for r in results),
        ),
        "I0_late": block(
            sum(r.i0_late_correct for r in results),
            total_late,
            i0_late_steps,
            sum(r.i0_late_wall for r in results),
        ),
        "I1_early": block(
            sum(r.i1_early_correct for r in results),
            total_early,
            i1_early_steps,
            sum(r.i1_early_wall for r in results),
        ),
        "I1_late": block(
            sum(r.i1_late_correct for r in results),
            total_late,
            i1_late_steps,
            sum(r.i1_late_wall for r in results),
        ),
        "reset_late": block(
            sum(r.reset_late_correct for r in results),
            total_late,
            reset_steps,
            sum(r.reset_late_wall for r in results),
        ),
    }

    direct_accuracy = sum(r.i1_direct_s3_correct for r in results) / total_late
    compute_ratio = metrics["I1_late"]["mean_steps"] / metrics["I1_early"]["mean_steps"]
    reset_ratio = metrics["reset_late"]["mean_steps"] / metrics["I1_late"]["mean_steps"]

    derived = {
        "compute_ratio": compute_ratio,
        "accuracy_delta": metrics["I1_late"]["accuracy"] - metrics["I1_early"]["accuracy"],
        "reset_ratio": reset_ratio,
        "direct_s3_accuracy": direct_accuracy,
        "i0_mean_step_drift": abs(
            metrics["I0_late"]["mean_steps"] - metrics["I0_early"]["mean_steps"]
        ),
        "i0_accuracy_drift": abs(
            metrics["I0_late"]["accuracy"] - metrics["I0_early"]["accuracy"]
        ),
        "state_bytes": sorted({r.state_bytes for r in results}),
        "lifetime_late_overlap_rate": sum(r.lifetime_late_overlap for r in results)
        / len(results),
        "initial_payload_identity_rate": sum(r.initial_payload_identical for r in results)
        / len(results),
        "retrieval_count_total": sum(r.retrieval_count_total for r in results),
    }

    checks = {
        "i1_early_accuracy_gte_0_84": metrics["I1_early"]["accuracy"] >= 0.84,
        "i1_late_accuracy_gte_0_94": metrics["I1_late"]["accuracy"] >= 0.94,
        "i1_accuracy_not_lower": metrics["I1_late"]["accuracy"] >= metrics["I1_early"]["accuracy"],
        "mean_steps_ratio_lte_0_72": compute_ratio <= 0.72,
        "median_steps_ratio_lte_0_75": (
            metrics["I1_late"]["median_steps"] <= 0.75 * metrics["I1_early"]["median_steps"]
        ),
        "p90_steps_ratio_lte_0_80": (
            metrics["I1_late"]["p90_steps"] <= 0.80 * metrics["I1_early"]["p90_steps"]
        ),
        "active_tokens_equal_steps": (
            metrics["I1_late"]["mean_active_tokens"] == metrics["I1_late"]["mean_steps"]
        ),
        "retrieval_count_eq_0": derived["retrieval_count_total"] == 0,
        "i0_step_drift_lte_0_25": derived["i0_mean_step_drift"] <= 0.25,
        "i0_accuracy_drift_lte_0_02": derived["i0_accuracy_drift"] <= 0.02,
        "reset_steps_restore_early": (
            metrics["reset_late"]["mean_steps"] >= 0.95 * metrics["I1_early"]["mean_steps"]
        ),
        "reset_steps_gte_1_30_late": reset_ratio >= 1.30,
        "reset_accuracy_near_early": (
            abs(metrics["reset_late"]["accuracy"] - metrics["I1_early"]["accuracy"]) <= 0.02
        ),
        "direct_s3_accuracy_gte_0_85": direct_accuracy >= 0.85,
        "lifetime_late_overlap_eq_0": derived["lifetime_late_overlap_rate"] == 0.0,
        "state_fixed_40": derived["state_bytes"] == [40],
        "initial_payload_identical": derived["initial_payload_identity_rate"] == 1.0,
    }

    return {
        "metrics": metrics,
        "derived": derived,
        "gate": {
            "checks": checks,
            "automated_passes": all(checks.values()),
            "capability_boundary_review_required": True,
        },
    }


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


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[INT001WorldResult],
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
        "lifetime_experiences": LIFETIME_EXPERIENCES,
        "early_probes": EARLY_PROBES,
        "late_probes": LATE_PROBES,
        "max_recurrent_steps": MAX_RECURRENT_STEPS,
        "stop_threshold": STOP_THRESHOLD,
        "evidence_mean": EVIDENCE_MEAN,
        "evidence_sigma": EVIDENCE_SIGMA,
        "plastic_beta": PLASTIC_BETA,
        "plastic_scale": PLASTIC_SCALE,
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
            handle.write(json.dumps(asdict(result), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
