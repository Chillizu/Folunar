#!/usr/bin/env python3
"""Spent-root cross-chart equal-actual-G feasibility scan for EI-BASIN-003.

Exploratory only. Reuses the spent 240M-243M formal roots and does not
instantiate any H=8 future trajectory.

For each d-norm-eligible world:

1. find the first max-identity boundary among the same deterministic branch
   family used by the exact chart-radius audit;
2. form the boundary displacement b from the post-replay slow state;
3. derive the old/new affine gradients on the two adjacent charts;
4. project the crossing normal q into the orthogonal complement of both
   b and g_old + g_new.

If that projection is non-degenerate, a symmetric pair

    delta_old = b - lambda*u
    delta_new = b + lambda*u

has exactly matched perturbation norm because <b,u> = 0, and equal affine gap
because <g_old + g_new,u> = 0. The sign is oriented so the two points lie on
opposite sides of the max-identity boundary.

Every accepted pair is finally validated with the actual max-defined owner gap
and actual max identities. Affine algebra alone is never treated as evidence.

This is a geometry feasibility scan only. It defines no formal success
threshold and must not be interpreted as rescuing the EI-BASIN-003 38/40
NO-GO.
"""

from __future__ import annotations

import argparse
import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics
import time

import numpy as np

import ei_basin003_chart_radius as chart
import folunar.ei_basin003 as formal
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import D_NORM_MIN, _apply_s_only, _owner_for_handle, _slow_owner_geometry
from folunar.ei_basin003_equalgap import _deterministic_orthobasis
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter


GAP_TOL = 1e-12
NORM_TOL = 1e-12
ORTH_TOL = 1e-12
PROJECTION_REL_TOL = 1e-10
LAMBDA_SLOW_RATIOS = (
    1e-2,
    5e-3,
    2e-3,
    1e-3,
    5e-4,
    2e-4,
    1e-4,
    5e-5,
    2e-5,
    1e-5,
)


def _coords_for_handle(life, handle: str) -> np.ndarray:
    owner = life["owner"][handle]
    return life["coords"][owner][handle]


def _branch_direction(d: np.ndarray, name: str) -> np.ndarray:
    d_norm = float(np.linalg.norm(d))
    unit_d = d / float(d @ d)
    if name == "along":
        return unit_d

    basis = _deterministic_orthobasis(d, formal.ORTHO_BASIS_COUNT)
    orth_per_unit_shift = formal.ORTH_SCALE / d_norm
    for index in formal.HELD_OUT_DIRECTION_INDICES:
        if name == f"orth{index}_plus":
            return unit_d + orth_per_unit_shift * basis[index]
        if name == f"orth{index}_minus":
            return unit_d - orth_per_unit_shift * basis[index]
    raise ValueError(f"unknown branch {name}")


def _actual_geometry(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
) -> dict[str, object]:
    state, only_s = _apply_s_only(payload, delta_s)
    gap, owner_handle, other_handle, _, _ = _slow_owner_geometry(
        state, life, selected_owner
    )
    return {
        "gap": float(gap),
        "owner_handle": owner_handle,
        "other_handle": other_handle,
        "only_s": bool(only_s),
        "state_bytes": len(state.serialize()),
        "retrieval_count": state.retrieval_count,
    }


def _orthogonal_projection(
    vector: np.ndarray,
    constraints: tuple[np.ndarray, ...],
) -> tuple[np.ndarray, int]:
    columns = [
        np.asarray(c, dtype=float)
        for c in constraints
        if float(np.linalg.norm(c)) > 1e-15
    ]
    if not columns:
        return vector.copy(), 0

    matrix = np.column_stack(columns)
    u, singular, _ = np.linalg.svd(matrix, full_matrices=False)
    if not len(singular):
        return vector.copy(), 0
    cutoff = max(matrix.shape) * np.finfo(float).eps * float(singular[0])
    rank = int(np.sum(singular > cutoff))
    if rank == 0:
        return vector.copy(), 0
    basis = u[:, :rank]
    return vector - basis @ (basis.T @ vector), rank


def _expected_new_identity(
    owner_handle: str,
    other_handle: str,
    limiting: chart.BranchRadius,
) -> tuple[str, str]:
    if limiting.crossing_group == "selected_owner":
        if limiting.challenger is None:
            raise AssertionError("selected-owner crossing lacks challenger")
        return limiting.challenger, other_handle
    if limiting.crossing_group == "other_owner_pool":
        if limiting.challenger is None:
            raise AssertionError("other-owner crossing lacks challenger")
        return owner_handle, limiting.challenger
    raise AssertionError(f"unknown crossing group {limiting.crossing_group}")


def _world_scan(block: int, seed_index: int) -> dict[str, object]:
    root = formal.BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)

    base: dict[str, object] = {
        "block": block,
        "seed_index": seed_index,
        "root": root,
        "selected_owner": selected_owner,
    }
    if selected_owner is None:
        return {**base, "feasible": False, "reason": "no_selected_owner"}

    replay = IntrinsicOperatorConsolidation.restore(pre_choice_payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_payload = replay.serialize()
    base_gap, owner_handle, other_handle, d, scores = _slow_owner_geometry(
        replay, life, selected_owner
    )
    d_norm = float(np.linalg.norm(d))
    slow_norm = float(np.linalg.norm(replay.s))

    base.update(
        {
            "base_gap": float(base_gap),
            "d_norm": d_norm,
            "slow_norm": slow_norm,
            "base_owner_handle": owner_handle,
            "base_other_handle": other_handle,
            "candidate_state_bytes": len(post_payload),
            "retrieval_count": replay.retrieval_count,
        }
    )

    if d_norm < D_NORM_MIN:
        return {**base, "feasible": False, "reason": "d_norm_gate"}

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

    branch_names = ["along"]
    for index in formal.HELD_OUT_DIRECTION_INDICES:
        branch_names.append(f"orth{index}_plus")
        branch_names.append(f"orth{index}_minus")

    branch_rows: list[tuple[chart.BranchRadius, np.ndarray]] = []
    for name in branch_names:
        p = _branch_direction(d, name)
        radius = chart._branch_radius(
            name=name,
            p=p,
            scores=scores,
            owner_handles=owner_handles,
            other_handles=other_handles,
            owner_handle=owner_handle,
            other_handle=other_handle,
            life=life,
        )
        branch_rows.append((radius, p))

    limiting, p = min(branch_rows, key=lambda item: item[0].radius)
    radius = float(limiting.radius)
    if not math.isfinite(radius) or radius <= 1e-12:
        return {
            **base,
            "feasible": False,
            "reason": "no_positive_finite_boundary",
            "limiting_branch": limiting.name,
            "limiting_group": limiting.crossing_group,
            "boundary_radius": radius,
        }

    boundary = radius * p
    boundary_norm = float(np.linalg.norm(boundary))
    old_identity = (owner_handle, other_handle)
    expected_new = _expected_new_identity(owner_handle, other_handle, limiting)

    old_owner, old_other = old_identity
    new_owner, new_other = expected_new
    g_old = _coords_for_handle(life, old_owner) - _coords_for_handle(life, old_other)
    g_new = _coords_for_handle(life, new_owner) - _coords_for_handle(life, new_other)

    if limiting.incumbent is None or limiting.challenger is None:
        return {
            **base,
            "feasible": False,
            "reason": "missing_crossing_identity",
            "limiting_branch": limiting.name,
            "limiting_group": limiting.crossing_group,
            "boundary_radius": radius,
        }

    q = (
        _coords_for_handle(life, limiting.challenger)
        - _coords_for_handle(life, limiting.incumbent)
    )
    if float(q @ p) <= 0.0:
        return {
            **base,
            "feasible": False,
            "reason": "crossing_orientation_guard",
            "limiting_branch": limiting.name,
            "limiting_group": limiting.crossing_group,
            "boundary_radius": radius,
            "q_dot_branch": float(q @ p),
        }

    g_sum = g_old + g_new
    projected, constraint_rank = _orthogonal_projection(q, (boundary, g_sum))
    projected_norm = float(np.linalg.norm(projected))
    q_norm = float(np.linalg.norm(q))
    projection_ratio = projected_norm / q_norm if q_norm > 0.0 else 0.0

    common = {
        **base,
        "limiting_branch": limiting.name,
        "limiting_group": limiting.crossing_group,
        "limiting_incumbent": limiting.incumbent,
        "limiting_challenger": limiting.challenger,
        "boundary_radius": radius,
        "boundary_perturbation_norm": boundary_norm,
        "boundary_perturbation_slow_ratio": (
            boundary_norm / slow_norm if slow_norm > 0.0 else math.inf
        ),
        "old_identity": list(old_identity),
        "expected_new_identity": list(expected_new),
        "constraint_rank": constraint_rank,
        "projection_ratio": projection_ratio,
    }

    if q_norm <= 1e-15 or projection_ratio <= PROJECTION_REL_TOL:
        return {**common, "feasible": False, "reason": "projection_degenerate"}

    u = projected / projected_norm
    if float(q @ u) < 0.0:
        u = -u

    b_dot_u = float(boundary @ u)
    gsum_dot_u = float(g_sum @ u)
    q_dot_u = float(q @ u)

    common.update(
        {
            "b_dot_unit": b_dot_u,
            "gsum_dot_unit": gsum_dot_u,
            "q_dot_unit": q_dot_u,
        }
    )

    if abs(b_dot_u) > ORTH_TOL or abs(gsum_dot_u) > ORTH_TOL or q_dot_u <= 0.0:
        return {**common, "feasible": False, "reason": "projection_constraint_guard"}

    candidate_attempts = []
    for lambda_ratio in LAMBDA_SLOW_RATIOS:
        lam = lambda_ratio * slow_norm
        if lam <= 0.0:
            continue
        old_delta = boundary - lam * u
        new_delta = boundary + lam * u

        old = _actual_geometry(post_payload, life, selected_owner, old_delta)
        new = _actual_geometry(post_payload, life, selected_owner, new_delta)

        old_pair = (str(old["owner_handle"]), str(old["other_handle"]))
        new_pair = (str(new["owner_handle"]), str(new["other_handle"]))
        gap_residual = abs(float(old["gap"]) - float(new["gap"]))
        old_norm = float(np.linalg.norm(old_delta))
        new_norm = float(np.linalg.norm(new_delta))
        norm_residual = abs(old_norm - new_norm)
        pair_separation = float(np.linalg.norm(new_delta - old_delta))

        attempt = {
            "lambda_slow_ratio": lambda_ratio,
            "lambda_norm": lam,
            "old_identity": list(old_pair),
            "new_identity": list(new_pair),
            "old_gap": float(old["gap"]),
            "new_gap": float(new["gap"]),
            "equal_g_residual": gap_residual,
            "old_perturbation_norm": old_norm,
            "new_perturbation_norm": new_norm,
            "norm_residual": norm_residual,
            "pair_separation": pair_separation,
            "pair_separation_slow_ratio": (
                pair_separation / slow_norm if slow_norm > 0.0 else math.inf
            ),
            "old_perturbation_slow_ratio": (
                old_norm / slow_norm if slow_norm > 0.0 else math.inf
            ),
            "new_perturbation_slow_ratio": (
                new_norm / slow_norm if slow_norm > 0.0 else math.inf
            ),
            "only_s": bool(old["only_s"] and new["only_s"]),
            "state_bytes_ok": int(old["state_bytes"]) == 20_000 and int(new["state_bytes"]) == 20_000,
            "retrieval_zero": int(old["retrieval_count"]) == 0 and int(new["retrieval_count"]) == 0,
        }
        candidate_attempts.append(attempt)

        if (
            old_pair == old_identity
            and new_pair == expected_new
            and gap_residual <= GAP_TOL
            and norm_residual <= NORM_TOL
            and attempt["only_s"]
            and attempt["state_bytes_ok"]
            and attempt["retrieval_zero"]
        ):
            return {
                **common,
                "feasible": True,
                "reason": "ok",
                "chosen": attempt,
                "attempt_count": len(candidate_attempts),
            }

    return {
        **common,
        "feasible": False,
        "reason": "identity_or_numeric_guard",
        "attempt_count": len(candidate_attempts),
        "attempts": candidate_attempts,
    }


def _mean(values: list[float]) -> float:
    return statistics.fmean(values) if values else 0.0


def _quantiles(values: list[float]) -> dict[str, float]:
    if not values:
        return {}
    arr = np.asarray(values, dtype=float)
    return {
        f"{q:.2f}": float(np.quantile(arr, q))
        for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)
    }


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    feasible = [row for row in rows if row["feasible"]]
    d_eligible = [row for row in rows if row.get("reason") != "d_norm_gate" and row.get("selected_owner") is not None]
    reason_counts = {
        reason: sum(str(row["reason"]) == reason for row in rows)
        for reason in sorted({str(row["reason"]) for row in rows})
    }

    pair_separations = [
        float(row["chosen"]["pair_separation"])
        for row in feasible
    ]
    pair_sep_ratios = [
        float(row["chosen"]["pair_separation_slow_ratio"])
        for row in feasible
    ]
    perturb_ratios = [
        max(
            float(row["chosen"]["old_perturbation_slow_ratio"]),
            float(row["chosen"]["new_perturbation_slow_ratio"]),
        )
        for row in feasible
    ]
    gap_residuals = [
        float(row["chosen"]["equal_g_residual"])
        for row in feasible
    ]
    norm_residuals = [
        float(row["chosen"]["norm_residual"])
        for row in feasible
    ]
    projection_ratios = [float(row["projection_ratio"]) for row in feasible]

    groups = {
        group: sum(row.get("limiting_group") == group for row in feasible)
        for group in ("selected_owner", "other_owner_pool")
    }
    locality_caps = {
        f"{cap:.2f}": sum(r <= cap for r in perturb_ratios)
        for cap in (0.10, 0.15, 0.20, 0.25)
    }

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Geometry feasibility only; no formal threshold and no rescue of "
            "EI-BASIN-003 38/40 NO-GO."
        ),
        "population": {
            "worlds": len(rows),
            "d_norm_eligible_expected": 114,
            "feasible": len(feasible),
            "reason_counts": reason_counts,
        },
        "construction": {
            "equal_g_tolerance": GAP_TOL,
            "norm_tolerance": NORM_TOL,
            "lambda_slow_ratios": list(LAMBDA_SLOW_RATIOS),
            "analytic_constraints": [
                "<boundary_displacement, u> = 0",
                "<g_old + g_new, u> = 0",
                "<crossing_normal, u> > 0",
            ],
            "actual_max_gap_guard": True,
            "actual_chart_identity_guard": True,
        },
        "geometry": {
            "limiting_group_counts": groups,
            "locality_cap_counts": locality_caps,
            "mean_pair_separation": _mean(pair_separations),
            "pair_separation_quantiles": _quantiles(pair_separations),
            "mean_pair_separation_slow_ratio": _mean(pair_sep_ratios),
            "pair_separation_slow_ratio_quantiles": _quantiles(pair_sep_ratios),
            "mean_max_perturbation_slow_ratio": _mean(perturb_ratios),
            "max_perturbation_slow_ratio": max(perturb_ratios, default=0.0),
            "perturbation_slow_ratio_quantiles": _quantiles(perturb_ratios),
            "projection_ratio_quantiles": _quantiles(projection_ratios),
        },
        "precision": {
            "max_equal_g_residual": max(gap_residuals, default=math.inf),
            "max_norm_residual": max(norm_residuals, default=math.inf),
        },
        "integrity": {
            "all_only_s": all(bool(row["chosen"]["only_s"]) for row in feasible),
            "all_state_bytes_20000": all(bool(row["chosen"]["state_bytes_ok"]) for row in feasible),
            "all_retrieval_zero": all(bool(row["chosen"]["retrieval_zero"]) for row in feasible),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(formal.WORLDS_PER_BLOCK)
    ]
    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(_world_scan, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows)
    summary["elapsed_seconds"] = elapsed

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
