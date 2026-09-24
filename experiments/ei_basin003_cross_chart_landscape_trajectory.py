#!/usr/bin/env python3
"""H=8 spent-root trajectory probe for cross-chart landscape matching."""

from __future__ import annotations

import argparse
import json
from multiprocessing import get_context
from pathlib import Path
import time

import numpy as np

import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_cross_chart_landscape as landscape
import ei_basin003_cross_chart_topscore as strong
import ei_basin003_cross_chart_topscore_trajectory as reportlib
from folunar.ei_basin003_equalgap import _future_seeds, _rollout_equalgap
from folunar.ei_geom002 import _cached_wash_vectors


def _load(path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _probe(args):
    row, k = args
    if row["reason"] != "ok":
        return {"root": row["root"], "eligible": False, "reason": row["reason"]}
    level = next(x for x in row["levels"] if x["k"] == k)
    if not level["feasible"]:
        return {"root": row["root"], "eligible": False, "reason": level["reason"]}

    ctx, fail = landscape._boundary_context(int(row["block"]), int(row["seed_index"]))
    assert fail is None
    life = ctx["life"]
    extras = ctx["extras"][:k]
    constraints = tuple(ctx["base_constraints"]) + tuple(
        prior._coords_for_handle(life, h) for _, h in extras
    )
    projected, _ = prior._orthogonal_projection(ctx["q"], constraints)
    u = projected / float(np.linalg.norm(projected))
    if float(ctx["q"] @ u) < 0:
        u = -u
    lam = float(level["lambda_slow_ratio"]) * ctx["slow_norm"]
    old_delta = ctx["boundary"] - lam * u
    new_delta = ctx["boundary"] + lam * u

    old = strong._actual_top_scores(ctx["post_payload"], life, ctx["selected_owner"], old_delta)
    new = strong._actual_top_scores(ctx["post_payload"], life, ctx["selected_owner"], new_delta)
    assert (old["owner_handle"], old["other_handle"]) == ctx["old_identity"]
    assert (new["owner_handle"], new["other_handle"]) == ctx["new_identity"]
    assert abs(old["owner_score"] - new["owner_score"]) <= strong.SCORE_TOL
    assert abs(old["other_score"] - new["other_score"]) <= strong.SCORE_TOL
    for _, h in extras:
        z = prior._coords_for_handle(life, h)
        assert abs(float((old_delta - new_delta) @ z)) <= landscape.SCORE_TOL

    envs = []
    for environment in range(4):
        seeds = _future_seeds(int(row["root"]), environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
        a = _rollout_equalgap(ctx["post_payload"], life, ctx["selected_owner"], old_delta, seeds, vectors, "old_chart")
        b = _rollout_equalgap(ctx["post_payload"], life, ctx["selected_owner"], new_delta, seeds, vectors, "new_chart")
        hamming = sum(x != y for x, y in zip(a.owners, b.owners))
        envs.append({
            "environment": environment,
            "capture_abs_diff": abs(a.capture_duration - b.capture_duration),
            "occupancy_abs_diff": abs(a.selected_occupancy - b.selected_occupancy),
            "first_owner_diff": a.first_owner != b.first_owner,
            "next_same_diff": a.next_same != b.next_same,
            "owner_hamming_fraction": hamming / 8.0,
            "old_final_state_bytes": a.final_state_bytes,
            "new_final_state_bytes": b.final_state_bytes,
            "old_retrieval_count": a.retrieval_count,
            "new_retrieval_count": b.retrieval_count,
        })
    return {
        "root": row["root"], "block": row["block"], "seed_index": row["seed_index"],
        "eligible": True, "reason": "ok", "k": k,
        "limiting_group": row["limiting_group"],
        "max_perturbation_slow_ratio": max(level["old_perturbation_slow_ratio"], level["new_perturbation_slow_ratio"]),
        "projection_ratio": level["projection_ratio"],
        "environments": envs,
    }


def summarize(rows, k):
    ok = [r for r in rows if r["eligible"]]
    summary = reportlib.summarize(ok)
    summary["matched_extra_handles"] = k
    summary["interpretation_guard"] = (
        "Spent-root H=8 landscape probe only; no formal threshold and no rescue of 38/40 NO-GO."
    )
    return summary


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--k", type=int, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    source = _load(a.landscape_rows)
    started = time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows = pool.map(_probe, [(r, a.k) for r in source])
    summary = summarize(rows, a.k)
    summary["elapsed_seconds"] = time.perf_counter() - started
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    with (a.output / "rows.jsonl").open("w") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
