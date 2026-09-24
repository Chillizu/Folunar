#!/usr/bin/env python3
"""H=8 spent-root probe for stronger cross-chart top-score matching."""

from __future__ import annotations

import argparse
import json
from multiprocessing import get_context
from pathlib import Path
import statistics
import time

import numpy as np

import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_cross_chart_topscore as strong
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle, _slow_owner_geometry
from folunar.ei_basin003_equalgap import _future_seeds, _rollout_equalgap
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter, _cached_wash_vectors


BOOTSTRAP_RESAMPLES = 10_000


def _load(path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _reconstruct(row):
    root = int(row["root"])
    life = _build_cached_lifetime(root)
    real = life["state"]
    payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    replay = IntrinsicOperatorConsolidation.restore(payload)
    _cached_chapter(replay, life["worlds"][selected_owner], life["coords"][selected_owner], quiet=True)
    post_payload = replay.serialize()
    _, owner_handle, other_handle, d, _ = _slow_owner_geometry(replay, life, selected_owner)
    boundary = float(row["boundary_radius"]) * prior._branch_direction(d, str(row["limiting_branch"]))
    old_identity = (owner_handle, other_handle)
    new_identity = tuple(row["expected_new_identity"])

    z_old_owner = prior._coords_for_handle(life, old_identity[0])
    z_new_owner = prior._coords_for_handle(life, new_identity[0])
    z_old_other = prior._coords_for_handle(life, old_identity[1])
    z_new_other = prior._coords_for_handle(life, new_identity[1])
    q = prior._coords_for_handle(life, row["limiting_challenger"]) - prior._coords_for_handle(life, row["limiting_incumbent"])
    projected, _ = prior._orthogonal_projection(
        q, (boundary, z_old_owner + z_new_owner, z_old_other + z_new_other)
    )
    u = projected / float(np.linalg.norm(projected))
    if float(q @ u) < 0:
        u = -u
    lam = float(row["chosen"]["lambda_norm"])
    old_delta = boundary - lam * u
    new_delta = boundary + lam * u

    old = strong._actual_top_scores(post_payload, life, selected_owner, old_delta)
    new = strong._actual_top_scores(post_payload, life, selected_owner, new_delta)
    assert (old["owner_handle"], old["other_handle"]) == old_identity
    assert (new["owner_handle"], new["other_handle"]) == new_identity
    assert abs(old["owner_score"] - new["owner_score"]) <= strong.SCORE_TOL
    assert abs(old["other_score"] - new["other_score"]) <= strong.SCORE_TOL
    assert abs(float(np.linalg.norm(old_delta)) - float(np.linalg.norm(new_delta))) <= strong.NORM_TOL
    return life, post_payload, selected_owner, old_delta, new_delta


def _probe(row):
    if not row["feasible"]:
        return {"root": row["root"], "eligible": False, "reason": row["reason"]}
    life, payload, selected_owner, old_delta, new_delta = _reconstruct(row)
    envs = []
    for environment in range(4):
        seeds = _future_seeds(int(row["root"]), environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        old = _rollout_equalgap(payload, life, selected_owner, old_delta, seeds, vectors, "old_chart")
        new = _rollout_equalgap(payload, life, selected_owner, new_delta, seeds, vectors, "new_chart")
        hamming = sum(a != b for a, b in zip(old.owners, new.owners))
        envs.append({
            "environment": environment,
            "capture_abs_diff": abs(old.capture_duration - new.capture_duration),
            "occupancy_abs_diff": abs(old.selected_occupancy - new.selected_occupancy),
            "first_owner_diff": old.first_owner != new.first_owner,
            "next_same_diff": old.next_same != new.next_same,
            "owner_hamming_fraction": hamming / 8.0,
            "old_final_state_bytes": old.final_state_bytes,
            "new_final_state_bytes": new.final_state_bytes,
            "old_retrieval_count": old.retrieval_count,
            "new_retrieval_count": new.retrieval_count,
        })
    return {
        "root": row["root"], "block": row["block"], "seed_index": row["seed_index"],
        "eligible": True, "reason": "ok", "limiting_group": row["limiting_group"],
        "max_perturbation_slow_ratio": max(row["chosen"]["old_perturbation_slow_ratio"], row["chosen"]["new_perturbation_slow_ratio"]),
        "environments": envs,
    }


def _mean(xs):
    xs = list(xs)
    return statistics.fmean(xs) if xs else 0.0


def _ci(world_values, seed):
    arr = np.asarray(world_values, dtype=float)
    if not len(arr):
        return [0.0, 0.0]
    rng = np.random.default_rng(seed)
    means = np.empty(BOOTSTRAP_RESAMPLES)
    for i in range(BOOTSTRAP_RESAMPLES):
        means[i] = np.mean(arr[rng.integers(0, len(arr), size=len(arr))])
    return [float(x) for x in np.quantile(means, [0.025, 0.975])]


def _report(rows):
    envs = [e for r in rows for e in r["environments"]]
    cap_world = [_mean(e["capture_abs_diff"] for e in r["environments"]) for r in rows]
    occ_world = [_mean(e["occupancy_abs_diff"] for e in r["environments"]) for r in rows]
    return {
        "worlds": len(rows), "environment_pairs": len(envs),
        "mean_capture_abs_diff": _mean(e["capture_abs_diff"] for e in envs),
        "capture_bootstrap_95": _ci(cap_world, 20260927),
        "capture_diff_fraction": _mean(e["capture_abs_diff"] > 0 for e in envs),
        "mean_occupancy_abs_diff": _mean(e["occupancy_abs_diff"] for e in envs),
        "occupancy_bootstrap_95": _ci(occ_world, 20260928),
        "occupancy_diff_fraction": _mean(e["occupancy_abs_diff"] > 0 for e in envs),
        "first_owner_diff_fraction": _mean(e["first_owner_diff"] for e in envs),
        "next_same_diff_fraction": _mean(e["next_same_diff"] for e in envs),
        "mean_owner_hamming_fraction": _mean(e["owner_hamming_fraction"] for e in envs),
    }


def summarize(rows):
    ok = [r for r in rows if r["eligible"]]
    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": "Stronger top-score matched H=8 probe only; no formal threshold and no rescue of 38/40 NO-GO.",
        "population": {"worlds": len(rows), "eligible": len(ok), "environment_pairs": sum(len(r["environments"]) for r in ok)},
        "overall": _report(ok),
        "locality_strata": {f"{c:.2f}": _report([r for r in ok if r["max_perturbation_slow_ratio"] <= c]) for c in (0.10, 0.15, 0.20, 0.25)},
        "limiting_group_strata": {g: _report([r for r in ok if r["limiting_group"] == g]) for g in ("other_owner_pool", "selected_owner")},
        "integrity": {
            "all_rollout_state_bytes_20000": all(e["old_final_state_bytes"] == 20_000 and e["new_final_state_bytes"] == 20_000 for r in ok for e in r["environments"]),
            "all_rollout_retrieval_zero": all(e["old_retrieval_count"] == 0 and e["new_retrieval_count"] == 0 for r in ok for e in r["environments"]),
        },
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--feasibility-rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    source = _load(a.feasibility_rows)
    started = time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows = pool.map(_probe, source)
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
