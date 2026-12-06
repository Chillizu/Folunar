#!/usr/bin/env python3
"""Post-hoc EI-BASIN-011 first-wash mechanism diagnostic.

The EI-BASIN-011 NO-SUPPORT verdict is closed. This script does not alter it.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics

import numpy as np

import ei_basin011_causal_geometry as e11
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

ROWS = Path("runs/ei-basin011-causal-geometry-heldout-v1/rows.jsonl")


def _wash_arm(root, environment, state, fast_start):
    selected = state["selected"]
    old = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f = np.asarray(fast_start, dtype=float).copy()
    new.f = np.asarray(fast_start, dtype=float).copy()

    seed = e11._future_seed(root, environment, 0)
    vectors = _cached_wash_vectors(seed)

    old_s = old.s.copy()
    new_s = new.s.copy()
    _cached_wash(old, vectors, seed)
    _cached_wash(new, vectors, seed)

    if not np.array_equal(old.s, old_s):
        raise AssertionError("old slow changed under diagnostic wash")
    if not np.array_equal(new.s, new_s):
        raise AssertionError("new slow changed under diagnostic wash")

    life = state["life"]
    old_owner = e11.e9._owner(old, life)
    new_owner = e11.e9._owner(new, life)

    centroid = 0.5 * (old.f + new.f)
    return {
        "old_fast": old.f.copy(),
        "new_fast": new.f.copy(),
        "centroid": centroid,
        "branch_fast_separation": float(np.linalg.norm(new.f - old.f)),
        "reexpressed_step0": old_owner != new_owner,
        "owners": [old_owner, new_owner],
    }


def _diagnose_root(root):
    state, failure = e11._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root, failure))

    obs = e11.e9._observability(root, state)
    if not obs["primary_eligible"]:
        raise AssertionError((root, "unexpected ineligible"))

    intervention, failure = e11._construct_intervention(root, state)
    if intervention is None:
        raise AssertionError((root, failure))

    pre_centroid_sep = float(np.linalg.norm(
        intervention["high_fast"] - intervention["low_fast"]
    ))

    env_rows = []
    for environment in range(e11.FUTURE_ENVIRONMENTS):
        low = _wash_arm(
            root, environment, state, intervention["low_fast"]
        )
        high = _wash_arm(
            root, environment, state, intervention["high_fast"]
        )

        centroid_diff = high["centroid"] - low["centroid"]
        centroid_sep = float(np.linalg.norm(centroid_diff))
        ratio = (
            centroid_sep / pre_centroid_sep
            if pre_centroid_sep > 1e-18 else math.nan
        )

        env_rows.append({
            "environment": environment,
            "centroid_separation": centroid_sep,
            "centroid_separation_ratio": ratio,
            "low_branch_fast_separation": low[
                "branch_fast_separation"
            ],
            "high_branch_fast_separation": high[
                "branch_fast_separation"
            ],
            "low_step0_reexpressed": low["reexpressed_step0"],
            "high_step0_reexpressed": high["reexpressed_step0"],
        })

        if environment == 0:
            life = state["life"]
            s_old = state["old"].s
            s_new = state["new"].s
            q_low_post = e11._q50_at(
                low["centroid"], s_old, s_new, life
            )
            q_high_post = e11._q50_at(
                high["centroid"], s_old, s_new, life
            )
            env_rows[-1].update({
                "q_low_post_centroid": q_low_post,
                "q_high_post_centroid": q_high_post,
                "q_order_preserved": (
                    math.isfinite(q_low_post)
                    and math.isfinite(q_high_post)
                    and q_low_post < q_high_post
                ),
                "q_order_reversed": (
                    math.isfinite(q_low_post)
                    and math.isfinite(q_high_post)
                    and q_low_post > q_high_post
                ),
                "q_post_gap": (
                    q_high_post - q_low_post
                    if math.isfinite(q_low_post)
                    and math.isfinite(q_high_post)
                    else None
                ),
            })

    return {
        "root": root,
        "q_low_pre": intervention["q_low"],
        "q_high_pre": intervention["q_high"],
        "q0": intervention["q0"],
        "relative_gap_pre": intervention["relative_gap"],
        "pre_centroid_separation": pre_centroid_sep,
        "env_rows": env_rows,
    }


def main():
    raw = [
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    roots = [
        row["root"]
        for row in raw
        if row.get("causal_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    with get_context("fork").Pool(4) as pool:
        rows = pool.map(_diagnose_root, roots)

    all_env = [
        env
        for row in rows
        for env in row["env_rows"]
    ]
    env0 = [row["env_rows"][0] for row in rows]

    ratios = [
        env["centroid_separation_ratio"]
        for env in all_env
    ]
    low_branch = [
        env["low_branch_fast_separation"]
        for env in all_env
    ]
    high_branch = [
        env["high_branch_fast_separation"]
        for env in all_env
    ]

    low_step0 = sum(env["low_step0_reexpressed"] for env in all_env)
    high_step0 = sum(env["high_step0_reexpressed"] for env in all_env)

    preserved = sum(env.get("q_order_preserved", False) for env in env0)
    reversed_n = sum(env.get("q_order_reversed", False) for env in env0)
    q_ties = len(env0) - preserved - reversed_n
    post_gaps = [
        env["q_post_gap"]
        for env in env0
        if env.get("q_post_gap") is not None
    ]
    pre_gaps = [
        row["q_high_pre"] - row["q_low_pre"]
        for row in rows
    ]

    result = {
        "states": len(rows),
        "matched_environment_pairs": len(all_env),
        "centroid_separation_ratio": {
            "min": float(np.min(ratios)),
            "q10": float(np.quantile(ratios, 0.10)),
            "median": float(np.median(ratios)),
            "mean": float(np.mean(ratios)),
            "q90": float(np.quantile(ratios, 0.90)),
            "max": float(np.max(ratios)),
        },
        "within_arm_branch_fast_separation": {
            "low_median": float(np.median(low_branch)),
            "low_mean": float(np.mean(low_branch)),
            "high_median": float(np.median(high_branch)),
            "high_mean": float(np.mean(high_branch)),
        },
        "step0_reexpression": {
            "low_count": int(low_step0),
            "high_count": int(high_step0),
            "denominator": len(all_env),
            "low_rate": low_step0 / len(all_env),
            "high_rate": high_step0 / len(all_env),
        },
        "environment0_q50_order": {
            "preserved": int(preserved),
            "reversed": int(reversed_n),
            "tie_or_nonfinite": int(q_ties),
            "denominator": len(env0),
            "pre_gap_median": float(np.median(pre_gaps)),
            "post_signed_gap_median": float(np.median(post_gaps)),
            "post_signed_gap_mean": float(np.mean(post_gaps)),
            "post_abs_gap_median": float(np.median(np.abs(post_gaps))),
            "post_to_pre_abs_gap_ratio_median": float(np.median(
                np.abs(np.asarray(post_gaps))
                / np.asarray(pre_gaps)
            )),
        },
    }

    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
