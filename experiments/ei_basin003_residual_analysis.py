#!/usr/bin/env python3
"""Characterize higher-dimensional residuals in EI-BASIN-003 spent-root runs.

Exploratory analysis only. This script consumes existing rows.jsonl files and
does not instantiate new worlds or alter candidate state.
"""

from __future__ import annotations

import argparse
import json
import math
from collections import defaultdict
from pathlib import Path
import statistics

from folunar.ei_basin002 import HISTORICAL_TAU


def _first_sequence_divergence(a: list[int | None], b: list[int | None]) -> int | None:
    for index, (left, right) in enumerate(zip(a, b)):
        if left != right:
            return index
    return None


def _quartile_edges(values: list[float]) -> tuple[float, float, float]:
    ordered = sorted(values)
    if not ordered:
        return (math.nan, math.nan, math.nan)

    def at(frac: float) -> float:
        pos = frac * (len(ordered) - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        if lo == hi:
            return ordered[lo]
        w = pos - lo
        return ordered[lo] * (1.0 - w) + ordered[hi] * w

    return at(0.25), at(0.50), at(0.75)


def _quartile(value: float, edges: tuple[float, float, float]) -> int:
    q1, q2, q3 = edges
    if value <= q1:
        return 1
    if value <= q2:
        return 2
    if value <= q3:
        return 3
    return 4


def load_rows(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def analyze(rows: list[dict]) -> dict:
    eligible = [row for row in rows if row.get("eligible")]
    target_g_values = [float(row["target_gap"]) for row in eligible]
    tau_distance_values = [
        abs(float(row["target_gap"]) - HISTORICAL_TAU)
        for row in eligible
    ]
    g_edges = _quartile_edges(target_g_values)
    tau_edges = _quartile_edges(tau_distance_values)

    records = []
    for row in eligible:
        geometry = {b["name"]: b for b in row["geometry_branches"]}
        for env in row["environments"]:
            outcomes = {o["name"]: o for o in env["outcomes"]}
            for direction in range(3):
                plus = outcomes[f"orth{direction}_plus"]
                minus = outcomes[f"orth{direction}_minus"]
                gp = geometry[f"orth{direction}_plus"]
                gm = geometry[f"orth{direction}_minus"]
                target_g = float(row["target_gap"])
                tau_distance = abs(target_g - HISTORICAL_TAU)
                first_div = _first_sequence_divergence(
                    plus["owners"],
                    minus["owners"],
                )
                records.append(
                    {
                        "block": int(row["block"]),
                        "environment": int(env["environment"]),
                        "direction": direction,
                        "target_g": target_g,
                        "target_g_quartile": _quartile(target_g, g_edges),
                        "tau_distance": tau_distance,
                        "tau_distance_quartile": _quartile(
                            tau_distance,
                            tau_edges,
                        ),
                        "d_norm": float(row["d_norm"]),
                        "perturbation_slow_ratio": (
                            float(gp["perturbation_slow_ratio"])
                            + float(gm["perturbation_slow_ratio"])
                        )
                        / 2.0,
                        "capture_abs_diff": abs(
                            int(plus["capture_duration"])
                            - int(minus["capture_duration"])
                        ),
                        "occupancy_abs_diff": abs(
                            int(plus["selected_occupancy"])
                            - int(minus["selected_occupancy"])
                        ),
                        "first_owner_diff": (
                            plus["first_owner"] != minus["first_owner"]
                        ),
                        "next_same_diff": bool(plus["next_same"]) != bool(
                            minus["next_same"]
                        ),
                        "first_sequence_divergence": first_div,
                    }
                )

    divergent = [
        r for r in records
        if r["capture_abs_diff"] > 0
        or r["occupancy_abs_diff"] > 0
        or r["first_owner_diff"]
    ]

    def grouped(key: str) -> dict[str, dict]:
        groups: dict[object, list[dict]] = defaultdict(list)
        for record in records:
            groups[record[key]].append(record)
        out = {}
        for value, local in sorted(groups.items(), key=lambda item: str(item[0])):
            out[str(value)] = {
                "n": len(local),
                "capture_diff_fraction": statistics.fmean(
                    r["capture_abs_diff"] > 0 for r in local
                ),
                "mean_capture_abs_diff": statistics.fmean(
                    r["capture_abs_diff"] for r in local
                ),
                "occupancy_diff_fraction": statistics.fmean(
                    r["occupancy_abs_diff"] > 0 for r in local
                ),
                "first_owner_diff_fraction": statistics.fmean(
                    r["first_owner_diff"] for r in local
                ),
            }
        return out

    divergence_steps = [
        int(r["first_sequence_divergence"])
        for r in divergent
        if r["first_sequence_divergence"] is not None
    ]

    return {
        "status": "EXPLORATORY_SPENT_ROOTS_ONLY",
        "historical_tau": HISTORICAL_TAU,
        "eligible_worlds": len(eligible),
        "pair_records": len(records),
        "divergent_pair_records": len(divergent),
        "divergent_pair_fraction": (
            len(divergent) / len(records) if records else 0.0
        ),
        "first_sequence_divergence": {
            "count": len(divergence_steps),
            "mean_step_zero_based": (
                statistics.fmean(divergence_steps)
                if divergence_steps else None
            ),
            "step_counts": {
                str(step): divergence_steps.count(step)
                for step in sorted(set(divergence_steps))
            },
        },
        "target_g_quartile_edges": g_edges,
        "tau_distance_quartile_edges": tau_edges,
        "by_direction": grouped("direction"),
        "by_block": grouped("block"),
        "by_environment": grouped("environment"),
        "by_target_g_quartile": grouped("target_g_quartile"),
        "by_tau_distance_quartile": grouped("tau_distance_quartile"),
        "divergent_examples": sorted(
            divergent,
            key=lambda r: (
                -r["capture_abs_diff"],
                -r["occupancy_abs_diff"],
                r["tau_distance"],
            ),
        )[:40],
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("rows", type=Path, nargs="+")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    merged = []
    for path in args.rows:
        merged.extend(load_rows(path))

    result = analyze(merged)
    text = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
