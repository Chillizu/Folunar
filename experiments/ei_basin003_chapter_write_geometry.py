#!/usr/bin/env python3
"""Spent-root owner-specific chapter-write geometry audit.

For the 11 k=45 futures with a first owner split, isolate the slow-state write
caused by the two different owner-specific chapters and project that induced
write difference onto the nearest next-step owner-decision boundary normal.

Diagnostic only: no fresh futures and no prospective threshold.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics

import numpy as np

import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_cross_chart_landscape as landscape
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei005 import PROMINENCE_THRESHOLD
from folunar.ei_bench001_v2 import _stable_hash_int
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors


K = 45


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _reconstruct(row):
    ctx, fail = landscape._boundary_context(int(row["block"]), int(row["seed_index"]))
    if fail is not None:
        raise AssertionError(fail)
    level = next(x for x in row["levels"] if x["k"] == K)
    constraints = tuple(ctx["base_constraints"]) + tuple(
        prior._coords_for_handle(ctx["life"], h)
        for _, h in ctx["extras"][:K]
    )
    projected, _ = prior._orthogonal_projection(ctx["q"], constraints)
    u = projected / float(np.linalg.norm(projected))
    if float(ctx["q"] @ u) < 0.0:
        u = -u
    lam = float(level["lambda_slow_ratio"]) * ctx["slow_norm"]
    return ctx, ctx["boundary"] - lam * u, ctx["boundary"] + lam * u


def _upper_envelope(midpoint, half_difference, life):
    lines = []
    for record in life["pool"]:
        handle = record.object_handle
        z = prior._coords_for_handle(life, handle)
        lines.append((
            float(half_difference @ z),
            float(midpoint @ z),
            handle,
            _owner_for_handle(life, handle),
        ))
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
    return hull, starts


def _nearest_owner_boundary(midpoint, half_difference, life):
    hull, starts = _upper_envelope(midpoint, half_difference, life)
    idx = 0
    for i, start in enumerate(starts):
        if start <= 0.0:
            idx = i
        else:
            break
    owner0 = hull[idx][3]

    candidates = []
    for j in range(idx + 1, len(hull)):
        if hull[j][3] != owner0:
            candidates.append((abs(starts[j]), starts[j], hull[j - 1], hull[j]))
            break
    for j in range(idx - 1, -1, -1):
        if hull[j][3] != owner0:
            boundary_index = j + 1
            candidates.append((
                abs(starts[boundary_index]),
                starts[boundary_index],
                hull[boundary_index - 1],
                hull[boundary_index],
            ))
            break
    if not candidates:
        return math.inf, None
    abs_t, signed_t, left, right = min(candidates, key=lambda item: item[0])
    z_left = prior._coords_for_handle(life, left[2])
    z_right = prior._coords_for_handle(life, right[2])
    normal = z_right - z_left
    if float(half_difference @ normal) < 0.0:
        normal = -normal
        left, right = right, left
    norm = float(np.linalg.norm(normal))
    unit = normal / norm if norm > 0.0 else normal
    return abs_t, {
        "signed_t": float(signed_t),
        "left_handle": left[2],
        "right_handle": right[2],
        "left_owner": left[3],
        "right_owner": right[3],
        "normal": normal,
        "unit_normal": unit,
    }


def _cos(a, b):
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na <= 1e-18 or nb <= 1e-18:
        return math.nan
    return float(a @ b) / (na * nb)


def _decision_owner_from_full(full_state, life):
    scored = []
    for record in life["pool"]:
        handle = record.object_handle
        score = float(full_state @ prior._coords_for_handle(life, handle))
        scored.append((handle, score))
    mean_score = statistics.fmean(score for _, score in scored)
    ranked = sorted(scored, key=lambda item: (-item[1], _stable_hash_int(item[0])))
    top_handle, top_score = ranked[0]
    if top_score - mean_score > PROMINENCE_THRESHOLD:
        return _owner_for_handle(life, top_handle)
    return None


def _audit_case(row, dynamics_env):
    ctx, old_delta, new_delta = _reconstruct(row)
    life = ctx["life"]
    env = int(dynamics_env["environment"])
    first = int(dynamics_env["first_owner_divergence"])

    old, _ = _apply_s_only(ctx["post_payload"], old_delta)
    new, _ = _apply_s_only(ctx["post_payload"], new_delta)
    seeds = _future_seeds(int(row["root"]), env)
    vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
    _cached_wash(old, vectors[seeds[0]], seeds[0])
    _cached_wash(new, vectors[seeds[0]], seeds[0])

    for step in range(first):
        old_dec = old.decide(life["pool"])
        new_dec = new.decide(life["pool"])
        old_owner = _owner_for_handle(life, old_dec.object_handle)
        new_owner = _owner_for_handle(life, new_dec.object_handle)
        if old_owner != new_owner:
            raise AssertionError("unexpected early owner divergence")
        if old_owner is not None:
            _cached_chapter(old, life["worlds"][old_owner], life["coords"][old_owner], quiet=True)
            _cached_chapter(new, life["worlds"][new_owner], life["coords"][new_owner], quiet=True)
        wash_seed = seeds[step + 1]
        _cached_wash(old, vectors[wash_seed], wash_seed)
        _cached_wash(new, vectors[wash_seed], wash_seed)

    old_dec = old.decide(life["pool"])
    new_dec = new.decide(life["pool"])
    old_owner = _owner_for_handle(life, old_dec.object_handle)
    new_owner = _owner_for_handle(life, new_dec.object_handle)
    if old_owner == new_owner:
        raise AssertionError("expected owner split")

    pre_s_old = old.s.copy()
    pre_s_new = new.s.copy()
    pre_f_old = old.f.copy()
    pre_f_new = new.f.copy()
    pre_s_sep = pre_s_new - pre_s_old
    pre_f_sep = pre_f_new - pre_f_old

    if old_owner is not None:
        _cached_chapter(old, life["worlds"][old_owner], life["coords"][old_owner], quiet=True)
    if new_owner is not None:
        _cached_chapter(new, life["worlds"][new_owner], life["coords"][new_owner], quiet=True)

    old_s_write = old.s - pre_s_old
    new_s_write = new.s - pre_s_new
    induced_slow_diff = new_s_write - old_s_write
    post_chapter_s_sep = new.s - old.s
    post_chapter_f_sep = new.f - old.f

    has_next = first + 1 < 8
    if not has_next:
        return {
            "root": row["root"],
            "environment": env,
            "first_owner_divergence": first,
            "old_owner": old_owner,
            "new_owner": new_owner,
            "has_next_step": False,
            "capture_residual": bool(dynamics_env["capture_residual"]),
        }

    wash_seed = seeds[first + 1]
    _cached_wash(old, vectors[wash_seed], wash_seed)
    _cached_wash(new, vectors[wash_seed], wash_seed)

    next_old_dec = old.decide(life["pool"])
    next_new_dec = new.decide(life["pool"])
    next_old_owner = _owner_for_handle(life, next_old_dec.object_handle)
    next_new_owner = _owner_for_handle(life, next_new_dec.object_handle)
    next_persistent = next_old_owner != next_new_owner

    midpoint = 0.5 * ((old.f + old.s) + (new.f + new.s))
    half_difference = 0.5 * ((new.f + new.s) - (old.f + old.s))
    boundary_t, boundary = _nearest_owner_boundary(midpoint, half_difference, life)
    if boundary is None:
        raise AssertionError("missing owner boundary")
    n = boundary["unit_normal"]

    next_s_sep = new.s - old.s
    next_f_sep = new.f - old.f
    next_full_sep = next_s_sep + next_f_sep

    slow_write_mean = 0.5 * (old_s_write + new_s_write)
    slow_write_halfdiff = 0.5 * (new_s_write - old_s_write)
    next_f_mid = 0.5 * (old.f + new.f)
    next_s_mid = 0.5 * (old.s + new.s)
    pre_s_mid = 0.5 * (pre_s_old + pre_s_new)

    def boundary_for(full_old, full_new):
        mid = 0.5 * (full_old + full_new)
        half = 0.5 * (full_new - full_old)
        return _nearest_owner_boundary(mid, half, life)[0]

    no_slow_write_boundary_t = boundary_for(
        old.f + pre_s_old,
        new.f + pre_s_new,
    )
    common_slow_write_only_boundary_t = boundary_for(
        old.f + pre_s_old + slow_write_mean,
        new.f + pre_s_new + slow_write_mean,
    )
    differential_slow_write_only_boundary_t = boundary_for(
        old.f + pre_s_old - slow_write_halfdiff,
        new.f + pre_s_new + slow_write_halfdiff,
    )
    no_fast_difference_boundary_t = boundary_for(
        next_f_mid + old.s,
        next_f_mid + new.s,
    )
    no_slow_difference_boundary_t = boundary_for(
        old.f + next_s_mid,
        new.f + next_s_mid,
    )
    no_pre_slow_residual_boundary_t = boundary_for(
        old.f + pre_s_mid + old_s_write,
        new.f + pre_s_mid + new_s_write,
    )
    write_only_old = next_f_mid + pre_s_mid + old_s_write
    write_only_new = next_f_mid + pre_s_mid + new_s_write
    write_only_no_fast_difference_boundary_t = boundary_for(
        write_only_old,
        write_only_new,
    )

    no_fast_old = next_f_mid + old.s
    no_fast_new = next_f_mid + new.s
    no_pre_residual_old = old.f + pre_s_mid + old_s_write
    no_pre_residual_new = new.f + pre_s_mid + new_s_write
    write_only_owners = [
        _decision_owner_from_full(write_only_old, life),
        _decision_owner_from_full(write_only_new, life),
    ]
    no_fast_owners = [
        _decision_owner_from_full(no_fast_old, life),
        _decision_owner_from_full(no_fast_new, life),
    ]
    no_pre_residual_owners = [
        _decision_owner_from_full(no_pre_residual_old, life),
        _decision_owner_from_full(no_pre_residual_new, life),
    ]

    pre_proj = float(pre_s_sep @ n)
    write_proj = float(induced_slow_diff @ n)
    next_slow_proj = float(next_s_sep @ n)
    next_fast_proj = float(next_f_sep @ n)
    next_full_proj = float(next_full_sep @ n)

    return {
        "root": row["root"],
        "environment": env,
        "first_owner_divergence": first,
        "capture_residual": bool(dynamics_env["capture_residual"]),
        "old_owner": old_owner,
        "new_owner": new_owner,
        "has_next_step": True,
        "next_old_owner": next_old_owner,
        "next_new_owner": next_new_owner,
        "next_owner_persistent": next_persistent,
        "next_boundary_abs_t": boundary_t,
        "no_slow_write_boundary_abs_t": no_slow_write_boundary_t,
        "common_slow_write_only_boundary_abs_t": common_slow_write_only_boundary_t,
        "differential_slow_write_only_boundary_abs_t": differential_slow_write_only_boundary_t,
        "no_fast_difference_boundary_abs_t": no_fast_difference_boundary_t,
        "no_slow_difference_boundary_abs_t": no_slow_difference_boundary_t,
        "no_pre_slow_residual_boundary_abs_t": no_pre_slow_residual_boundary_t,
        "write_only_no_fast_difference_boundary_abs_t": write_only_no_fast_difference_boundary_t,
        "write_only_no_fast_difference_owners": write_only_owners,
        "write_only_no_fast_difference_owner_diff": write_only_owners[0] != write_only_owners[1],
        "no_fast_difference_owners": no_fast_owners,
        "no_fast_difference_owner_diff": no_fast_owners[0] != no_fast_owners[1],
        "no_pre_slow_residual_owners": no_pre_residual_owners,
        "no_pre_slow_residual_owner_diff": no_pre_residual_owners[0] != no_pre_residual_owners[1],
        "next_boundary_handles": [boundary["left_handle"], boundary["right_handle"]],
        "next_boundary_owners": [boundary["left_owner"], boundary["right_owner"]],
        "pre_slow_sep_norm": float(np.linalg.norm(pre_s_sep)),
        "pre_fast_sep_norm": float(np.linalg.norm(pre_f_sep)),
        "old_slow_write_norm": float(np.linalg.norm(old_s_write)),
        "new_slow_write_norm": float(np.linalg.norm(new_s_write)),
        "induced_slow_write_diff_norm": float(np.linalg.norm(induced_slow_diff)),
        "post_chapter_slow_sep_norm": float(np.linalg.norm(post_chapter_s_sep)),
        "post_chapter_fast_sep_norm": float(np.linalg.norm(post_chapter_f_sep)),
        "next_slow_sep_norm": float(np.linalg.norm(next_s_sep)),
        "next_fast_sep_norm": float(np.linalg.norm(next_f_sep)),
        "slow_sep_gain": (
            float(np.linalg.norm(next_s_sep)) / float(np.linalg.norm(pre_s_sep))
            if float(np.linalg.norm(pre_s_sep)) > 1e-18
            else math.nan
        ),
        "write_vs_pre_cosine": _cos(induced_slow_diff, pre_s_sep),
        "write_vs_boundary_cosine": _cos(induced_slow_diff, n),
        "pre_slow_boundary_projection": pre_proj,
        "induced_write_boundary_projection": write_proj,
        "next_slow_boundary_projection": next_slow_proj,
        "next_fast_boundary_projection": next_fast_proj,
        "next_full_boundary_projection": next_full_proj,
        "write_fraction_of_next_slow_boundary_projection": (
            write_proj / next_slow_proj if abs(next_slow_proj) > 1e-18 else math.nan
        ),
        "pre_fraction_of_next_slow_boundary_projection": (
            pre_proj / next_slow_proj if abs(next_slow_proj) > 1e-18 else math.nan
        ),
    }


def _group(rows):
    if not rows:
        return {"n": 0}
    def vals(key):
        return [float(r[key]) for r in rows if math.isfinite(float(r[key]))]
    return {
        "n": len(rows),
        "next_boundary_inside_count": sum(float(r["next_boundary_abs_t"]) <= 1.0 for r in rows),
        "no_slow_write_boundary_inside_count": sum(float(r["no_slow_write_boundary_abs_t"]) <= 1.0 for r in rows),
        "common_slow_write_only_boundary_inside_count": sum(float(r["common_slow_write_only_boundary_abs_t"]) <= 1.0 for r in rows),
        "differential_slow_write_only_boundary_inside_count": sum(float(r["differential_slow_write_only_boundary_abs_t"]) <= 1.0 for r in rows),
        "no_fast_difference_boundary_inside_count": sum(float(r["no_fast_difference_boundary_abs_t"]) <= 1.0 for r in rows),
        "no_slow_difference_boundary_inside_count": sum(float(r["no_slow_difference_boundary_abs_t"]) <= 1.0 for r in rows),
        "no_pre_slow_residual_boundary_inside_count": sum(float(r["no_pre_slow_residual_boundary_abs_t"]) <= 1.0 for r in rows),
        "write_only_no_fast_difference_boundary_inside_count": sum(float(r["write_only_no_fast_difference_boundary_abs_t"]) <= 1.0 for r in rows),
        "write_only_no_fast_difference_owner_diff_count": sum(bool(r["write_only_no_fast_difference_owner_diff"]) for r in rows),
        "no_fast_difference_owner_diff_count": sum(bool(r["no_fast_difference_owner_diff"]) for r in rows),
        "no_pre_slow_residual_owner_diff_count": sum(bool(r["no_pre_slow_residual_owner_diff"]) for r in rows),
        "slow_sep_gain_median": statistics.median(vals("slow_sep_gain")),
        "induced_slow_write_diff_norm_median": statistics.median(vals("induced_slow_write_diff_norm")),
        "write_vs_pre_cosine_median": statistics.median(vals("write_vs_pre_cosine")),
        "write_vs_boundary_cosine_median": statistics.median(vals("write_vs_boundary_cosine")),
        "abs_induced_write_boundary_projection_median": statistics.median(
            abs(x) for x in vals("induced_write_boundary_projection")
        ),
        "abs_pre_slow_boundary_projection_median": statistics.median(
            abs(x) for x in vals("pre_slow_boundary_projection")
        ),
        "abs_next_slow_boundary_projection_median": statistics.median(
            abs(x) for x in vals("next_slow_boundary_projection")
        ),
        "abs_next_fast_boundary_projection_median": statistics.median(
            abs(x) for x in vals("next_fast_boundary_projection")
        ),
        "write_fraction_of_next_slow_boundary_projection_values": vals(
            "write_fraction_of_next_slow_boundary_projection"
        ),
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--dynamics-rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    geom = {
        int(r["root"]): r for r in _load(a.landscape_rows) if r.get("reason") == "ok"
    }
    dynamics = _load(a.dynamics_rows)
    records = []
    for world in dynamics:
        row = geom[int(world["root"])]
        for env in world["environments"]:
            if env["owner_sequence_divergence"]:
                records.append(_audit_case(row, env))

    with_next = [r for r in records if r["has_next_step"]]
    persistent = [r for r in with_next if r["next_owner_persistent"]]
    reconverged = [r for r in with_next if not r["next_owner_persistent"]]

    summary = {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Owner-specific chapter-write geometry audit only; retrospective "
            "spent-root diagnostic, no prospective threshold or formal rescue."
        ),
        "population": {
            "owner_divergent_futures": len(records),
            "with_next_step": len(with_next),
            "immediately_persistent": len(persistent),
            "immediately_reconverged": len(reconverged),
        },
        "groups": {
            "all_with_next": _group(with_next),
            "immediately_persistent": _group(persistent),
            "immediately_reconverged": _group(reconverged),
        },
        "records": records,
    }

    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    with (a.output / "records.jsonl").open("w", encoding="utf-8") as f:
        for row in records:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
