#!/usr/bin/env python3
"""Spent-state diagnostic for EI-BASIN-011 intervention washout.

Descriptive only. Does not alter EI-BASIN-011 NO-SUPPORT verdict.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

import numpy as np

import ei_basin011_causal_geometry as e11
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

ROWS = Path("runs/ei-basin011-causal-geometry-heldout-v1/rows.jsonl")


def q50_for_pair(fast, old, new, life):
    return e11._q50_at(fast, old.s, new.s, life)


def main():
    rows = [
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    roots = [
        row["root"]
        for row in rows
        if row.get("causal_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    records = []
    for n, root in enumerate(roots, 1):
        state, failure = e11._with_discovery_namespace(root)
        if state is None:
            raise AssertionError((root, failure))
        intervention, failure = e11._construct_intervention(root, state)
        if intervention is None:
            raise AssertionError((root, failure))

        life = state["life"]
        selected = state["selected"]

        q0_low = intervention["q_low"]
        q0_high = intervention["q_high"]
        gap0 = q0_high - q0_low

        env_rows = []
        for env in range(e11.FUTURE_ENVIRONMENTS):
            seed = e11._future_seed(root, env, 0)
            vectors = _cached_wash_vectors(seed)

            arm_data = {}
            for arm, fast in (
                ("low", intervention["low_fast"]),
                ("high", intervention["high_fast"]),
            ):
                old = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
                new = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
                old.f = np.asarray(fast, dtype=float).copy()
                new.f = np.asarray(fast, dtype=float).copy()

                for branch in (old, new):
                    before = branch.s.copy()
                    _cached_wash(branch, vectors, seed)
                    if not np.array_equal(branch.s, before):
                        raise AssertionError("wash changed slow state")

                # Both branch fast states are identical because they receive the same wash
                # from the same fast start within an arm.
                if not np.allclose(old.f, new.f, atol=0.0, rtol=0.0):
                    raise AssertionError("shared wash diverged branch fast contexts")

                q = q50_for_pair(old.f, old, new, life)
                owners = e11.e9.e6.observability._decision_pair(
                    old.f, old.s, new.s, life
                )
                arm_data[arm] = {
                    "q50": q,
                    "owners": owners,
                    "fast": old.f.copy(),
                }

            q1_low = arm_data["low"]["q50"]
            q1_high = arm_data["high"]["q50"]
            gap1 = q1_high - q1_low
            ordering_preserved = (
                math.isfinite(q1_low)
                and math.isfinite(q1_high)
                and q1_low < q1_high
            )
            arm_fast_distance = float(np.linalg.norm(
                arm_data["high"]["fast"] - arm_data["low"]["fast"]
            ))
            pre_fast_distance = float(np.linalg.norm(
                intervention["high_fast"] - intervention["low_fast"]
            ))

            env_rows.append({
                "env": env,
                "q1_low": q1_low,
                "q1_high": q1_high,
                "gap1": gap1,
                "ordering_preserved": ordering_preserved,
                "gap_retention_signed": gap1 / gap0 if gap0 > 0 else math.nan,
                "gap_retention_abs": abs(gap1) / gap0 if gap0 > 0 else math.nan,
                "pre_fast_distance": pre_fast_distance,
                "postwash_fast_distance": arm_fast_distance,
                "fast_distance_retention": (
                    arm_fast_distance / pre_fast_distance
                    if pre_fast_distance > 0 else math.nan
                ),
                "low_owner_pair": list(arm_data["low"]["owners"]),
                "high_owner_pair": list(arm_data["high"]["owners"]),
            })

        records.append({
            "root": root,
            "q0_low": q0_low,
            "q0_high": q0_high,
            "gap0": gap0,
            "env_rows": env_rows,
        })

        if n % 20 == 0:
            print("processed", n, "/", len(roots), flush=True)

    all_env = [er for r in records for er in r["env_rows"]]
    preserved = sum(er["ordering_preserved"] for er in all_env)
    total = len(all_env)
    signed = [er["gap_retention_signed"] for er in all_env if math.isfinite(er["gap_retention_signed"])]
    absv = [er["gap_retention_abs"] for er in all_env if math.isfinite(er["gap_retention_abs"])]
    fastret = [er["fast_distance_retention"] for er in all_env if math.isfinite(er["fast_distance_retention"])]

    per_state_preserve = [
        sum(er["ordering_preserved"] for er in r["env_rows"]) / len(r["env_rows"])
        for r in records
    ]
    per_state_signed = [
        statistics.fmean(
            er["gap_retention_signed"]
            for er in r["env_rows"]
            if math.isfinite(er["gap_retention_signed"])
        )
        for r in records
    ]

    print("states", len(records), "environment_pairs", total)
    print("ordering_preserved", preserved, "/", total, preserved / total)
    print("per_state_preserve median/min/max",
          statistics.median(per_state_preserve), min(per_state_preserve), max(per_state_preserve))
    print("signed_gap_retention median/q10/q90",
          statistics.median(signed),
          float(np.quantile(signed, 0.10)),
          float(np.quantile(signed, 0.90)))
    print("abs_gap_retention median/q10/q90",
          statistics.median(absv),
          float(np.quantile(absv, 0.10)),
          float(np.quantile(absv, 0.90)))
    print("fast_distance_retention median/q10/q90",
          statistics.median(fastret),
          float(np.quantile(fastret, 0.10)),
          float(np.quantile(fastret, 0.90)))
    print("per_state_signed_retention median/q10/q90",
          statistics.median(per_state_signed),
          float(np.quantile(per_state_signed, 0.10)),
          float(np.quantile(per_state_signed, 0.90)))

    out = {
        "states": len(records),
        "environment_pairs": total,
        "ordering_preserved_fraction": preserved / total,
        "signed_gap_retention": {
            "median": statistics.median(signed),
            "q10": float(np.quantile(signed, 0.10)),
            "q90": float(np.quantile(signed, 0.90)),
        },
        "abs_gap_retention": {
            "median": statistics.median(absv),
            "q10": float(np.quantile(absv, 0.10)),
            "q90": float(np.quantile(absv, 0.90)),
        },
        "fast_distance_retention": {
            "median": statistics.median(fastret),
            "q10": float(np.quantile(fastret, 0.10)),
            "q90": float(np.quantile(fastret, 0.90)),
        },
        "per_state_ordering_preserved": {
            "median": statistics.median(per_state_preserve),
            "min": min(per_state_preserve),
            "max": max(per_state_preserve),
        },
        "per_state_signed_gap_retention": {
            "median": statistics.median(per_state_signed),
            "q10": float(np.quantile(per_state_signed, 0.10)),
            "q90": float(np.quantile(per_state_signed, 0.90)),
        },
    }
    Path("runs/ei-basin011-causal-geometry-heldout-v1/washout_diagnostic.json").write_text(
        json.dumps(out, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
