#!/usr/bin/env python3
"""Spent-root boundary-discontinuity probe after EI-BASIN-003.

Exploratory only. Reuses the spent 240M-243M formal roots and future
environments. For each d-norm-eligible world, find the first exact max-identity
boundary along the locally limiting branch, then sample the same branch at:

    0.85 r, 0.95 r, 1.05 r, 1.15 r

where r is the first crossing radius. Adjacent intervals all have width 0.10 r.
The middle interval crosses the chart boundary; the flanking intervals remain
inside the old/new chart when the world passes the endpoint identity guard.

This tests whether H=8 trajectory change is locally discontinuous at a
max-identity boundary rather than being explained only by perturbation size.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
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
from folunar.ei_basin003_equalgap import _deterministic_orthobasis, _rollout_equalgap
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter, _cached_wash_vectors

FRACTIONS = (0.85, 0.95, 1.05, 1.15)
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20_260_924


def _branch_direction(
    d: np.ndarray,
    name: str,
) -> np.ndarray:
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


def _identity(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
) -> tuple[str, str, float, int, int]:
    state, only_s = _apply_s_only(payload, delta_s)
    gap, owner_handle, other_handle, _, _ = _slow_owner_geometry(
        state, life, selected_owner
    )
    return (
        owner_handle,
        other_handle,
        float(gap),
        len(state.serialize()),
        state.retrieval_count,
    ) if only_s else (
        owner_handle,
        other_handle,
        float(gap),
        -1,
        state.retrieval_count,
    )


def _world_probe(block: int, seed_index: int) -> dict[str, object]:
    root = formal.BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)

    base = {
        "block": block,
        "seed_index": seed_index,
        "root": root,
        "selected_owner": selected_owner,
    }

    if selected_owner is None:
        return {**base, "eligible": False, "reason": "no_selected_owner"}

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
    if d_norm < D_NORM_MIN:
        return {
            **base,
            "eligible": False,
            "reason": "d_norm_gate",
            "d_norm": d_norm,
        }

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

    unit_d = d / float(d @ d)
    basis = _deterministic_orthobasis(d, formal.ORTHO_BASIS_COUNT)
    orth_per_unit_shift = formal.ORTH_SCALE / d_norm
    branch_dirs: list[tuple[str, np.ndarray]] = [("along", unit_d)]
    for index in formal.HELD_OUT_DIRECTION_INDICES:
        orth = orth_per_unit_shift * basis[index]
        branch_dirs.append((f"orth{index}_plus", unit_d + orth))
        branch_dirs.append((f"orth{index}_minus", unit_d - orth))

    radii = []
    for name, p in branch_dirs:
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
        radii.append((radius, p))

    limiting, p = min(radii, key=lambda item: item[0].radius)
    r = float(limiting.radius)
    if not math.isfinite(r) or r <= 1e-12:
        return {
            **base,
            "eligible": False,
            "reason": "no_positive_finite_boundary",
            "d_norm": d_norm,
        }

    slow_norm = float(np.linalg.norm(replay.s))
    point_rows = []
    identities = []
    deltas = []
    for fraction in FRACTIONS:
        t = fraction * r
        delta = t * p
        deltas.append(delta)
        ident = _identity(post_payload, life, selected_owner, delta)
        identities.append((ident[0], ident[1]))
        point_rows.append(
            {
                "fraction": fraction,
                "target_shift": t,
                "gap": ident[2],
                "owner_handle": ident[0],
                "other_handle": ident[1],
                "perturbation_norm": float(np.linalg.norm(delta)),
                "perturbation_slow_ratio": (
                    float(np.linalg.norm(delta)) / slow_norm
                    if slow_norm > 0
                    else math.inf
                ),
                "state_bytes": ident[3],
                "retrieval_count": ident[4],
            }
        )

    old_pair = identities[0]
    new_pair = identities[2]
    endpoint_guard = (
        identities[0] == identities[1]
        and identities[2] == identities[3]
        and identities[1] != identities[2]
    )
    if not endpoint_guard:
        return {
            **base,
            "eligible": False,
            "reason": "endpoint_identity_guard",
            "d_norm": d_norm,
            "boundary_radius": r,
            "limiting_branch": limiting.name,
            "limiting_group": limiting.crossing_group,
            "identities": identities,
            "points": point_rows,
        }

    environments = []
    for environment in range(formal.FUTURE_ENVIRONMENTS):
        seeds = formal._future_seeds(root, environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        outcomes = [
            _rollout_equalgap(
                post_payload,
                life,
                selected_owner,
                delta,
                seeds,
                vectors,
                f"f{fraction:.2f}",
            )
            for fraction, delta in zip(FRACTIONS, deltas)
        ]
        environments.append(
            {
                "environment": environment,
                "outcomes": [asdict(o) for o in outcomes],
            }
        )

    return {
        **base,
        "eligible": True,
        "reason": "ok",
        "d_norm": d_norm,
        "base_gap": float(base_gap),
        "boundary_radius": r,
        "limiting_branch": limiting.name,
        "limiting_group": limiting.crossing_group,
        "old_identity": old_pair,
        "new_identity": new_pair,
        "points": point_rows,
        "environments": environments,
        "candidate_state_bytes": len(post_payload),
        "retrieval_count": replay.retrieval_count,
    }


def _mean(xs: list[float]) -> float:
    return statistics.fmean(xs) if xs else 0.0


def _bootstrap_ci(values: list[float]) -> list[float]:
    if not values:
        return [0.0, 0.0]
    arr = np.asarray(values, dtype=float)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    n = len(arr)
    samples = np.empty(BOOTSTRAP_RESAMPLES, dtype=float)
    for i in range(BOOTSTRAP_RESAMPLES):
        idx = rng.integers(0, n, size=n)
        samples[i] = float(np.mean(arr[idx]))
    lo, hi = np.quantile(samples, [0.025, 0.975])
    return [float(lo), float(hi)]


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    eligible = [r for r in rows if r["eligible"]]
    world_metrics = []

    for row in eligible:
        capture_pre = []
        capture_cross = []
        capture_post = []
        occupancy_pre = []
        occupancy_cross = []
        occupancy_post = []
        first_pre = []
        first_cross = []
        first_post = []
        next_pre = []
        next_cross = []
        next_post = []

        for env in row["environments"]:
            outs = env["outcomes"]
            caps = [o["capture_duration"] for o in outs]
            occs = [o["selected_occupancy"] for o in outs]
            first = [o["first_owner"] for o in outs]
            nxt = [o["next_same"] for o in outs]

            capture_pre.append(abs(caps[1] - caps[0]))
            capture_cross.append(abs(caps[2] - caps[1]))
            capture_post.append(abs(caps[3] - caps[2]))

            occupancy_pre.append(abs(occs[1] - occs[0]))
            occupancy_cross.append(abs(occs[2] - occs[1]))
            occupancy_post.append(abs(occs[3] - occs[2]))

            first_pre.append(float(first[1] != first[0]))
            first_cross.append(float(first[2] != first[1]))
            first_post.append(float(first[3] != first[2]))

            next_pre.append(float(nxt[1] != nxt[0]))
            next_cross.append(float(nxt[2] != nxt[1]))
            next_post.append(float(nxt[3] != nxt[2]))

        pre_c = _mean(capture_pre)
        cross_c = _mean(capture_cross)
        post_c = _mean(capture_post)
        pre_o = _mean(occupancy_pre)
        cross_o = _mean(occupancy_cross)
        post_o = _mean(occupancy_post)
        pre_f = _mean(first_pre)
        cross_f = _mean(first_cross)
        post_f = _mean(first_post)
        pre_n = _mean(next_pre)
        cross_n = _mean(next_cross)
        post_n = _mean(next_post)

        world_metrics.append(
            {
                "root": row["root"],
                "capture_pre": pre_c,
                "capture_cross": cross_c,
                "capture_post": post_c,
                "capture_jump": cross_c - 0.5 * (pre_c + post_c),
                "occupancy_pre": pre_o,
                "occupancy_cross": cross_o,
                "occupancy_post": post_o,
                "occupancy_jump": cross_o - 0.5 * (pre_o + post_o),
                "first_pre": pre_f,
                "first_cross": cross_f,
                "first_post": post_f,
                "first_jump": cross_f - 0.5 * (pre_f + post_f),
                "next_pre": pre_n,
                "next_cross": cross_n,
                "next_post": post_n,
                "next_jump": cross_n - 0.5 * (pre_n + post_n),
            }
        )

    def metric(name: str) -> list[float]:
        return [float(m[name]) for m in world_metrics]

    reason_counts = {
        reason: sum(r["reason"] == reason for r in rows)
        for reason in sorted({str(r["reason"]) for r in rows})
    }
    limiting_groups = {
        group: sum(r.get("limiting_group") == group for r in eligible)
        for group in sorted({str(r.get("limiting_group")) for r in eligible})
    }
    limiting_branches = {
        branch: sum(r.get("limiting_branch") == branch for r in eligible)
        for branch in sorted({str(r.get("limiting_branch")) for r in eligible})
    }

    ratios = [
        float(point["perturbation_slow_ratio"])
        for r in eligible
        for point in r["points"]
    ]
    radii = [float(r["boundary_radius"]) for r in eligible]

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "population": {
            "worlds": len(rows),
            "eligible": len(eligible),
            "reason_counts": reason_counts,
        },
        "design": {
            "fractions": list(FRACTIONS),
            "adjacent_fraction_step": 0.10,
            "future_environments": formal.FUTURE_ENVIRONMENTS,
            "horizon": 8,
        },
        "geometry": {
            "mean_boundary_radius": _mean(radii),
            "median_boundary_radius": float(np.median(radii)) if radii else 0.0,
            "mean_perturbation_slow_ratio": _mean(ratios),
            "max_perturbation_slow_ratio": max(ratios, default=0.0),
            "limiting_group_counts": limiting_groups,
            "limiting_branch_counts": limiting_branches,
        },
        "capture": {
            "pre": _mean(metric("capture_pre")),
            "cross": _mean(metric("capture_cross")),
            "post": _mean(metric("capture_post")),
            "cross_minus_side_mean": _mean(metric("capture_jump")),
            "cross_minus_side_bootstrap_95": _bootstrap_ci(metric("capture_jump")),
        },
        "occupancy": {
            "pre": _mean(metric("occupancy_pre")),
            "cross": _mean(metric("occupancy_cross")),
            "post": _mean(metric("occupancy_post")),
            "cross_minus_side_mean": _mean(metric("occupancy_jump")),
            "cross_minus_side_bootstrap_95": _bootstrap_ci(metric("occupancy_jump")),
        },
        "first_owner": {
            "pre": _mean(metric("first_pre")),
            "cross": _mean(metric("first_cross")),
            "post": _mean(metric("first_post")),
            "cross_minus_side_mean": _mean(metric("first_jump")),
            "cross_minus_side_bootstrap_95": _bootstrap_ci(metric("first_jump")),
        },
        "next_same": {
            "pre": _mean(metric("next_pre")),
            "cross": _mean(metric("next_cross")),
            "post": _mean(metric("next_post")),
            "cross_minus_side_mean": _mean(metric("next_jump")),
            "cross_minus_side_bootstrap_95": _bootstrap_ci(metric("next_jump")),
        },
        "integrity": {
            "candidate_state_bytes_20000": all(
                int(r["candidate_state_bytes"]) == 20_000 for r in eligible
            ),
            "retrieval_zero": all(int(r["retrieval_count"]) == 0 for r in eligible),
            "point_state_bytes_20000": all(
                int(p["state_bytes"]) == 20_000
                for r in eligible
                for p in r["points"]
            ),
            "point_retrieval_zero": all(
                int(p["retrieval_count"]) == 0
                for r in eligible
                for p in r["points"]
            ),
        },
        "world_metrics": world_metrics,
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
        rows = pool.starmap(_world_probe, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows)
    summary["elapsed_seconds"] = elapsed

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(
        {
            "eligible": summary["population"]["eligible"],
            "reason_counts": summary["population"]["reason_counts"],
            "capture": summary["capture"],
            "occupancy": summary["occupancy"],
            "first_owner": summary["first_owner"],
            "next_same": summary["next_same"],
            "geometry": summary["geometry"],
            "integrity": summary["integrity"],
            "elapsed_seconds": elapsed,
        },
        indent=2,
        sort_keys=True,
    ))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
