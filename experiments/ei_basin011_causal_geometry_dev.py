#!/usr/bin/env python3
"""Development-only causal q50 geometry intervention feasibility audit.

Uses spent EI-BASIN-010 states. No prospective future outcome is read.
"""

from __future__ import annotations

import collections
import json
import math
import statistics
from pathlib import Path

import numpy as np

import ei_basin010_probability_validation as e10
import ei_basin009_incremental_validity as e9

ROWS = Path("runs/ei-basin010-probability-heldout-v1/rows.jsonl")
ALPHAS = (0.10, 0.25, 0.40, 0.50)


def ray_geometry(state):
    life = state["life"]
    selected = state["selected"]
    old = state["old"]
    new = state["new"]
    fast = selected["fast_mid"]

    basis, _, _ = e9.e6.observability._canonical_basis(life)
    rays = []
    for axis, vector in enumerate(basis):
        for sign in (+1, -1):
            direction = sign * vector
            rho = e9.e6.observability._first_ray_exposure(
                fast, old.s, new.s, direction, life
            )
            rays.append({
                "axis": axis,
                "sign": sign,
                "direction": direction,
                "rho": rho,
            })

    finite = [r["rho"] for r in rays if math.isfinite(r["rho"])]
    if not finite:
        return None
    q50 = float(np.quantile(np.asarray(finite), 0.5))

    candidates = [r for r in rays if math.isfinite(r["rho"])]
    chosen = min(
        candidates,
        key=lambda r: (
            abs(r["rho"] - q50),
            r["axis"],
            0 if r["sign"] == +1 else 1,
        ),
    )
    return q50, chosen


def q50_at(fast, old, new, life):
    basis, _, _ = e9.e6.observability._canonical_basis(life)
    finite = []
    for vector in basis:
        for sign in (+1, -1):
            rho = e9.e6.observability._first_ray_exposure(
                fast, old.s, new.s, sign * vector, life
            )
            if math.isfinite(rho):
                finite.append(rho)
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite), 0.5))


def reconstruct(root):
    state, failure = e10._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root, failure))
    obs = e9._observability(root, state)
    if not obs["primary_eligible"]:
        raise AssertionError((root, "unexpected ineligible spent primary"))
    return state, obs


def main():
    rows = [
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    roots = [
        row["root"]
        for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]

    summaries = {alpha: [] for alpha in ALPHAS}

    for n, root in enumerate(roots, 1):
        state, obs = reconstruct(root)
        life = state["life"]
        selected = state["selected"]
        old = state["old"]
        new = state["new"]
        fast0 = selected["fast_mid"].copy()
        owner0 = e9.e6.observability._decision_pair(
            fast0, old.s, new.s, life
        )
        if owner0[0] != owner0[1]:
            raise AssertionError("spent baseline not dormant")

        geometry = ray_geometry(state)
        if geometry is None:
            raise AssertionError("missing finite rays")
        q0, ray = geometry
        direction = ray["direction"]

        for alpha in ALPHAS:
            delta = alpha * q0
            plus = fast0 + delta * direction
            minus = fast0 - delta * direction

            owner_plus = e9.e6.observability._decision_pair(
                plus, old.s, new.s, life
            )
            owner_minus = e9.e6.observability._decision_pair(
                minus, old.s, new.s, life
            )

            same_owner = (
                owner_plus == owner0
                and owner_minus == owner0
            )

            if same_owner:
                q_plus = q50_at(plus, old, new, life)
                q_minus = q50_at(minus, old, new, life)
                q_low = min(q_plus, q_minus)
                q_high = max(q_plus, q_minus)
                summaries[alpha].append({
                    "root": root,
                    "feasible": True,
                    "q0": q0,
                    "q_plus": q_plus,
                    "q_minus": q_minus,
                    "q_low": q_low,
                    "q_high": q_high,
                    "abs_gap": q_high - q_low,
                    "relative_gap": (
                        (q_high - q_low) / q0
                        if q0 > 1e-18 else math.inf
                    ),
                    "brackets_baseline": (
                        q_low < q0 < q_high
                    ),
                    "delta": delta,
                })
            else:
                summaries[alpha].append({
                    "root": root,
                    "feasible": False,
                    "q0": q0,
                    "owner0": owner0,
                    "owner_plus": owner_plus,
                    "owner_minus": owner_minus,
                    "delta": delta,
                })

        if n % 20 == 0:
            print("processed", n, "/", len(roots), flush=True)

    print("states", len(roots))
    for alpha in ALPHAS:
        rows_a = summaries[alpha]
        feasible = [r for r in rows_a if r["feasible"]]
        gaps = [r["relative_gap"] for r in feasible]
        abs_gaps = [r["abs_gap"] for r in feasible]
        bracket = sum(r["brackets_baseline"] for r in feasible)
        print("alpha", alpha)
        print(" feasible", len(feasible), "/", len(rows_a))
        print(" blocks_n/a")
        if feasible:
            print(
                " rel_gap median/q10/q90",
                statistics.median(gaps),
                float(np.quantile(gaps, 0.10)),
                float(np.quantile(gaps, 0.90)),
            )
            print(
                " abs_gap median/q10/q90",
                statistics.median(abs_gaps),
                float(np.quantile(abs_gaps, 0.10)),
                float(np.quantile(abs_gaps, 0.90)),
            )
            print(
                " bracket_q0",
                bracket,
                "/",
                len(feasible),
            )


if __name__ == "__main__":
    main()
