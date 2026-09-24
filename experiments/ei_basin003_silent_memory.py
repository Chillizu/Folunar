#!/usr/bin/env python3
"""Silent-memory persistence and re-expression audit on spent EI-BASIN-003 roots.

Focuses on post-first-split transitions whose current endpoint decisions have
reconverged to the same owner. Decomposes the shared transition into:
1. same-owner chapter,
2. matched wash,
and asks when preserved latent slow separation becomes behaviorally visible.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import statistics

import numpy as np

import ei_basin003_chapter_write_geometry as writegeom
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors


HORIZON = 8


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _decision_pair(old, new, life):
    od = old.decide(life["pool"])
    nd = new.decide(life["pool"])
    return (
        _owner_for_handle(life, od.object_handle),
        _owner_for_handle(life, nd.object_handle),
    )


def _boundary_t_from_states(old, new, life):
    a = old.f + old.s
    b = new.f + new.s
    return writegeom._nearest_owner_boundary(
        0.5 * (a + b), 0.5 * (b - a), life
    )[0]


def _boundary_t_no_fast_difference(old, new, life):
    fmid = 0.5 * (old.f + new.f)
    a = fmid + old.s
    b = fmid + new.s
    return writegeom._nearest_owner_boundary(
        0.5 * (a + b), 0.5 * (b - a), life
    )[0]


def _owners_no_fast_difference(old, new, life):
    fmid = 0.5 * (old.f + new.f)
    return (
        writegeom._decision_owner_from_full(fmid + old.s, life),
        writegeom._decision_owner_from_full(fmid + new.s, life),
    )


def _audit_future(row, dynamics_env):
    ctx, old_delta, new_delta = writegeom._reconstruct(row)
    life = ctx["life"]
    env = int(dynamics_env["environment"])
    first = int(dynamics_env["first_owner_divergence"])

    seeds = _future_seeds(int(row["root"]), env)
    vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
    old, _ = _apply_s_only(ctx["post_payload"], old_delta)
    new, _ = _apply_s_only(ctx["post_payload"], new_delta)
    _cached_wash(old, vectors[seeds[0]], seeds[0])
    _cached_wash(new, vectors[seeds[0]], seeds[0])

    silent = []
    for step in range(HORIZON):
        current_owners = _decision_pair(old, new, life)
        current_diff = current_owners[0] != current_owners[1]

        pre_s_old = old.s.copy()
        pre_s_new = new.s.copy()
        pre_f_old = old.f.copy()
        pre_f_new = new.f.copy()
        pre_s_sep = pre_s_new - pre_s_old
        pre_f_sep = pre_f_new - pre_f_old

        current_boundary_t = _boundary_t_from_states(old, new, life)
        current_no_fast_owners = _owners_no_fast_difference(old, new, life)

        if current_owners[0] is not None:
            _cached_chapter(
                old,
                life["worlds"][current_owners[0]],
                life["coords"][current_owners[0]],
                quiet=True,
            )
        if current_owners[1] is not None:
            _cached_chapter(
                new,
                life["worlds"][current_owners[1]],
                life["coords"][current_owners[1]],
                quiet=True,
            )

        post_chapter_owners = _decision_pair(old, new, life)
        post_chapter_boundary_t = _boundary_t_from_states(old, new, life)
        post_chapter_no_fast_owners = _owners_no_fast_difference(old, new, life)
        post_chapter_s_sep = new.s - old.s
        post_chapter_f_sep = new.f - old.f
        chapter_write_diff = post_chapter_s_sep - pre_s_sep

        if step + 1 >= HORIZON:
            break

        wash_seed = seeds[step + 1]
        _cached_wash(old, vectors[wash_seed], wash_seed)
        _cached_wash(new, vectors[wash_seed], wash_seed)

        next_owners = _decision_pair(old, new, life)
        next_boundary_t = _boundary_t_from_states(old, new, life)
        next_no_fast_owners = _owners_no_fast_difference(old, new, life)
        next_s_sep = new.s - old.s
        next_f_sep = new.f - old.f

        if step >= first and not current_diff:
            silent.append({
                "step": step,
                "current_owners": list(current_owners),
                "current_boundary_abs_t": current_boundary_t,
                "current_no_fast_owners": list(current_no_fast_owners),
                "pre_slow_separation_norm": float(np.linalg.norm(pre_s_sep)),
                "pre_fast_separation_norm": float(np.linalg.norm(pre_f_sep)),
                "post_chapter_owners": list(post_chapter_owners),
                "post_chapter_owner_diff": post_chapter_owners[0] != post_chapter_owners[1],
                "post_chapter_boundary_abs_t": post_chapter_boundary_t,
                "post_chapter_no_fast_owners": list(post_chapter_no_fast_owners),
                "post_chapter_no_fast_owner_diff": post_chapter_no_fast_owners[0] != post_chapter_no_fast_owners[1],
                "post_chapter_slow_separation_norm": float(np.linalg.norm(post_chapter_s_sep)),
                "post_chapter_fast_separation_norm": float(np.linalg.norm(post_chapter_f_sep)),
                "chapter_write_difference_norm": float(np.linalg.norm(chapter_write_diff)),
                "chapter_preserves_slow_separation_ratio": (
                    float(np.linalg.norm(post_chapter_s_sep)) / float(np.linalg.norm(pre_s_sep))
                    if float(np.linalg.norm(pre_s_sep)) > 1e-18 else math.nan
                ),
                "next_owners": list(next_owners),
                "next_owner_diff": next_owners[0] != next_owners[1],
                "next_boundary_abs_t": next_boundary_t,
                "next_no_fast_owners": list(next_no_fast_owners),
                "next_no_fast_owner_diff": next_no_fast_owners[0] != next_no_fast_owners[1],
                "next_slow_separation_norm": float(np.linalg.norm(next_s_sep)),
                "next_fast_separation_norm": float(np.linalg.norm(next_f_sep)),
                "wash_slow_separation_change_norm": float(np.linalg.norm(next_s_sep - post_chapter_s_sep)),
                "wash_fast_separation_change_norm": float(np.linalg.norm(next_f_sep - post_chapter_f_sep)),
                "boundary_change_chapter": post_chapter_boundary_t - current_boundary_t,
                "boundary_change_wash": next_boundary_t - post_chapter_boundary_t,
            })

    return {
        "root": row["root"],
        "environment": env,
        "first_owner_divergence": first,
        "silent_transitions": silent,
    }


def _median(rows, key):
    vals = [float(r[key]) for r in rows if math.isfinite(float(r[key]))]
    return statistics.median(vals) if vals else None


def _quantiles(values):
    values = list(values)
    if not values:
        return {}
    a = np.asarray(values, dtype=float)
    return {
        str(q): float(np.quantile(a, q))
        for q in (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)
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
    records = []
    for world in _load(a.dynamics_rows):
        row = geom[int(world["root"])]
        for env in world["environments"]:
            if env["owner_sequence_divergence"]:
                records.append(_audit_future(row, env))

    silent = [t for r in records for t in r["silent_transitions"]]
    resplit = [t for t in silent if t["next_owner_diff"]]
    remain_silent = [t for t in silent if not t["next_owner_diff"]]

    summary = {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Silent-memory retrospective spent-root diagnostic only; no "
            "prospective threshold or formal rescue."
        ),
        "population": {
            "futures": len(records),
            "silent_transitions": len(silent),
            "next_step_reexpression": len(resplit),
            "remain_silent": len(remain_silent),
        },
        "all_silent": {
            "pre_slow_separation_median": _median(silent, "pre_slow_separation_norm"),
            "pre_slow_separation_min": min(float(t["pre_slow_separation_norm"]) for t in silent),
            "pre_slow_separation_max": max(float(t["pre_slow_separation_norm"]) for t in silent),
            "chapter_write_difference_median": _median(silent, "chapter_write_difference_norm"),
            "chapter_preserves_slow_separation_ratio_median": _median(silent, "chapter_preserves_slow_separation_ratio"),
            "chapter_preserves_slow_separation_ratio_quantiles": _quantiles(
                t["chapter_preserves_slow_separation_ratio"] for t in silent
            ),
            "chapter_retention_ge_0_90_count": sum(
                float(t["chapter_preserves_slow_separation_ratio"]) >= 0.90 for t in silent
            ),
            "chapter_retention_ge_0_99_count": sum(
                float(t["chapter_preserves_slow_separation_ratio"]) >= 0.99 for t in silent
            ),
            "wash_slow_separation_change_median": _median(silent, "wash_slow_separation_change_norm"),
            "wash_preserves_slow_separation_exact_count": sum(
                float(t["wash_slow_separation_change_norm"]) <= 1e-12 for t in silent
            ),
            "current_no_fast_owner_diff_count": sum(t["current_no_fast_owners"][0] != t["current_no_fast_owners"][1] for t in silent),
            "post_chapter_owner_diff_count": sum(t["post_chapter_owner_diff"] for t in silent),
            "post_chapter_no_fast_owner_diff_count": sum(t["post_chapter_no_fast_owner_diff"] for t in silent),
            "next_no_fast_owner_diff_count": sum(t["next_no_fast_owner_diff"] for t in silent),
        },
        "reexpression": resplit,
        "remain_silent_summary": {
            "n": len(remain_silent),
            "pre_slow_separation_median": _median(remain_silent, "pre_slow_separation_norm"),
            "chapter_write_difference_median": _median(remain_silent, "chapter_write_difference_norm"),
            "next_boundary_abs_t_median": _median(remain_silent, "next_boundary_abs_t"),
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
