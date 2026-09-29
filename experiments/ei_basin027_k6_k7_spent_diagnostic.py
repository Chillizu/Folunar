#!/usr/bin/env python3
"""Reporting-only spent diagnostic for EI-BASIN-027.

Reads only EI-BASIN-025/027 outcome-independent development rows.
Does not read any future-outcome artifact.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

K6_ROOT = Path("runs/ei-basin025-adaptive-weighted-k6-dev-v1")
K7_ROOT = Path("runs/ei-basin027-adaptive-weighted-k7-dev-v1")
OUT = Path("runs/ei-basin027-adaptive-weighted-k7-dev-v1/k6_k7_spent_diagnostic.json")


def _rows(path: Path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def _rmse(values):
    return math.sqrt(sum(x * x for x in values) / len(values))


def main():
    cells = {}
    focus_rows = []

    for regime in ("n6", "n8", "n10"):
        r6 = {int(r["root"]): r for r in _rows(K6_ROOT / f"rows_{regime}.jsonl")}
        r7 = {int(r["root"]): r for r in _rows(K7_ROOT / f"rows_{regime}.jsonl")}
        if set(r6) != set(r7):
            raise AssertionError(f"root mismatch: {regime}")

        for block in range(4):
            roots = sorted(root for root, row in r6.items() if int(row["block"]) == block)
            details = []
            for root in roots:
                a, b = r6[root], r7[root]
                e6 = float(a["p6w"]) - float(a["p16"])
                e7 = float(b["p7w"]) - float(b["p16"])
                s6 = set(int(x) for x in a["subset"])
                s7 = set(int(x) for x in b["subset"])
                item = {
                    "root": root,
                    "e6": e6,
                    "e7": e7,
                    "sq_error_delta_k7_minus_k6": e7 * e7 - e6 * e6,
                    "abs_error_delta_k7_minus_k6": abs(e7) - abs(e6),
                    "support_overlap": len(s6 & s7),
                    "k7_contains_k6": s6.issubset(s7),
                    "weighted_fast_error_k6": float(a["weighted_fast_error"]),
                    "weighted_fast_error_k7": float(b["weighted_fast_error"]),
                    "boundary_error_k6": float(a["b6w"]) - float(a["b16"]),
                    "boundary_error_k7": float(b["b7w"]) - float(b["b16"]),
                    "k6_subset": a["subset"],
                    "k7_subset": b["subset"],
                }
                details.append(item)

            e6s = [d["e6"] for d in details]
            e7s = [d["e7"] for d in details]
            overlaps = [d["support_overlap"] for d in details]
            key = f"{regime}:b{block}"
            cells[key] = {
                "n": len(details),
                "rmse_k6": _rmse(e6s),
                "rmse_k7": _rmse(e7s),
                "rmse_delta_k7_minus_k6": _rmse(e7s) - _rmse(e6s),
                "abs_error_improved_states": sum(
                    d["abs_error_delta_k7_minus_k6"] < 0 for d in details
                ),
                "abs_error_worsened_states": sum(
                    d["abs_error_delta_k7_minus_k6"] > 0 for d in details
                ),
                "mean_support_overlap": sum(overlaps) / len(overlaps),
                "support_overlap_counts": {
                    str(k): sum(x == k for x in overlaps) for k in range(8)
                },
                "k7_contains_k6_count": sum(d["k7_contains_k6"] for d in details),
                "fast_error_improved_count": sum(
                    d["weighted_fast_error_k7"] <= d["weighted_fast_error_k6"] + 1e-15
                    for d in details
                ),
                "mean_fast_error_k6": sum(
                    d["weighted_fast_error_k6"] for d in details
                ) / len(details),
                "mean_fast_error_k7": sum(
                    d["weighted_fast_error_k7"] for d in details
                ) / len(details),
            }

            if key == "n8:b3":
                focus_rows = details

    focus_sorted = sorted(
        focus_rows,
        key=lambda d: d["sq_error_delta_k7_minus_k6"],
        reverse=True,
    )
    focus = {
        "n": len(focus_rows),
        "top_squared_error_regressions": focus_sorted[:12],
        "top_squared_error_improvements": list(reversed(focus_sorted[-12:])),
        "positive_sq_error_contribution_count": sum(
            d["sq_error_delta_k7_minus_k6"] > 0 for d in focus_rows
        ),
        "negative_sq_error_contribution_count": sum(
            d["sq_error_delta_k7_minus_k6"] < 0 for d in focus_rows
        ),
        "top5_positive_share_of_net_sq_error_change": None,
    }

    net = sum(d["sq_error_delta_k7_minus_k6"] for d in focus_rows)
    pos = [d["sq_error_delta_k7_minus_k6"] for d in focus_sorted if d["sq_error_delta_k7_minus_k6"] > 0]
    if net != 0:
        focus["top5_positive_share_of_net_sq_error_change"] = sum(pos[:5]) / net

    payload = {
        "status": "REPORTING_ONLY_SPENT_DIAGNOSTIC",
        "outcomes_read": False,
        "ei_basin026_outcomes_read": False,
        "cells": cells,
        "focus_n8_b3": focus,
    }
    OUT.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
