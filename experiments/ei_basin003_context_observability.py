#!/usr/bin/env python3
"""Canonical shared-context observability audit for silent EI-BASIN-003 states.

Implements the already-frozen probe contract:
docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np

import ei_basin003_chapter_write_geometry as wg
import ei_basin003_context_sensitivity as ctxsens
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_bench001_v2 import _stable_hash_int
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

RANK_REL_TOL = 1e-10
SHELL_MULTIPLIERS = (1.0, 2.0, 4.0, 8.0, 16.0)
HORIZON = 8
EVENT_TOL = 1e-12


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _decision_owner(full_state, life):
    return wg._decision_owner_from_full(full_state, life)


def _decision_pair(fast, s_old, s_new, life):
    return (
        _decision_owner(fast + s_old, life),
        _decision_owner(fast + s_new, life),
    )


def _canonical_basis(life):
    z = np.stack(
        [wg.prior._coords_for_handle(life, record.object_handle)
         for record in life["pool"]],
        axis=0,
    )
    z = z - np.mean(z, axis=0, keepdims=True)
    _, singular, vt = np.linalg.svd(z, full_matrices=False)
    keep = singular > RANK_REL_TOL * singular[0]
    basis = vt[keep].copy()
    kept = singular[keep].copy()

    # Deterministic sign convention. We still probe both signs.
    for i in range(len(basis)):
        pivot = int(np.argmax(np.abs(basis[i])))
        if basis[i, pivot] < 0:
            basis[i] *= -1.0
    return basis, kept, singular


def _branch_decision_intervals(fast, slow, direction, life):
    """Exact open decision intervals along fast + alpha*direction, alpha>=0."""
    lines = []
    mean_a = 0.0
    mean_b = 0.0
    n_handles = len(life["pool"])

    for record in life["pool"]:
        handle = record.object_handle
        z = wg.prior._coords_for_handle(life, handle)
        a = float((fast + slow) @ z)
        b = float(direction @ z)
        mean_a += a
        mean_b += b
        lines.append((b, a, handle, _owner_for_handle(life, handle)))

    mean_a /= n_handles
    mean_b /= n_handles

    # Collapse equal-slope lines, retaining the one that dominates for all alpha.
    # Exact-equal intercept ties use the actual stable-hash tie ordering.
    lines.sort(key=lambda x: (x[0], -x[1], _stable_hash_int(x[2])))
    dedup = []
    for line in lines:
        if dedup and abs(line[0] - dedup[-1][0]) <= 1e-15:
            if line[1] > dedup[-1][1] + 1e-15:
                dedup[-1] = line
            elif abs(line[1] - dedup[-1][1]) <= 1e-15:
                if _stable_hash_int(line[2]) < _stable_hash_int(dedup[-1][2]):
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
            if cross <= starts[-1] + EVENT_TOL:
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

    intervals = []
    for i, line in enumerate(hull):
        seg_lo = max(0.0, starts[i])
        seg_hi = starts[i + 1] if i + 1 < len(starts) else math.inf
        if seg_hi <= seg_lo + EVENT_TOL:
            continue

        slope, intercept, handle, owner = line
        p_a = intercept - mean_a - wg.PROMINENCE_THRESHOLD
        p_b = slope - mean_b

        split = None
        if abs(p_b) > 1e-18:
            root = -p_a / p_b
            if root > seg_lo + EVENT_TOL and (
                math.isinf(seg_hi) or root < seg_hi - EVENT_TOL
            ):
                split = root

        pieces = (
            [(seg_lo, split), (split, seg_hi)]
            if split is not None else [(seg_lo, seg_hi)]
        )
        for lo, hi in pieces:
            if hi <= lo + EVENT_TOL:
                continue
            if math.isinf(hi):
                probe = lo + max(1.0, 0.1 * (1.0 + lo))
            else:
                probe = 0.5 * (lo + hi)
            prominence = p_a + p_b * probe
            decision_owner = owner if prominence > 0.0 else None
            intervals.append((lo, hi, decision_owner))

    # Merge adjacent intervals with identical owners.
    merged = []
    for lo, hi, owner in intervals:
        if merged and merged[-1][2] == owner and abs(merged[-1][1] - lo) <= 1e-10:
            merged[-1] = (merged[-1][0], hi, owner)
        else:
            merged.append((lo, hi, owner))
    return merged


def _first_ray_exposure(fast, s_old, s_new, direction, life):
    old = _branch_decision_intervals(fast, s_old, direction, life)
    new = _branch_decision_intervals(fast, s_new, direction, life)

    i = j = 0
    while i < len(old) and j < len(new):
        lo = max(old[i][0], new[j][0])
        hi = min(old[i][1], new[j][1])
        positive_width = math.isinf(hi) or hi > lo + EVENT_TOL
        if positive_width and old[i][2] != new[j][2]:
            return float(lo)
        old_hi = old[i][1]
        new_hi = new[j][1]
        if old_hi <= new_hi + EVENT_TOL:
            i += 1
        if new_hi <= old_hi + EVENT_TOL:
            j += 1
    return math.inf


def _quantiles(values: Iterable[float]):
    vals = np.asarray([v for v in values if math.isfinite(v)], dtype=float)
    if len(vals) == 0:
        return {}
    return {
        str(q): float(np.quantile(vals, q))
        for q in (0.10, 0.25, 0.50, 0.75, 0.90)
    }


def _profile_state(fast_mid, s_old, s_new, life, r_ctx):
    basis, singular, all_singular = _canonical_basis(life)
    ray_rows = []

    for axis, vector in enumerate(basis):
        for sign in (+1, -1):
            direction = float(sign) * vector
            rho = _first_ray_exposure(fast_mid, s_old, s_new, direction, life)
            ray_rows.append({
                "axis": axis,
                "sign": sign,
                "rho": rho,
            })

    finite = [r["rho"] for r in ray_rows if math.isfinite(r["rho"])]
    r_axis = min(finite) if finite else math.inf

    shells = {}
    for multiplier in SHELL_MULTIPLIERS:
        radius = multiplier * r_ctx
        pairs = []
        for row in ray_rows:
            direction = row["sign"] * basis[row["axis"]]
            pairs.append(_decision_pair(
                fast_mid + radius * direction,
                s_old,
                s_new,
                life,
            ))
        exposed = [pair for pair in pairs if pair[0] != pair[1]]
        shells[str(multiplier)] = {
            "radius": radius,
            "exposure_fraction": len(exposed) / len(pairs),
            "exposed_ray_count": len(exposed),
            "distinct_ordered_owner_pairs": len(set(pairs)),
            "distinct_exposed_ordered_owner_pairs": len(set(exposed)),
        }

    return {
        "decision_relevant_rank": int(len(basis)),
        "singular_values": [float(x) for x in singular],
        "null_singular_values": [float(x) for x in all_singular[len(basis):]],
        "ray_count": len(ray_rows),
        "finite_ray_count": len(finite),
        "finite_ray_fraction": len(finite) / len(ray_rows),
        "R_axis": r_axis,
        "R_axis_over_R_ctx": (
            r_axis / r_ctx if r_ctx > 0 and math.isfinite(r_axis) else math.inf
        ),
        "rho_quantiles": _quantiles(finite),
        "shells": shells,
        "rays": ray_rows,
    }


def _audit_future(row, dynamics_env):
    ctx, old_delta, new_delta = wg._reconstruct(row)
    life = ctx["life"]
    env = int(dynamics_env["environment"])
    first = int(dynamics_env["first_owner_divergence"])

    seeds = _future_seeds(int(row["root"]), env)
    vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
    old, _ = _apply_s_only(ctx["post_payload"], old_delta)
    new, _ = _apply_s_only(ctx["post_payload"], new_delta)
    _cached_wash(old, vectors[seeds[0]], seeds[0])
    _cached_wash(new, vectors[seeds[0]], seeds[0])

    records = []
    for step in range(HORIZON):
        old_dec = old.decide(life["pool"])
        new_dec = new.decide(life["pool"])
        owners_now = (
            _owner_for_handle(life, old_dec.object_handle),
            _owner_for_handle(life, new_dec.object_handle),
        )

        fast_mid = 0.5 * (old.f + new.f)
        s_old = old.s.copy()
        s_new = new.s.copy()

        if (
            step >= first
            and owners_now[0] == owners_now[1]
            and step + 1 < HORIZON
        ):
            r_ctx_data = ctxsens.radius(fast_mid, s_old, s_new, life)
            r_ctx = float(r_ctx_data["radius"])
            fast_mid_owners = _decision_pair(fast_mid, s_old, s_new, life)
            if fast_mid_owners[0] != fast_mid_owners[1]:
                records.append({
                    "step": step,
                    "mode": "fast_masked",
                    "R_ctx": 0.0,
                    "shared_midpoint_owners": list(fast_mid_owners),
                })
            else:
                profile = _profile_state(
                    fast_mid, s_old, s_new, life, r_ctx
                )
                records.append({
                    "step": step,
                    "mode": "dormant",
                    "R_ctx": r_ctx,
                    "shared_midpoint_owners": list(fast_mid_owners),
                    "slow_separation_norm": float(np.linalg.norm(s_new - s_old)),
                    "next_owner_diff": bool(dynamics_env["steps"][step + 1]["owner_diff"]),
                    **profile,
                })

        if owners_now[0] is not None:
            _cached_chapter(
                old,
                life["worlds"][owners_now[0]],
                life["coords"][owners_now[0]],
                quiet=True,
            )
        if owners_now[1] is not None:
            _cached_chapter(
                new,
                life["worlds"][owners_now[1]],
                life["coords"][owners_now[1]],
                quiet=True,
            )
        if step + 1 < HORIZON:
            wash_seed = seeds[step + 1]
            _cached_wash(old, vectors[wash_seed], wash_seed)
            _cached_wash(new, vectors[wash_seed], wash_seed)

    return {
        "root": row["root"],
        "environment": env,
        "records": records,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--dynamics-rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    geom = {
        int(r["root"]): r
        for r in _load(a.landscape_rows)
        if r.get("reason") == "ok"
    }

    worlds = []
    for world in _load(a.dynamics_rows):
        row = geom[int(world["root"])]
        for env in world["environments"]:
            if env["owner_sequence_divergence"]:
                worlds.append(_audit_future(row, env))

    records = [
        {"root": w["root"], "environment": w["environment"], **record}
        for w in worlds
        for record in w["records"]
    ]
    dormant = [r for r in records if r["mode"] == "dormant"]
    masked = [r for r in records if r["mode"] == "fast_masked"]
    reexpress = [r for r in dormant if r["next_owner_diff"]]
    quiet = [r for r in dormant if not r["next_owner_diff"]]

    def _rank(metric, row):
        ordered = sorted(dormant, key=lambda x: x[metric])
        key = (row["root"], row["environment"], row["step"])
        for i, item in enumerate(ordered, 1):
            if (item["root"], item["environment"], item["step"]) == key:
                return i
        return None

    def _value_rank(value, values, ascending=True):
        vals = list(values)
        if ascending:
            return 1 + sum(v < value for v in vals)
        return 1 + sum(v > value for v in vals)

    reexpress_summary = []
    for r in reexpress:
        reexpress_summary.append({
            "root": r["root"],
            "environment": r["environment"],
            "step": r["step"],
            "R_ctx": r["R_ctx"],
            "R_ctx_rank": _rank("R_ctx", r),
            "R_axis": r["R_axis"],
            "R_axis_rank": _rank("R_axis", r),
            "R_axis_over_R_ctx": r["R_axis_over_R_ctx"],
            "finite_ray_fraction": r["finite_ray_fraction"],
            "rho_quantiles": r["rho_quantiles"],
            "shells": r["shells"],
            "predeclared_summary_ranks": {
                "R_axis_over_R_ctx_low_rank": _value_rank(
                    r["R_axis_over_R_ctx"],
                    (x["R_axis_over_R_ctx"] for x in dormant),
                    True,
                ),
                "finite_ray_fraction_high_rank": _value_rank(
                    r["finite_ray_fraction"],
                    (x["finite_ray_fraction"] for x in dormant),
                    False,
                ),
                "rho_quantile_low_ranks": {
                    q: _value_rank(
                        r["rho_quantiles"][q],
                        (x["rho_quantiles"][q] for x in dormant),
                        True,
                    )
                    for q in ("0.1", "0.25", "0.5", "0.75", "0.9")
                },
                "shell_exposure_fraction_high_ranks": {
                    str(m): _value_rank(
                        r["shells"][str(m)]["exposure_fraction"],
                        (x["shells"][str(m)]["exposure_fraction"] for x in dormant),
                        False,
                    )
                    for m in SHELL_MULTIPLIERS
                },
                "shell_distinct_exposed_pair_high_ranks": {
                    str(m): _value_rank(
                        r["shells"][str(m)]["distinct_exposed_ordered_owner_pairs"],
                        (x["shells"][str(m)]["distinct_exposed_ordered_owner_pairs"] for x in dormant),
                        False,
                    )
                    for m in SHELL_MULTIPLIERS
                },
            },
        })

    summary = {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "contract": "EI-BASIN-003-shared-context-probe-contract-v1",
        "interpretation_guard": (
            "Probe family was frozen before this audit. No component is a "
            "success metric or fresh-root threshold."
        ),
        "population": {
            "silent_states": len(records),
            "fast_masked": len(masked),
            "dormant": len(dormant),
            "dormant_reexpress_next": len(reexpress),
            "dormant_quiet_next": len(quiet),
        },
        "rank_counts": {
            str(rank): sum(r["decision_relevant_rank"] == rank for r in dormant)
            for rank in sorted({r["decision_relevant_rank"] for r in dormant})
        },
        "dormant": {
            "R_axis_quantiles": _quantiles(r["R_axis"] for r in dormant),
            "R_axis_over_R_ctx_quantiles": _quantiles(
                r["R_axis_over_R_ctx"] for r in dormant
            ),
            "finite_ray_fraction_quantiles": _quantiles(
                r["finite_ray_fraction"] for r in dormant
            ),
            "reexpression": reexpress_summary,
            "quiet_R_axis_quantiles": _quantiles(r["R_axis"] for r in quiet),
            "quiet_R_axis_over_R_ctx_quantiles": _quantiles(
                r["R_axis_over_R_ctx"] for r in quiet
            ),
            "shell_exposure_fraction_quantiles": {
                str(m): _quantiles(
                    r["shells"][str(m)]["exposure_fraction"] for r in dormant
                )
                for m in SHELL_MULTIPLIERS
            },
        },
        "records": records,
    }

    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (a.output / "records.jsonl").open("w", encoding="utf-8") as f:
        for row in records:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(
        {k: v for k, v in summary.items() if k != "records"},
        indent=2,
        sort_keys=True,
    ))


if __name__ == "__main__":
    main()
