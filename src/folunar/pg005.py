"""Frozen PG-005 error-gated projected-plasticity experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import subprocess
import time

from .mg001 import paired_bootstrap_delta, wilson_interval
from .pg003 import (
    ACTIVE_CONTEXT_CAPACITY,
    CONTEXT_FLUSH_COUNT,
    CURVE_COUNTS,
    DECAY,
    INITIAL_PER_CONTEXT,
    CONTRADICTORY_A_COUNT,
    SharedExperience,
    SharedFastMatrix,
    SharedInterferenceWorld,
    SharedObservation,
)
from .plasticity import BoundedContextTracker
from .pg004 import ProjectedDecayedFastMatrix
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-005-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 6_000_013
BOOTSTRAP_SEED = 20_260_923
BOOTSTRAP_RESAMPLES = 10_000


class ErrorGatedProjectedFastMatrix(SharedFastMatrix):
    """Apply projected decay only when the pre-update prediction is wrong."""

    name = "S3"

    def prediction_error(self, experience: SharedExperience) -> bool:
        return self.decide_index(experience.observation) != experience.correct_index

    def update(self, experience: SharedExperience) -> float:
        before = tuple(self.weights)
        c0, c1 = experience.observation.context_cue
        x0, x1 = experience.observation.features
        sign = 1.0 if experience.correct_index == 1 else -1.0

        if self.prediction_error(experience):
            w00, w01, w10, w11 = self.weights
            addressed0 = c0 * w00 + c1 * w10
            addressed1 = c0 * w01 + c1 * w11
            forget = 1.0 - DECAY
            self.weights[0] -= forget * c0 * addressed0
            self.weights[1] -= forget * c0 * addressed1
            self.weights[2] -= forget * c1 * addressed0
            self.weights[3] -= forget * c1 * addressed1

        self.weights[0] += sign * c0 * x0
        self.weights[1] += sign * c0 * x1
        self.weights[2] += sign * c1 * x0
        self.weights[3] += sign * c1 * x1
        self.update_count += 1

        return sum(
            (self.weights[index] - before[index]) ** 2
            for index in range(4)
        ) ** 0.5


@dataclass(frozen=True, slots=True)
class PG005WorldResult:
    seed_index: int
    world_seed: int
    cue_overlap: float
    s2_initial_a: bool
    s2_initial_b: bool
    s3_initial_a: bool
    s3_initial_b: bool
    s2_flip_pre_a: bool
    s3_flip_pre_a: bool
    s2_post_a: bool
    s2_post_b: bool
    s3_post_a: bool
    s3_post_b: bool
    s2_curve_a: dict[str, bool]
    s2_curve_b: dict[str, bool]
    s3_curve_a: dict[str, bool]
    s3_curve_b: dict[str, bool]
    adaptation_absent_from_context: bool
    contradictory_absent_from_context: bool
    surface_overlap: bool
    s2_bytes: int
    s3_bytes: int
    s2_update_count: int
    s3_update_count: int
    s2_mean_update_magnitude: float
    s3_mean_update_magnitude: float
    s3_retrieval_count: int
    s3_initial_decay_triggers: int
    s3_contradictory_decay_triggers: int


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
            effect={"event_role": role, "context": observation.context_name},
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
                "update_magnitude": update_magnitude,
                "decay_applied": decay_applied,
                "active_context_budget": ACTIVE_CONTEXT_CAPACITY,
            },
        )
    )


def _evaluate(
    world: SharedInterferenceWorld,
    state: SharedFastMatrix,
    observation: SharedObservation,
) -> bool:
    return world.verify(observation, state.decide(observation)).correct


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> PG005WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = SharedInterferenceWorld(world_seed)
    s2 = ProjectedDecayedFastMatrix()
    s3 = ErrorGatedProjectedFastMatrix()
    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    adaptation_ids: set[str] = set()
    adaptation_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    magnitudes = {"S2": [], "S3": []}
    s3_initial_decay_triggers = 0
    s3_contradictory_decay_triggers = 0
    step = 0

    for index in range(INITIAL_PER_CONTEXT):
        for context_name in ("A", "B"):
            observation = world.sample(context_name, f"initial-{index}-{context_name}")
            experience = world.label(observation)
            adaptation_ids.add(observation.sample_id)
            adaptation_surfaces.add(observation.surface_tuple)
            tracker.observe(observation.sample_id)

            for condition, state in (("S2", s2), ("S3", s3)):
                action = state.decide(observation)
                correct = world.verify(observation, action).correct
                decay_applied = condition == "S2" or (condition == "S3" and not correct)
                if condition == "S3" and decay_applied:
                    s3_initial_decay_triggers += 1
                magnitude = state.update(experience)
                magnitudes[condition].append(magnitude)
                _trace(
                    trace_log,
                    world_seed=world_seed,
                    seed_index=seed_index,
                    step=step,
                    role="initial-adaptation",
                    condition=condition,
                    observation=observation,
                    action=action,
                    correct=correct,
                    checkpoint=state.checkpoint_id(),
                    update_magnitude=magnitude,
                    decay_applied=decay_applied,
                )
            step += 1

    for flush_index in range(CONTEXT_FLUSH_COUNT):
        context_name = "A" if flush_index % 2 == 0 else "B"
        tracker.observe(world.sample(context_name, "initial-flush").sample_id)
        step += 1

    adaptation_absent = not tracker.contains_any(adaptation_ids)
    if not adaptation_absent:
        raise AssertionError("initial adaptation leaked into active context")

    initial_a = world.sample("A", "initial-primary-a")
    initial_b = world.sample("B", "initial-primary-b")
    evaluation_surfaces = {initial_a.surface_tuple, initial_b.surface_tuple}
    if evaluation_surfaces & adaptation_surfaces:
        raise AssertionError("initial primary surface overlapped adaptation")

    s2_initial_a = _evaluate(world, s2, initial_a)
    s2_initial_b = _evaluate(world, s2, initial_b)
    s3_initial_a = _evaluate(world, s3, initial_a)
    s3_initial_b = _evaluate(world, s3, initial_b)

    world.flip_a()
    flip_pre = world.sample("A", "flip-pre")
    evaluation_surfaces.add(flip_pre.surface_tuple)
    s2_flip_pre_a = _evaluate(world, s2, flip_pre)
    s3_flip_pre_a = _evaluate(world, s3, flip_pre)

    contradictory_ids: set[str] = set()
    contradictory_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    s2_curve_a: dict[str, bool] = {}
    s2_curve_b: dict[str, bool] = {}
    s3_curve_a: dict[str, bool] = {}
    s3_curve_b: dict[str, bool] = {}

    for count in range(1, CONTRADICTORY_A_COUNT + 1):
        observation = world.sample("A", f"counter-a-{count}")
        experience = world.label(observation)
        contradictory_ids.add(observation.sample_id)
        contradictory_surfaces.add(observation.surface_tuple)
        tracker.observe(observation.sample_id)

        for condition, state in (("S2", s2), ("S3", s3)):
            action = state.decide(observation)
            correct = world.verify(observation, action).correct
            decay_applied = condition == "S2" or (condition == "S3" and not correct)
            if condition == "S3" and decay_applied:
                s3_contradictory_decay_triggers += 1
            magnitude = state.update(experience)
            magnitudes[condition].append(magnitude)
            _trace(
                trace_log,
                world_seed=world_seed,
                seed_index=seed_index,
                step=step,
                role="contradictory-a-adaptation",
                condition=condition,
                observation=observation,
                action=action,
                correct=correct,
                checkpoint=state.checkpoint_id(),
                update_magnitude=magnitude,
                decay_applied=decay_applied,
            )
        step += 1

        if count in CURVE_COUNTS:
            probe_a = world.sample("A", f"curve-a-{count}")
            probe_b = world.sample("B", f"curve-b-{count}")
            s2_curve_a[str(count)] = _evaluate(world, s2, probe_a)
            s2_curve_b[str(count)] = _evaluate(world, s2, probe_b)
            s3_curve_a[str(count)] = _evaluate(world, s3, probe_a)
            s3_curve_b[str(count)] = _evaluate(world, s3, probe_b)

    for flush_index in range(CONTEXT_FLUSH_COUNT):
        context_name = "A" if flush_index % 2 == 0 else "B"
        tracker.observe(world.sample(context_name, "counter-flush").sample_id)
        step += 1

    contradictory_absent = not tracker.contains_any(contradictory_ids)
    if not contradictory_absent:
        raise AssertionError("contradictory adaptation leaked into active context")

    post_a = world.sample("A", "post-primary-a")
    post_b = world.sample("B", "post-primary-b")
    evaluation_surfaces |= {post_a.surface_tuple, post_b.surface_tuple}
    surface_overlap = bool(
        evaluation_surfaces & (adaptation_surfaces | contradictory_surfaces)
    )
    if surface_overlap:
        raise AssertionError("evaluation surface overlapped adaptation surface")

    s2_post_a = _evaluate(world, s2, post_a)
    s2_post_b = _evaluate(world, s2, post_b)
    s3_post_a = _evaluate(world, s3, post_a)
    s3_post_b = _evaluate(world, s3, post_b)

    for condition, state, a_result, b_result in (
        ("S2", s2, s2_post_a, s2_post_b),
        ("S3", s3, s3_post_a, s3_post_b),
    ):
        for observation, result in ((post_a, a_result), (post_b, b_result)):
            _trace(
                trace_log,
                world_seed=world_seed,
                seed_index=seed_index,
                step=step,
                role="post-revision-primary",
                condition=condition,
                observation=observation,
                action=state.decide(observation),
                correct=result,
                checkpoint=state.checkpoint_id(),
            )

    return PG005WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        cue_overlap=world.cue_overlap,
        s2_initial_a=s2_initial_a,
        s2_initial_b=s2_initial_b,
        s3_initial_a=s3_initial_a,
        s3_initial_b=s3_initial_b,
        s2_flip_pre_a=s2_flip_pre_a,
        s3_flip_pre_a=s3_flip_pre_a,
        s2_post_a=s2_post_a,
        s2_post_b=s2_post_b,
        s3_post_a=s3_post_a,
        s3_post_b=s3_post_b,
        s2_curve_a=s2_curve_a,
        s2_curve_b=s2_curve_b,
        s3_curve_a=s3_curve_a,
        s3_curve_b=s3_curve_b,
        adaptation_absent_from_context=adaptation_absent,
        contradictory_absent_from_context=contradictory_absent,
        surface_overlap=surface_overlap,
        s2_bytes=len(s2.serialize()),
        s3_bytes=len(s3.serialize()),
        s2_update_count=s2.update_count,
        s3_update_count=s3.update_count,
        s2_mean_update_magnitude=statistics.fmean(magnitudes["S2"]),
        s3_mean_update_magnitude=statistics.fmean(magnitudes["S3"]),
        s3_retrieval_count=0,
        s3_initial_decay_triggers=s3_initial_decay_triggers,
        s3_contradictory_decay_triggers=s3_contradictory_decay_triggers,
    )

def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PG005WorldResult], float]:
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


def summarize(results: list[PG005WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "S2-initial-A": [r.s2_initial_a for r in results],
        "S2-initial-B": [r.s2_initial_b for r in results],
        "S3-initial-A": [r.s3_initial_a for r in results],
        "S3-initial-B": [r.s3_initial_b for r in results],
        "S2-flip-pre-A": [r.s2_flip_pre_a for r in results],
        "S3-flip-pre-A": [r.s3_flip_pre_a for r in results],
        "S2-post-A": [r.s2_post_a for r in results],
        "S2-post-B": [r.s2_post_b for r in results],
        "S3-post-A": [r.s3_post_a for r in results],
        "S3-post-B": [r.s3_post_b for r in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}

    s2_joint = [
        a and b for a, b in zip(vectors["S2-post-A"], vectors["S2-post-B"])
    ]
    s3_joint = [
        a and b for a, b in zip(vectors["S3-post-A"], vectors["S3-post-B"])
    ]
    joint_rates = {"S2": _rate(s2_joint), "S3": _rate(s3_joint)}
    joint_delta = joint_rates["S3"]["rate"] - joint_rates["S2"]["rate"]
    joint_ci = paired_bootstrap_delta(
        s3_joint,
        s2_joint,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )

    delta_a = rates["S3-post-A"]["rate"] - rates["S2-post-A"]["rate"]
    delta_b = rates["S3-post-B"]["rate"] - rates["S2-post-B"]["rate"]
    b_regression = rates["S3-initial-B"]["rate"] - rates["S3-post-B"]["rate"]
    min_post = min(rates["S3-post-A"]["rate"], rates["S3-post-B"]["rate"])

    curve: dict[str, dict[str, float]] = {}
    for count in CURVE_COUNTS:
        key = str(count)
        s2_a = [r.s2_curve_a[key] for r in results]
        s2_b = [r.s2_curve_b[key] for r in results]
        s3_a = [r.s3_curve_a[key] for r in results]
        s3_b = [r.s3_curve_b[key] for r in results]
        curve[key] = {
            "S2-A": sum(s2_a) / len(results),
            "S2-B": sum(s2_b) / len(results),
            "S2-joint": sum(a and b for a, b in zip(s2_a, s2_b)) / len(results),
            "S3-A": sum(s3_a) / len(results),
            "S3-B": sum(s3_b) / len(results),
            "S3-joint": sum(a and b for a, b in zip(s3_a, s3_b)) / len(results),
        }

    state_sizes = {r.s2_bytes for r in results} | {r.s3_bytes for r in results}
    initial_triggers = sum(r.s3_initial_decay_triggers for r in results)
    contradictory_triggers = sum(
        r.s3_contradictory_decay_triggers for r in results
    )
    total_triggers = initial_triggers + contradictory_triggers
    total_updates = sum(r.s3_update_count for r in results)

    gate_checks = {
        "s3_initial_a_gte_0_75": rates["S3-initial-A"]["rate"] >= 0.75,
        "s3_initial_b_gte_0_75": rates["S3-initial-B"]["rate"] >= 0.75,
        "s3_post_a_gte_0_75": rates["S3-post-A"]["rate"] >= 0.75,
        "s3_post_b_gte_0_75": rates["S3-post-B"]["rate"] >= 0.75,
        "s3_b_regression_lte_0_10": b_regression <= 0.10,
        "s3_min_post_gte_0_75": min_post >= 0.75,
        "s3_joint_gte_0_60": joint_rates["S3"]["rate"] >= 0.60,
        "joint_delta_gte_0_05": joint_delta >= 0.05,
        "joint_delta_ci_lower_gt_0": joint_ci[0] > 0.0,
        "s3_retrieval_count_eq_0": sum(r.s3_retrieval_count for r in results) == 0,
        "initial_adaptation_absent": all(
            r.adaptation_absent_from_context for r in results
        ),
        "contradictory_adaptation_absent": all(
            r.contradictory_absent_from_context for r in results
        ),
        "surface_overlap_eq_0": not any(r.surface_overlap for r in results),
        "state_size_identical_fixed_40": state_sizes == {40},
        "error_gate_nondegenerate": 0 < total_triggers < total_updates,
    }

    return {
        "rates": rates,
        "joint_rates": joint_rates,
        "s3_b_regression": b_regression,
        "s3_min_post": min_post,
        "s3_minus_s2_post_a": delta_a,
        "s3_minus_s2_post_b": delta_b,
        "s3_minus_s2_joint": joint_delta,
        "s3_minus_s2_joint_bootstrap95": list(joint_ci),
        "curve": curve,
        "error_gate": {
            "initial_triggers": initial_triggers,
            "contradictory_triggers": contradictory_triggers,
            "total_triggers": total_triggers,
            "total_updates": total_updates,
            "initial_trigger_fraction": initial_triggers
            / (len(results) * INITIAL_PER_CONTEXT * 2),
            "contradictory_trigger_fraction": contradictory_triggers
            / (len(results) * CONTRADICTORY_A_COUNT),
            "total_trigger_fraction": total_triggers / total_updates,
        },
        "mean_cue_overlap": statistics.fmean(r.cue_overlap for r in results),
        "cue_overlap_range": [
            min(r.cue_overlap for r in results),
            max(r.cue_overlap for r in results),
        ],
        "state_bytes": next(iter(state_sizes)) if len(state_sizes) == 1 else None,
        "mean_s2_update_magnitude": statistics.fmean(
            r.s2_mean_update_magnitude for r in results
        ),
        "mean_s3_update_magnitude": statistics.fmean(
            r.s3_mean_update_magnitude for r in results
        ),
        "gate": {
            "checks": gate_checks,
            "passes": all(gate_checks.values()),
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
    results: list[PG005WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "generator_version": "pg003-shared-linear-v1",
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "seeds": FROZEN_SEEDS,
        "initial_per_context": INITIAL_PER_CONTEXT,
        "contradictory_a_count": CONTRADICTORY_A_COUNT,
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
