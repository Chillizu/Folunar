#!/usr/bin/env python3
"""Forensic audit of first owner divergence in the k=45 spent-root probe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_cross_chart_landscape as landscape
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors


def _load(path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _classify(handle, crossing, matched, unmatched):
    if handle in crossing:
        return "crossing_active"
    if handle in matched:
        return "matched_extra"
    if handle in unmatched:
        return "unmatched_extra"
    return "unknown"


def _reconstruct(row, k):
    ctx, fail = landscape._boundary_context(int(row["block"]), int(row["seed_index"]))
    assert fail is None
    level = next(x for x in row["levels"] if x["k"] == k)
    extras = ctx["extras"]
    constraints = tuple(ctx["base_constraints"]) + tuple(
        prior._coords_for_handle(ctx["life"], h) for _, h in extras[:k]
    )
    projected, _ = prior._orthogonal_projection(ctx["q"], constraints)
    u = projected / float(np.linalg.norm(projected))
    if float(ctx["q"] @ u) < 0:
        u = -u
    lam = float(level["lambda_slow_ratio"]) * ctx["slow_norm"]
    return ctx, ctx["boundary"] - lam * u, ctx["boundary"] + lam * u


def _audit_env(row, env, k):
    ctx, old_delta, new_delta = _reconstruct(row, k)
    old, _ = _apply_s_only(ctx["post_payload"], old_delta)
    new, _ = _apply_s_only(ctx["post_payload"], new_delta)
    seeds = _future_seeds(int(row["root"]), env)
    vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
    _cached_wash(old, vectors[seeds[0]], seeds[0])
    _cached_wash(new, vectors[seeds[0]], seeds[0])

    crossing = set(ctx["old_identity"]) | set(ctx["new_identity"])
    matched = {h for _, h in ctx["extras"][:k]}
    unmatched = {h for _, h in ctx["extras"][k:]}
    trace = []
    first_owner_divergence = None

    for step in range(8):
        da = old.decide(ctx["life"]["pool"])
        db = new.decide(ctx["life"]["pool"])
        ha, hb = da.object_handle, db.object_handle
        oa = _owner_for_handle(ctx["life"], ha)
        ob = _owner_for_handle(ctx["life"], hb)
        za = prior._coords_for_handle(ctx["life"], ha)
        zb = prior._coords_for_handle(ctx["life"], hb)
        event = {
            "step": step,
            "old_handle": ha,
            "new_handle": hb,
            "old_owner": oa,
            "new_owner": ob,
            "owner_diff": oa != ob,
            "old_handle_class": _classify(ha, crossing, matched, unmatched),
            "new_handle_class": _classify(hb, crossing, matched, unmatched),
            "old_winner_score": float(old.s @ za),
            "new_winner_score": float(new.s @ zb),
        }
        trace.append(event)
        if oa != ob and first_owner_divergence is None:
            first_owner_divergence = event

        if oa is not None:
            _cached_chapter(old, ctx["life"]["worlds"][oa], ctx["life"]["coords"][oa], quiet=True)
        if ob is not None:
            _cached_chapter(new, ctx["life"]["worlds"][ob], ctx["life"]["coords"][ob], quiet=True)
        wash_seed = seeds[step + 1]
        _cached_wash(old, vectors[wash_seed], wash_seed)
        _cached_wash(new, vectors[wash_seed], wash_seed)

    return {
        "root": row["root"],
        "environment": env,
        "selected_owner": ctx["selected_owner"],
        "limiting_group": ctx["limiting"].crossing_group,
        "projection_ratio": next(x for x in row["levels"] if x["k"] == k)["projection_ratio"],
        "crossing_handles": sorted(crossing),
        "matched_extra_count": len(matched),
        "unmatched_extra_count": len(unmatched),
        "first_owner_divergence": first_owner_divergence,
        "trace": trace,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--trajectory-rows", type=Path, required=True)
    p.add_argument("--k", type=int, default=45)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    geom = {r["root"]: r for r in _load(a.landscape_rows)}
    traj = _load(a.trajectory_rows)

    cases = []
    for row in traj:
        if not row.get("eligible"):
            continue
        for env in row["environments"]:
            if env["owner_hamming_fraction"] > 0:
                cases.append(_audit_env(geom[row["root"]], int(env["environment"]), a.k))

    summary = {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "k": a.k,
        "cases_with_owner_divergence": len(cases),
        "first_divergence_class_pairs": {},
        "capture_residual_cases": [],
    }
    for case in cases:
        first = case["first_owner_divergence"]
        if first is not None:
            key = first["old_handle_class"] + " -> " + first["new_handle_class"]
            summary["first_divergence_class_pairs"][key] = summary["first_divergence_class_pairs"].get(key, 0) + 1

    traj_by = {(r["root"], e["environment"]): e for r in traj if r.get("eligible") for e in r["environments"]}
    for case in cases:
        e = traj_by[(case["root"], case["environment"])]
        if e["capture_abs_diff"] > 0:
            summary["capture_residual_cases"].append({
                "root": case["root"],
                "environment": case["environment"],
                "capture_abs_diff": e["capture_abs_diff"],
                "first_owner_divergence": case["first_owner_divergence"],
            })

    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    with (a.output / "cases.jsonl").open("w") as f:
        for case in cases:
            f.write(json.dumps(case, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
