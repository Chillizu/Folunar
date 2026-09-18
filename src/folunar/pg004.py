"""Frozen PG-004 selective projected-plasticity experiment."""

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
    SharedDecayedFastMatrix,
    SharedExperience,
    SharedFastMatrix,
    SharedInterferenceWorld,
    SharedObservation,
)
from .plasticity import BoundedContextTracker
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-004-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 5_000_011
BOOTSTRAP_SEED = 20_260_922
BOOTSTRAP_RESAMPLES = 10_000


class ProjectedDecayedFastMatrix(SharedFastMatrix):
    """Decay only the row-space component addressed by the current context."""

    name = "S2"

    def update(self, experience: SharedExperience) -> float:
        before = tuple(self.weights)
        c0, c1 = experience.observation.context_cue
        x0, x1 = experience.observation.features
        sign = 1.0 if experience.correct_index == 1 else -1.0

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
class PG004WorldResult:
    seed_index: int
    world_seed: int
    cue_overlap: float
    s1_initial_a: bool
    s1_initial_b: bool
    s2_initial_a: bool
    s2_initial_b: bool
    s1_flip_pre_a: bool
    s2_flip_pre_a: bool
    s1_post_a: bool
    s1_post_b: bool
    s2_post_a: bool
    s2_post_b: bool
    s1_curve_a: dict[str, bool]
    s1_curve_b: dict[str, bool]
    s2_curve_a: dict[str, bool]
    s2_curve_b: dict[str, bool]
    adaptation_absent_from_context: bool
    contradictory_absent_from_context: bool
    surface_overlap: bool
    s1_bytes: int
    s2_bytes: int
    s1_update_count: int
    s2_update_count: int
    s1_mean_update_magnitude: float
    s2_mean_update_magnitude: float
    s2_retrieval_count: int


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
) -> PG004WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = SharedInterferenceWorld(world_seed)
    s1 = SharedDecayedFastMatrix()
    s2 = ProjectedDecayedFastMatrix()
    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    adaptation_ids: set[str] = set()
    adaptation_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    magnitudes = {"S1": [], "S2": []}
    step = 0

    for index in range(INITIAL_PER_CONTEXT):
        for context_name in ("A", "B"):
            observation = world.sample(context_name, f"initial-{index}-{context_name}")
            experience = world.label(observation)
            adaptation_ids.add(observation.sample_id)
            adaptation_surfaces.add(observation.surface_tuple)
            tracker.observe(observation.sample_id)
            for condition, state in (("S1", s1), ("S2", s2)):
                action = state.decide(observation)
                correct = world.verify(observation, action).correct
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

    s1_initial_a = _evaluate(world, s1, initial_a)
    s1_initial_b = _evaluate(world, s1, initial_b)
    s2_initial_a = _evaluate(world, s2, initial_a)
    s2_initial_b = _evaluate(world, s2, initial_b)

    world.flip_a()
    flip_pre = world.sample("A", "flip-pre")
    evaluation_surfaces.add(flip_pre.surface_tuple)
    s1_flip_pre_a = _evaluate(world, s1, flip_pre)
    s2_flip_pre_a = _evaluate(world, s2, flip_pre)

    contradictory_ids: set[str] = set()
    contradictory_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    s1_curve_a: dict[str, bool] = {}
    s1_curve_b: dict[str, bool] = {}
    s2_curve_a: dict[str, bool] = {}
    s2_curve_b: dict[str, bool] = {}

    for count in range(1, CONTRADICTORY_A_COUNT + 1):
        observation = world.sample("A", f"counter-a-{count}")
        experience = world.label(observation)
        contradictory_ids.add(observation.sample_id)
        contradictory_surfaces.add(observation.surface_tuple)
        tracker.observe(observation.sample_id)

        for condition, state in (("S1", s1), ("S2", s2)):
            action = state.decide(observation)
            correct = world.verify(observation, action).correct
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
            )
        step += 1

        if count in CURVE_COUNTS:
            probe_a = world.sample("A", f"curve-a-{count}")
            probe_b = world.sample("B", f"curve-b-{count}")
            s1_curve_a[str(count)] = _evaluate(world, s1, probe_a)
            s1_curve_b[str(count)] = _evaluate(world, s1, probe_b)
            s2_curve_a[str(count)] = _evaluate(world, s2, probe_a)
            s2_curve_b[str(count)] = _evaluate(world, s2, probe_b)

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

    s1_post_a = _evaluate(world, s1, post_a)
    s1_post_b = _evaluate(world, s1, post_b)
    s2_post_a = _evaluate(world, s2, post_a)
    s2_post_b = _evaluate(world, s2, post_b)

    for condition, state, a_result, b_result in (
        ("S1", s1, s1_post_a, s1_post_b),
        ("S2", s2, s2_post_a, s2_post_b),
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

    return PG004WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        cue_overlap=world.cue_overlap,
        s1_initial_a=s1_initial_a,
        s1_initial_b=s1_initial_b,
        s2_initial_a=s2_initial_a,
        s2_initial_b=s2_initial_b,
        s1_flip_pre_a=s1_flip_pre_a,
        s2_flip_pre_a=s2_flip_pre_a,
        s1_post_a=s1_post_a,
        s1_post_b=s1_post_b,
        s2_post_a=s2_post_a,
        s2_post_b=s2_post_b,
        s1_curve_a=s1_curve_a,
        s1_curve_b=s1_curve_b,
        s2_curve_a=s2_curve_a,
        s2_curve_b=s2_curve_b,
        adaptation_absent_from_context=adaptation_absent,
        contradictory_absent_from_context=contradictory_absent,
        surface_overlap=surface_overlap,
        s1_bytes=len(s1.serialize()),
        s2_bytes=len(s2.serialize()),
        s1_update_count=s1.update_count,
        s2_update_count=s2.update_count,
        s1_mean_update_magnitude=statistics.fmean(magnitudes["S1"]),
        s2_mean_update_magnitude=statistics.fmean(magnitudes["S2"]),
        s2_retrieval_count=0,
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PG004WorldResult], float]:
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


def summarize(results: list[PG004WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "S1-initial-A": [r.s1_initial_a for r in results],
        "S1-initial-B": [r.s1_initial_b for r in results],
        "S2-initial-A": [r.s2_initial_a for r in results],
        "S2-initial-B": [r.s2_initial_b for r in results],
        "S1-flip-pre-A": [r.s1_flip_pre_a for r in results],
        "S2-flip-pre-A": [r.s2_flip_pre_a for r in results],
        "S1-post-A": [r.s1_post_a for r in results],
        "S1-post-B": [r.s1_post_b for r in results],
        "S2-post-A": [r.s2_post_a for r in results],
        "S2-post-B": [r.s2_post_b for r in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}

    s1_joint = [
        a and b for a, b in zip(vectors["S1-post-A"], vectors["S1-post-B"])
    ]
    s2_joint = [
        a and b for a, b in zip(vectors["S2-post-A"], vectors["S2-post-B"])
    ]
    joint_rates = {
        "S1": _rate(s1_joint),
        "S2": _rate(s2_joint),
    }
    joint_delta = joint_rates["S2"]["rate"] - joint_rates["S1"]["rate"]
    joint_ci = paired_bootstrap_delta(
        s2_joint,
        s1_joint,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )

    delta_a = rates["S2-post-A"]["rate"] - rates["S1-post-A"]["rate"]
    delta_b = rates["S2-post-B"]["rate"] - rates["S1-post-B"]["rate"]
    b_regression = rates["S2-initial-B"]["rate"] - rates["S2-post-B"]["rate"]
    min_post = min(rates["S2-post-A"]["rate"], rates["S2-post-B"]["rate"])

    curve: dict[str, dict[str, float]] = {}
    for count in CURVE_COUNTS:
        key = str(count)
        curve[key] = {
            "S1-A": sum(r.s1_curve_a[key] for r in results) / len(results),
            "S1-B": sum(r.s1_curve_b[key] for r in results) / len(results),
            "S2-A": sum(r.s2_curve_a[key] for r in results) / len(results),
            "S2-B": sum(r.s2_curve_b[key] for r in results) / len(results),
        }

    state_sizes = {r.s1_bytes for r in results} | {r.s2_bytes for r in results}
    gate_checks = {
        "s2_initial_a_gte_0_75": rates["S2-initial-A"]["rate"] >= 0.75,
        "s2_initial_b_gte_0_75": rates["S2-initial-B"]["rate"] >= 0.75,
        "s2_post_a_gte_0_75": rates["S2-post-A"]["rate"] >= 0.75,
        "s2_post_b_gte_0_75": rates["S2-post-B"]["rate"] >= 0.75,
        "s2_b_regression_lte_0_10": b_regression <= 0.10,
        "s2_min_post_gte_0_75": min_post >= 0.75,
        "s2_joint_gte_0_60": joint_rates["S2"]["rate"] >= 0.60,
        "joint_delta_gte_0_10": joint_delta >= 0.10,
        "joint_delta_ci_lower_gt_0": joint_ci[0] > 0.0,
        "s2_retrieval_count_eq_0": sum(r.s2_retrieval_count for r in results) == 0,
        "initial_adaptation_absent": all(
            r.adaptation_absent_from_context for r in results
        ),
        "contradictory_adaptation_absent": all(
            r.contradictory_absent_from_context for r in results
        ),
        "surface_overlap_eq_0": not any(r.surface_overlap for r in results),
        "state_size_identical_fixed": len(state_sizes) == 1,
    }

    return {
        "rates": rates,
        "joint_rates": joint_rates,
        "s2_b_regression": b_regression,
        "s2_min_post": min_post,
        "s2_minus_s1_post_a": delta_a,
        "s2_minus_s1_post_b": delta_b,
        "s2_minus_s1_joint": joint_delta,
        "s2_minus_s1_joint_bootstrap95": list(joint_ci),
        "curve": curve,
        "mean_cue_overlap": statistics.fmean(r.cue_overlap for r in results),
        "cue_overlap_range": [
            min(r.cue_overlap for r in results),
            max(r.cue_overlap for r in results),
        ],
        "state_bytes": next(iter(state_sizes)),
        "mean_s1_update_magnitude": statistics.fmean(
            r.s1_mean_update_magnitude for r in results
        ),
        "mean_s2_update_magnitude": statistics.fmean(
            r.s2_mean_update_magnitude for r in results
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
    results: list[PG004WorldResult],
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
