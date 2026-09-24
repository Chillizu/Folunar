#!/usr/bin/env python3
"""Spent-root stronger cross-chart matching feasibility scan.

Matches across adjacent max-identity charts:
- actual selected-owner maximum score;
- actual strongest-other maximum score;
- therefore actual G as their difference;
- perturbation norm.

Geometry only: no H=8 rollout and no formal threshold.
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

import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_chart_radius as chart
import folunar.ei_basin003 as formal
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import D_NORM_MIN, _apply_s_only, _owner_for_handle, _slow_owner_geometry
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter


SCORE_TOL = 1e-12
NORM_TOL = 1e-12
PROJECTION_REL_TOL = 1e-10
LAMBDA_SLOW_RATIOS = prior.LAMBDA_SLOW_RATIOS


def _actual_top_scores(payload, life, selected_owner, delta_s):
    state, only_s = _apply_s_only(payload, delta_s)
    gap, owner_handle, other_handle, _, _ = _slow_owner_geometry(
        state, life, selected_owner
    )
    owner_score = float(state.s @ prior._coords_for_handle(life, owner_handle))
    other_score = float(state.s @ prior._coords_for_handle(life, other_handle))
    return {
        "gap": float(gap),
        "owner_handle": owner_handle,
        "other_handle": other_handle,
        "owner_score": owner_score,
        "other_score": other_score,
        "only_s": bool(only_s),
        "state_bytes": len(state.serialize()),
        "retrieval_count": state.retrieval_count,
    }


def _world_scan(block, seed_index):
    root = formal.BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    base = {"block": block, "seed_index": seed_index, "root": root, "selected_owner": selected_owner}
    if selected_owner is None:
        return {**base, "feasible": False, "reason": "no_selected_owner"}

    replay = IntrinsicOperatorConsolidation.restore(pre_payload)
    _cached_chapter(replay, life["worlds"][selected_owner], life["coords"][selected_owner], quiet=True)
    post_payload = replay.serialize()
    base_gap, owner_handle, other_handle, d, scores = _slow_owner_geometry(replay, life, selected_owner)
    d_norm = float(np.linalg.norm(d))
    slow_norm = float(np.linalg.norm(replay.s))
    base.update({"base_gap": float(base_gap), "d_norm": d_norm, "slow_norm": slow_norm})
    if d_norm < D_NORM_MIN:
        return {**base, "feasible": False, "reason": "d_norm_gate"}

    owner_handles = [r.object_handle for r in life["pool"] if life["owner"][r.object_handle] == selected_owner]
    other_handles = [r.object_handle for r in life["pool"] if life["owner"][r.object_handle] != selected_owner]
    names = ["along"]
    for index in formal.HELD_OUT_DIRECTION_INDICES:
        names += [f"orth{index}_plus", f"orth{index}_minus"]

    branches = []
    for name in names:
        p = prior._branch_direction(d, name)
        radius = chart._branch_radius(
            name=name, p=p, scores=scores,
            owner_handles=owner_handles, other_handles=other_handles,
            owner_handle=owner_handle, other_handle=other_handle, life=life,
        )
        branches.append((radius, p))

    limiting, p = min(branches, key=lambda item: item[0].radius)
    radius = float(limiting.radius)
    if not math.isfinite(radius) or radius <= 1e-12:
        return {**base, "feasible": False, "reason": "no_positive_finite_boundary"}

    boundary = radius * p
    old_identity = (owner_handle, other_handle)
    new_identity = prior._expected_new_identity(owner_handle, other_handle, limiting)
    if limiting.incumbent is None or limiting.challenger is None:
        return {**base, "feasible": False, "reason": "missing_crossing_identity"}

    z_old_owner = prior._coords_for_handle(life, old_identity[0])
    z_new_owner = prior._coords_for_handle(life, new_identity[0])
    z_old_other = prior._coords_for_handle(life, old_identity[1])
    z_new_other = prior._coords_for_handle(life, new_identity[1])
    q = prior._coords_for_handle(life, limiting.challenger) - prior._coords_for_handle(life, limiting.incumbent)

    projected, rank = prior._orthogonal_projection(
        q, (boundary, z_old_owner + z_new_owner, z_old_other + z_new_other)
    )
    projected_norm = float(np.linalg.norm(projected))
    q_norm = float(np.linalg.norm(q))
    projection_ratio = projected_norm / q_norm if q_norm else 0.0

    common = {
        **base,
        "limiting_branch": limiting.name,
        "limiting_group": limiting.crossing_group,
        "limiting_incumbent": limiting.incumbent,
        "limiting_challenger": limiting.challenger,
        "boundary_radius": radius,
        "boundary_perturbation_norm": float(np.linalg.norm(boundary)),
        "boundary_perturbation_slow_ratio": float(np.linalg.norm(boundary)) / slow_norm,
        "old_identity": list(old_identity),
        "expected_new_identity": list(new_identity),
        "constraint_rank": rank,
        "projection_ratio": projection_ratio,
    }
    if q_norm <= 1e-15 or projection_ratio <= PROJECTION_REL_TOL:
        return {**common, "feasible": False, "reason": "projection_degenerate"}

    u = projected / projected_norm
    if float(q @ u) < 0:
        u = -u

    attempts = []
    for lambda_ratio in LAMBDA_SLOW_RATIOS:
        lam = lambda_ratio * slow_norm
        old_delta = boundary - lam * u
        new_delta = boundary + lam * u
        old = _actual_top_scores(post_payload, life, selected_owner, old_delta)
        new = _actual_top_scores(post_payload, life, selected_owner, new_delta)
        old_pair = (str(old["owner_handle"]), str(old["other_handle"]))
        new_pair = (str(new["owner_handle"]), str(new["other_handle"]))
        owner_resid = abs(float(old["owner_score"]) - float(new["owner_score"]))
        other_resid = abs(float(old["other_score"]) - float(new["other_score"]))
        gap_resid = abs(float(old["gap"]) - float(new["gap"]))
        old_norm = float(np.linalg.norm(old_delta))
        new_norm = float(np.linalg.norm(new_delta))
        norm_resid = abs(old_norm - new_norm)
        attempt = {
            "lambda_slow_ratio": lambda_ratio,
            "lambda_norm": lam,
            "old_identity": list(old_pair),
            "new_identity": list(new_pair),
            "old_owner_score": old["owner_score"],
            "new_owner_score": new["owner_score"],
            "owner_score_residual": owner_resid,
            "old_other_score": old["other_score"],
            "new_other_score": new["other_score"],
            "other_score_residual": other_resid,
            "old_gap": old["gap"],
            "new_gap": new["gap"],
            "equal_g_residual": gap_resid,
            "old_perturbation_norm": old_norm,
            "new_perturbation_norm": new_norm,
            "norm_residual": norm_resid,
            "pair_separation": float(np.linalg.norm(new_delta - old_delta)),
            "pair_separation_slow_ratio": float(np.linalg.norm(new_delta - old_delta)) / slow_norm,
            "old_perturbation_slow_ratio": old_norm / slow_norm,
            "new_perturbation_slow_ratio": new_norm / slow_norm,
            "only_s": bool(old["only_s"] and new["only_s"]),
            "state_bytes_ok": old["state_bytes"] == 20_000 and new["state_bytes"] == 20_000,
            "retrieval_zero": old["retrieval_count"] == 0 and new["retrieval_count"] == 0,
        }
        attempts.append(attempt)
        if (
            old_pair == old_identity and new_pair == new_identity
            and owner_resid <= SCORE_TOL and other_resid <= SCORE_TOL
            and gap_resid <= SCORE_TOL and norm_resid <= NORM_TOL
            and attempt["only_s"] and attempt["state_bytes_ok"] and attempt["retrieval_zero"]
        ):
            return {**common, "feasible": True, "reason": "ok", "chosen": attempt, "attempt_count": len(attempts)}

    return {**common, "feasible": False, "reason": "identity_or_numeric_guard", "attempt_count": len(attempts), "attempts": attempts}


def _quantiles(values):
    if not values:
        return {}
    a = np.asarray(values, dtype=float)
    return {f"{q:.2f}": float(np.quantile(a, q)) for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)}


def summarize(rows):
    feasible = [r for r in rows if r["feasible"]]
    ratios = [max(r["chosen"]["old_perturbation_slow_ratio"], r["chosen"]["new_perturbation_slow_ratio"]) for r in feasible]
    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": "Stronger geometry feasibility only; no H=8 threshold and no rescue of EI-BASIN-003 38/40 NO-GO.",
        "population": {
            "worlds": len(rows),
            "feasible": len(feasible),
            "reason_counts": {reason: sum(r["reason"] == reason for r in rows) for reason in sorted({r["reason"] for r in rows})},
        },
        "construction": {
            "score_tolerance": SCORE_TOL,
            "norm_tolerance": NORM_TOL,
            "matches": ["actual selected-owner max score", "actual strongest-other max score", "actual G", "perturbation norm"],
        },
        "geometry": {
            "limiting_group_counts": {g: sum(r.get("limiting_group") == g for r in feasible) for g in ("selected_owner", "other_owner_pool")},
            "locality_cap_counts": {f"{cap:.2f}": sum(x <= cap for x in ratios) for cap in (0.10, 0.15, 0.20, 0.25)},
            "max_perturbation_slow_ratio_quantiles": _quantiles(ratios),
            "max_perturbation_slow_ratio": max(ratios, default=0.0),
            "projection_ratio_quantiles": _quantiles([r["projection_ratio"] for r in feasible]),
        },
        "precision": {
            "max_owner_score_residual": max((r["chosen"]["owner_score_residual"] for r in feasible), default=math.inf),
            "max_other_score_residual": max((r["chosen"]["other_score_residual"] for r in feasible), default=math.inf),
            "max_equal_g_residual": max((r["chosen"]["equal_g_residual"] for r in feasible), default=math.inf),
            "max_norm_residual": max((r["chosen"]["norm_residual"] for r in feasible), default=math.inf),
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    jobs = [(b, i) for b in range(4) for i in range(formal.WORLDS_PER_BLOCK)]
    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(_world_scan, jobs)
    summary = summarize(rows)
    summary["elapsed_seconds"] = time.perf_counter() - started
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    with (args.output / "rows.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
