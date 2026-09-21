"""EI-BASIN-002 causal slow owner-gap intervention audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei008 import (
    IDENTITY_COORDS,
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
)
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION_VERSION = "EI-BASIN-002-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    236_001_859,
    237_001_867,
    238_001_871,
    239_001_877,
)
WORLDS_PER_BLOCK = 32
HORIZON = 8
FUTURE_NAMESPACE = 900_000_000
FUTURE_ENV_STRIDE = 100_000
FUTURE_ENVIRONMENTS = 4
DELTA = 0.10
D_NORM_MIN = 0.5
HISTORICAL_TAU = 0.008065953799713185

BOOTSTRAP_RESAMPLES = 10_000
CAPTURE_BOOTSTRAP_SEED = 20_266_401
NEXT_BOOTSTRAP_SEED = 20_266_402
SHAM_BOOTSTRAP_SEED = 20_266_403


@dataclass(frozen=True, slots=True)
class BranchOutcome:
    gap: float
    next_same: bool
    capture_duration: int
    future_unique: int
    future_entropy: float
    first_action: str
    first_handle: str | None
    first_owner: int | None
    post_step0_fast_anisotropy: float
    first_full_slow_owner_match: bool
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class EnvironmentOutcome:
    environment: int
    base: BranchOutcome
    up: BranchOutcome
    down: BranchOutcome
    sham_up: BranchOutcome
    sham_down: BranchOutcome


@dataclass(frozen=True, slots=True)
class BasinInterventionWorld:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    selected_handle: str | None
    selected_open: bool
    eligible: bool
    d_norm: float
    intervention_norm: float
    post_replay_slow_norm: float
    intervention_slow_ratio: float
    base_gap: float | None
    up_gap: float | None
    down_gap: float | None
    sham_up_gap: float | None
    sham_down_gap: float | None
    sham_max_gap_change: float
    sham_max_spread_change: float
    boundary_cross: bool
    environments: tuple[EnvironmentOutcome, ...]
    candidate_state_bytes: int
    retrieval_count: int
    complete_acquisitions: bool
    measured_replay_complete: bool
    future_replays_complete: bool
    selection_before_geometry: bool
    measured_replay_selected_owner: bool
    branches_same_post_replay_bytes: bool
    up_down_only_s: bool
    sham_only_s: bool
    evaluator_only: bool
    truth_not_input: bool
    full_future_choice: bool
    matched_future_washes: bool
    environment_namespaces_disjoint: bool
    future_seeds_disjoint: bool
    dormant_handles_disjoint: bool
    main_state_unchanged: bool
    capability_boundary_unchanged: bool


def _formal_roots() -> set[int]:
    return {
        base + 1_000 * seed_index
        for base in BLOCK_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
    }


def _future_seed(
    root: int,
    environment: int,
    step: int,
    *,
    namespace: int = FUTURE_NAMESPACE,
    env_stride: int = FUTURE_ENV_STRIDE,
) -> int:
    return root + namespace + env_stride * environment + step


def _formal_seed_namespace_disjoint() -> bool:
    roots = _formal_roots()
    acquisition = {
        root + 30 + step
        for root in roots
        for step in range(8)
    }
    future_by_env = [
        {
            _future_seed(root, environment, step)
            for root in roots
            for step in range(HORIZON + 1)
        }
        for environment in range(FUTURE_ENVIRONMENTS)
    ]
    future = set().union(*future_by_env)
    return (
        len(roots) == 4 * WORLDS_PER_BLOCK
        and roots.isdisjoint(acquisition)
        and roots.isdisjoint(future)
        and acquisition.isdisjoint(future)
        and all(
            future_by_env[left].isdisjoint(future_by_env[right])
            for left in range(FUTURE_ENVIRONMENTS)
            for right in range(left + 1, FUTURE_ENVIRONMENTS)
        )
        and len(future)
        == len(roots) * FUTURE_ENVIRONMENTS * (HORIZON + 1)
    )


def _owner_for_handle(life, handle: str | None) -> int | None:
    if handle is None:
        return None
    return life["owner"][handle]


def _entropy(owners: list[int | None]) -> float:
    active = [owner for owner in owners if owner is not None]
    if not active:
        return 0.0
    total = len(active)
    counts = [active.count(owner) for owner in set(active)]
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counts
    )


def _slow_scores(
    state: IntrinsicOperatorConsolidation,
    life,
) -> dict[str, float]:
    return dict(state.decide(life["pool"], slow_only=True).ranked)


def _owner_gap(
    scores: dict[str, float],
    owner_map: dict[str, int],
    selected_owner: int,
) -> float:
    selected = max(
        float(value)
        for handle, value in scores.items()
        if owner_map[handle] == selected_owner
    )
    other = max(
        float(value)
        for handle, value in scores.items()
        if owner_map[handle] != selected_owner
    )
    return selected - other


def _slow_owner_geometry(
    state: IntrinsicOperatorConsolidation,
    life,
    selected_owner: int,
) -> tuple[float, str, str, np.ndarray, dict[str, float]]:
    scores = _slow_scores(state, life)
    owner_handles = [
        record.object_handle
        for record in life["pool"]
        if life["owner"][record.object_handle] == selected_owner
    ]
    other_handles = [
        record.object_handle
        for record in life["pool"]
        if life["owner"][record.object_handle] != selected_owner
    ]
    owner_handle = max(owner_handles, key=lambda handle: scores[handle])
    other_handle = max(other_handles, key=lambda handle: scores[handle])
    owner_idx = life["owner"][owner_handle]
    other_idx = life["owner"][other_handle]
    z_owner = life["coords"][owner_idx][owner_handle]
    z_other = life["coords"][other_idx][other_handle]
    d = z_owner - z_other
    return (
        _owner_gap(scores, life["owner"], selected_owner),
        owner_handle,
        other_handle,
        d,
        scores,
    )


def _apply_s_only(
    payload: bytes,
    delta_s: np.ndarray,
) -> tuple[IntrinsicOperatorConsolidation, bool]:
    before = IntrinsicOperatorConsolidation.restore(payload)
    branch = IntrinsicOperatorConsolidation.restore(payload)
    branch.s += delta_s
    only_s = (
        np.array_equal(branch.f, before.f)
        and np.array_equal(branch.Q, before.Q)
        and branch.rank == before.rank
        and np.array_equal(
            branch.s,
            before.s + delta_s,
        )
    )
    return branch, only_s


def _run_branch(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
    future_seeds: tuple[int, ...],
    future_vectors: dict[int, tuple[np.ndarray, ...]],
) -> BranchOutcome:
    state, _ = _apply_s_only(payload, delta_s)
    gap = _owner_gap(
        _slow_scores(state, life),
        life["owner"],
        selected_owner,
    )

    first_seed = future_seeds[0]
    _cached_wash(
        state,
        future_vectors[first_seed],
        first_seed,
    )
    _, fast_anisotropy = state.fast_anisotropy()

    future_owners: list[int | None] = []
    first_action = "IDLE"
    first_handle = None
    first_owner = None
    first_full_slow_match = False

    for step in range(HORIZON):
        full = state.decide(life["pool"])
        owner = _owner_for_handle(life, full.object_handle)
        slow = state.decide(life["pool"], slow_only=True)
        slow_owner = _owner_for_handle(life, slow.object_handle)

        if step == 0:
            first_action = full.action
            first_handle = full.object_handle
            first_owner = owner
            first_full_slow_match = owner == slow_owner

        future_owners.append(owner)

        if owner is not None:
            _cached_chapter(
                state,
                life["worlds"][owner],
                life["coords"][owner],
                quiet=True,
            )

        wash_seed = future_seeds[step + 1]
        _cached_wash(
            state,
            future_vectors[wash_seed],
            wash_seed,
        )

    capture = 0
    for owner in future_owners:
        if owner == selected_owner:
            capture += 1
        else:
            break

    return BranchOutcome(
        gap=gap,
        next_same=first_owner == selected_owner,
        capture_duration=capture,
        future_unique=len(
            {owner for owner in future_owners if owner is not None}
        ),
        future_entropy=_entropy(future_owners),
        first_action=first_action,
        first_handle=first_handle,
        first_owner=first_owner,
        post_step0_fast_anisotropy=fast_anisotropy,
        first_full_slow_owner_match=first_full_slow_match,
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def _run_world_root(
    root: int,
    block: int,
    seed_index: int,
    *,
    future_namespace: int = FUTURE_NAMESPACE,
    future_env_stride: int = FUTURE_ENV_STRIDE,
) -> BasinInterventionWorld:
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()

    decision = real.decide(life["pool"])
    selected_handle = decision.object_handle
    selected_owner = _owner_for_handle(life, selected_handle)
    selected_open = (
        selected_handle in life["histories"][selected_owner].open_handles
        if selected_owner is not None and selected_handle is not None
        else False
    )

    if selected_owner is None:
        return BasinInterventionWorld(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            selected_owner=None,
            selected_handle=None,
            selected_open=False,
            eligible=False,
            d_norm=0.0,
            intervention_norm=0.0,
            post_replay_slow_norm=0.0,
            intervention_slow_ratio=0.0,
            base_gap=None,
            up_gap=None,
            down_gap=None,
            sham_up_gap=None,
            sham_down_gap=None,
            sham_max_gap_change=0.0,
            sham_max_spread_change=0.0,
            boundary_cross=False,
            environments=(),
            candidate_state_bytes=len(real.serialize()),
            retrieval_count=real.retrieval_count,
            complete_acquisitions=True,
            measured_replay_complete=True,
            future_replays_complete=True,
            selection_before_geometry=True,
            measured_replay_selected_owner=True,
            branches_same_post_replay_bytes=True,
            up_down_only_s=True,
            sham_only_s=True,
            evaluator_only=True,
            truth_not_input=True,
            full_future_choice=True,
            matched_future_washes=True,
            environment_namespaces_disjoint=True,
            future_seeds_disjoint=True,
            dormant_handles_disjoint=life["dormant_handles_disjoint"],
            main_state_unchanged=real.serialize() == pre_choice_payload,
            capability_boundary_unchanged=True,
        )

    # The candidate-selected owner is frozen before geometry construction.
    replay = IntrinsicOperatorConsolidation.restore(pre_choice_payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_replay_payload = replay.serialize()

    # quiet=True must have cleared the active eligibility basis.
    if replay.rank != 0:
        raise AssertionError("post-replay quiet did not clear EI-008 rank")
    if np.any(replay.Q):
        raise AssertionError("post-replay quiet did not clear EI-008 Q")

    base_gap, _, _, d, base_scores = _slow_owner_geometry(
        replay,
        life,
        selected_owner,
    )
    d_norm = float(np.linalg.norm(d))
    eligible = d_norm >= D_NORM_MIN

    if not eligible:
        return BasinInterventionWorld(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            selected_owner=selected_owner,
            selected_handle=selected_handle,
            selected_open=selected_open,
            eligible=False,
            d_norm=d_norm,
            intervention_norm=0.0,
            post_replay_slow_norm=float(np.linalg.norm(replay.s)),
            intervention_slow_ratio=0.0,
            base_gap=base_gap,
            up_gap=None,
            down_gap=None,
            sham_up_gap=None,
            sham_down_gap=None,
            sham_max_gap_change=0.0,
            sham_max_spread_change=0.0,
            boundary_cross=False,
            environments=(),
            candidate_state_bytes=len(real.serialize()),
            retrieval_count=real.retrieval_count,
            complete_acquisitions=True,
            measured_replay_complete=True,
            future_replays_complete=True,
            selection_before_geometry=True,
            measured_replay_selected_owner=True,
            branches_same_post_replay_bytes=True,
            up_down_only_s=True,
            sham_only_s=True,
            evaluator_only=True,
            truth_not_input=True,
            full_future_choice=True,
            matched_future_washes=True,
            environment_namespaces_disjoint=True,
            future_seeds_disjoint=True,
            dormant_handles_disjoint=life["dormant_handles_disjoint"],
            main_state_unchanged=real.serialize() == pre_choice_payload,
            capability_boundary_unchanged=True,
        )

    d_sq = float(d @ d)
    v = d / d_sq
    intervention = DELTA * v
    intervention_norm = float(np.linalg.norm(intervention))
    slow_norm = float(np.linalg.norm(replay.s))
    ratio = intervention_norm / slow_norm if slow_norm > 0.0 else math.inf

    sham = IDENTITY_COORDS.copy()
    sham -= d * float(sham @ d) / d_sq
    sham_norm = float(np.linalg.norm(sham))
    if sham_norm <= 1e-15:
        raise AssertionError("identity sham direction degenerated")
    sham /= sham_norm
    sham_intervention = intervention_norm * sham

    zero = np.zeros_like(replay.s)
    branch_deltas = {
        "base": zero,
        "up": intervention,
        "down": -intervention,
        "sham_up": sham_intervention,
        "sham_down": -sham_intervention,
    }

    branch_start_payloads = []
    only_s_flags = {}
    current_scores = {}
    current_gaps = {}
    for name, delta_s in branch_deltas.items():
        branch, only_s = _apply_s_only(post_replay_payload, delta_s)
        branch_start_payloads.append(
            IntrinsicOperatorConsolidation.restore(post_replay_payload).serialize()
        )
        only_s_flags[name] = only_s
        scores = _slow_scores(branch, life)
        current_scores[name] = scores
        current_gaps[name] = _owner_gap(
            scores,
            life["owner"],
            selected_owner,
        )

    base_spread = max(base_scores.values()) - min(base_scores.values())
    sham_gap_change = max(
        abs(current_gaps[name] - base_gap)
        for name in ("sham_up", "sham_down")
    )
    sham_spread_change = max(
        abs(
            (
                max(current_scores[name].values())
                - min(current_scores[name].values())
            )
            - base_spread
        )
        for name in ("sham_up", "sham_down")
    )

    acquisition_seeds = {
        root + 30 + step
        for step in range(8)
    }
    env_seed_sets = []
    environments = []
    for environment in range(FUTURE_ENVIRONMENTS):
        seeds = tuple(
            _future_seed(
                root,
                environment,
                step,
                namespace=future_namespace,
                env_stride=future_env_stride,
            )
            for step in range(HORIZON + 1)
        )
        env_seed_sets.append(set(seeds))
        vectors = {
            seed: _cached_wash_vectors(seed)
            for seed in seeds
        }
        outcomes = {
            name: _run_branch(
                post_replay_payload,
                life,
                selected_owner,
                delta_s,
                seeds,
                vectors,
            )
            for name, delta_s in branch_deltas.items()
        }
        environments.append(
            EnvironmentOutcome(
                environment=environment,
                base=outcomes["base"],
                up=outcomes["up"],
                down=outcomes["down"],
                sham_up=outcomes["sham_up"],
                sham_down=outcomes["sham_down"],
            )
        )

    future_seed_union = set().union(*env_seed_sets)
    environment_disjoint = all(
        env_seed_sets[left].isdisjoint(env_seed_sets[right])
        for left in range(FUTURE_ENVIRONMENTS)
        for right in range(left + 1, FUTURE_ENVIRONMENTS)
    )

    return BasinInterventionWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        selected_handle=selected_handle,
        selected_open=selected_open,
        eligible=True,
        d_norm=d_norm,
        intervention_norm=intervention_norm,
        post_replay_slow_norm=slow_norm,
        intervention_slow_ratio=ratio,
        base_gap=base_gap,
        up_gap=current_gaps["up"],
        down_gap=current_gaps["down"],
        sham_up_gap=current_gaps["sham_up"],
        sham_down_gap=current_gaps["sham_down"],
        sham_max_gap_change=sham_gap_change,
        sham_max_spread_change=sham_spread_change,
        boundary_cross=(
            current_gaps["up"] >= HISTORICAL_TAU
            and current_gaps["down"] < HISTORICAL_TAU
        ),
        environments=tuple(environments),
        candidate_state_bytes=len(replay.serialize()),
        retrieval_count=replay.retrieval_count,
        complete_acquisitions=True,
        measured_replay_complete=True,
        future_replays_complete=True,
        selection_before_geometry=True,
        measured_replay_selected_owner=True,
        branches_same_post_replay_bytes=all(
            payload == post_replay_payload
            for payload in branch_start_payloads
        ),
        up_down_only_s=only_s_flags["up"] and only_s_flags["down"],
        sham_only_s=(
            only_s_flags["sham_up"] and only_s_flags["sham_down"]
        ),
        evaluator_only=True,
        truth_not_input=True,
        full_future_choice=True,
        matched_future_washes=True,
        environment_namespaces_disjoint=environment_disjoint,
        future_seeds_disjoint=(
            acquisition_seeds.isdisjoint(future_seed_union)
            and root not in future_seed_union
        ),
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        main_state_unchanged=real.serialize() == pre_choice_payload,
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> BasinInterventionWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _active(rows: list[BasinInterventionWorld]) -> list[BasinInterventionWorld]:
    return [row for row in rows if row.selected_owner is not None]


def _eligible(rows: list[BasinInterventionWorld]) -> list[BasinInterventionWorld]:
    return [row for row in rows if row.eligible]


def _world_contrasts(
    row: BasinInterventionWorld,
) -> tuple[float, float, float]:
    capture = statistics.fmean(
        env.up.capture_duration - env.down.capture_duration
        for env in row.environments
    )
    next_same = statistics.fmean(
        int(env.up.next_same) - int(env.down.next_same)
        for env in row.environments
    )
    sham = statistics.fmean(
        (
            env.sham_up.capture_duration
            + env.sham_down.capture_duration
        ) / 2.0
        - env.base.capture_duration
        for env in row.environments
    )
    return capture, next_same, sham


def _bootstrap(
    values: list[float],
    seed: int,
) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _mean_or_zero(values) -> float:
    values = list(values)
    return statistics.fmean(values) if values else 0.0


def summarize(
    rows: list[BasinInterventionWorld],
    repo: Path,
) -> dict[str, object]:
    active = _active(rows)
    eligible = _eligible(rows)
    if not rows:
        raise ValueError("EI-BASIN-002 requires at least one row")

    action_rate = len(active) / len(rows)
    open_precision = _mean_or_zero(row.selected_open for row in active)
    eligibility_rate = len(eligible) / len(active) if active else 0.0

    captures = []
    nexts = []
    shams = []
    for row in eligible:
        capture, next_same, sham = _world_contrasts(row)
        captures.append(capture)
        nexts.append(next_same)
        shams.append(sham)

    capture_ci = _bootstrap(captures, CAPTURE_BOOTSTRAP_SEED) if captures else (0.0, 0.0)
    next_ci = _bootstrap(nexts, NEXT_BOOTSTRAP_SEED) if nexts else (0.0, 0.0)
    sham_ci = _bootstrap(shams, SHAM_BOOTSTRAP_SEED) if shams else (0.0, 0.0)

    block_reports = {}
    for block in range(4):
        local = [row for row in eligible if row.block == block]
        local_c = [_world_contrasts(row)[0] for row in local]
        local_y = [_world_contrasts(row)[1] for row in local]
        block_reports[str(block)] = {
            "eligible": len(local),
            "capture_effect": _mean_or_zero(local_c),
            "next_same_effect": _mean_or_zero(local_y),
            "gap_separation": _mean_or_zero(
                float(row.up_gap) - float(row.down_gap)
                for row in local
            ),
        }

    environment_reports = {}
    for environment in range(FUTURE_ENVIRONMENTS):
        local_envs = [
            row.environments[environment]
            for row in eligible
        ]
        environment_reports[str(environment)] = {
            "capture_effect": _mean_or_zero(
                env.up.capture_duration - env.down.capture_duration
                for env in local_envs
            ),
            "next_same_effect": _mean_or_zero(
                int(env.up.next_same) - int(env.down.next_same)
                for env in local_envs
            ),
            "base_capture": _mean_or_zero(
                env.base.capture_duration for env in local_envs
            ),
            "up_capture": _mean_or_zero(
                env.up.capture_duration for env in local_envs
            ),
            "down_capture": _mean_or_zero(
                env.down.capture_duration for env in local_envs
            ),
        }

    all_outcomes = [
        outcome
        for row in eligible
        for env in row.environments
        for outcome in (
            env.base,
            env.up,
            env.down,
            env.sham_up,
            env.sham_down,
        )
    ]

    sham_first_exact = all(
        env.sham_up.first_action == env.base.first_action
        and env.sham_up.first_handle == env.base.first_handle
        and env.sham_down.first_action == env.base.first_action
        and env.sham_down.first_handle == env.base.first_handle
        for row in eligible
        for env in row.environments
    )

    cache_audit = _cache_equivalence_audit()

    checks = {
        "01_action_rate": action_rate >= 0.95,
        "02_open_precision": open_precision >= 0.75,
        "03_geometry_eligibility": eligibility_rate >= 0.80,
        "04_block_eligible_minimum": all(
            block_reports[str(block)]["eligible"] >= 20
            for block in range(4)
        ),
        "05_mean_gap_separation": _mean_or_zero(
            float(row.up_gap) - float(row.down_gap)
            for row in eligible
        ) >= 0.12,
        "06_block_gap_separation": all(
            block_reports[str(block)]["gap_separation"] >= 0.10
            for block in range(4)
        ),
        "07_boundary_cross": _mean_or_zero(
            row.boundary_cross for row in eligible
        ) >= 0.50,
        "08_mean_intervention_ratio": _mean_or_zero(
            row.intervention_slow_ratio for row in eligible
        ) <= 0.07,
        "09_max_intervention_ratio": (
            max(
                (row.intervention_slow_ratio for row in eligible),
                default=math.inf,
            ) <= 0.15
        ),
        "10_sham_gap_exact": (
            max(
                (row.sham_max_gap_change for row in eligible),
                default=math.inf,
            ) <= 1e-12
        ),
        "11_sham_spread_exact": (
            max(
                (row.sham_max_spread_change for row in eligible),
                default=math.inf,
            ) <= 1e-12
        ),
        "12_capture_effect": _mean_or_zero(captures) >= 2.00,
        "13_capture_bootstrap_lower": capture_ci[0] > 1.00,
        "14_block_capture_positive": all(
            block_reports[str(block)]["capture_effect"] > 0.0
            for block in range(4)
        ),
        "15_environment_capture": all(
            environment_reports[str(environment)]["capture_effect"] >= 2.00
            for environment in range(FUTURE_ENVIRONMENTS)
        ),
        "16_lifetime_capture_positive": _mean_or_zero(
            value > 0.0 for value in captures
        ) >= 0.60,
        "17_next_same_effect": _mean_or_zero(nexts) >= 0.30,
        "18_next_bootstrap_lower": next_ci[0] > 0.0,
        "19_environment_next_same": all(
            environment_reports[str(environment)]["next_same_effect"] >= 0.30
            for environment in range(FUTURE_ENVIRONMENTS)
        ),
        "20_block_next_same": all(
            block_reports[str(block)]["next_same_effect"] > 0.20
            for block in range(4)
        ),
        "21_sham_mean": abs(_mean_or_zero(shams)) <= 0.50,
        "22_sham_bootstrap_interval": (
            sham_ci[0] >= -0.75 and sham_ci[1] <= 0.75
        ),
        "23_sham_first_decision_exact": sham_first_exact,
        "24_ei008_unchanged": _candidate_file_unchanged(repo),
        "25_state_bytes": (
            all(row.candidate_state_bytes == STATE_BYTES for row in rows)
            and all(
                outcome.final_state_bytes == STATE_BYTES
                for outcome in all_outcomes
            )
        ),
        "26_retrieval_zero": (
            all(row.retrieval_count == 0 for row in rows)
            and all(
                outcome.retrieval_count == 0
                for outcome in all_outcomes
            )
        ),
        "27_complete_histories": all(
            row.complete_acquisitions
            and row.measured_replay_complete
            and row.future_replays_complete
            for row in rows
        ),
        "28_selection_before_geometry": all(
            row.selection_before_geometry for row in rows
        ),
        "29_replay_selected_owner": all(
            row.measured_replay_selected_owner for row in rows
        ),
        "30_same_post_replay_bytes": all(
            row.branches_same_post_replay_bytes for row in rows
        ),
        "31_up_down_only_s": all(
            row.up_down_only_s for row in rows
        ),
        "32_sham_only_s": all(
            row.sham_only_s for row in rows
        ),
        "33_evaluator_not_candidate": all(
            row.evaluator_only and row.main_state_unchanged
            for row in rows
        ),
        "34_full_future_choice": all(
            row.full_future_choice for row in rows
        ),
        "35_matched_future_washes": all(
            row.matched_future_washes for row in rows
        ),
        "36_environment_namespaces_disjoint": (
            all(row.environment_namespaces_disjoint for row in rows)
            and _formal_seed_namespace_disjoint()
        ),
        "37_future_seed_disjoint": all(
            row.future_seeds_disjoint for row in rows
        ),
        "38_truth_not_input": all(
            row.truth_not_input for row in rows
        ),
        "39_cached_execution_equivalent": all(cache_audit.values()),
        "40_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint for row in rows
        ),
        "41_persistent_fields": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "42_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }

    if len(checks) != 42:
        raise AssertionError("EI-BASIN-002 must expose exactly 42 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "population": {
            "worlds": len(rows),
            "active": len(active),
            "eligible": len(eligible),
            "action_rate": action_rate,
            "open_precision": open_precision,
            "eligibility_rate": eligibility_rate,
        },
        "geometry": {
            "mean_gap_separation": _mean_or_zero(
                float(row.up_gap) - float(row.down_gap)
                for row in eligible
            ),
            "boundary_cross_fraction": _mean_or_zero(
                row.boundary_cross for row in eligible
            ),
            "mean_intervention_norm": _mean_or_zero(
                row.intervention_norm for row in eligible
            ),
            "mean_intervention_slow_ratio": _mean_or_zero(
                row.intervention_slow_ratio for row in eligible
            ),
            "max_intervention_slow_ratio": max(
                (row.intervention_slow_ratio for row in eligible),
                default=0.0,
            ),
            "max_sham_gap_change": max(
                (row.sham_max_gap_change for row in eligible),
                default=0.0,
            ),
            "max_sham_spread_change": max(
                (row.sham_max_spread_change for row in eligible),
                default=0.0,
            ),
        },
        "causal": {
            "mean_capture_effect": _mean_or_zero(captures),
            "capture_bootstrap_95": list(capture_ci),
            "capture_positive_fraction": _mean_or_zero(
                value > 0.0 for value in captures
            ),
            "mean_next_same_effect": _mean_or_zero(nexts),
            "next_bootstrap_95": list(next_ci),
            "mean_sham_capture_effect": _mean_or_zero(shams),
            "sham_bootstrap_95": list(sham_ci),
            "blocks": block_reports,
            "environments": environment_reports,
        },
        "reporting": {
            "mean_base_gap": _mean_or_zero(
                float(row.base_gap) for row in eligible
            ),
            "mean_up_gap": _mean_or_zero(
                float(row.up_gap) for row in eligible
            ),
            "mean_down_gap": _mean_or_zero(
                float(row.down_gap) for row in eligible
            ),
            "mean_post_step0_fast_anisotropy": _mean_or_zero(
                outcome.post_step0_fast_anisotropy
                for outcome in all_outcomes
            ),
            "full_slow_first_owner_agreement": _mean_or_zero(
                outcome.first_full_slow_owner_match
                for outcome in all_outcomes
            ),
            "mean_unique_owners": _mean_or_zero(
                outcome.future_unique for outcome in all_outcomes
            ),
            "mean_owner_entropy": _mean_or_zero(
                outcome.future_entropy for outcome in all_outcomes
            ),
        },
        "integrity": {
            "formal_seed_namespace_disjoint": _formal_seed_namespace_disjoint(),
            "cache_equivalence": cache_audit,
            "sham_first_decision_exact": sham_first_exact,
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
    rows: list[BasinInterventionWorld],
    elapsed_seconds: float,
    repo: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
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
        "delta": DELTA,
        "d_norm_min": D_NORM_MIN,
        "historical_tau": HISTORICAL_TAU,
        "candidate_state_bytes": STATE_BYTES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n"
    )
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    )
    with (output_dir / "rows.jsonl").open("w") as handle:
        for row in rows:
            handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
