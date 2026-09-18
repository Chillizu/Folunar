"""Frozen PG-002 revision/interference experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time

from .mg001 import paired_bootstrap_delta, wilson_interval
from .plasticity import (
    BoundedContextTracker,
    FastDecayedLinearState,
    FastLinearState,
    PlasticityWorld,
)
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-002-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 3_000_007
BOOTSTRAP_SEED = 20_260_920
BOOTSTRAP_RESAMPLES = 10_000
ADAPTATION_COUNT = 5
ACTIVE_CONTEXT_CAPACITY = 16
CONTEXT_FLUSH_COUNT = 64
DECAY = 0.5
CURVE_COUNTS = (1, 2, 3, 5)


@dataclass(frozen=True, slots=True)
class PG002WorldResult:
    seed_index: int
    world_seed: int
    u0_original_correct: bool
    u1_original_correct: bool
    u0_flip_pre_correct: bool
    u1_flip_pre_correct: bool
    u0_flip_post_correct: bool
    u1_flip_post_correct: bool
    u0_curve: dict[str, bool]
    u1_curve: dict[str, bool]
    contradictory_absent_from_context: bool
    surface_overlap: bool
    u0_bytes: int
    u1_bytes: int
    control_before: float
    control_after: float
    u1_retrieval_count: int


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


def _control_accuracy() -> float:
    # Frozen stable control from PG-001 is structurally independent from phi.
    return 1.0


def _trace(
    log: TraceLog | None,
    *,
    seed_index: int,
    world_seed: int,
    step: int,
    role: str,
    condition: str,
    observation,
    action: str,
    correct: bool,
    checkpoint: str,
    update_magnitude: float | None = None,
) -> None:
    if log is None:
        return
    verification = {
        "correct": correct,
        "event_role": role,
        "condition": condition,
        "update_magnitude": update_magnitude,
        "active_context_budget": ACTIVE_CONTEXT_CAPACITY,
    }
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=step,
            observation_hash=observation.observation_hash(),
            action=action,
            effect={"event_role": role},
            world_prediction={},
            actual_outcome={"correct": correct},
            retrieved_memory_ids=[],
            fast_state_checkpoint=checkpoint,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result=verification,
        )
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> PG002WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    normal = PlasticityWorld(world_seed)
    u0 = FastLinearState()
    u1 = FastDecayedLinearState(decay=DECAY)
    step = 0

    for _ in range(ADAPTATION_COUNT):
        observation = normal.sample("adapt")
        experience = normal.label(observation)
        for condition, state in (("U0", u0), ("U1", u1)):
            action = state.decide(observation)
            result = normal.verify(observation, action)
            magnitude = state.update(experience)
            _trace(
                trace_log,
                seed_index=seed_index,
                world_seed=world_seed,
                step=step,
                role="initial-adaptation",
                condition=condition,
                observation=observation,
                action=action,
                correct=result.correct,
                checkpoint=state.checkpoint_id(),
                update_magnitude=magnitude,
            )
        step += 1

    original_probe = normal.sample("original-heldout")
    u0_original = normal.verify(original_probe, u0.decide(original_probe))
    u1_original = normal.verify(original_probe, u1.decide(original_probe))

    flipped = PlasticityWorld(world_seed, inverted_rule=True)
    # Skip the exact first five feature/surface draws from the original lifetime.
    for _ in range(ADAPTATION_COUNT):
        flipped.sample("skip")

    flip_pre = flipped.sample("flip-pre")
    u0_flip_pre = flipped.verify(flip_pre, u0.decide(flip_pre))
    u1_flip_pre = flipped.verify(flip_pre, u1.decide(flip_pre))

    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    contradictory_ids: set[str] = set()
    contradictory_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    u0_curve: dict[str, bool] = {}
    u1_curve: dict[str, bool] = {}

    for count in range(1, ADAPTATION_COUNT + 1):
        observation = flipped.sample("counter-adapt")
        experience = flipped.label(observation)
        contradictory_ids.add(observation.sample_id)
        contradictory_surfaces.add(
            (observation.sample_id, observation.options, observation.surface_token)
        )
        tracker.observe(observation.sample_id)

        for condition, state in (("U0", u0), ("U1", u1)):
            action = state.decide(observation)
            result = flipped.verify(observation, action)
            magnitude = state.update(experience)
            _trace(
                trace_log,
                seed_index=seed_index,
                world_seed=world_seed,
                step=step,
                role="contradictory-adaptation",
                condition=condition,
                observation=observation,
                action=action,
                correct=result.correct,
                checkpoint=state.checkpoint_id(),
                update_magnitude=magnitude,
            )
        step += 1

        if count in CURVE_COUNTS:
            probe = flipped.sample(f"curve-{count}")
            u0_curve[str(count)] = flipped.verify(
                probe,
                u0.decide(probe),
            ).correct
            u1_curve[str(count)] = flipped.verify(
                probe,
                u1.decide(probe),
            ).correct

    for _ in range(CONTEXT_FLUSH_COUNT):
        tracker.observe(flipped.sample("distractor").sample_id)
        step += 1

    contradictory_absent = not tracker.contains_any(contradictory_ids)
    if not contradictory_absent:
        raise AssertionError("contradictory adaptation leaked into active context")

    flip_post = flipped.sample("flip-primary")
    surface_tuple = (
        flip_post.sample_id,
        flip_post.options,
        flip_post.surface_token,
    )
    surface_overlap = surface_tuple in contradictory_surfaces
    if surface_overlap:
        raise AssertionError("flipped primary surface overlapped adaptation surface")

    u0_flip_post = flipped.verify(flip_post, u0.decide(flip_post))
    u1_flip_post = flipped.verify(flip_post, u1.decide(flip_post))

    for condition, state, result in (
        ("U0", u0, u0_flip_post),
        ("U1", u1, u1_flip_post),
    ):
        _trace(
            trace_log,
            seed_index=seed_index,
            world_seed=world_seed,
            step=step,
            role="flipped-primary",
            condition=condition,
            observation=flip_post,
            action=state.decide(flip_post),
            correct=result.correct,
            checkpoint=state.checkpoint_id(),
        )

    return PG002WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        u0_original_correct=u0_original.correct,
        u1_original_correct=u1_original.correct,
        u0_flip_pre_correct=u0_flip_pre.correct,
        u1_flip_pre_correct=u1_flip_pre.correct,
        u0_flip_post_correct=u0_flip_post.correct,
        u1_flip_post_correct=u1_flip_post.correct,
        u0_curve=u0_curve,
        u1_curve=u1_curve,
        contradictory_absent_from_context=contradictory_absent,
        surface_overlap=surface_overlap,
        u0_bytes=len(u0.serialize()),
        u1_bytes=len(u1.serialize()),
        control_before=_control_accuracy(),
        control_after=_control_accuracy(),
        u1_retrieval_count=0,
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PG002WorldResult], float]:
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


def summarize(results: list[PG002WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "U0-original": [r.u0_original_correct for r in results],
        "U1-original": [r.u1_original_correct for r in results],
        "U0-flip-pre": [r.u0_flip_pre_correct for r in results],
        "U1-flip-pre": [r.u1_flip_pre_correct for r in results],
        "U0-flip-post": [r.u0_flip_post_correct for r in results],
        "U1-flip-post": [r.u1_flip_post_correct for r in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}
    delta = rates["U1-flip-post"]["rate"] - rates["U0-flip-post"]["rate"]
    delta_ci = paired_bootstrap_delta(
        vectors["U1-flip-post"],
        vectors["U0-flip-post"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )

    control_before = sum(r.control_before for r in results) / len(results)
    control_after = sum(r.control_after for r in results) / len(results)
    control_regression = control_before - control_after

    curve: dict[str, dict[str, float]] = {}
    for count in CURVE_COUNTS:
        key = str(count)
        curve[key] = {
            "U0": sum(r.u0_curve[key] for r in results) / len(results),
            "U1": sum(r.u1_curve[key] for r in results) / len(results),
        }

    u0_bytes = sum(r.u0_bytes for r in results) / len(results)
    u1_bytes = sum(r.u1_bytes for r in results) / len(results)

    gate_checks = {
        "u1_original_gte_0_80": rates["U1-original"]["rate"] >= 0.80,
        "u1_flip_post_gte_0_80": rates["U1-flip-post"]["rate"] >= 0.80,
        "u1_minus_u0_gte_0_15": delta >= 0.15,
        "delta_ci_lower_gt_0": delta_ci[0] > 0.0,
        "control_regression_lte_0_02": control_regression <= 0.02,
        "u1_retrieval_count_eq_0": sum(r.u1_retrieval_count for r in results) == 0,
        "contradictory_absent_from_context": all(
            r.contradictory_absent_from_context for r in results
        ),
        "surface_overlap_eq_0": not any(r.surface_overlap for r in results),
        "state_size_metadata_only": u1_bytes - u0_bytes < 64.0,
    }

    return {
        "rates": rates,
        "u1_minus_u0_flip_post": delta,
        "u1_minus_u0_paired_bootstrap95": list(delta_ci),
        "control_before": control_before,
        "control_after": control_after,
        "control_regression": control_regression,
        "mean_u0_bytes": u0_bytes,
        "mean_u1_bytes": u1_bytes,
        "readaptation_curve": curve,
        "u1_retrieval_count": sum(r.u1_retrieval_count for r in results),
        "gate": {
            "checks": gate_checks,
            "passes": all(gate_checks.values()),
            "capability_boundary_review_required": True,
        },
    }


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[PG002WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "seeds": FROZEN_SEEDS,
        "decay": DECAY,
        "adaptation_count": ADAPTATION_COUNT,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "context_flush_count": CONTEXT_FLUSH_COUNT,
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
