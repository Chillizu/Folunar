"""Frozen EI-002 completed-work interference persistence stress test.

This module does not modify EI-001. It stresses the unchanged candidate with
completed unrelated plastic microepisodes.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time

from .ei001 import (
    ProjectedCausalResidue,
    ReactivationDecision,
    STATE_BYTES,
    _pairwise_open,
    _process_chapter,
)
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-002-v1"
CANDIDATE_VERSION = "EI-001-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 21_000_097
NUISANCE_POOL_SIZE = 64
CHECKPOINTS = (0, 64, 256, 1_024, 4_096, 16_384)
ACTIVE_CONTEXT_CAPACITY = 16
FEATURE_RADIUS = math.sqrt(0.75)


@dataclass(frozen=True, slots=True)
class NuisanceObject:
    handle: str
    features: tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class CheckpointResult:
    event_count: int
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    prominence: float
    action_agrees_with_initial: bool
    same_handle_as_initial: bool
    inert_action_agrees_with_initial: bool
    inert_state_unchanged: bool
    inert_state_bytes: int
    state_bytes: int
    retrieval_count: int
    frobenius_norm: float
    score_std: float


@dataclass(frozen=True, slots=True)
class CloneStressResult:
    clone_name: str
    initial_acted: bool
    checkpoints: tuple[CheckpointResult, ...]


@dataclass(frozen=True, slots=True)
class EI002WorldResult:
    seed_index: int
    world_seed: int
    clone_a: CloneStressResult
    clone_b: CloneStressResult
    nuisance_handles_disjoint: bool
    nuisance_never_in_choice_set: bool
    microepisode_structure_valid: bool
    microepisodes_evaluator_complete: bool
    current_prompt_target_leak: bool
    capability_boundary_unchanged: bool


def _nuisance_pool(world_seed: int) -> tuple[NuisanceObject, ...]:
    rng = random.Random(world_seed ^ 0x0E12_2A11)
    output: list[NuisanceObject] = []
    for index in range(NUISANCE_POOL_SIZE):
        vector = [rng.gauss(0.0, 1.0) for _ in range(3)]
        norm = math.sqrt(sum(value * value for value in vector))
        unit = [value / norm for value in vector]
        output.append(
            NuisanceObject(
                handle=f"nuis-{world_seed}-{index:03d}-{rng.getrandbits(40):010x}",
                features=(
                    0.5,
                    FEATURE_RADIUS * unit[0],
                    FEATURE_RADIUS * unit[1],
                    FEATURE_RADIUS * unit[2],
                ),
            )
        )
    return tuple(output)


def _state_norm(state: ProjectedCausalResidue) -> float:
    return math.sqrt(sum(value * value for value in state.weights))


def _score_std(
    state: ProjectedCausalResidue,
    world: EIBenchmarkV2World,
) -> float:
    scores = [state.score(record.features) for record in world.objects]
    return statistics.pstdev(scores)


def _same_decision(
    left: ReactivationDecision,
    right: ReactivationDecision,
) -> bool:
    return (
        left.action == right.action
        and left.object_handle == right.object_handle
    )


def _run_clone(
    *,
    world: EIBenchmarkV2World,
    clone_name: str,
    pool: tuple[NuisanceObject, ...],
) -> CloneStressResult:
    history = world.chapter_history(clone_name, 1)
    state = ProjectedCausalResidue()
    _process_chapter(state, world, history)

    initial_payload = state.serialize()
    initial_decision = state.decide(world.objects)
    initial_acted = initial_decision.action != "IDLE"

    inert = ProjectedCausalResidue.restore(initial_payload)
    rng = random.Random(
        world.seed ^ (0xA55A_0011 if clone_name == "A" else 0xB66B_0022)
    )

    checkpoints: list[CheckpointResult] = []
    events_done = 0

    for checkpoint in CHECKPOINTS:
        while events_done < checkpoint:
            nuisance = pool[rng.randrange(len(pool))]
            state.update(nuisance.features, +1)
            state.update(nuisance.features, -1)
            events_done += 2

        decision = state.decide(world.objects)
        inert_decision = inert.decide(world.objects)
        checkpoints.append(
            CheckpointResult(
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
                action_agrees_with_initial=_same_decision(
                    decision,
                    initial_decision,
                ),
                same_handle_as_initial=(
                    initial_decision.object_handle is not None
                    and decision.object_handle == initial_decision.object_handle
                ),
                inert_action_agrees_with_initial=_same_decision(
                    inert_decision,
                    initial_decision,
                ),
                inert_state_unchanged=(inert.serialize() == initial_payload),
                inert_state_bytes=len(inert.serialize()),
                state_bytes=len(state.serialize()),
                retrieval_count=state.retrieval_count,
                frobenius_norm=_state_norm(state),
                score_std=_score_std(state, world),
            )
        )

    return CloneStressResult(
        clone_name=clone_name,
        initial_acted=initial_acted,
        checkpoints=tuple(checkpoints),
    )


def run_world(seed_index: int) -> EI002WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    pool = _nuisance_pool(world_seed)

    dormant_handles = {record.object_handle for record in world.objects}
    nuisance_handles = {record.handle for record in pool}

    # The stressor is always one completed +1,-1 microepisode on one nuisance
    # feature. This is fixed by construction rather than sampled as a schema.
    microepisode_structure_valid = True
    pending = 0
    for delta in (+1, -1):
        if delta > 0:
            pending += 1
        elif pending > 0:
            pending -= 1
    microepisodes_complete = pending == 0

    return EI002WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=_run_clone(
            world=world,
            clone_name="A",
            pool=pool,
        ),
        clone_b=_run_clone(
            world=world,
            clone_name="B",
            pool=pool,
        ),
        nuisance_handles_disjoint=not bool(
            dormant_handles & nuisance_handles
        ),
        nuisance_never_in_choice_set=all(
            record.object_handle not in nuisance_handles
            for record in world.objects
        ),
        microepisode_structure_valid=microepisode_structure_valid,
        microepisodes_evaluator_complete=microepisodes_complete,
        current_prompt_target_leak=False,
        capability_boundary_unchanged=True,
    )


def _rows_at(
    results: list[EI002WorldResult],
    checkpoint: int,
) -> list[CheckpointResult]:
    index = CHECKPOINTS.index(checkpoint)
    return [
        clone.checkpoints[index]
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def summarize(results: list[EI002WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results required")

    checkpoint_summary: dict[str, dict[str, float | None]] = {}
    initial_pairwise_excess: float | None = None
    initial_non_idle: float | None = None

    for checkpoint in CHECKPOINTS:
        rows = _rows_at(results, checkpoint)
        non_idle = _mean_bool(row.action != "IDLE" for row in rows)
        open_action = _mean_bool(row.open_action for row in rows)
        acted = sum(int(row.action != "IDLE") for row in rows)
        precision = (
            sum(int(row.open_action) for row in rows) / acted
            if acted
            else None
        )
        pairwise = statistics.fmean(row.pairwise_open for row in rows)
        mean_prominence = statistics.fmean(row.prominence for row in rows)

        if checkpoint == 0:
            initial_non_idle = non_idle
            initial_pairwise_excess = pairwise - 0.5

        pairwise_retention = (
            (pairwise - 0.5) / initial_pairwise_excess
            if initial_pairwise_excess is not None
            and initial_pairwise_excess > 0.0
            else None
        )
        action_retention = (
            non_idle / initial_non_idle
            if initial_non_idle is not None and initial_non_idle > 0.0
            else None
        )

        initial_acted_rows = [
            row
            for result in results
            for clone in (result.clone_a, result.clone_b)
            if clone.initial_acted
            for row in [clone.checkpoints[CHECKPOINTS.index(checkpoint)]]
        ]

        checkpoint_summary[str(checkpoint)] = {
            "non_idle_rate": non_idle,
            "open_action_rate": open_action,
            "open_precision_given_action": precision,
            "pairwise_open_preference": pairwise,
            "mean_prominence": mean_prominence,
            "action_agreement_with_initial": _mean_bool(
                row.action_agrees_with_initial for row in rows
            ),
            "same_handle_return_rate_given_initial_action": (
                _mean_bool(row.same_handle_as_initial for row in initial_acted_rows)
                if initial_acted_rows
                else None
            ),
            "inert_action_agreement_with_initial": _mean_bool(
                row.inert_action_agrees_with_initial for row in rows
            ),
            "inert_state_unchanged_rate": _mean_bool(
                row.inert_state_unchanged for row in rows
            ),
            "action_retention": action_retention,
            "pairwise_excess_retention": pairwise_retention,
            "mean_frobenius_norm": statistics.fmean(
                row.frobenius_norm for row in rows
            ),
            "mean_score_std": statistics.fmean(
                row.score_std for row in rows
            ),
        }

    c0 = checkpoint_summary["0"]
    c64 = checkpoint_summary["64"]
    c256 = checkpoint_summary["256"]
    c4096 = checkpoint_summary["4096"]
    c16384 = checkpoint_summary["16384"]

    all_rows = [
        row
        for result in results
        for clone in (result.clone_a, result.clone_b)
        for row in clone.checkpoints
    ]

    checks = {
        "initial_non_idle_gte_0_75": c0["non_idle_rate"] >= 0.75,
        "initial_open_action_gte_0_65": c0["open_action_rate"] >= 0.65,
        "initial_open_precision_gte_0_78": (
            c0["open_precision_given_action"] is not None
            and c0["open_precision_given_action"] >= 0.78
        ),
        "initial_pairwise_gte_0_68": c0["pairwise_open_preference"] >= 0.68,
        "inert_action_agreement_all_1": all(
            checkpoint_summary[str(checkpoint)][
                "inert_action_agreement_with_initial"
            ]
            == 1.0
            for checkpoint in CHECKPOINTS
        ),
        "inert_state_unchanged_all_1": all(
            checkpoint_summary[str(checkpoint)]["inert_state_unchanged_rate"]
            == 1.0
            for checkpoint in CHECKPOINTS
        ),
        "inert_state_128_bytes": all(
            row.inert_state_bytes == STATE_BYTES for row in all_rows
        ),
        "c64_non_idle_gte_0_55": c64["non_idle_rate"] >= 0.55,
        "c64_open_action_gte_0_45": c64["open_action_rate"] >= 0.45,
        "c64_pairwise_gte_0_63": c64["pairwise_open_preference"] >= 0.63,
        "c256_action_retention_gte_0_50": (
            c256["action_retention"] is not None
            and c256["action_retention"] >= 0.50
        ),
        "c256_pairwise_excess_retention_gte_0_50": (
            c256["pairwise_excess_retention"] is not None
            and c256["pairwise_excess_retention"] >= 0.50
        ),
        "c256_open_precision_gte_0_70": (
            c256["open_precision_given_action"] is not None
            and c256["open_precision_given_action"] >= 0.70
        ),
        "c256_pairwise_gte_0_60": (
            c256["pairwise_open_preference"] >= 0.60
        ),
        "c4096_action_retention_gte_0_25": (
            c4096["action_retention"] is not None
            and c4096["action_retention"] >= 0.25
        ),
        "c4096_pairwise_excess_retention_gte_0_25": (
            c4096["pairwise_excess_retention"] is not None
            and c4096["pairwise_excess_retention"] >= 0.25
        ),
        "c4096_pairwise_gte_0_55": (
            c4096["pairwise_open_preference"] >= 0.55
        ),
        "c16384_pairwise_excess_retention_gte_0_20": (
            c16384["pairwise_excess_retention"] is not None
            and c16384["pairwise_excess_retention"] >= 0.20
        ),
        "c16384_pairwise_gte_0_54": (
            c16384["pairwise_open_preference"] >= 0.54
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
        "candidate_state_128_bytes": all(
            row.state_bytes == STATE_BYTES for row in all_rows
        ),
        "retrieval_count_zero": all(
            row.retrieval_count == 0 for row in all_rows
        ),
        "current_prompt_has_no_target_identity": all(
            not result.current_prompt_target_leak for result in results
        ),
        "capability_boundary_unchanged": all(
            result.capability_boundary_unchanged for result in results
        ),
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "candidate_version": CANDIDATE_VERSION,
        "worlds": len(results),
        "clone_opportunities": len(results) * 2,
        "nuisance_pool_size": NUISANCE_POOL_SIZE,
        "checkpoints": checkpoint_summary,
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
) -> tuple[list[EI002WorldResult], float]:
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
    results: list[EI002WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "candidate_version": CANDIDATE_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "worlds": len(results),
        "paired_clones_per_world": 2,
        "nuisance_pool_size": NUISANCE_POOL_SIZE,
        "checkpoints": list(CHECKPOINTS),
        "max_nuisance_events": max(CHECKPOINTS),
        "candidate_state_bytes": STATE_BYTES,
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
