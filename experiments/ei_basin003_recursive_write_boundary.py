#!/usr/bin/env python3
"""Recursive post-split write/boundary audit on spent k=45 residual futures.

Tests whether the first-split mechanism repeats at later transitions:
decision -> chapter write -> matched wash -> next owner-boundary state.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import ei_basin003_chapter_write_geometry as writegeom
import ei_basin003_cross_chart_landscape as landscape
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors


K = 45
HORIZON = 8


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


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

    transitions = []
    for step in range(HORIZON):
        old_dec = old.decide(life["pool"])
        new_dec = new.decide(life["pool"])
        old_owner = _owner_for_handle(life, old_dec.object_handle)
        new_owner = _owner_for_handle(life, new_dec.object_handle)
        current_diff = old_owner != new_owner

        pre_s_old = old.s.copy()
        pre_s_new = new.s.copy()
        pre_s_mid = 0.5 * (pre_s_old + pre_s_new)

        if old_owner is not None:
            _cached_chapter(
                old, life["worlds"][old_owner], life["coords"][old_owner], quiet=True
            )
        if new_owner is not None:
            _cached_chapter(
                new, life["worlds"][new_owner], life["coords"][new_owner], quiet=True
            )

        old_write = old.s - pre_s_old
        new_write = new.s - pre_s_new

        if step + 1 >= HORIZON:
            break

        wash_seed = seeds[step + 1]
        _cached_wash(old, vectors[wash_seed], wash_seed)
        _cached_wash(new, vectors[wash_seed], wash_seed)

        next_old_dec = old.decide(life["pool"])
        next_new_dec = new.decide(life["pool"])
        next_old_owner = _owner_for_handle(life, next_old_dec.object_handle)
        next_new_owner = _owner_for_handle(life, next_new_dec.object_handle)
        next_diff = next_old_owner != next_new_owner

        next_f_mid = 0.5 * (old.f + new.f)
        actual_old = old.f + old.s
        actual_new = new.f + new.s
        actual_mid = 0.5 * (actual_old + actual_new)
        actual_half = 0.5 * (actual_new - actual_old)
        actual_t, _ = writegeom._nearest_owner_boundary(
            actual_mid, actual_half, life
        )
        actual_cf_owners = [
            writegeom._decision_owner_from_full(actual_old, life),
            writegeom._decision_owner_from_full(actual_new, life),
        ]

        no_fast_mid = next_f_mid
        no_fast_old = no_fast_mid + old.s
        no_fast_new = no_fast_mid + new.s
        no_fast_t, _ = writegeom._nearest_owner_boundary(
            0.5 * (no_fast_old + no_fast_new),
            0.5 * (no_fast_new - no_fast_old),
            life,
        )

        write_only_old = next_f_mid + pre_s_mid + old_write
        write_only_new = next_f_mid + pre_s_mid + new_write
        write_only_t, _ = writegeom._nearest_owner_boundary(
            0.5 * (write_only_old + write_only_new),
            0.5 * (write_only_new - write_only_old),
            life,
        )
        no_fast_owners = [
            writegeom._decision_owner_from_full(no_fast_old, life),
            writegeom._decision_owner_from_full(no_fast_new, life),
        ]
        write_only_owners = [
            writegeom._decision_owner_from_full(write_only_old, life),
            writegeom._decision_owner_from_full(write_only_new, life),
        ]

        transitions.append({
            "step": step,
            "after_first_split": step >= first,
            "current_owner_diff": current_diff,
            "current_owners": [old_owner, new_owner],
            "next_owner_diff": next_diff,
            "next_owners": [next_old_owner, next_new_owner],
            "actual_next_boundary_abs_t": actual_t,
            "actual_boundary_inside": actual_t <= 1.0,
            "actual_recomputed_owners": actual_cf_owners,
            "actual_recomputed_owner_diff": actual_cf_owners[0] != actual_cf_owners[1],
            "no_fast_difference_boundary_abs_t": no_fast_t,
            "no_fast_difference_boundary_inside": no_fast_t <= 1.0,
            "no_fast_difference_owners": no_fast_owners,
            "no_fast_difference_owner_diff": no_fast_owners[0] != no_fast_owners[1],
            "write_only_boundary_abs_t": write_only_t,
            "write_only_boundary_inside": write_only_t <= 1.0,
            "write_only_owners": write_only_owners,
            "write_only_owner_diff": write_only_owners[0] != write_only_owners[1],
            "old_write_norm": float(np.linalg.norm(old_write)),
            "new_write_norm": float(np.linalg.norm(new_write)),
            "write_difference_norm": float(np.linalg.norm(new_write - old_write)),
            "pre_slow_separation_norm": float(np.linalg.norm(pre_s_new - pre_s_old)),
            "next_slow_separation_norm": float(np.linalg.norm(new.s - old.s)),
        })

    return {
        "root": row["root"],
        "environment": env,
        "first_owner_divergence": first,
        "capture_residual": bool(dynamics_env["capture_residual"]),
        "transitions": transitions,
    }


def _stats(transitions):
    if not transitions:
        return {"n": 0}
    return {
        "n": len(transitions),
        "next_owner_diff_count": sum(t["next_owner_diff"] for t in transitions),
        "actual_recomputed_decision_matches": sum(
            bool(t["actual_recomputed_owner_diff"]) == bool(t["next_owner_diff"])
            for t in transitions
        ),
        "actual_boundary_matches_next_owner_diff": sum(
            bool(t["actual_boundary_inside"]) == bool(t["next_owner_diff"])
            for t in transitions
        ),
        "no_fast_decision_matches_next_owner_diff": sum(
            bool(t["no_fast_difference_owner_diff"]) == bool(t["next_owner_diff"])
            for t in transitions
        ),
        "write_only_decision_matches_next_owner_diff": sum(
            bool(t["write_only_owner_diff"]) == bool(t["next_owner_diff"])
            for t in transitions
        ),
        "write_only_true_positive": sum(
            t["write_only_owner_diff"] and t["next_owner_diff"]
            for t in transitions
        ),
        "write_only_false_positive": sum(
            t["write_only_owner_diff"] and not t["next_owner_diff"]
            for t in transitions
        ),
        "write_only_false_negative": sum(
            (not t["write_only_owner_diff"]) and t["next_owner_diff"]
            for t in transitions
        ),
        "write_only_true_negative": sum(
            (not t["write_only_owner_diff"]) and (not t["next_owner_diff"])
            for t in transitions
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
    records = []
    for world in _load(a.dynamics_rows):
        row = geom[int(world["root"])]
        for env in world["environments"]:
            if env["owner_sequence_divergence"]:
                records.append(_audit_future(row, env))

    all_after = [
        t for r in records for t in r["transitions"] if t["after_first_split"]
    ]
    divergent_current = [t for t in all_after if t["current_owner_diff"]]
    same_current = [t for t in all_after if not t["current_owner_diff"]]

    summary = {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Recursive retrospective spent-root diagnostic only; no prospective "
            "threshold or formal rescue."
        ),
        "population": {
            "futures": len(records),
            "post_first_split_transitions_with_next": len(all_after),
            "current_owner_divergent": len(divergent_current),
            "current_owner_same": len(same_current),
        },
        "all_post_first_split": _stats(all_after),
        "current_owner_divergent": _stats(divergent_current),
        "current_owner_same": _stats(same_current),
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
