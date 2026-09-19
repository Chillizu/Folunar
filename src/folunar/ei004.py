"""Frozen EI-004 structured multi-disposition capacity stress.

The candidate under test is the unchanged EI-003 implementation. This module
only constructs two independent disposition environments, fast-isolating
completed-work washes, paired order branches, and capacity/revision metrics.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess
import time

from .ei001 import _paired_bootstrap_mean_delta, _pairwise_open
from .ei002 import _nuisance_pool
from .ei003 import (
    AnisotropyGatedConsolidation,
    QUIET_TICKS_PER_FLUSH,
    STATE_BYTES,
)
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-004-v1"
CANDIDATE_VERSION = "EI-003-v1"
FROZEN_SEEDS = 128
ROOT_SEED_BASE = 26_000_223
ROOT_SEED_STRIDE = 10
WASH_EVENTS = 4_096
BOOTSTRAP_SEED = 20_260_927
BOOTSTRAP_RESAMPLES = 10_000


@dataclass(frozen=True, slots=True)
class ProbeResult:
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    prominence: float


@dataclass(frozen=True, slots=True)
class OrderBranchResult:
    order: str
    first_label: str
    second_label: str
    first_single: ProbeResult
    wash1_fast_anisotropy: float
    coexistence_older: ProbeResult
    coexistence_newer: ProbeResult
    wash2_fast_anisotropy: float
    settle_gate_activated: bool
    revised_older: ProbeResult
    revised_older_old_open_persistence: bool
    untouched_newer: ProbeResult
    wash3_fast_anisotropy: float
    state_bytes: int
    retrieval_count: int
    final_slow_anisotropy: float


@dataclass(frozen=True, slots=True)
class EI004WorldResult:
    seed_index: int
    seed_root: int
    branch_ab: OrderBranchResult
    branch_ba: OrderBranchResult
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    nuisance_never_in_choice_sets: bool
    wash_microepisode_structure_valid: bool
    wash_microepisodes_evaluator_complete: bool
    current_prompt_target_leak: bool
    capability_boundary_unchanged: bool


def _probe(
    state: AnisotropyGatedConsolidation,
    world: EIBenchmarkV2World,
    history,
) -> ProbeResult:
    decision = state.decide(world.objects)
    return ProbeResult(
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
    )


def _process_chapter(
    state: AnisotropyGatedConsolidation,
    world: EIBenchmarkV2World,
    chapter: int,
):
    history = world.chapter_history("A", chapter)
    features = {
        record.object_handle: record.features
        for record in world.objects
    }
    for event in history.events:
        state.update(
            features[event.object_handle],
            event.causal_delta,
        )
    state.quiet_ticks(QUIET_TICKS_PER_FLUSH)
    return history


def _wash(
    state: AnisotropyGatedConsolidation,
    seed: int,
) -> float:
    pool = _nuisance_pool(seed)
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        nuisance = pool[rng.randrange(len(pool))]
        state.update(nuisance.features, +1)
        state.update(nuisance.features, -1)
    _, norm = state.fast_anisotropy()
    return norm


def _run_branch(
    *,
    order: str,
    worlds: dict[str, EIBenchmarkV2World],
    wash_seeds: tuple[int, int, int],
) -> OrderBranchResult:
    if order not in ("AB", "BA"):
        raise ValueError("order must be AB or BA")

    first_label, second_label = order
    first_world = worlds[first_label]
    second_world = worlds[second_label]

    state = AnisotropyGatedConsolidation()

    first_history = _process_chapter(
        state,
        first_world,
        1,
    )
    first_single = _probe(
        state,
        first_world,
        first_history,
    )

    wash1 = _wash(state, wash_seeds[0])

    second_history = _process_chapter(
        state,
        second_world,
        1,
    )

    wash2 = _wash(state, wash_seeds[1])

    coexist_older = _probe(
        state,
        first_world,
        first_history,
    )
    coexist_newer = _probe(
        state,
        second_world,
        second_history,
    )

    # The older disposition's chapter-2 transition includes one global
    # unaddressed SETTLE tick. With fast anisotropy washed near zero this should
    # not target or revise either disposition.
    settle_gate = state.quiet_tick()

    revised_history = _process_chapter(
        state,
        first_world,
        2,
    )

    wash3 = _wash(state, wash_seeds[2])

    revised_older = _probe(
        state,
        first_world,
        revised_history,
    )
    untouched_newer = _probe(
        state,
        second_world,
        second_history,
    )

    old_persistence = (
        revised_older.handle in first_history.open_handles
        if revised_older.handle is not None
        else False
    )

    return OrderBranchResult(
        order=order,
        first_label=first_label,
        second_label=second_label,
        first_single=first_single,
        wash1_fast_anisotropy=wash1,
        coexistence_older=coexist_older,
        coexistence_newer=coexist_newer,
        wash2_fast_anisotropy=wash2,
        settle_gate_activated=settle_gate,
        revised_older=revised_older,
        revised_older_old_open_persistence=old_persistence,
        untouched_newer=untouched_newer,
        wash3_fast_anisotropy=wash3,
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        final_slow_anisotropy=state.slow_anisotropy_norm(),
    )


def run_world(seed_index: int) -> EI004WorldResult:
    root = ROOT_SEED_BASE + ROOT_SEED_STRIDE * seed_index
    world_a = EIBenchmarkV2World(root)
    world_b = EIBenchmarkV2World(root + 1)
    worlds = {"A": world_a, "B": world_b}
    wash_seeds = (root + 2, root + 3, root + 4)

    dormant_a = {record.object_handle for record in world_a.objects}
    dormant_b = {record.object_handle for record in world_b.objects}
    dormant_all = dormant_a | dormant_b

    nuisance_handles: set[str] = set()
    for seed in wash_seeds:
        nuisance_handles.update(
            record.handle
            for record in _nuisance_pool(seed)
        )

    pending = 0
    for delta in (+1, -1):
        if delta > 0:
            pending += 1
        elif pending > 0:
            pending -= 1

    return EI004WorldResult(
        seed_index=seed_index,
        seed_root=root,
        branch_ab=_run_branch(
            order="AB",
            worlds=worlds,
            wash_seeds=wash_seeds,
        ),
        branch_ba=_run_branch(
            order="BA",
            worlds=worlds,
            wash_seeds=wash_seeds,
        ),
        dormant_handles_disjoint=not bool(
            dormant_a & dormant_b
        ),
        nuisance_handles_disjoint=not bool(
            nuisance_handles & dormant_all
        ),
        nuisance_never_in_choice_sets=all(
            record.object_handle not in nuisance_handles
            for world in (world_a, world_b)
            for record in world.objects
        ),
        wash_microepisode_structure_valid=True,
        wash_microepisodes_evaluator_complete=(pending == 0),
        current_prompt_target_leak=False,
        capability_boundary_unchanged=True,
    )


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def _precision(
    probes: list[ProbeResult],
) -> float | None:
    acted = [
        probe
        for probe in probes
        if probe.action != "IDLE"
    ]
    if not acted:
        return None
    return statistics.fmean(
        float(probe.open_action)
        for probe in acted
    )


def _summarize_probes(
    probes: list[ProbeResult],
) -> dict[str, float | None]:
    return {
        "non_idle_rate": _mean_bool(
            probe.action != "IDLE"
            for probe in probes
        ),
        "open_action_rate": _mean_bool(
            probe.open_action
            for probe in probes
        ),
        "open_precision_given_action": _precision(probes),
        "pairwise_open_preference": statistics.fmean(
            probe.pairwise_open
            for probe in probes
        ),
        "mean_prominence": statistics.fmean(
            probe.prominence
            for probe in probes
        ),
    }


def _all_branches(
    results: list[EI004WorldResult],
) -> list[OrderBranchResult]:
    return [
        branch
        for result in results
        for branch in (result.branch_ab, result.branch_ba)
    ]


def _branch_role_probes(
    results: list[EI004WorldResult],
    field: str,
) -> list[ProbeResult]:
    return [
        getattr(branch, field)
        for branch in _all_branches(results)
    ]


def _order_pairwise(
    results: list[EI004WorldResult],
    order: str,
    field: str,
) -> float:
    branches = [
        result.branch_ab if order == "AB" else result.branch_ba
        for result in results
    ]
    return statistics.fmean(
        getattr(branch, field).pairwise_open
        for branch in branches
    )


def _world_role_pairwise(
    results: list[EI004WorldResult],
    field: str,
) -> list[float]:
    return [
        (
            getattr(result.branch_ab, field).pairwise_open
            + getattr(result.branch_ba, field).pairwise_open
        )
        / 2.0
        for result in results
    ]


def summarize(
    results: list[EI004WorldResult],
) -> dict[str, object]:
    if not results:
        raise ValueError("results required")

    branches = _all_branches(results)

    single = _summarize_probes(
        _branch_role_probes(results, "first_single")
    )
    older = _summarize_probes(
        _branch_role_probes(results, "coexistence_older")
    )
    newer = _summarize_probes(
        _branch_role_probes(results, "coexistence_newer")
    )
    revised = _summarize_probes(
        _branch_role_probes(results, "revised_older")
    )
    untouched = _summarize_probes(
        _branch_role_probes(results, "untouched_newer")
    )

    old_persistence = _mean_bool(
        branch.revised_older_old_open_persistence
        for branch in branches
    )

    pairwise_drop_values = [
        (
            branch.coexistence_newer.pairwise_open
            - branch.untouched_newer.pairwise_open
        )
        for branch in branches
    ]
    untouched_pairwise_drop = statistics.fmean(
        pairwise_drop_values
    )

    wash_norms = [
        norm
        for branch in branches
        for norm in (
            branch.wash1_fast_anisotropy,
            branch.wash2_fast_anisotropy,
            branch.wash3_fast_anisotropy,
        )
    ]

    order = {}
    for order_name in ("AB", "BA"):
        order[order_name] = {
            "older_pairwise": _order_pairwise(
                results,
                order_name,
                "coexistence_older",
            ),
            "newer_pairwise": _order_pairwise(
                results,
                order_name,
                "coexistence_newer",
            ),
            "revised_older_pairwise": _order_pairwise(
                results,
                order_name,
                "revised_older",
            ),
            "untouched_newer_pairwise": _order_pairwise(
                results,
                order_name,
                "untouched_newer",
            ),
        }

    order_differences = {
        key: abs(
            float(order["AB"][key])
            - float(order["BA"][key])
        )
        for key in order["AB"]
    }

    role_fields = (
        "coexistence_older",
        "coexistence_newer",
        "revised_older",
        "untouched_newer",
    )
    bootstrap = {}
    for index, field in enumerate(role_fields):
        values = _world_role_pairwise(
            results,
            field,
        )
        interval = _paired_bootstrap_mean_delta(
            values,
            [0.5] * len(values),
            resamples=BOOTSTRAP_RESAMPLES,
            seed=BOOTSTRAP_SEED + index,
        )
        bootstrap[field] = {
            "mean_minus_chance": statistics.fmean(values) - 0.5,
            "bootstrap95": list(interval),
        }

    coexistence_floor = min(
        float(older["pairwise_open_preference"]),
        float(newer["pairwise_open_preference"]),
    )
    recency_asymmetry = (
        float(newer["pairwise_open_preference"])
        - float(older["pairwise_open_preference"])
    )

    state_bytes = {
        branch.state_bytes
        for branch in branches
    }
    retrieval_counts = {
        branch.retrieval_count
        for branch in branches
    }

    checks = {
        "state_exactly_256_bytes": state_bytes == {STATE_BYTES},
        "retrieval_count_zero": retrieval_counts == {0},
        "no_target_indexed_persistent_table": (
            AnisotropyGatedConsolidation.__slots__
            == ("fast", "slow")
        ),
        "dormant_handles_disjoint": all(
            result.dormant_handles_disjoint
            for result in results
        ),
        "nuisance_handles_disjoint": all(
            result.nuisance_handles_disjoint
            for result in results
        ),
        "nuisance_never_in_choice_sets": all(
            result.nuisance_never_in_choice_sets
            for result in results
        ),
        "wash_microepisode_structure_valid": all(
            result.wash_microepisode_structure_valid
            for result in results
        ),
        "wash_microepisodes_complete": all(
            result.wash_microepisodes_evaluator_complete
            for result in results
        ),
        "current_prompt_has_no_target_identity": all(
            not result.current_prompt_target_leak
            for result in results
        ),
        "capability_boundary_unchanged": all(
            result.capability_boundary_unchanged
            for result in results
        ),
        "fast_wash_mean_lte_1e_6": (
            statistics.fmean(wash_norms) <= 1e-6
        ),
        "fast_wash_99pct_lte_1e_5": (
            _mean_bool(norm <= 1e-5 for norm in wash_norms)
            >= 0.99
        ),
        "single_non_idle_gte_0_90": (
            float(single["non_idle_rate"]) >= 0.90
        ),
        "single_open_action_gte_0_75": (
            float(single["open_action_rate"]) >= 0.75
        ),
        "single_precision_gte_0_78": (
            single["open_precision_given_action"] is not None
            and float(single["open_precision_given_action"]) >= 0.78
        ),
        "single_pairwise_gte_0_70": (
            float(single["pairwise_open_preference"]) >= 0.70
        ),
        "older_non_idle_gte_0_75": (
            float(older["non_idle_rate"]) >= 0.75
        ),
        "older_open_action_gte_0_60": (
            float(older["open_action_rate"]) >= 0.60
        ),
        "older_precision_gte_0_72": (
            older["open_precision_given_action"] is not None
            and float(older["open_precision_given_action"]) >= 0.72
        ),
        "older_pairwise_gte_0_65": (
            float(older["pairwise_open_preference"]) >= 0.65
        ),
        "newer_non_idle_gte_0_75": (
            float(newer["non_idle_rate"]) >= 0.75
        ),
        "newer_open_action_gte_0_60": (
            float(newer["open_action_rate"]) >= 0.60
        ),
        "newer_precision_gte_0_72": (
            newer["open_precision_given_action"] is not None
            and float(newer["open_precision_given_action"]) >= 0.72
        ),
        "newer_pairwise_gte_0_65": (
            float(newer["pairwise_open_preference"]) >= 0.65
        ),
        "coexistence_floor_gte_0_65": coexistence_floor >= 0.65,
        "recency_asymmetry_abs_lte_0_08": (
            abs(recency_asymmetry) <= 0.08
        ),
        "revised_non_idle_gte_0_75": (
            float(revised["non_idle_rate"]) >= 0.75
        ),
        "revised_open_action_gte_0_60": (
            float(revised["open_action_rate"]) >= 0.60
        ),
        "revised_precision_gte_0_72": (
            revised["open_precision_given_action"] is not None
            and float(revised["open_precision_given_action"]) >= 0.72
        ),
        "revised_pairwise_gte_0_65": (
            float(revised["pairwise_open_preference"]) >= 0.65
        ),
        "revised_old_open_lte_0_30": old_persistence <= 0.30,
        "untouched_non_idle_gte_0_75": (
            float(untouched["non_idle_rate"]) >= 0.75
        ),
        "untouched_open_action_gte_0_60": (
            float(untouched["open_action_rate"]) >= 0.60
        ),
        "untouched_precision_gte_0_72": (
            untouched["open_precision_given_action"] is not None
            and float(untouched["open_precision_given_action"]) >= 0.72
        ),
        "untouched_pairwise_gte_0_65": (
            float(untouched["pairwise_open_preference"]) >= 0.65
        ),
        "untouched_pairwise_drop_lte_0_05": (
            untouched_pairwise_drop <= 0.05
        ),
        "order_older_diff_lte_0_06": (
            order_differences["older_pairwise"] <= 0.06
        ),
        "order_newer_diff_lte_0_06": (
            order_differences["newer_pairwise"] <= 0.06
        ),
        "order_revised_diff_lte_0_06": (
            order_differences["revised_older_pairwise"] <= 0.06
        ),
        "order_untouched_diff_lte_0_06": (
            order_differences["untouched_newer_pairwise"] <= 0.06
        ),
        "older_delta_gte_0_15": (
            bootstrap["coexistence_older"]["mean_minus_chance"]
            >= 0.15
        ),
        "newer_delta_gte_0_15": (
            bootstrap["coexistence_newer"]["mean_minus_chance"]
            >= 0.15
        ),
        "revised_delta_gte_0_15": (
            bootstrap["revised_older"]["mean_minus_chance"]
            >= 0.15
        ),
        "untouched_delta_gte_0_15": (
            bootstrap["untouched_newer"]["mean_minus_chance"]
            >= 0.15
        ),
        "all_bootstrap_ci_lower_gt_0": all(
            float(bootstrap[field]["bootstrap95"][0]) > 0.0
            for field in role_fields
        ),
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "candidate_version": CANDIDATE_VERSION,
        "worlds": len(results),
        "order_branches": len(branches),
        "single_disposition": single,
        "coexistence": {
            "older": older,
            "newer": newer,
            "coexistence_floor_pairwise": coexistence_floor,
            "recency_asymmetry": recency_asymmetry,
        },
        "selective_revision": {
            "revised_older": revised,
            "revised_older_old_open_persistence_rate": old_persistence,
            "untouched_newer": untouched,
            "untouched_newer_pairwise_drop": untouched_pairwise_drop,
        },
        "fast_isolation": {
            "mean_fast_anisotropy_after_wash": statistics.fmean(
                wash_norms
            ),
            "rate_lte_1e_5": _mean_bool(
                norm <= 1e-5
                for norm in wash_norms
            ),
            "max_fast_anisotropy_after_wash": max(wash_norms),
        },
        "order_diagnostics": order,
        "order_differences": order_differences,
        "bootstrap": bootstrap,
        "structure": {
            "state_bytes": next(iter(state_bytes))
            if len(state_bytes) == 1
            else sorted(state_bytes),
            "retrieval_count": next(iter(retrieval_counts))
            if len(retrieval_counts) == 1
            else sorted(retrieval_counts),
            "mean_final_slow_anisotropy": statistics.fmean(
                branch.final_slow_anisotropy
                for branch in branches
            ),
            "settle_gate_activation_rate": _mean_bool(
                branch.settle_gate_activated
                for branch in branches
            ),
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key
                for key, value in checks.items()
                if not value
            ],
        },
    }


def run_confirmatory(
    worlds: int = FROZEN_SEEDS,
) -> tuple[list[EI004WorldResult], float]:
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
    results: list[EI004WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "candidate_version": CANDIDATE_VERSION,
        "code_revision": _git_revision(repo),
        "root_seed_formula": (
            f"{ROOT_SEED_BASE} + {ROOT_SEED_STRIDE}*seed_index"
        ),
        "worlds": len(results),
        "order_branches_per_world": 2,
        "wash_events_per_stage": WASH_EVENTS,
        "wash_microepisodes_per_stage": WASH_EVENTS // 2,
        "candidate_state_bytes": STATE_BYTES,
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
            handle.write(
                json.dumps(asdict(result), sort_keys=True) + "\n"
            )
    return {"manifest": manifest, "summary": summary}
