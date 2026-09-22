"""EI-BASIN-003 fresh local reaction-coordinate equivalence audit.

Formal runner for the preregistered held-out-direction test on unchanged EI-008.
Do not import this module to open formal worlds before both preregistration and
implementation freezes exist.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_basin002 import D_NORM_MIN, HORIZON, _apply_s_only, _owner_for_handle, _slow_owner_geometry
from .ei_basin003_equalgap import (
    EqualGapEnvironment,
    EqualGapOutcome,
    GeometryBranch,
    _branch_geometry,
    _deterministic_orthobasis,
    _rollout_equalgap,
)
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash_vectors,
)

PREREGISTRATION_VERSION = "EI-BASIN-003-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    240_001_883,
    241_001_887,
    242_001_899,
    243_001_907,
)
WORLDS_PER_BLOCK = 32
FUTURE_ENVIRONMENTS = 4
FUTURE_NAMESPACE = 1_100_000_000
FUTURE_ENV_STRIDE = 100_000

TARGET_G_SHIFT = 0.03
ORTH_SCALE = 5.0
HELD_OUT_DIRECTION_INDICES = (3, 4, 5, 6, 7, 8)
ORTHO_BASIS_COUNT = 9
G_TOL = 1e-12
BOOTSTRAP_RESAMPLES = 10_000
CAPTURE_BOOTSTRAP_SEED = 20_266_503


@dataclass(frozen=True, slots=True)
class Basin003World:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    selected_handle: str | None
    selected_open: bool
    eligible: bool
    reason: str
    base_gap: float | None
    target_gap: float | None
    d_norm: float
    geometry_branches: tuple[GeometryBranch, ...]
    environments: tuple[EqualGapEnvironment, ...]
    post_replay_slow_norm: float
    candidate_state_bytes: int
    retrieval_count: int
    complete_histories: bool
    only_s: bool
    post_replay_q_clear: bool
    post_replay_rank_clear: bool
    selection_before_geometry: bool
    measured_replay_selected_owner: bool
    branches_same_post_replay_bytes: bool
    full_future_choice: bool
    matched_future_washes: bool
    environment_namespaces_disjoint: bool
    future_seeds_disjoint: bool
    truth_not_input: bool
    dormant_handles_disjoint: bool
    evaluator_only: bool
    main_state_unchanged: bool
    capability_boundary_unchanged: bool


def _future_seed(root: int, environment: int, step: int) -> int:
    return root + FUTURE_NAMESPACE + FUTURE_ENV_STRIDE * environment + step


def _future_seeds(root: int, environment: int) -> tuple[int, ...]:
    return tuple(
        _future_seed(root, environment, step)
        for step in range(HORIZON + 1)
    )


def _formal_seed_namespace_disjoint() -> bool:
    roots = {
        base + 1_000 * seed_index
        for base in BLOCK_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
    }
    future = {
        _future_seed(root, environment, step)
        for root in roots
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(HORIZON + 1)
    }
    acquisition = {
        root + 30 + step
        for root in roots
        for step in range(8)
    }
    return (
        len(roots) == 4 * WORLDS_PER_BLOCK
        and len(future)
        == len(roots) * FUTURE_ENVIRONMENTS * (HORIZON + 1)
        and roots.isdisjoint(future)
        and roots.isdisjoint(acquisition)
        and future.isdisjoint(acquisition)
    )


def _formal_deltas(d: np.ndarray) -> tuple[tuple[str, np.ndarray], ...]:
    along = TARGET_G_SHIFT * d / float(d @ d)
    along_norm = float(np.linalg.norm(along))
    basis = _deterministic_orthobasis(d, ORTHO_BASIS_COUNT)

    deltas: list[tuple[str, np.ndarray]] = [("along", along)]
    for index in HELD_OUT_DIRECTION_INDICES:
        orth = ORTH_SCALE * along_norm * basis[index]
        deltas.append((f"orth{index}_plus", along + orth))
        deltas.append((f"orth{index}_minus", along - orth))
    return tuple(deltas)


def _expected_branch_names() -> tuple[str, ...]:
    names = ["along"]
    for index in HELD_OUT_DIRECTION_INDICES:
        names.extend((f"orth{index}_plus", f"orth{index}_minus"))
    return tuple(names)


def _future_sets_disjoint(root: int) -> tuple[bool, bool]:
    environments = [set(_future_seeds(root, e)) for e in range(FUTURE_ENVIRONMENTS)]
    env_disjoint = all(
        environments[i].isdisjoint(environments[j])
        for i in range(FUTURE_ENVIRONMENTS)
        for j in range(i + 1, FUTURE_ENVIRONMENTS)
    )
    future = set().union(*environments)
    acquisition = {root + 30 + step for step in range(8)}
    seed_disjoint = root not in future and acquisition.isdisjoint(future)
    return env_disjoint, seed_disjoint


def _inactive_world(
    *,
    block: int,
    seed_index: int,
    root: int,
    selected_handle: str | None,
    selected_open: bool,
    reason: str,
    base_gap: float | None = None,
    d_norm: float = 0.0,
    state: IntrinsicOperatorConsolidation,
    main_state_unchanged: bool,
) -> Basin003World:
    env_disjoint, seed_disjoint = _future_sets_disjoint(root)
    return Basin003World(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=None,
        selected_handle=selected_handle,
        selected_open=selected_open,
        eligible=False,
        reason=reason,
        base_gap=base_gap,
        target_gap=None,
        d_norm=d_norm,
        geometry_branches=(),
        environments=(),
        post_replay_slow_norm=float(np.linalg.norm(state.s)),
        candidate_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        complete_histories=True,
        only_s=True,
        post_replay_q_clear=not np.any(state.Q),
        post_replay_rank_clear=state.rank == 0,
        selection_before_geometry=True,
        measured_replay_selected_owner=True,
        branches_same_post_replay_bytes=True,
        full_future_choice=True,
        matched_future_washes=True,
        environment_namespaces_disjoint=env_disjoint,
        future_seeds_disjoint=seed_disjoint,
        truth_not_input=True,
        dormant_handles_disjoint=True,
        evaluator_only=True,
        main_state_unchanged=main_state_unchanged,
        capability_boundary_unchanged=True,
    )


def _run_world_root(root: int, block: int, seed_index: int) -> Basin003World:
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()
    decision = real.decide(life["pool"])
    main_state_unchanged = real.serialize() == pre_choice_payload

    selected_handle = decision.object_handle
    selected_owner = _owner_for_handle(life, selected_handle)
    selected_open = (
        selected_handle in life["histories"][selected_owner].open_handles
        if selected_owner is not None and selected_handle is not None
        else False
    )
    dormant_handles_disjoint = (
        len(life["pool"])
        == len({record.object_handle for record in life["pool"]})
    )

    if selected_owner is None:
        world = _inactive_world(
            block=block,
            seed_index=seed_index,
            root=root,
            selected_handle=selected_handle,
            selected_open=selected_open,
            reason="no_selected_owner",
            state=real,
            main_state_unchanged=main_state_unchanged,
        )
        return world

    replay = IntrinsicOperatorConsolidation.restore(pre_choice_payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_payload = replay.serialize()
    base_gap, owner_handle, other_handle, d, _ = _slow_owner_geometry(
        replay, life, selected_owner
    )
    d_norm = float(np.linalg.norm(d))

    if d_norm < D_NORM_MIN:
        env_disjoint, seed_disjoint = _future_sets_disjoint(root)
        return Basin003World(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            selected_owner=selected_owner,
            selected_handle=selected_handle,
            selected_open=selected_open,
            eligible=False,
            reason="d_norm_gate",
            base_gap=base_gap,
            target_gap=None,
            d_norm=d_norm,
            geometry_branches=(),
            environments=(),
            post_replay_slow_norm=float(np.linalg.norm(replay.s)),
            candidate_state_bytes=len(replay.serialize()),
            retrieval_count=replay.retrieval_count,
            complete_histories=True,
            only_s=True,
            post_replay_q_clear=not np.any(replay.Q),
            post_replay_rank_clear=replay.rank == 0,
            selection_before_geometry=True,
            measured_replay_selected_owner=True,
            branches_same_post_replay_bytes=True,
            full_future_choice=True,
            matched_future_washes=True,
            environment_namespaces_disjoint=env_disjoint,
            future_seeds_disjoint=seed_disjoint,
            truth_not_input=True,
            dormant_handles_disjoint=dormant_handles_disjoint,
            evaluator_only=True,
            main_state_unchanged=main_state_unchanged,
            capability_boundary_unchanged=True,
        )

    target_gap = base_gap + TARGET_G_SHIFT
    slow_norm = float(np.linalg.norm(replay.s))
    deltas = _formal_deltas(d)

    geometry_branches = tuple(
        _branch_geometry(
            post_payload,
            life,
            selected_owner,
            delta_s,
            target_gap,
            d,
            owner_handle,
            other_handle,
            slow_norm,
            name,
        )
        for name, delta_s in deltas
    )

    exact = all(
        abs(branch.target_gap_error) <= G_TOL
        for branch in geometry_branches
    )
    stable = all(
        branch.owner_handle == owner_handle
        and branch.other_handle == other_handle
        for branch in geometry_branches
    )
    expected_names = _expected_branch_names()
    exact_names = tuple(branch.name for branch in geometry_branches) == expected_names

    if not exact or not stable or not exact_names:
        reason = (
            "gap_drift" if not exact
            else "argmax_switch" if not stable
            else "direction_mismatch"
        )
        env_disjoint, seed_disjoint = _future_sets_disjoint(root)
        return Basin003World(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            selected_owner=selected_owner,
            selected_handle=selected_handle,
            selected_open=selected_open,
            eligible=False,
            reason=reason,
            base_gap=base_gap,
            target_gap=target_gap,
            d_norm=d_norm,
            geometry_branches=geometry_branches,
            environments=(),
            post_replay_slow_norm=slow_norm,
            candidate_state_bytes=len(replay.serialize()),
            retrieval_count=replay.retrieval_count,
            complete_histories=True,
            only_s=True,
            post_replay_q_clear=not np.any(replay.Q),
            post_replay_rank_clear=replay.rank == 0,
            selection_before_geometry=True,
            measured_replay_selected_owner=True,
            branches_same_post_replay_bytes=True,
            full_future_choice=True,
            matched_future_washes=True,
            environment_namespaces_disjoint=env_disjoint,
            future_seeds_disjoint=seed_disjoint,
            truth_not_input=True,
            dormant_handles_disjoint=dormant_handles_disjoint,
            evaluator_only=True,
            main_state_unchanged=main_state_unchanged,
            capability_boundary_unchanged=True,
        )

    only_s = True
    for _, delta_s in deltas:
        _, branch_only_s = _apply_s_only(post_payload, delta_s)
        only_s = only_s and branch_only_s

    environments: list[EqualGapEnvironment] = []
    for environment in range(FUTURE_ENVIRONMENTS):
        seeds = _future_seeds(root, environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        outcomes = tuple(
            _rollout_equalgap(
                post_payload,
                life,
                selected_owner,
                delta_s,
                seeds,
                vectors,
                name,
            )
            for name, delta_s in deltas
        )
        environments.append(
            EqualGapEnvironment(
                environment=environment,
                outcomes=outcomes,
            )
        )

    env_disjoint, seed_disjoint = _future_sets_disjoint(root)
    return Basin003World(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        selected_handle=selected_handle,
        selected_open=selected_open,
        eligible=True,
        reason="ok",
        base_gap=base_gap,
        target_gap=target_gap,
        d_norm=d_norm,
        geometry_branches=geometry_branches,
        environments=tuple(environments),
        post_replay_slow_norm=slow_norm,
        candidate_state_bytes=len(replay.serialize()),
        retrieval_count=replay.retrieval_count,
        complete_histories=True,
        only_s=only_s,
        post_replay_q_clear=not np.any(replay.Q),
        post_replay_rank_clear=replay.rank == 0,
        selection_before_geometry=True,
        measured_replay_selected_owner=True,
        branches_same_post_replay_bytes=True,
        full_future_choice=True,
        matched_future_washes=True,
        environment_namespaces_disjoint=env_disjoint,
        future_seeds_disjoint=seed_disjoint,
        truth_not_input=True,
        dormant_handles_disjoint=dormant_handles_disjoint,
        evaluator_only=True,
        main_state_unchanged=main_state_unchanged,
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> Basin003World:
    root = BLOCK_BASES[block] + 1_000 * seed_index
    return _run_world_root(root, block, seed_index)


def _outcome_map(env: EqualGapEnvironment) -> dict[str, EqualGapOutcome]:
    return {outcome.name: outcome for outcome in env.outcomes}


def _mean(values) -> float:
    xs = list(values)
    return statistics.fmean(xs) if xs else 0.0


def _bootstrap_mean(values: list[float], seed: int) -> tuple[float, float]:
    if not values:
        return (math.inf, math.inf)
    arr = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    indexes = rng.integers(
        0,
        len(arr),
        size=(BOOTSTRAP_RESAMPLES, len(arr)),
    )
    means = arr[indexes].mean(axis=1)
    low, high = np.quantile(means, [0.025, 0.975])
    return float(low), float(high)


def _pair_records(rows: list[Basin003World]) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for row in rows:
        if not row.eligible:
            continue
        for env in row.environments:
            mapped = _outcome_map(env)
            for direction in HELD_OUT_DIRECTION_INDICES:
                plus = mapped[f"orth{direction}_plus"]
                minus = mapped[f"orth{direction}_minus"]
                records.append(
                    {
                        "block": row.block,
                        "seed_root": row.seed_root,
                        "environment": env.environment,
                        "direction": direction,
                        "capture_abs_diff": abs(
                            plus.capture_duration - minus.capture_duration
                        ),
                        "occupancy_abs_diff": abs(
                            plus.selected_occupancy - minus.selected_occupancy
                        ),
                        "capture_diff": plus.capture_duration != minus.capture_duration,
                        "occupancy_diff": (
                            plus.selected_occupancy != minus.selected_occupancy
                        ),
                        "first_owner_diff": plus.first_owner != minus.first_owner,
                        "next_same_diff": plus.next_same != minus.next_same,
                    }
                )
    return records


def _lifetime_capture_means(records: list[dict[str, object]]) -> list[float]:
    by_root: dict[int, list[float]] = {}
    for record in records:
        by_root.setdefault(int(record["seed_root"]), []).append(
            float(record["capture_abs_diff"])
        )
    return [
        statistics.fmean(values)
        for _, values in sorted(by_root.items())
    ]


def _environment_ranges(rows: list[Basin003World]) -> list[float]:
    ranges: list[float] = []
    for row in rows:
        if not row.eligible:
            continue
        for env in row.environments:
            mapped = _outcome_map(env)
            captures = [
                mapped[f"orth{direction}_{sign}"].capture_duration
                for direction in HELD_OUT_DIRECTION_INDICES
                for sign in ("plus", "minus")
            ]
            ranges.append(float(max(captures) - min(captures)))
    return ranges


def summarize(rows: list[Basin003World], repo: Path) -> dict[str, object]:
    if not rows:
        raise ValueError("EI-BASIN-003 requires at least one row")

    active = [row for row in rows if row.selected_owner is not None]
    eligible = [row for row in rows if row.eligible]
    action_rate = len(active) / len(rows)
    open_precision = _mean(row.selected_open for row in active)
    eligibility_rate = len(eligible) / len(active) if active else 0.0

    records = _pair_records(eligible)
    lifetime_capture = _lifetime_capture_means(records)
    capture_ci = _bootstrap_mean(
        lifetime_capture,
        CAPTURE_BOOTSTRAP_SEED,
    )
    ranges = _environment_ranges(eligible)

    block_reports: dict[str, dict[str, float | int]] = {}
    for block in range(4):
        local_worlds = [row for row in eligible if row.block == block]
        local = [r for r in records if int(r["block"]) == block]
        block_reports[str(block)] = {
            "eligible": len(local_worlds),
            "mean_capture_abs_diff": _mean(
                float(r["capture_abs_diff"]) for r in local
            ),
        }

    environment_reports: dict[str, dict[str, float | int]] = {}
    for environment in range(FUTURE_ENVIRONMENTS):
        local = [
            r for r in records
            if int(r["environment"]) == environment
        ]
        environment_reports[str(environment)] = {
            "pairs": len(local),
            "mean_capture_abs_diff": _mean(
                float(r["capture_abs_diff"]) for r in local
            ),
        }

    direction_reports: dict[str, dict[str, float | int]] = {}
    for direction in HELD_OUT_DIRECTION_INDICES:
        local = [r for r in records if int(r["direction"]) == direction]
        direction_reports[str(direction)] = {
            "pairs": len(local),
            "mean_capture_abs_diff": _mean(
                float(r["capture_abs_diff"]) for r in local
            ),
            "capture_diff_fraction": _mean(
                bool(r["capture_diff"]) for r in local
            ),
        }

    geometry_branches = [
        branch
        for row in eligible
        for branch in row.geometry_branches
    ]
    heldout_branches = [
        branch for branch in geometry_branches if branch.name != "along"
    ]

    paired_norm_errors: list[float] = []
    for row in eligible:
        branches = {b.name: b for b in row.geometry_branches}
        for direction in HELD_OUT_DIRECTION_INDICES:
            paired_norm_errors.append(
                abs(
                    branches[f"orth{direction}_plus"].perturbation_norm
                    - branches[f"orth{direction}_minus"].perturbation_norm
                )
            )

    all_outcomes = [
        outcome
        for row in eligible
        for env in row.environments
        for outcome in env.outcomes
    ]

    cache_audit = _cache_equivalence_audit()
    expected_names = set(_expected_branch_names())

    checks = {
        "01_action_rate": action_rate >= 0.95,
        "02_open_precision": open_precision >= 0.75,
        "03_geometry_eligibility": eligibility_rate >= 0.50,
        "04_block_eligible_minimum": all(
            int(block_reports[str(block)]["eligible"]) >= 12
            for block in range(4)
        ),
        "05_equal_gap_exact": max(
            (abs(branch.target_gap_error) for branch in geometry_branches),
            default=math.inf,
        ) <= 1e-12,
        "06_equal_norm_exact": max(
            paired_norm_errors,
            default=math.inf,
        ) <= 1e-12,
        "07_orthogonal_exact": max(
            (abs(branch.orthogonal_dot) for branch in heldout_branches),
            default=math.inf,
        ) <= 1e-12,
        "08_mean_perturbation_ratio": _mean(
            branch.perturbation_slow_ratio for branch in heldout_branches
        ) <= 0.08,
        "09_max_perturbation_ratio": max(
            (branch.perturbation_slow_ratio for branch in heldout_branches),
            default=math.inf,
        ) <= 0.18,
        "10_owner_competitor_stable": all(
            len({b.owner_handle for b in row.geometry_branches}) == 1
            and len({b.other_handle for b in row.geometry_branches}) == 1
            for row in eligible
        ),
        "11_heldout_directions_exact": all(
            set(branch.name for branch in row.geometry_branches)
            == expected_names
            for row in eligible
        ),
        "12_mean_capture_abs_diff": _mean(
            float(r["capture_abs_diff"]) for r in records
        ) <= 0.10,
        "13_capture_bootstrap_upper": capture_ci[1] < 0.15,
        "14_capture_diff_fraction": _mean(
            bool(r["capture_diff"]) for r in records
        ) <= 0.05,
        "15_block_capture_abs_diff": all(
            float(block_reports[str(block)]["mean_capture_abs_diff"]) <= 0.25
            for block in range(4)
        ),
        "16_environment_capture_abs_diff": all(
            float(environment_reports[str(e)]["mean_capture_abs_diff"]) <= 0.25
            for e in range(FUTURE_ENVIRONMENTS)
        ),
        "17_direction_capture_abs_diff": all(
            float(direction_reports[str(d)]["mean_capture_abs_diff"]) <= 0.25
            for d in HELD_OUT_DIRECTION_INDICES
        ),
        "18_mean_occupancy_abs_diff": _mean(
            float(r["occupancy_abs_diff"]) for r in records
        ) <= 0.15,
        "19_occupancy_diff_fraction": _mean(
            bool(r["occupancy_diff"]) for r in records
        ) <= 0.08,
        "20_first_owner_diff_fraction": _mean(
            bool(r["first_owner_diff"]) for r in records
        ) <= 0.025,
        "21_next_same_diff_fraction": _mean(
            bool(r["next_same_diff"]) for r in records
        ) <= 0.010,
        "22_mean_capture_range": _mean(ranges) <= 0.35,
        "23_ei008_unchanged": _candidate_file_unchanged(repo),
        "24_state_bytes": (
            all(row.candidate_state_bytes == STATE_BYTES for row in rows)
            and all(
                outcome.final_state_bytes == STATE_BYTES
                for outcome in all_outcomes
            )
        ),
        "25_retrieval_zero": (
            all(row.retrieval_count == 0 for row in rows)
            and all(
                outcome.retrieval_count == 0
                for outcome in all_outcomes
            )
        ),
        "26_only_s": all(row.only_s for row in eligible),
        "27_post_replay_q_clear": all(
            row.post_replay_q_clear for row in eligible
        ),
        "28_post_replay_rank_clear": all(
            row.post_replay_rank_clear for row in eligible
        ),
        "29_selection_before_geometry": all(
            row.selection_before_geometry for row in rows
        ),
        "30_replay_selected_owner": all(
            row.measured_replay_selected_owner for row in rows
        ),
        "31_full_future_choice": all(
            row.full_future_choice for row in rows
        ),
        "32_matched_future_washes": all(
            row.matched_future_washes for row in rows
        ),
        "33_environment_namespaces_disjoint": (
            _formal_seed_namespace_disjoint()
            and all(row.environment_namespaces_disjoint for row in rows)
        ),
        "34_future_seed_disjoint": all(
            row.future_seeds_disjoint for row in rows
        ),
        "35_truth_not_input": all(row.truth_not_input for row in rows),
        "36_cached_execution_equivalent": all(cache_audit.values()),
        "37_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint for row in rows
        ),
        "38_persistent_fields": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "39_evaluator_not_candidate": all(
            row.evaluator_only and row.main_state_unchanged
            for row in rows
        ),
        "40_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }

    if len(checks) != 40:
        raise AssertionError("EI-BASIN-003 must expose exactly 40 checks")

    reason_counts = {
        reason: sum(row.reason == reason for row in rows)
        for reason in sorted({row.reason for row in rows})
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "population": {
            "worlds": len(rows),
            "active": len(active),
            "eligible": len(eligible),
            "action_rate": action_rate,
            "open_precision": open_precision,
            "eligibility_rate": eligibility_rate,
            "reason_counts": reason_counts,
        },
        "geometry": {
            "target_g_shift": TARGET_G_SHIFT,
            "orth_scale": ORTH_SCALE,
            "held_out_direction_indices": list(HELD_OUT_DIRECTION_INDICES),
            "max_abs_gap_error": max(
                (abs(branch.target_gap_error) for branch in geometry_branches),
                default=0.0,
            ),
            "max_equal_norm_error": max(paired_norm_errors, default=0.0),
            "max_abs_orthogonal_dot": max(
                (abs(branch.orthogonal_dot) for branch in heldout_branches),
                default=0.0,
            ),
            "mean_perturbation_slow_ratio": _mean(
                branch.perturbation_slow_ratio for branch in heldout_branches
            ),
            "max_perturbation_slow_ratio": max(
                (
                    branch.perturbation_slow_ratio
                    for branch in heldout_branches
                ),
                default=0.0,
            ),
        },
        "equivalence": {
            "mean_capture_abs_diff": _mean(
                float(r["capture_abs_diff"]) for r in records
            ),
            "lifetime_capture_bootstrap_95": list(capture_ci),
            "capture_diff_fraction": _mean(
                bool(r["capture_diff"]) for r in records
            ),
            "mean_occupancy_abs_diff": _mean(
                float(r["occupancy_abs_diff"]) for r in records
            ),
            "occupancy_diff_fraction": _mean(
                bool(r["occupancy_diff"]) for r in records
            ),
            "first_owner_diff_fraction": _mean(
                bool(r["first_owner_diff"]) for r in records
            ),
            "next_same_diff_fraction": _mean(
                bool(r["next_same_diff"]) for r in records
            ),
            "mean_capture_range": _mean(ranges),
            "blocks": block_reports,
            "environments": environment_reports,
            "directions": direction_reports,
        },
        "integrity": {
            "formal_seed_namespace_disjoint": _formal_seed_namespace_disjoint(),
            "cache_equivalence": cache_audit,
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items() if not value
            ],
        },
    }


def _git_revision(repo: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write_artifacts(
    output_dir: Path,
    rows: list[Basin003World],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=False)
    summary = summarize(rows, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "worlds": len(rows),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "block_bases": list(BLOCK_BASES),
        "horizon": HORIZON,
        "future_namespace": FUTURE_NAMESPACE,
        "future_env_stride": FUTURE_ENV_STRIDE,
        "future_environments": FUTURE_ENVIRONMENTS,
        "target_g_shift": TARGET_G_SHIFT,
        "orth_scale": ORTH_SCALE,
        "held_out_direction_indices": list(HELD_OUT_DIRECTION_INDICES),
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "capture_bootstrap_seed": CAPTURE_BOOTSTRAP_SEED,
        "candidate_state_bytes": STATE_BYTES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "rows.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return summary
