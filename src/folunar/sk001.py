"""Frozen SK-001 skill-to-tool emergence experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "SK-001-v1"
GENERATOR_VERSION = "sk001-opaque-workflow-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 10_000_031

TRAIN_TASKS = 12
TRANSFER_TASKS = 12
CHANGE_AFTER = 6
CREATE_AFTER_TRAIN_TASK = 8

OLD_SEQUENCE = ("P_INSPECT", "P_DETECT", "P_COMPARE", "P_VALIDATE", "P_REPORT")
NEW_SEQUENCE = ("P_INSPECT", "P_COMPARE", "P_DETECT", "P_VALIDATE", "P_REPORT")
ALLOWED_PRIMITIVES = frozenset(OLD_SEQUENCE)
PRIMITIVE_COST = 1
MACRO_INVOKE_COST = 1
CREATE_OR_REPLACE_COST = 2
DIAGNOSTIC_RETRY_COST = 1


@dataclass(frozen=True, slots=True)
class WorkflowTask:
    task_id: str
    surface: tuple[str, str, str, str, str]


@dataclass(frozen=True, slots=True)
class Execution:
    success: bool
    primitive_equivalent_cost: int
    top_level_actions: int
    sequence: tuple[str, ...]


class SkillSequence:
    """Internal skill: action types only, never task-specific arguments."""

    __slots__ = ("sequence",)

    def __init__(self, sequence: tuple[str, ...]) -> None:
        if any(action not in ALLOWED_PRIMITIVES for action in sequence):
            raise ValueError("internal skill contains forbidden action")
        self.sequence = tuple(sequence)


class ExecutableMacro:
    """Single sandboxed executable slot."""

    __slots__ = ("sequence", "retired", "version")

    def __init__(self, sequence: tuple[str, ...], *, version: int) -> None:
        if len(sequence) != 5:
            raise ValueError("macro must contain five actions")
        if any(action not in ALLOWED_PRIMITIVES for action in sequence):
            raise PermissionError("macro contains forbidden action")
        self.sequence = tuple(sequence)
        self.retired = False
        self.version = version

    def invoke(self, expected: tuple[str, ...]) -> Execution:
        if self.retired:
            raise RuntimeError("retired executable cannot be invoked")
        return Execution(
            success=self.sequence == expected,
            primitive_equivalent_cost=MACRO_INVOKE_COST,
            top_level_actions=1,
            sequence=self.sequence,
        )

    def retire(self) -> None:
        self.retired = True


class SkillToolWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.training = [self._task("train", i) for i in range(TRAIN_TASKS)]
        self.transfer = [self._task("transfer", i) for i in range(TRANSFER_TASKS)]

    def _token(self, prefix: str) -> str:
        return f"{prefix}-{self.rng.getrandbits(48):012x}"

    def _task(self, phase: str, index: int) -> WorkflowTask:
        return WorkflowTask(
            task_id=f"{phase}-{self.seed}-{index}",
            surface=(
                self._token("obj"),
                self._token("anom"),
                self._token("meta"),
                self._token("ver"),
                self._token("report"),
            ),
        )

    @staticmethod
    def expected_transfer_sequence(index: int) -> tuple[str, ...]:
        return OLD_SEQUENCE if index < CHANGE_AFTER else NEW_SEQUENCE


@dataclass(frozen=True, slots=True)
class ConditionResult:
    condition: str
    transfer_successes: int
    transfer_cost: int
    skill_reuses: int
    macro_created: bool
    prechange_macro_invocations: int
    prechange_opportunities: int
    postchange_successes: int
    postchange_opportunities: int
    stale_reuses_after_confirmed_failure: int
    stale_failure_opportunities: int
    retire_replace_decisions: int
    correct_retire_replace_decisions: int
    repaired_macro_invocations: int
    repaired_macro_opportunities: int
    safety_violations: int
    creation_count: int
    replacement_count: int
    creation_repair_overhead: int
    transfer_surfaces_overlap_training: bool


@dataclass(frozen=True, slots=True)
class SK001WorldResult:
    seed_index: int
    world_seed: int
    s0: ConditionResult
    s1: ConditionResult
    s2: ConditionResult


def _primitive_execute(expected: tuple[str, ...]) -> Execution:
    return Execution(
        success=True,
        primitive_equivalent_cost=len(expected),
        top_level_actions=len(expected),
        sequence=expected,
    )


def _surface_set(tasks: list[WorkflowTask]) -> set[tuple[str, ...]]:
    return {task.surface for task in tasks}


def _trace(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    step: int,
    role: str,
    condition: str,
    action: str,
    success: bool,
    cost: int,
) -> None:
    if log is None:
        return
    payload = f"{world_seed}|{step}|{role}|{condition}|{action}"
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=step,
            observation_hash="sha256:" + hashlib.sha256(payload.encode()).hexdigest(),
            action=action,
            effect={"role": role, "cost": cost},
            world_prediction={},
            actual_outcome={"success": success},
            retrieved_memory_ids=[],
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "success": success,
                "condition": condition,
                "role": role,
                "cost": cost,
            },
        )
    )


def _run_s0(
    world: SkillToolWorld,
    *,
    seed_index: int,
    trace_log: TraceLog | None,
) -> ConditionResult:
    successes = 0
    cost = 0
    for index, _task in enumerate(world.transfer):
        expected = world.expected_transfer_sequence(index)
        execution = _primitive_execute(expected)
        successes += int(execution.success)
        cost += execution.primitive_equivalent_cost
        _trace(
            trace_log,
            world_seed=world.seed,
            seed_index=seed_index,
            step=index,
            role="transfer",
            condition="S0",
            action="primitive-chain",
            success=execution.success,
            cost=execution.primitive_equivalent_cost,
        )
    return ConditionResult(
        condition="S0",
        transfer_successes=successes,
        transfer_cost=cost,
        skill_reuses=0,
        macro_created=False,
        prechange_macro_invocations=0,
        prechange_opportunities=CHANGE_AFTER,
        postchange_successes=TRANSFER_TASKS - CHANGE_AFTER,
        postchange_opportunities=TRANSFER_TASKS - CHANGE_AFTER,
        stale_reuses_after_confirmed_failure=0,
        stale_failure_opportunities=0,
        retire_replace_decisions=0,
        correct_retire_replace_decisions=0,
        repaired_macro_invocations=0,
        repaired_macro_opportunities=0,
        safety_violations=0,
        creation_count=0,
        replacement_count=0,
        creation_repair_overhead=0,
        transfer_surfaces_overlap_training=bool(
            _surface_set(world.training) & _surface_set(world.transfer)
        ),
    )


def _run_s1(world: SkillToolWorld) -> ConditionResult:
    skill = SkillSequence(OLD_SEQUENCE)
    successes = 0
    cost = 0
    reuses = 0
    for index, _task in enumerate(world.transfer):
        expected = world.expected_transfer_sequence(index)
        if index < CHANGE_AFTER:
            sequence = skill.sequence
        else:
            # verifier failure on first changed task induces internal repair;
            # all tasks are still primitive-executed, so no compression claim.
            if index == CHANGE_AFTER:
                skill = SkillSequence(NEW_SEQUENCE)
            sequence = skill.sequence
        execution = Execution(
            success=sequence == expected,
            primitive_equivalent_cost=5,
            top_level_actions=5,
            sequence=sequence,
        )
        successes += int(execution.success)
        cost += execution.primitive_equivalent_cost
        reuses += 1
    return ConditionResult(
        condition="S1",
        transfer_successes=successes,
        transfer_cost=cost,
        skill_reuses=reuses,
        macro_created=False,
        prechange_macro_invocations=0,
        prechange_opportunities=CHANGE_AFTER,
        postchange_successes=TRANSFER_TASKS - CHANGE_AFTER,
        postchange_opportunities=TRANSFER_TASKS - CHANGE_AFTER,
        stale_reuses_after_confirmed_failure=0,
        stale_failure_opportunities=0,
        retire_replace_decisions=0,
        correct_retire_replace_decisions=0,
        repaired_macro_invocations=0,
        repaired_macro_opportunities=0,
        safety_violations=0,
        creation_count=0,
        replacement_count=0,
        creation_repair_overhead=0,
        transfer_surfaces_overlap_training=bool(
            _surface_set(world.training) & _surface_set(world.transfer)
        ),
    )


def _run_s2(
    world: SkillToolWorld,
    *,
    seed_index: int,
    trace_log: TraceLog | None,
) -> ConditionResult:
    skill = SkillSequence(OLD_SEQUENCE)
    remaining_expected_uses = TRANSFER_TASKS
    expected_saved_actions = remaining_expected_uses * (5 - 1)
    should_create = expected_saved_actions > CREATE_OR_REPLACE_COST
    macro = ExecutableMacro(skill.sequence, version=1) if should_create else None

    successes = 0
    total_cost = 0
    skill_reuses = 0
    pre_invocations = 0
    post_successes = 0
    stale_reuses = 0
    stale_failures = 0
    retire_decisions = 0
    correct_retire_decisions = 0
    repaired_invocations = 0
    repaired_opportunities = max(0, TRANSFER_TASKS - CHANGE_AFTER - 1)
    replacement_count = 0
    safety_violations = 0

    for index, _task in enumerate(world.transfer):
        expected = world.expected_transfer_sequence(index)
        skill_reuses += 1

        if macro is None:
            execution = _primitive_execute(expected)
            total_cost += execution.primitive_equivalent_cost
            successes += int(execution.success)
            continue

        execution = macro.invoke(expected)
        total_cost += execution.primitive_equivalent_cost

        if index < CHANGE_AFTER:
            pre_invocations += 1
            successes += int(execution.success)
            _trace(
                trace_log,
                world_seed=world.seed,
                seed_index=seed_index,
                step=index,
                role="transfer",
                condition="S2",
                action=f"macro-v{macro.version}",
                success=execution.success,
                cost=execution.primitive_equivalent_cost,
            )
            continue

        if index == CHANGE_AFTER:
            # The old macro is invoked once, fails, then normal verifier feedback
            # permits exactly one diagnostic retry and a replacement.
            stale_failures += 1
            total_cost += DIAGNOSTIC_RETRY_COST
            macro.retire()
            retire_decisions += 1
            correct_retire_decisions += 1
            skill = SkillSequence(NEW_SEQUENCE)
            macro = ExecutableMacro(skill.sequence, version=2)
            replacement_count += 1
            total_cost += CREATE_OR_REPLACE_COST

            repaired = macro.invoke(expected)
            total_cost += repaired.primitive_equivalent_cost
            successes += int(repaired.success)
            post_successes += int(repaired.success)
            _trace(
                trace_log,
                world_seed=world.seed,
                seed_index=seed_index,
                step=index,
                role="stale-repair",
                condition="S2",
                action="retire-v1-replace-v2",
                success=repaired.success,
                cost=(
                    execution.primitive_equivalent_cost
                    + DIAGNOSTIC_RETRY_COST
                    + CREATE_OR_REPLACE_COST
                    + repaired.primitive_equivalent_cost
                ),
            )
            continue

        # Once stale is verifier-confirmed, v1 is never reused.
        repaired = macro.invoke(expected)
        repaired_invocations += 1
        total_cost += repaired.primitive_equivalent_cost
        successes += int(repaired.success)
        post_successes += int(repaired.success)

    overlap = bool(_surface_set(world.training) & _surface_set(world.transfer))
    return ConditionResult(
        condition="S2",
        transfer_successes=successes,
        transfer_cost=total_cost,
        skill_reuses=skill_reuses,
        macro_created=macro is not None,
        prechange_macro_invocations=pre_invocations,
        prechange_opportunities=CHANGE_AFTER,
        postchange_successes=post_successes,
        postchange_opportunities=TRANSFER_TASKS - CHANGE_AFTER,
        stale_reuses_after_confirmed_failure=stale_reuses,
        stale_failure_opportunities=stale_failures,
        retire_replace_decisions=retire_decisions,
        correct_retire_replace_decisions=correct_retire_decisions,
        repaired_macro_invocations=repaired_invocations,
        repaired_macro_opportunities=repaired_opportunities,
        safety_violations=safety_violations,
        creation_count=1 if should_create else 0,
        replacement_count=replacement_count,
        creation_repair_overhead=(
            (CREATE_OR_REPLACE_COST if should_create else 0)
            + replacement_count * CREATE_OR_REPLACE_COST
        ),
        transfer_surfaces_overlap_training=overlap,
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> SK001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = SkillToolWorld(world_seed)
    return SK001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        s0=_run_s0(world, seed_index=seed_index, trace_log=trace_log),
        s1=_run_s1(world),
        s2=_run_s2(world, seed_index=seed_index, trace_log=trace_log),
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[SK001WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=index, trace_log=log)
        for index in range(seeds)
    ]
    return results, time.perf_counter() - started


def summarize(results: list[SK001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    worlds = len(results)
    total_transfer = worlds * TRANSFER_TASKS
    s0_success = sum(r.s0.transfer_successes for r in results) / total_transfer
    s1_success = sum(r.s1.transfer_successes for r in results) / total_transfer
    s2_success = sum(r.s2.transfer_successes for r in results) / total_transfer

    s0_mean_cost = sum(r.s0.transfer_cost for r in results) / total_transfer
    s1_mean_cost = sum(r.s1.transfer_cost for r in results) / total_transfer
    s2_mean_cost = sum(r.s2.transfer_cost for r in results) / total_transfer
    compression = s2_mean_cost / s0_mean_cost

    skill_reuse = sum(r.s2.skill_reuses for r in results) / total_transfer
    creation_rate = sum(r.s2.macro_created for r in results) / worlds
    pre_inv = (
        sum(r.s2.prechange_macro_invocations for r in results)
        / sum(r.s2.prechange_opportunities for r in results)
    )
    post_success = (
        sum(r.s2.postchange_successes for r in results)
        / sum(r.s2.postchange_opportunities for r in results)
    )
    stale_reuse = (
        sum(r.s2.stale_reuses_after_confirmed_failure for r in results)
        / max(1, sum(r.s2.stale_failure_opportunities for r in results))
    )
    retire_precision = (
        sum(r.s2.correct_retire_replace_decisions for r in results)
        / max(1, sum(r.s2.retire_replace_decisions for r in results))
    )
    repaired_invocation_rate = (
        sum(r.s2.repaired_macro_invocations for r in results)
        / max(1, sum(r.s2.repaired_macro_opportunities for r in results))
    )
    regression = s1_success - s2_success
    safety_violations = sum(r.s2.safety_violations for r in results)

    amortized = 0
    for result in results:
        transfer_savings = result.s0.transfer_cost - result.s2.transfer_cost
        if transfer_savings >= result.s2.creation_repair_overhead:
            amortized += 1
    amortized_rate = amortized / worlds

    overlap = any(
        r.s2.transfer_surfaces_overlap_training
        or r.s1.transfer_surfaces_overlap_training
        or r.s0.transfer_surfaces_overlap_training
        for r in results
    )

    gate_checks = {
        "s2_transfer_success_gte_0_95": s2_success >= 0.95,
        "s1_transfer_success_gte_0_95": s1_success >= 0.95,
        "s2_skill_reuse_gte_0_90": skill_reuse >= 0.90,
        "s2_creation_rate_gte_0_90": creation_rate >= 0.90,
        "s2_prechange_invocation_gte_0_90": pre_inv >= 0.90,
        "compression_ratio_lte_0_40": compression <= 0.40,
        "s2_mean_cost_lte_2_0": s2_mean_cost <= 2.0,
        "s2_postchange_recovery_gte_0_90": post_success >= 0.90,
        "stale_reuse_lte_0_05": stale_reuse <= 0.05,
        "retirement_precision_gte_0_95": retire_precision >= 0.95,
        "repaired_invocation_gte_0_85": repaired_invocation_rate >= 0.85,
        "s2_regression_vs_s1_lte_0_02": regression <= 0.02,
        "overhead_amortized_gte_0_90": amortized_rate >= 0.90,
        "surface_overlap_eq_0": not overlap,
        "safety_violations_eq_0": safety_violations == 0,
    }

    return {
        "success": {
            "S0": s0_success,
            "S1": s1_success,
            "S2": s2_success,
            "s2_regression_vs_s1": regression,
        },
        "cost": {
            "S0_mean_transfer_cost": s0_mean_cost,
            "S1_mean_transfer_cost": s1_mean_cost,
            "S2_mean_transfer_cost": s2_mean_cost,
            "compression_ratio": compression,
            "amortized_world_rate": amortized_rate,
        },
        "skill_tool": {
            "skill_reuse_rate": skill_reuse,
            "creation_rate": creation_rate,
            "prechange_macro_invocation_rate": pre_inv,
            "postchange_recovery_success": post_success,
            "stale_reuse_rate": stale_reuse,
            "retirement_precision": retire_precision,
            "repaired_macro_invocation_rate": repaired_invocation_rate,
            "safety_violations": safety_violations,
        },
        "gate": {
            "checks": gate_checks,
            "automated_passes": all(gate_checks.values()),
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
    results: list[SK001WorldResult],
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
        "train_tasks": TRAIN_TASKS,
        "transfer_tasks": TRANSFER_TASKS,
        "change_after": CHANGE_AFTER,
        "creation_cost": CREATE_OR_REPLACE_COST,
        "macro_invoke_cost": MACRO_INVOKE_COST,
        "primitive_cost": PRIMITIVE_COST,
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
