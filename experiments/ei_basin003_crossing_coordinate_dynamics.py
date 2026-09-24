#!/usr/bin/env python3
"""Spent-root k=45 crossing-coordinate dynamics audit for EI-BASIN-003.

Tracks the one remaining cross-chart direction after 45 additional local score
constraints. Diagnostic only: no prospective threshold and no formal rescue.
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
import ei_basin003_cross_chart_landscape as landscape
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors


K = 45
HORIZON = 8


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _reconstruct(row):
    ctx, fail = landscape._boundary_context(int(row["block"]), int(row["seed_index"]))
    if fail is not None:
        raise AssertionError(fail)
    level = next(x for x in row["levels"] if x["k"] == K)
    if not level["feasible"]:
        raise AssertionError("k=45 must be feasible")
    constraints = tuple(ctx["base_constraints"]) + tuple(
        prior._coords_for_handle(ctx["life"], h)
        for _, h in ctx["extras"][:K]
    )
    projected, rank = prior._orthogonal_projection(ctx["q"], constraints)
    u = projected / float(np.linalg.norm(projected))
    if float(ctx["q"] @ u) < 0.0:
        u = -u
    lam = float(level["lambda_slow_ratio"]) * ctx["slow_norm"]
    old_delta = ctx["boundary"] - lam * u
    new_delta = ctx["boundary"] + lam * u
    return ctx, level, old_delta, new_delta, rank


def _score(state, life, handle):
    return float((state.f + state.s) @ prior._coords_for_handle(life, handle))


def _margin(state, life, positive, negative):
    return _score(state, life, positive) - _score(state, life, negative)


def _handle_class(handle, crossing, matched, unmatched):
    if handle in crossing:
        return "crossing_active"
    if handle in matched:
        return "matched_extra"
    if handle in unmatched:
        return "unmatched_extra"
    return "unknown"


def _nearest_owner_boundary_t(midpoint, half_difference, life):
    """Exact nearest top-owner change along midpoint + t * half_difference.

    Builds the upper envelope of all 64 affine handle-score lines. Same-owner
    handle changes are skipped; the returned distance is to the nearest
    envelope breakpoint that changes owner relative to t=0.
    """
    lines = []
    for record in life["pool"]:
        handle = record.object_handle
        z = prior._coords_for_handle(life, handle)
        lines.append((float(half_difference @ z), float(midpoint @ z), handle, _owner_for_handle(life, handle)))
    lines.sort(key=lambda x: (x[0], x[1], x[2]))

    dedup = []
    for line in lines:
        if dedup and abs(line[0] - dedup[-1][0]) <= 1e-15:
            if line[1] > dedup[-1][1]:
                dedup[-1] = line
            continue
        dedup.append(line)

    hull = []
    starts = []
    for line in dedup:
        start = -math.inf
        while hull:
            prev = hull[-1]
            denom = line[0] - prev[0]
            if abs(denom) <= 1e-18:
                start = math.inf
                break
            cross = (prev[1] - line[1]) / denom
            if cross <= starts[-1]:
                hull.pop()
                starts.pop()
                continue
            start = cross
            break
        if not hull:
            start = -math.inf
        if math.isfinite(start) or not hull:
            hull.append(line)
            starts.append(start)

    idx = 0
    for i, start in enumerate(starts):
        if start <= 0.0:
            idx = i
        else:
            break
    owner0 = hull[idx][3]

    right = math.inf
    for j in range(idx + 1, len(hull)):
        if hull[j][3] != owner0:
            right = starts[j]
            break

    left = math.inf
    for j in range(idx - 1, -1, -1):
        if hull[j][3] != owner0:
            left = abs(starts[j + 1])
            break

    return min(left, right), owner0


def _world_scan(payload):
    row, trajectory_row = payload
    ctx, level, old_delta, new_delta, rank = _reconstruct(row)
    life = ctx["life"]
    incumbent = ctx["limiting"].incumbent
    challenger = ctx["limiting"].challenger
    if incumbent is None or challenger is None:
        raise AssertionError("missing crossing handles")

    crossing = set(ctx["old_identity"]) | set(ctx["new_identity"])
    matched = {h for _, h in ctx["extras"][:K]}
    unmatched = {h for _, h in ctx["extras"][K:]}
    traj_env = {int(e["environment"]): e for e in trajectory_row["environments"]}

    environments = []
    for env in range(4):
        old, _ = _apply_s_only(ctx["post_payload"], old_delta)
        new, _ = _apply_s_only(ctx["post_payload"], new_delta)
        pre_future = {
            "old_slow_crossing_margin": float(old.s @ ctx["q"]),
            "new_slow_crossing_margin": float(new.s @ ctx["q"]),
            "slow_state_separation_norm": float(np.linalg.norm(new.s - old.s)),
        }

        seeds = _future_seeds(int(row["root"]), env)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        _cached_wash(old, vectors[seeds[0]], seeds[0])
        _cached_wash(new, vectors[seeds[0]], seeds[0])

        steps = []
        first_owner_divergence = None
        previous_midpoint = None
        previous_half_difference = None
        for step in range(HORIZON):
            old_cross = _margin(old, life, challenger, incumbent)
            new_cross = _margin(new, life, challenger, incumbent)
            center = 0.5 * (old_cross + new_cross)
            separation = new_cross - old_cross
            ratio = (
                2.0 * abs(center) / abs(separation)
                if abs(separation) > 1e-18
                else math.inf
            )

            old_oldchart_gap = _margin(
                old, life, ctx["old_identity"][0], ctx["old_identity"][1]
            )
            new_oldchart_gap = _margin(
                new, life, ctx["old_identity"][0], ctx["old_identity"][1]
            )
            old_newchart_gap = _margin(
                old, life, ctx["new_identity"][0], ctx["new_identity"][1]
            )
            new_newchart_gap = _margin(
                new, life, ctx["new_identity"][0], ctx["new_identity"][1]
            )

            old_full = old.f + old.s
            new_full = new.f + new.s
            midpoint = 0.5 * (old_full + new_full)
            half_difference = 0.5 * (new_full - old_full)
            owner_boundary_t, midpoint_top_owner = _nearest_owner_boundary_t(
                midpoint, half_difference, life
            )
            if previous_midpoint is None:
                midpoint_only_boundary_t = None
                residual_only_boundary_t = None
                midpoint_move_norm = None
                residual_direction_cosine = None
                residual_norm_ratio = None
            else:
                midpoint_only_boundary_t, _ = _nearest_owner_boundary_t(
                    midpoint, previous_half_difference, life
                )
                residual_only_boundary_t, _ = _nearest_owner_boundary_t(
                    previous_midpoint, half_difference, life
                )
                midpoint_move_norm = float(np.linalg.norm(midpoint - previous_midpoint))
                prev_norm = float(np.linalg.norm(previous_half_difference))
                curr_norm = float(np.linalg.norm(half_difference))
                residual_norm_ratio = curr_norm / prev_norm if prev_norm > 1e-18 else math.nan
                residual_direction_cosine = (
                    float(previous_half_difference @ half_difference) / (prev_norm * curr_norm)
                    if prev_norm > 1e-18 and curr_norm > 1e-18
                    else math.nan
                )

            old_decision = old.decide(life["pool"])
            new_decision = new.decide(life["pool"])
            old_owner = _owner_for_handle(life, old_decision.object_handle)
            new_owner = _owner_for_handle(life, new_decision.object_handle)
            owner_diff = old_owner != new_owner
            if owner_diff and first_owner_divergence is None:
                first_owner_divergence = step

            steps.append({
                "step": step,
                "old_crossing_margin": old_cross,
                "new_crossing_margin": new_cross,
                "crossing_center": center,
                "crossing_separation": separation,
                "center_to_halfsep_ratio": ratio,
                "crossing_straddle": old_cross * new_cross <= 0.0,
                "old_oldchart_gap": old_oldchart_gap,
                "new_oldchart_gap": new_oldchart_gap,
                "old_newchart_gap": old_newchart_gap,
                "new_newchart_gap": new_newchart_gap,
                "slow_state_separation_norm": float(np.linalg.norm(new.s - old.s)),
                "fast_state_separation_norm": float(np.linalg.norm(new.f - old.f)),
                "nearest_full_owner_boundary_abs_t": owner_boundary_t,
                "full_owner_boundary_inside_endpoints": owner_boundary_t <= 1.0,
                "midpoint_top_owner": midpoint_top_owner,
                "midpoint_only_owner_boundary_abs_t": midpoint_only_boundary_t,
                "residual_only_owner_boundary_abs_t": residual_only_boundary_t,
                "midpoint_move_norm_from_previous": midpoint_move_norm,
                "residual_norm_ratio_from_previous": residual_norm_ratio,
                "residual_direction_cosine_from_previous": residual_direction_cosine,
                "old_handle": old_decision.object_handle,
                "new_handle": new_decision.object_handle,
                "old_owner": old_owner,
                "new_owner": new_owner,
                "owner_diff": owner_diff,
                "old_handle_class": _handle_class(old_decision.object_handle, crossing, matched, unmatched),
                "new_handle_class": _handle_class(new_decision.object_handle, crossing, matched, unmatched),
            })

            if old_owner is not None:
                _cached_chapter(
                    old, life["worlds"][old_owner], life["coords"][old_owner], quiet=True
                )
            if new_owner is not None:
                _cached_chapter(
                    new, life["worlds"][new_owner], life["coords"][new_owner], quiet=True
                )
            previous_midpoint = midpoint.copy()
            previous_half_difference = half_difference.copy()
            wash_seed = seeds[step + 1]
            _cached_wash(old, vectors[wash_seed], wash_seed)
            _cached_wash(new, vectors[wash_seed], wash_seed)

        outcome = traj_env[env]
        environments.append({
            "environment": env,
            "capture_residual": int(outcome["capture_abs_diff"]) > 0,
            "capture_abs_diff": int(outcome["capture_abs_diff"]),
            "owner_sequence_divergence": any(s["owner_diff"] for s in steps),
            "first_owner_divergence": first_owner_divergence,
            "pre_future": pre_future,
            "steps": steps,
        })

    return {
        "root": row["root"],
        "block": row["block"],
        "seed_index": row["seed_index"],
        "limiting_group": row["limiting_group"],
        "projection_ratio": level["projection_ratio"],
        "constraint_rank": rank,
        "crossing_incumbent": incumbent,
        "crossing_challenger": challenger,
        "crossing_incumbent_owner": _owner_for_handle(life, incumbent),
        "crossing_challenger_owner": _owner_for_handle(life, challenger),
        "old_identity": list(ctx["old_identity"]),
        "new_identity": list(ctx["new_identity"]),
        "environments": environments,
    }


def _mean(xs):
    xs = list(xs)
    return statistics.fmean(xs) if xs else None


def _quantiles(xs):
    xs = list(xs)
    if not xs:
        return {}
    a = np.asarray(xs, dtype=float)
    return {
        f"{q:.2f}": float(np.quantile(a, q))
        for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)
    }


def _group_summary(items):
    if not items:
        return {"n": 0}
    ratio0 = [float(x["steps"][0]["center_to_halfsep_ratio"]) for x in items]
    sep0 = [abs(float(x["steps"][0]["crossing_separation"])) for x in items]
    center0 = [abs(float(x["steps"][0]["crossing_center"])) for x in items]
    owner_boundary0 = [
        float(x["steps"][0]["nearest_full_owner_boundary_abs_t"])
        for x in items
        if math.isfinite(float(x["steps"][0]["nearest_full_owner_boundary_abs_t"]))
    ]
    first_steps = [
        int(x["first_owner_divergence"])
        for x in items
        if x["first_owner_divergence"] is not None
    ]
    return {
        "n": len(items),
        "step0_straddle_count": sum(bool(x["steps"][0]["crossing_straddle"]) for x in items),
        "step0_center_to_halfsep_ratio_quantiles": _quantiles(ratio0),
        "step0_abs_crossing_center_quantiles": _quantiles(center0),
        "step0_abs_crossing_separation_quantiles": _quantiles(sep0),
        "step0_nearest_full_owner_boundary_abs_t_quantiles": _quantiles(owner_boundary0),
        "step0_full_owner_boundary_inside_endpoints_count": sum(
            bool(x["steps"][0]["full_owner_boundary_inside_endpoints"]) for x in items
        ),
        "first_owner_divergence_step_counts": {
            str(step): sum(x["first_owner_divergence"] == step for x in items)
            for step in range(HORIZON)
        },
        "mean_step0_center_to_halfsep_ratio": _mean(ratio0),
    }


def summarize(rows):
    envs = [e for r in rows for e in r["environments"]]
    diverged = [e for e in envs if e["owner_sequence_divergence"]]
    capture = [e for e in envs if e["capture_residual"]]
    stable = [e for e in envs if not e["owner_sequence_divergence"]]

    divergence_step_straddle = []
    strict_prediv_straddle = []
    fast_equal_before_divergence = []
    for e in diverged:
        first = int(e["first_owner_divergence"])
        divergence_step_straddle.append(bool(e["steps"][first]["crossing_straddle"]))
        strict_prediv_straddle.append(any(
            bool(s["crossing_straddle"]) for s in e["steps"][:first]
        ))
        fast_equal_before_divergence.append(all(
            float(s["fast_state_separation_norm"]) <= 1e-12
            for s in e["steps"][:first + 1]
        ))

    capture_cases = []
    for r in rows:
        for e in r["environments"]:
            if not e["capture_residual"]:
                continue
            first = int(e["first_owner_divergence"])
            s = e["steps"][first]
            capture_cases.append({
                "root": r["root"],
                "environment": e["environment"],
                "capture_abs_diff": e["capture_abs_diff"],
                "first_owner_divergence": first,
                "step0_center_to_halfsep_ratio": e["steps"][0]["center_to_halfsep_ratio"],
                "divergence_step_crossing_straddle": s["crossing_straddle"],
                "divergence_step_center_to_halfsep_ratio": s["center_to_halfsep_ratio"],
                "step0_nearest_full_owner_boundary_abs_t": e["steps"][0]["nearest_full_owner_boundary_abs_t"],
                "divergence_step_nearest_full_owner_boundary_abs_t": s["nearest_full_owner_boundary_abs_t"],
                "divergence_handles": [s["old_handle"], s["new_handle"]],
                "divergence_handle_classes": [s["old_handle_class"], s["new_handle_class"]],
                "divergence_owners": [s["old_owner"], s["new_owner"]],
            })

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "k=45 crossing-coordinate dynamics diagnostic only; no prospective "
            "threshold and no rescue of EI-BASIN-003 38/40 NO-GO."
        ),
        "population": {
            "worlds": len(rows),
            "environment_pairs": len(envs),
            "owner_divergent_pairs": len(diverged),
            "capture_residual_pairs": len(capture),
        },
        "groups": {
            "all": _group_summary(envs),
            "stable_owner_sequence": _group_summary(stable),
            "owner_divergent": _group_summary(diverged),
            "capture_residual": _group_summary(capture),
        },
        "predivergence": {
            "owner_divergent_count": len(diverged),
            "divergence_step_crossing_straddle_count": sum(divergence_step_straddle),
            "strictly_before_divergence_any_straddle_count": sum(strict_prediv_straddle),
            "fast_states_equal_through_divergence_decision_count": sum(fast_equal_before_divergence),
        },
        "capture_residual_cases": capture_cases,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--trajectory-rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    geom = [r for r in _load(a.landscape_rows) if r["reason"] == "ok"]
    traj = {r["root"]: r for r in _load(a.trajectory_rows) if r.get("eligible")}
    jobs = [(r, traj[r["root"]]) for r in geom]

    started = time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows = pool.map(_world_scan, jobs)
    summary = summarize(rows)
    summary["elapsed_seconds"] = time.perf_counter() - started

    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    with (a.output / "rows.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
