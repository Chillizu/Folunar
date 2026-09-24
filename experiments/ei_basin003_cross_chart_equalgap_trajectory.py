#!/usr/bin/env python3
"""Spent-root H=8 cross-chart equal-actual-G trajectory probe.

Exploratory only. Consumes the deterministic feasibility pairs produced by
ei_basin003_cross_chart_equalgap.py on the spent 240M-243M roots.

Each world contributes two slow-state perturbations that:
- lie in different max-identity charts;
- have equal actual max-defined owner gap G within numerical precision;
- have matched perturbation norm from the same post-replay state;
- modify only s.

The two branches then receive exactly matched future environments for H=8.
No formal success threshold is defined here.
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

import ei_basin003_cross_chart_equalgap as feasibility
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle, _slow_owner_geometry
from folunar.ei_basin003_equalgap import _future_seeds, _rollout_equalgap
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter, _cached_wash_vectors


BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED_CAPTURE = 20_260_925
BOOTSTRAP_SEED_OCCUPANCY = 20_260_926


def _load_rows(path: Path) -> list[dict[str, object]]:
    rows = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _reconstruct_pair(row: dict[str, object]):
    block = int(row["block"])
    seed_index = int(row["seed_index"])
    root = int(row["root"])

    life = _build_cached_lifetime(root)
    real = life["state"]
    payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    if selected_owner != int(row["selected_owner"]):
        raise AssertionError("selected owner changed while reconstructing pair")

    replay = IntrinsicOperatorConsolidation.restore(payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_payload = replay.serialize()
    _, owner_handle, other_handle, d, _ = _slow_owner_geometry(
        replay, life, selected_owner
    )

    branch = str(row["limiting_branch"])
    radius = float(row["boundary_radius"])
    p = feasibility._branch_direction(d, branch)
    boundary = radius * p

    expected_new = tuple(str(x) for x in row["expected_new_identity"])
    old_identity = (owner_handle, other_handle)
    if tuple(str(x) for x in row["old_identity"]) != old_identity:
        raise AssertionError("old chart identity changed while reconstructing pair")

    old_owner, old_other = old_identity
    new_owner, new_other = expected_new
    g_old = (
        feasibility._coords_for_handle(life, old_owner)
        - feasibility._coords_for_handle(life, old_other)
    )
    g_new = (
        feasibility._coords_for_handle(life, new_owner)
        - feasibility._coords_for_handle(life, new_other)
    )

    incumbent = str(row["limiting_incumbent"])
    challenger = str(row["limiting_challenger"])
    q = (
        feasibility._coords_for_handle(life, challenger)
        - feasibility._coords_for_handle(life, incumbent)
    )
    projected, _ = feasibility._orthogonal_projection(q, (boundary, g_old + g_new))
    projected_norm = float(np.linalg.norm(projected))
    if projected_norm <= 1e-15:
        raise AssertionError("stored feasible pair reconstructed as degenerate")
    u = projected / projected_norm
    if float(q @ u) < 0.0:
        u = -u

    lam = float(row["chosen"]["lambda_norm"])
    old_delta = boundary - lam * u
    new_delta = boundary + lam * u

    old_actual = feasibility._actual_geometry(
        post_payload, life, selected_owner, old_delta
    )
    new_actual = feasibility._actual_geometry(
        post_payload, life, selected_owner, new_delta
    )

    if (
        (old_actual["owner_handle"], old_actual["other_handle"]) != old_identity
        or (new_actual["owner_handle"], new_actual["other_handle"]) != expected_new
    ):
        raise AssertionError("actual chart identity guard failed during reconstruction")
    if abs(float(old_actual["gap"]) - float(new_actual["gap"])) > feasibility.GAP_TOL:
        raise AssertionError("actual equal-G guard failed during reconstruction")
    if abs(float(np.linalg.norm(old_delta)) - float(np.linalg.norm(new_delta))) > feasibility.NORM_TOL:
        raise AssertionError("equal-norm guard failed during reconstruction")

    return (
        life,
        post_payload,
        selected_owner,
        old_delta,
        new_delta,
        old_actual,
        new_actual,
    )


def _world_probe(row: dict[str, object]) -> dict[str, object]:
    if not bool(row["feasible"]):
        return {
            "block": row["block"],
            "seed_index": row["seed_index"],
            "root": row["root"],
            "eligible": False,
            "reason": row["reason"],
        }

    (
        life,
        post_payload,
        selected_owner,
        old_delta,
        new_delta,
        old_actual,
        new_actual,
    ) = _reconstruct_pair(row)

    environments = []
    for environment in range(4):
        seeds = _future_seeds(int(row["root"]), environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        old_out = _rollout_equalgap(
            post_payload,
            life,
            selected_owner,
            old_delta,
            seeds,
            vectors,
            "old_chart",
        )
        new_out = _rollout_equalgap(
            post_payload,
            life,
            selected_owner,
            new_delta,
            seeds,
            vectors,
            "new_chart",
        )
        owner_hamming = sum(
            left != right
            for left, right in zip(old_out.owners, new_out.owners)
        )
        environments.append(
            {
                "environment": environment,
                "old": {
                    "gap": old_out.gap,
                    "capture_duration": old_out.capture_duration,
                    "selected_occupancy": old_out.selected_occupancy,
                    "next_same": old_out.next_same,
                    "first_owner": old_out.first_owner,
                    "owners": list(old_out.owners),
                    "final_state_bytes": old_out.final_state_bytes,
                    "retrieval_count": old_out.retrieval_count,
                },
                "new": {
                    "gap": new_out.gap,
                    "capture_duration": new_out.capture_duration,
                    "selected_occupancy": new_out.selected_occupancy,
                    "next_same": new_out.next_same,
                    "first_owner": new_out.first_owner,
                    "owners": list(new_out.owners),
                    "final_state_bytes": new_out.final_state_bytes,
                    "retrieval_count": new_out.retrieval_count,
                },
                "capture_abs_diff": abs(
                    old_out.capture_duration - new_out.capture_duration
                ),
                "occupancy_abs_diff": abs(
                    old_out.selected_occupancy - new_out.selected_occupancy
                ),
                "first_owner_diff": old_out.first_owner != new_out.first_owner,
                "next_same_diff": old_out.next_same != new_out.next_same,
                "owner_hamming": owner_hamming,
                "owner_hamming_fraction": owner_hamming / 8.0,
            }
        )

    return {
        "block": row["block"],
        "seed_index": row["seed_index"],
        "root": row["root"],
        "eligible": True,
        "reason": "ok",
        "selected_owner": selected_owner,
        "limiting_group": row["limiting_group"],
        "limiting_branch": row["limiting_branch"],
        "old_identity": row["old_identity"],
        "new_identity": row["expected_new_identity"],
        "equal_g_residual": abs(
            float(old_actual["gap"]) - float(new_actual["gap"])
        ),
        "norm_residual": abs(
            float(np.linalg.norm(old_delta)) - float(np.linalg.norm(new_delta))
        ),
        "pair_separation": float(np.linalg.norm(new_delta - old_delta)),
        "pair_separation_slow_ratio": row["chosen"]["pair_separation_slow_ratio"],
        "max_perturbation_slow_ratio": max(
            float(row["chosen"]["old_perturbation_slow_ratio"]),
            float(row["chosen"]["new_perturbation_slow_ratio"]),
        ),
        "only_s": bool(old_actual["only_s"] and new_actual["only_s"]),
        "state_bytes_ok": (
            int(old_actual["state_bytes"]) == 20_000
            and int(new_actual["state_bytes"]) == 20_000
        ),
        "retrieval_zero": (
            int(old_actual["retrieval_count"]) == 0
            and int(new_actual["retrieval_count"]) == 0
        ),
        "environments": environments,
    }


def _mean(values) -> float:
    xs = list(values)
    return statistics.fmean(xs) if xs else 0.0


def _bootstrap_ci(values: list[float], seed: int) -> list[float]:
    if not values:
        return [0.0, 0.0]
    arr = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    n = len(arr)
    samples = np.empty(BOOTSTRAP_RESAMPLES, dtype=float)
    for i in range(BOOTSTRAP_RESAMPLES):
        idx = rng.integers(0, n, size=n)
        samples[i] = float(np.mean(arr[idx]))
    lo, hi = np.quantile(samples, [0.025, 0.975])
    return [float(lo), float(hi)]


def _subset_report(rows: list[dict[str, object]]) -> dict[str, object]:
    if not rows:
        return {
            "worlds": 0,
            "environment_pairs": 0,
            "mean_capture_abs_diff": 0.0,
            "mean_occupancy_abs_diff": 0.0,
            "capture_diff_fraction": 0.0,
            "occupancy_diff_fraction": 0.0,
            "first_owner_diff_fraction": 0.0,
            "next_same_diff_fraction": 0.0,
            "mean_owner_hamming_fraction": 0.0,
        }

    envs = [env for row in rows for env in row["environments"]]
    lifetime_capture = [
        _mean(float(env["capture_abs_diff"]) for env in row["environments"])
        for row in rows
    ]
    lifetime_occupancy = [
        _mean(float(env["occupancy_abs_diff"]) for env in row["environments"])
        for row in rows
    ]
    return {
        "worlds": len(rows),
        "environment_pairs": len(envs),
        "mean_capture_abs_diff": _mean(
            float(env["capture_abs_diff"]) for env in envs
        ),
        "lifetime_capture_bootstrap_95": _bootstrap_ci(
            lifetime_capture, BOOTSTRAP_SEED_CAPTURE
        ),
        "capture_diff_fraction": _mean(
            int(env["capture_abs_diff"]) > 0 for env in envs
        ),
        "mean_occupancy_abs_diff": _mean(
            float(env["occupancy_abs_diff"]) for env in envs
        ),
        "lifetime_occupancy_bootstrap_95": _bootstrap_ci(
            lifetime_occupancy, BOOTSTRAP_SEED_OCCUPANCY
        ),
        "occupancy_diff_fraction": _mean(
            int(env["occupancy_abs_diff"]) > 0 for env in envs
        ),
        "first_owner_diff_fraction": _mean(
            bool(env["first_owner_diff"]) for env in envs
        ),
        "next_same_diff_fraction": _mean(
            bool(env["next_same_diff"]) for env in envs
        ),
        "mean_owner_hamming_fraction": _mean(
            float(env["owner_hamming_fraction"]) for env in envs
        ),
    }


def summarize(rows: list[dict[str, object]]) -> dict[str, object]:
    eligible = [row for row in rows if row["eligible"]]

    locality = {
        f"{cap:.2f}": _subset_report(
            [
                row
                for row in eligible
                if float(row["max_perturbation_slow_ratio"]) <= cap
            ]
        )
        for cap in (0.10, 0.15, 0.20, 0.25)
    }
    by_group = {
        group: _subset_report(
            [row for row in eligible if row["limiting_group"] == group]
        )
        for group in ("selected_owner", "other_owner_pool")
    }
    by_block = {
        str(block): _subset_report(
            [row for row in eligible if int(row["block"]) == block]
        )
        for block in range(4)
    }

    all_envs = [env for row in eligible for env in row["environments"]]

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Cross-chart H=8 exploratory evidence only; no formal threshold "
            "and no rescue of EI-BASIN-003 38/40 NO-GO."
        ),
        "population": {
            "worlds": len(rows),
            "eligible": len(eligible),
            "environment_pairs": len(all_envs),
            "reason_counts": {
                reason: sum(str(row["reason"]) == reason for row in rows)
                for reason in sorted({str(row["reason"]) for row in rows})
            },
        },
        "overall": _subset_report(eligible),
        "locality_strata": locality,
        "limiting_group_strata": by_group,
        "block_strata": by_block,
        "precision": {
            "max_equal_g_residual": max(
                (float(row["equal_g_residual"]) for row in eligible),
                default=math.inf,
            ),
            "max_norm_residual": max(
                (float(row["norm_residual"]) for row in eligible),
                default=math.inf,
            ),
        },
        "integrity": {
            "all_only_s": all(bool(row["only_s"]) for row in eligible),
            "all_state_bytes_20000": all(
                bool(row["state_bytes_ok"]) for row in eligible
            ),
            "all_retrieval_zero": all(
                bool(row["retrieval_zero"]) for row in eligible
            ),
            "all_rollout_state_bytes_20000": all(
                int(branch["final_state_bytes"]) == 20_000
                for row in eligible
                for env in row["environments"]
                for branch in (env["old"], env["new"])
            ),
            "all_rollout_retrieval_zero": all(
                int(branch["retrieval_count"]) == 0
                for row in eligible
                for env in row["environments"]
                for branch in (env["old"], env["new"])
            ),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--feasibility-rows", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    source_rows = _load_rows(args.feasibility_rows)
    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(_world_probe, source_rows)
    elapsed = time.perf_counter() - started

    summary = summarize(rows)
    summary["elapsed_seconds"] = elapsed
    summary["feasibility_rows"] = str(args.feasibility_rows)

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
