#!/usr/bin/env python3
"""Spent-root dimensionality audit for cross-chart local score landscape.

Starting from the stronger cross-chart construction, progressively match the
scores of additional nearby non-active handles across the two states. Because
the active pool-top scores are already matched, matching an extra handle score
also matches its margin to the corresponding active pool top.

No H=8 rollout. No formal threshold.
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
import ei_basin003_cross_chart_topscore as strong
import ei_basin003_chart_radius as chart
import folunar.ei_basin003 as formal
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import D_NORM_MIN, _owner_for_handle, _slow_owner_geometry
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter


K_LEVELS = (0, 1, 2, 4, 8, 12, 16, 24, 32, 40, 42, 44, 45, 46, 47, 48, 50, 56, 61)
PROJECTION_REL_TOL = 1e-10
SCORE_TOL = 1e-12
NORM_TOL = 1e-12


def _boundary_context(block: int, seed_index: int):
    root = formal.BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    base = {"block": block, "seed_index": seed_index, "root": root, "selected_owner": selected_owner}
    if selected_owner is None:
        return None, {**base, "reason": "no_selected_owner"}

    replay = IntrinsicOperatorConsolidation.restore(pre_payload)
    _cached_chapter(replay, life["worlds"][selected_owner], life["coords"][selected_owner], quiet=True)
    post_payload = replay.serialize()
    base_gap, owner_handle, other_handle, d, scores = _slow_owner_geometry(replay, life, selected_owner)
    d_norm = float(np.linalg.norm(d))
    slow_norm = float(np.linalg.norm(replay.s))
    base.update({"base_gap": float(base_gap), "d_norm": d_norm, "slow_norm": slow_norm})
    if d_norm < D_NORM_MIN:
        return None, {**base, "reason": "d_norm_gate"}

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
        return None, {**base, "reason": "no_positive_finite_boundary"}

    old_identity = (owner_handle, other_handle)
    new_identity = prior._expected_new_identity(owner_handle, other_handle, limiting)
    boundary = radius * p
    if limiting.incumbent is None or limiting.challenger is None:
        return None, {**base, "reason": "missing_crossing_identity"}

    q = prior._coords_for_handle(life, limiting.challenger) - prior._coords_for_handle(life, limiting.incumbent)
    z_old_owner = prior._coords_for_handle(life, old_identity[0])
    z_new_owner = prior._coords_for_handle(life, new_identity[0])
    z_old_other = prior._coords_for_handle(life, old_identity[1])
    z_new_other = prior._coords_for_handle(life, new_identity[1])

    sb = replay.s + boundary
    selected_top = max(float(sb @ prior._coords_for_handle(life, h)) for h in owner_handles)
    other_top = max(float(sb @ prior._coords_for_handle(life, h)) for h in other_handles)
    excluded = set(old_identity) | set(new_identity)

    extras = []
    for h in owner_handles + other_handles:
        if h in excluded:
            continue
        score = float(sb @ prior._coords_for_handle(life, h))
        top = selected_top if h in owner_handles else other_top
        extras.append((top - score, h))
    extras.sort(key=lambda x: (x[0], x[1]))

    return {
        "life": life,
        "post_payload": post_payload,
        "selected_owner": selected_owner,
        "slow_norm": slow_norm,
        "boundary": boundary,
        "old_identity": old_identity,
        "new_identity": new_identity,
        "q": q,
        "base_constraints": (boundary, z_old_owner + z_new_owner, z_old_other + z_new_other),
        "extras": extras,
        "limiting": limiting,
        "base": base,
    }, None


def _attempt(ctx, k: int):
    life = ctx["life"]
    selected_owner = ctx["selected_owner"]
    boundary = ctx["boundary"]
    q = ctx["q"]
    extras = ctx["extras"][:k]
    constraints = tuple(ctx["base_constraints"]) + tuple(
        prior._coords_for_handle(life, h) for _, h in extras
    )
    projected, rank = prior._orthogonal_projection(q, constraints)
    q_norm = float(np.linalg.norm(q))
    p_norm = float(np.linalg.norm(projected))
    ratio = p_norm / q_norm if q_norm else 0.0
    base = {
        "k": k,
        "constraint_rank": rank,
        "projection_ratio": ratio,
        "extra_handles": [h for _, h in extras],
        "extra_boundary_margins": [float(m) for m, _ in extras],
    }
    if q_norm <= 1e-15 or ratio <= PROJECTION_REL_TOL:
        return {**base, "feasible": False, "reason": "projection_degenerate"}

    u = projected / p_norm
    if float(q @ u) < 0:
        u = -u
    slow_norm = ctx["slow_norm"]
    old_identity = ctx["old_identity"]
    new_identity = ctx["new_identity"]

    for lam_ratio in prior.LAMBDA_SLOW_RATIOS:
        lam = lam_ratio * slow_norm
        old_delta = boundary - lam * u
        new_delta = boundary + lam * u
        old = strong._actual_top_scores(ctx["post_payload"], life, selected_owner, old_delta)
        new = strong._actual_top_scores(ctx["post_payload"], life, selected_owner, new_delta)
        old_pair = (str(old["owner_handle"]), str(old["other_handle"]))
        new_pair = (str(new["owner_handle"]), str(new["other_handle"]))
        extra_resids = []
        for _, h in extras:
            z = prior._coords_for_handle(life, h)
            extra_resids.append(abs(float((old_delta - new_delta) @ z)))
        owner_resid = abs(float(old["owner_score"]) - float(new["owner_score"]))
        other_resid = abs(float(old["other_score"]) - float(new["other_score"]))
        gap_resid = abs(float(old["gap"]) - float(new["gap"]))
        old_norm = float(np.linalg.norm(old_delta))
        new_norm = float(np.linalg.norm(new_delta))
        norm_resid = abs(old_norm - new_norm)
        ok = (
            old_pair == old_identity and new_pair == new_identity
            and owner_resid <= SCORE_TOL and other_resid <= SCORE_TOL
            and gap_resid <= SCORE_TOL and norm_resid <= NORM_TOL
            and max(extra_resids, default=0.0) <= SCORE_TOL
            and old["only_s"] and new["only_s"]
            and old["state_bytes"] == 20_000 and new["state_bytes"] == 20_000
            and old["retrieval_count"] == 0 and new["retrieval_count"] == 0
        )
        if ok:
            return {
                **base, "feasible": True, "reason": "ok",
                "lambda_slow_ratio": lam_ratio,
                "owner_score_residual": owner_resid,
                "other_score_residual": other_resid,
                "equal_g_residual": gap_resid,
                "norm_residual": norm_resid,
                "max_extra_score_residual": max(extra_resids, default=0.0),
                "old_perturbation_slow_ratio": old_norm / slow_norm,
                "new_perturbation_slow_ratio": new_norm / slow_norm,
                "pair_separation_slow_ratio": float(np.linalg.norm(new_delta - old_delta)) / slow_norm,
            }
    return {**base, "feasible": False, "reason": "identity_or_numeric_guard"}


def _world_scan(block: int, seed_index: int):
    ctx, fail = _boundary_context(block, seed_index)
    if ctx is None:
        return {**fail, "levels": []}
    levels = [_attempt(ctx, k) for k in K_LEVELS]
    max_feasible = max((x["k"] for x in levels if x["feasible"]), default=-1)
    return {
        **ctx["base"],
        "reason": "ok",
        "limiting_group": ctx["limiting"].crossing_group,
        "limiting_branch": ctx["limiting"].name,
        "old_identity": list(ctx["old_identity"]),
        "new_identity": list(ctx["new_identity"]),
        "extra_candidate_count": len(ctx["extras"]),
        "max_feasible_k": max_feasible,
        "levels": levels,
    }


def _q(values):
    if not values:
        return {}
    a = np.asarray(values, dtype=float)
    return {f"{p:.2f}": float(np.quantile(a, p)) for p in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)}


def summarize(rows):
    eligible = [r for r in rows if r["reason"] == "ok"]
    levels = {}
    for k in K_LEVELS:
        items = [next(x for x in r["levels"] if x["k"] == k) for r in eligible]
        ok = [x for x in items if x["feasible"]]
        perturb = [max(x["old_perturbation_slow_ratio"], x["new_perturbation_slow_ratio"]) for x in ok]
        levels[str(k)] = {
            "feasible": len(ok),
            "reason_counts": {reason: sum(x["reason"] == reason for x in items) for reason in sorted({x["reason"] for x in items})},
            "constraint_rank_quantiles": _q([x["constraint_rank"] for x in items]),
            "projection_ratio_quantiles": _q([x["projection_ratio"] for x in items]),
            "locality_cap_counts": {f"{cap:.2f}": sum(v <= cap for v in perturb) for cap in (0.10, 0.15, 0.20, 0.25)},
            "max_perturbation_slow_ratio": max(perturb, default=None),
            "max_extra_score_residual": max((x["max_extra_score_residual"] for x in ok), default=None),
            "limiting_group_counts": {g: sum(r["limiting_group"] == g and next(x for x in r["levels"] if x["k"] == k)["feasible"] for r in eligible) for g in ("other_owner_pool", "selected_owner")},
        }
    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": "Geometry dimensionality audit only; no H=8 threshold and no rescue of EI-BASIN-003 38/40 NO-GO.",
        "state_dimension": 49,
        "k_levels": list(K_LEVELS),
        "population": {
            "worlds": len(rows),
            "eligible": len(eligible),
            "reason_counts": {reason: sum(r["reason"] == reason for r in rows) for reason in sorted({r["reason"] for r in rows})},
        },
        "ordering": "extra non-active handles sorted by boundary deficit to their own pool top",
        "levels": levels,
        "max_feasible_k_distribution": {str(k): sum(r["max_feasible_k"] == k for r in eligible) for k in [-1, *K_LEVELS]},
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    jobs = [(b, i) for b in range(4) for i in range(formal.WORLDS_PER_BLOCK)]
    started = time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows = pool.starmap(_world_scan, jobs)
    summary = summarize(rows)
    summary["elapsed_seconds"] = time.perf_counter() - started
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    with (a.output / "rows.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
