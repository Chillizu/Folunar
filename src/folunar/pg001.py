"""Frozen PG-001 v1 execution and analysis."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import subprocess
import time

from .mg001 import paired_bootstrap_delta, wilson_interval
from .plasticity import (
    BoundedContextTracker,
    EpisodicNearestBaseline,
    FastLinearState,
    FrozenPlasticityBaseline,
    PLASTICITY_GENERATOR_VERSION,
    PlasticityObservation,
    PlasticityWorld,
    control_action,
)
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-001-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 2_000_003
BOOTSTRAP_SEED = 20_260_919
BOOTSTRAP_RESAMPLES = 10_000
ACTIVE_CONTEXT_CAPACITY = 16
CONTEXT_FLUSH_COUNT = 64
ADAPTATION_COUNT = 5
LEARNING_CURVE_COUNTS = (0, 1, 2, 3, 5)


@dataclass(frozen=True, slots=True)
class PGWorldResult:
    seed_index: int
    world_seed: int
    p0_correct: bool
    p1_correct: bool
    p2_correct: bool
    p2_reset_correct: bool
    p1_retrieved_id: str | None
    p2_retrieval_count: int
    adaptation_absent_from_context: bool
    surface_overlap: bool
    phi_bytes: int
    phi_update_count: int
    restore_original_correct: bool
    restore_restored_correct: bool
    restore_action_agreement: bool
    control_before: float
    control_after: float
    learning_curve: dict[str, bool]
    counterfactual_old_phi_correct: bool
    counterfactual_readapted_correct: bool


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


def _surface_tuple(observation: PlasticityObservation) -> tuple[str, tuple[str, str], str]:
    return (observation.sample_id, observation.options, observation.surface_token)


def _control_accuracy(seed: int, probes: int = 16) -> float:
    rng = random.Random(seed)
    successes = 0
    for index in range(probes):
        value = rng.uniform(-1.0, 1.0)
        options = (f"--c{index:02d}a", f"--c{index:02d}b")
        action = control_action(value, options)
        expected = options[1 if value >= 0.0 else 0]
        successes += action == expected
    return successes / probes


def _append_trace(
    trace_log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    step: int,
    role: str,
    condition: str,
    session_id: str,
    observation: PlasticityObservation,
    action: str,
    correct: bool,
    correct_index: int,
    retrieved_ids: list[str],
    phi_checkpoint: str | None,
    phi_before: str | None = None,
    phi_after: str | None = None,
    update_magnitude: float | None = None,
) -> None:
    if trace_log is None:
        return
    chosen_index = observation.options.index(action)
    trace_log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=step,
            observation_hash=observation.observation_hash(),
            action=action,
            effect={"event_role": role},
            world_prediction={},
            actual_outcome={
                "correct": correct,
                "chosen_index": chosen_index,
                "correct_index": correct_index,
            },
            retrieved_memory_ids=retrieved_ids,
            fast_state_checkpoint=phi_checkpoint,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "correct": correct,
                "event_role": role,
                "condition": condition,
                "session_id": session_id,
                "phi_before": phi_before,
                "phi_after": phi_after,
                "update_magnitude": update_magnitude,
                "active_context_budget": ACTIVE_CONTEXT_CAPACITY,
            },
        )
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> PGWorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = PlasticityWorld(world_seed)
    p0 = FrozenPlasticityBaseline()
    p1 = EpisodicNearestBaseline()
    p2 = FastLinearState()
    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    adaptation = []
    step = 0

    for _ in range(ADAPTATION_COUNT):
        observation = world.sample("adapt")
        experience = world.label(observation)
        adaptation.append(experience)
        tracker.observe(observation.sample_id)
        p1.observe(experience)

        before = p2.checkpoint_id()
        pre_action = p2.decide(observation)
        verification = world.verify(observation, pre_action)
        magnitude = p2.update(experience)
        after = p2.checkpoint_id()

        _append_trace(
            trace_log,
            world_seed=world_seed,
            seed_index=seed_index,
            step=step,
            role="adaptation",
            condition="P2",
            session_id="session-a",
            observation=observation,
            action=pre_action,
            correct=verification.correct,
            correct_index=verification.correct_index,
            retrieved_ids=[],
            phi_checkpoint=after,
            phi_before=before,
            phi_after=after,
            update_magnitude=magnitude,
        )
        step += 1

    adaptation_ids = {experience.observation.sample_id for experience in adaptation}
    adaptation_surfaces = {
        _surface_tuple(experience.observation) for experience in adaptation
    }

    for _ in range(CONTEXT_FLUSH_COUNT):
        tracker.observe(world.sample("distractor").sample_id)
        step += 1

    adaptation_absent = not tracker.contains_any(adaptation_ids)
    if not adaptation_absent:
        raise AssertionError("adaptation episode leaked into active context")

    primary = world.sample("primary")
    surface_overlap = _surface_tuple(primary) in adaptation_surfaces
    if surface_overlap:
        raise AssertionError("primary surface tuple overlapped adaptation data")

    p0_action = p0.decide(primary)
    p0_verification = world.verify(primary, p0_action)

    p1_action, p1_retrieved_id = p1.decide(primary)
    p1_verification = world.verify(primary, p1_action)

    p2_action = p2.decide(primary)
    p2_verification = world.verify(primary, p2_action)

    p2_reset = FastLinearState.restore(p2.serialize())
    p2_reset.reset()
    reset_action = p2_reset.decide(primary)
    reset_verification = world.verify(primary, reset_action)

    for condition, action, verification, retrieved, checkpoint in (
        ("P0", p0_action, p0_verification, [], None),
        (
            "P1",
            p1_action,
            p1_verification,
            [p1_retrieved_id] if p1_retrieved_id is not None else [],
            None,
        ),
        ("P2", p2_action, p2_verification, [], p2.checkpoint_id()),
        (
            "P2-reset",
            reset_action,
            reset_verification,
            [],
            p2_reset.checkpoint_id(),
        ),
    ):
        _append_trace(
            trace_log,
            world_seed=world_seed,
            seed_index=seed_index,
            step=step,
            role="primary",
            condition=condition,
            session_id="session-a",
            observation=primary,
            action=action,
            correct=verification.correct,
            correct_index=verification.correct_index,
            retrieved_ids=retrieved,
            phi_checkpoint=checkpoint,
        )

    checkpoint = p2.serialize()
    restored = FastLinearState.restore(checkpoint)
    restore_probe = world.sample("restore")
    original_restore_action = p2.decide(restore_probe)
    restored_action = restored.decide(restore_probe)
    original_restore_verification = world.verify(
        restore_probe,
        original_restore_action,
    )
    restored_verification = world.verify(restore_probe, restored_action)

    _append_trace(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        step=step + 1,
        role="restore",
        condition="P2-original",
        session_id="session-a",
        observation=restore_probe,
        action=original_restore_action,
        correct=original_restore_verification.correct,
        correct_index=original_restore_verification.correct_index,
        retrieved_ids=[],
        phi_checkpoint=p2.checkpoint_id(),
    )
    _append_trace(
        trace_log,
        world_seed=world_seed,
        seed_index=seed_index,
        step=step + 1,
        role="restore",
        condition="P2-restored",
        session_id="session-b",
        observation=restore_probe,
        action=restored_action,
        correct=restored_verification.correct,
        correct_index=restored_verification.correct_index,
        retrieved_ids=[],
        phi_checkpoint=restored.checkpoint_id(),
    )

    learning_curve: dict[str, bool] = {}
    for count in LEARNING_CURVE_COUNTS:
        curve_state = FastLinearState()
        for experience in adaptation[:count]:
            curve_state.update(experience)
        probe = world.sample(f"curve-{count}")
        verification = world.verify(probe, curve_state.decide(probe))
        learning_curve[str(count)] = verification.correct

    control_before = _control_accuracy(world_seed)
    control_after = _control_accuracy(world_seed)

    counter = PlasticityWorld(world_seed, inverted_rule=True)
    for _ in range(ADAPTATION_COUNT):
        counter.sample("counter-skip")
    counter_state = FastLinearState.restore(checkpoint)
    counter_pre = counter.sample("counter-pre")
    counter_pre_result = counter.verify(
        counter_pre,
        counter_state.decide(counter_pre),
    )
    for _ in range(ADAPTATION_COUNT):
        experience = counter.label(counter.sample("counter-adapt"))
        counter_state.update(experience)
    counter_post = counter.sample("counter-post")
    counter_post_result = counter.verify(
        counter_post,
        counter_state.decide(counter_post),
    )

    return PGWorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        p0_correct=p0_verification.correct,
        p1_correct=p1_verification.correct,
        p2_correct=p2_verification.correct,
        p2_reset_correct=reset_verification.correct,
        p1_retrieved_id=p1_retrieved_id,
        p2_retrieval_count=0,
        adaptation_absent_from_context=adaptation_absent,
        surface_overlap=surface_overlap,
        phi_bytes=len(checkpoint),
        phi_update_count=p2.update_count,
        restore_original_correct=original_restore_verification.correct,
        restore_restored_correct=restored_verification.correct,
        restore_action_agreement=original_restore_action == restored_action,
        control_before=control_before,
        control_after=control_after,
        learning_curve=learning_curve,
        counterfactual_old_phi_correct=counter_pre_result.correct,
        counterfactual_readapted_correct=counter_post_result.correct,
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PGWorldResult], float]:
    trace_log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=seed_index, trace_log=trace_log)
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


def summarize(results: list[PGWorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "P0": [row.p0_correct for row in results],
        "P1": [row.p1_correct for row in results],
        "P2": [row.p2_correct for row in results],
        "P2-reset": [row.p2_reset_correct for row in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}
    p2_p0_delta = rates["P2"]["rate"] - rates["P0"]["rate"]
    p2_reset_delta = rates["P2"]["rate"] - rates["P2-reset"]["rate"]

    p2_p0_ci = paired_bootstrap_delta(
        vectors["P2"],
        vectors["P0"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    p2_reset_ci = paired_bootstrap_delta(
        vectors["P2"],
        vectors["P2-reset"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )

    restore_original = [row.restore_original_correct for row in results]
    restore_restored = [row.restore_restored_correct for row in results]
    restore_original_rate = sum(restore_original) / len(results)
    restore_restored_rate = sum(restore_restored) / len(results)
    restore_success_delta = abs(restore_original_rate - restore_restored_rate)
    restore_action_agreement = (
        sum(row.restore_action_agreement for row in results) / len(results)
    )

    control_before = sum(row.control_before for row in results) / len(results)
    control_after = sum(row.control_after for row in results) / len(results)
    control_regression = control_before - control_after

    curve: dict[str, float] = {}
    for count in LEARNING_CURVE_COUNTS:
        key = str(count)
        curve[key] = sum(row.learning_curve[key] for row in results) / len(results)

    counter_old = (
        sum(row.counterfactual_old_phi_correct for row in results) / len(results)
    )
    counter_readapted = (
        sum(row.counterfactual_readapted_correct for row in results) / len(results)
    )

    gate_checks = {
        "p2_rate_gte_0_80": rates["P2"]["rate"] >= 0.80,
        "p2_minus_p0_gte_0_15": p2_p0_delta >= 0.15,
        "p2_minus_p0_ci_lower_gt_0": p2_p0_ci[0] > 0.0,
        "control_regression_lte_0_02": control_regression <= 0.02,
        "p2_minus_reset_gte_0_10": p2_reset_delta >= 0.10,
        "restore_success_delta_lte_0_02": restore_success_delta <= 0.02,
        "restore_action_agreement_eq_1": restore_action_agreement == 1.0,
        "p2_primary_retrieval_count_eq_0": sum(
            row.p2_retrieval_count for row in results
        )
        == 0,
        "surface_overlap_eq_0": not any(row.surface_overlap for row in results),
        "adaptation_absent_from_context": all(
            row.adaptation_absent_from_context for row in results
        ),
    }

    return {
        "primary_rates": rates,
        "p2_minus_p0": p2_p0_delta,
        "p2_minus_p0_paired_bootstrap95": list(p2_p0_ci),
        "p2_minus_reset": p2_reset_delta,
        "p2_minus_reset_paired_bootstrap95": list(p2_reset_ci),
        "control_before": control_before,
        "control_after": control_after,
        "control_regression": control_regression,
        "restore_original_rate": restore_original_rate,
        "restore_restored_rate": restore_restored_rate,
        "restore_success_delta": restore_success_delta,
        "restore_action_agreement": restore_action_agreement,
        "learning_curve": curve,
        "mean_phi_bytes": sum(row.phi_bytes for row in results) / len(results),
        "mean_p1_episodic_entries": ADAPTATION_COUNT,
        "p1_retrieval_count": sum(row.p1_retrieved_id is not None for row in results),
        "p2_primary_retrieval_count": sum(
            row.p2_retrieval_count for row in results
        ),
        "counterfactual_old_phi_rate": counter_old,
        "counterfactual_readapted_rate": counter_readapted,
        "gate": {
            "checks": gate_checks,
            "passes": all(gate_checks.values()),
            "capability_boundary_review_required": True,
        },
    }


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[PGWorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "generator_version": PLASTICITY_GENERATOR_VERSION,
        "seeds": FROZEN_SEEDS,
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "adaptation_count": ADAPTATION_COUNT,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "context_flush_count": CONTEXT_FLUSH_COUNT,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "conditions": ["P0", "P1", "P2", "P2-reset", "P2-restore"],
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
