"""Exploratory equal-gap / different-direction slow-geometry probe.

Spent roots only. No confirmatory status is implied.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import statistics

import numpy as np

from .ei008 import MANIFOLD_DIMENSION, STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_basin002 import (
    D_NORM_MIN,
    HORIZON,
    _apply_s_only,
    _owner_for_handle,
    _slow_owner_geometry,
)
from .ei_choice002 import BLOCK_BASES as SPENT_BLOCK_BASES
from .ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

WORLDS_PER_BLOCK = 32
FUTURE_ENVIRONMENTS = 4
SPENT_FUTURE_NAMESPACES = (970_000, 980_000, 990_000, 1_000_000)
TARGET_G_SHIFT = 0.03
ORTH_SCALE = 1.0
G_TOL = 1e-12
ORTHOGONAL_DIRECTIONS = 3


@dataclass(frozen=True, slots=True)
class GeometryBranch:
    name: str
    gap: float
    target_gap_error: float
    owner_handle: str
    other_handle: str
    perturbation_norm: float
    perturbation_slow_ratio: float
    orthogonal_dot: float
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class GeometryWorld:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    eligible: bool
    reason: str
    base_gap: float | None
    target_gap: float | None
    d_norm: float
    branches: tuple[GeometryBranch, ...]
    post_replay_slow_norm: float
    candidate_state_bytes: int
    retrieval_count: int


def _deterministic_orthobasis(d: np.ndarray, count: int) -> tuple[np.ndarray, ...]:
    unit_d = d / float(np.linalg.norm(d))
    basis: list[np.ndarray] = []
    candidates: list[tuple[float, int, np.ndarray]] = []
    eye = np.eye(MANIFOLD_DIMENSION, dtype=float)
    for axis in range(MANIFOLD_DIMENSION):
        v = eye[axis] - unit_d * float(eye[axis] @ unit_d)
        n = float(np.linalg.norm(v))
        if n > 1e-12:
            candidates.append((-n, axis, v / n))
    candidates.sort(key=lambda item: (item[0], item[1]))

    for _, _, candidate in candidates:
        v = candidate.copy()
        for q in basis:
            v -= q * float(v @ q)
        v -= unit_d * float(v @ unit_d)
        n = float(np.linalg.norm(v))
        if n > 1e-10:
            basis.append(v / n)
            if len(basis) == count:
                break

    if len(basis) != count:
        raise AssertionError("failed to build deterministic d-orthogonal basis")
    return tuple(basis)


def _branch_geometry(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
    target_gap: float,
    d: np.ndarray,
    base_owner_handle: str,
    base_other_handle: str,
    slow_norm: float,
    name: str,
) -> GeometryBranch:
    state, _ = _apply_s_only(payload, delta_s)
    gap, owner_handle, other_handle, _, _ = _slow_owner_geometry(
        state, life, selected_owner
    )
    return GeometryBranch(
        name=name,
        gap=gap,
        target_gap_error=gap - target_gap,
        owner_handle=owner_handle,
        other_handle=other_handle,
        perturbation_norm=float(np.linalg.norm(delta_s)),
        perturbation_slow_ratio=(
            float(np.linalg.norm(delta_s)) / slow_norm if slow_norm > 0 else math.inf
        ),
        orthogonal_dot=float(
            (delta_s - TARGET_G_SHIFT * d / float(d @ d)) @ d
        ),
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def run_geometry_world(block: int, seed_index: int) -> GeometryWorld:
    root = SPENT_BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    if selected_owner is None:
        return GeometryWorld(
            block, seed_index, root, None, False, "no_selected_owner",
            None, None, 0.0, (), 0.0, len(real.serialize()), real.retrieval_count,
        )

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
        return GeometryWorld(
            block, seed_index, root, selected_owner, False, "d_norm_gate",
            base_gap, None, d_norm, (), float(np.linalg.norm(replay.s)),
            len(replay.serialize()), replay.retrieval_count,
        )

    target_gap = base_gap + TARGET_G_SHIFT
    along = TARGET_G_SHIFT * d / float(d @ d)
    along_norm = float(np.linalg.norm(along))
    orth_basis = _deterministic_orthobasis(d, ORTHOGONAL_DIRECTIONS)
    slow_norm = float(np.linalg.norm(replay.s))

    deltas: list[tuple[str, np.ndarray]] = [("along", along)]
    for index, w in enumerate(orth_basis):
        orth = ORTH_SCALE * along_norm * w
        deltas.append((f"orth{index}_plus", along + orth))
        deltas.append((f"orth{index}_minus", along - orth))

    branches = tuple(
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

    exact = all(abs(branch.target_gap_error) <= G_TOL for branch in branches)
    stable = all(
        branch.owner_handle == owner_handle and branch.other_handle == other_handle
        for branch in branches
    )
    reason = "ok" if exact and stable else ("gap_drift" if not exact else "argmax_switch")

    return GeometryWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        eligible=exact and stable,
        reason=reason,
        base_gap=base_gap,
        target_gap=target_gap,
        d_norm=d_norm,
        branches=branches,
        post_replay_slow_norm=slow_norm,
        candidate_state_bytes=len(replay.serialize()),
        retrieval_count=replay.retrieval_count,
    )


def summarize_geometry(rows: list[GeometryWorld]) -> dict[str, object]:
    active = [r for r in rows if r.selected_owner is not None]
    eligible = [r for r in rows if r.eligible]
    return {
        "status": "EXPLORATORY_SPENT_ROOTS_ONLY",
        "population": {
            "worlds": len(rows),
            "active": len(active),
            "eligible": len(eligible),
            "eligibility_rate_active": len(eligible) / len(active) if active else 0.0,
            "reason_counts": {
                reason: sum(r.reason == reason for r in rows)
                for reason in sorted({r.reason for r in rows})
            },
        },
        "geometry": {
            "target_g_shift": TARGET_G_SHIFT,
            "orth_scale": ORTH_SCALE,
            "directions": ORTHOGONAL_DIRECTIONS,
            "max_abs_gap_error": max(
                (abs(b.target_gap_error) for r in eligible for b in r.branches),
                default=0.0,
            ),
            "max_abs_orthogonal_dot": max(
                (abs(b.orthogonal_dot) for r in eligible for b in r.branches),
                default=0.0,
            ),
            "mean_perturbation_slow_ratio": statistics.fmean(
                b.perturbation_slow_ratio for r in eligible for b in r.branches
            ) if eligible else 0.0,
            "max_perturbation_slow_ratio": max(
                (b.perturbation_slow_ratio for r in eligible for b in r.branches),
                default=0.0,
            ),
        },
        "integrity": {
            "state_bytes_20000": all(
                b.state_bytes == STATE_BYTES for r in eligible for b in r.branches
            ),
            "retrieval_zero": all(
                b.retrieval_count == 0 for r in eligible for b in r.branches
            ),
        },
    }


@dataclass(frozen=True, slots=True)
class EqualGapOutcome:
    name: str
    gap: float
    capture_duration: int
    selected_occupancy: int
    next_same: bool
    first_owner: int | None
    owners: tuple[int | None, ...]
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class EqualGapEnvironment:
    environment: int
    outcomes: tuple[EqualGapOutcome, ...]


@dataclass(frozen=True, slots=True)
class EqualGapWorld:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    eligible: bool
    reason: str
    base_gap: float | None
    target_gap: float | None
    d_norm: float
    geometry_branches: tuple[GeometryBranch, ...]
    environments: tuple[EqualGapEnvironment, ...]
    candidate_state_bytes: int
    retrieval_count: int
    only_s: bool
    post_replay_q_clear: bool
    post_replay_rank_clear: bool


def _future_seeds(root: int, environment: int) -> tuple[int, ...]:
    offset = SPENT_FUTURE_NAMESPACES[environment]
    return tuple(root + offset + step for step in range(HORIZON + 1))


def _capture_duration(owners: list[int | None], selected_owner: int) -> int:
    capture = 0
    for owner in owners:
        if owner == selected_owner:
            capture += 1
        else:
            break
    return capture


def _rollout_equalgap(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
    seeds: tuple[int, ...],
    vectors: dict[int, tuple[np.ndarray, ...]],
    name: str,
) -> EqualGapOutcome:
    state, _ = _apply_s_only(payload, delta_s)
    gap = _slow_owner_geometry(state, life, selected_owner)[0]

    _cached_wash(state, vectors[seeds[0]], seeds[0])
    owners: list[int | None] = []
    for step in range(HORIZON):
        decision = state.decide(life["pool"])
        owner = _owner_for_handle(life, decision.object_handle)
        owners.append(owner)
        if owner is not None:
            _cached_chapter(
                state,
                life["worlds"][owner],
                life["coords"][owner],
                quiet=True,
            )
        wash_seed = seeds[step + 1]
        _cached_wash(state, vectors[wash_seed], wash_seed)

    return EqualGapOutcome(
        name=name,
        gap=gap,
        capture_duration=_capture_duration(owners, selected_owner),
        selected_occupancy=sum(owner == selected_owner for owner in owners),
        next_same=owners[0] == selected_owner,
        first_owner=owners[0],
        owners=tuple(owners),
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def _equalgap_deltas(d: np.ndarray) -> tuple[tuple[str, np.ndarray], ...]:
    along = TARGET_G_SHIFT * d / float(d @ d)
    along_norm = float(np.linalg.norm(along))
    orth_basis = _deterministic_orthobasis(d, ORTHOGONAL_DIRECTIONS)
    deltas: list[tuple[str, np.ndarray]] = [("along", along)]
    for index, w in enumerate(orth_basis):
        orth = ORTH_SCALE * along_norm * w
        deltas.append((f"orth{index}_plus", along + orth))
        deltas.append((f"orth{index}_minus", along - orth))
    return tuple(deltas)


def run_equalgap_world(block: int, seed_index: int) -> EqualGapWorld:
    root = SPENT_BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)

    if selected_owner is None:
        return EqualGapWorld(
            block, seed_index, root, None, False, "no_selected_owner",
            None, None, 0.0, (), (), len(real.serialize()), real.retrieval_count,
            True, True, True,
        )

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
        return EqualGapWorld(
            block, seed_index, root, selected_owner, False, "d_norm_gate",
            base_gap, None, d_norm, (), (), len(replay.serialize()),
            replay.retrieval_count, True, not np.any(replay.Q), replay.rank == 0,
        )

    target_gap = base_gap + TARGET_G_SHIFT
    slow_norm = float(np.linalg.norm(replay.s))
    deltas = _equalgap_deltas(d)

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
        branch.owner_handle == owner_handle and branch.other_handle == other_handle
        for branch in geometry_branches
    )
    if not exact or not stable:
        return EqualGapWorld(
            block, seed_index, root, selected_owner, False,
            "gap_drift" if not exact else "argmax_switch",
            base_gap, target_gap, d_norm, geometry_branches, (),
            len(replay.serialize()), replay.retrieval_count,
            True, not np.any(replay.Q), replay.rank == 0,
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

    return EqualGapWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        eligible=True,
        reason="ok",
        base_gap=base_gap,
        target_gap=target_gap,
        d_norm=d_norm,
        geometry_branches=geometry_branches,
        environments=tuple(environments),
        candidate_state_bytes=len(replay.serialize()),
        retrieval_count=replay.retrieval_count,
        only_s=only_s,
        post_replay_q_clear=not np.any(replay.Q),
        post_replay_rank_clear=replay.rank == 0,
    )


def _outcome_map(environment: EqualGapEnvironment) -> dict[str, EqualGapOutcome]:
    return {outcome.name: outcome for outcome in environment.outcomes}


def _mean(values) -> float:
    xs = list(values)
    return statistics.fmean(xs) if xs else 0.0


def summarize_equalgap(rows: list[EqualGapWorld]) -> dict[str, object]:
    active = [row for row in rows if row.selected_owner is not None]
    eligible = [row for row in rows if row.eligible]

    pair_records: list[dict[str, float | int | bool]] = []
    environment_spreads: list[dict[str, float | int]] = []
    for row in eligible:
        for env in row.environments:
            mapped = _outcome_map(env)
            orth_outcomes = [
                mapped[f"orth{direction}_{sign}"]
                for direction in range(ORTHOGONAL_DIRECTIONS)
                for sign in ("plus", "minus")
            ]
            captures = [outcome.capture_duration for outcome in orth_outcomes]
            occupancies = [outcome.selected_occupancy for outcome in orth_outcomes]
            first_owners = [outcome.first_owner for outcome in orth_outcomes]
            environment_spreads.append(
                {
                    "block": row.block,
                    "environment": env.environment,
                    "capture_range": max(captures) - min(captures),
                    "occupancy_range": max(occupancies) - min(occupancies),
                    "first_owner_unique": len(set(first_owners)),
                }
            )
            for direction in range(ORTHOGONAL_DIRECTIONS):
                plus = mapped[f"orth{direction}_plus"]
                minus = mapped[f"orth{direction}_minus"]
                pair_records.append(
                    {
                        "block": row.block,
                        "environment": env.environment,
                        "direction": direction,
                        "capture_abs_diff": abs(
                            plus.capture_duration - minus.capture_duration
                        ),
                        "occupancy_abs_diff": abs(
                            plus.selected_occupancy - minus.selected_occupancy
                        ),
                        "next_same_diff": plus.next_same != minus.next_same,
                        "first_owner_diff": plus.first_owner != minus.first_owner,
                    }
                )

    by_direction = {}
    for direction in range(ORTHOGONAL_DIRECTIONS):
        local = [r for r in pair_records if r["direction"] == direction]
        by_direction[str(direction)] = {
            "pairs": len(local),
            "mean_capture_abs_diff": _mean(r["capture_abs_diff"] for r in local),
            "mean_occupancy_abs_diff": _mean(r["occupancy_abs_diff"] for r in local),
            "capture_diff_fraction": _mean(
                r["capture_abs_diff"] > 0 for r in local
            ),
            "occupancy_diff_fraction": _mean(
                r["occupancy_abs_diff"] > 0 for r in local
            ),
            "next_same_diff_fraction": _mean(r["next_same_diff"] for r in local),
            "first_owner_diff_fraction": _mean(r["first_owner_diff"] for r in local),
        }

    by_block = {}
    for block in range(4):
        local_pairs = [r for r in pair_records if r["block"] == block]
        local_spreads = [r for r in environment_spreads if r["block"] == block]
        by_block[str(block)] = {
            "eligible_worlds": sum(row.block == block for row in eligible),
            "mean_pair_capture_abs_diff": _mean(
                r["capture_abs_diff"] for r in local_pairs
            ),
            "mean_pair_occupancy_abs_diff": _mean(
                r["occupancy_abs_diff"] for r in local_pairs
            ),
            "mean_capture_range_six_branches": _mean(
                r["capture_range"] for r in local_spreads
            ),
            "mean_occupancy_range_six_branches": _mean(
                r["occupancy_range"] for r in local_spreads
            ),
        }

    by_environment = {}
    for environment in range(FUTURE_ENVIRONMENTS):
        local_pairs = [
            r for r in pair_records if r["environment"] == environment
        ]
        local_spreads = [
            r for r in environment_spreads if r["environment"] == environment
        ]
        by_environment[str(environment)] = {
            "pair_count": len(local_pairs),
            "mean_pair_capture_abs_diff": _mean(
                r["capture_abs_diff"] for r in local_pairs
            ),
            "mean_pair_occupancy_abs_diff": _mean(
                r["occupancy_abs_diff"] for r in local_pairs
            ),
            "mean_capture_range_six_branches": _mean(
                r["capture_range"] for r in local_spreads
            ),
            "mean_occupancy_range_six_branches": _mean(
                r["occupancy_range"] for r in local_spreads
            ),
        }

    all_outcomes = [
        outcome
        for row in eligible
        for env in row.environments
        for outcome in env.outcomes
    ]
    geometry_branches = [
        branch
        for row in eligible
        for branch in row.geometry_branches
    ]

    return {
        "status": "EXPLORATORY_SPENT_ROOTS_ONLY",
        "population": {
            "worlds": len(rows),
            "active": len(active),
            "eligible": len(eligible),
            "eligibility_rate_active": len(eligible) / len(active) if active else 0.0,
            "environment_branches": sum(
                len(row.environments) for row in eligible
            ),
            "orthogonal_pair_records": len(pair_records),
        },
        "geometry": {
            "target_g_shift": TARGET_G_SHIFT,
            "orth_scale": ORTH_SCALE,
            "directions": ORTHOGONAL_DIRECTIONS,
            "max_abs_gap_error": max(
                (abs(branch.target_gap_error) for branch in geometry_branches),
                default=0.0,
            ),
            "mean_orth_branch_perturbation_slow_ratio": _mean(
                branch.perturbation_slow_ratio
                for branch in geometry_branches
                if branch.name != "along"
            ),
            "max_orth_branch_perturbation_slow_ratio": max(
                (
                    branch.perturbation_slow_ratio
                    for branch in geometry_branches
                    if branch.name != "along"
                ),
                default=0.0,
            ),
        },
        "same_gap_same_norm_divergence": {
            "mean_pair_capture_abs_diff": _mean(
                r["capture_abs_diff"] for r in pair_records
            ),
            "mean_pair_occupancy_abs_diff": _mean(
                r["occupancy_abs_diff"] for r in pair_records
            ),
            "capture_diff_fraction": _mean(
                r["capture_abs_diff"] > 0 for r in pair_records
            ),
            "occupancy_diff_fraction": _mean(
                r["occupancy_abs_diff"] > 0 for r in pair_records
            ),
            "next_same_diff_fraction": _mean(
                r["next_same_diff"] for r in pair_records
            ),
            "first_owner_diff_fraction": _mean(
                r["first_owner_diff"] for r in pair_records
            ),
            "mean_capture_range_six_branches": _mean(
                r["capture_range"] for r in environment_spreads
            ),
            "mean_occupancy_range_six_branches": _mean(
                r["occupancy_range"] for r in environment_spreads
            ),
            "capture_range_nonzero_fraction": _mean(
                r["capture_range"] > 0 for r in environment_spreads
            ),
            "occupancy_range_nonzero_fraction": _mean(
                r["occupancy_range"] > 0 for r in environment_spreads
            ),
            "first_owner_multiple_fraction": _mean(
                r["first_owner_unique"] > 1 for r in environment_spreads
            ),
        },
        "by_direction": by_direction,
        "by_block": by_block,
        "by_environment": by_environment,
        "integrity": {
            "all_state_bytes_20000": all(
                outcome.final_state_bytes == STATE_BYTES
                for outcome in all_outcomes
            ),
            "all_retrieval_zero": all(
                outcome.retrieval_count == 0 for outcome in all_outcomes
            ),
            "all_only_s": all(row.only_s for row in eligible),
            "all_post_replay_q_clear": all(
                row.post_replay_q_clear for row in eligible
            ),
            "all_post_replay_rank_clear": all(
                row.post_replay_rank_clear for row in eligible
            ),
            "all_equal_gap": all(
                abs(branch.target_gap_error) <= G_TOL
                for branch in geometry_branches
            ),
        },
    }


def write_equalgap_artifacts(
    output: Path,
    rows: list[EqualGapWorld],
) -> dict[str, object]:
    output.mkdir(parents=True, exist_ok=True)
    summary = summarize_equalgap(rows)
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return summary
