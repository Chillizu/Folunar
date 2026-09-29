#!/usr/bin/env python3
"""Reporting-only timing benchmark for EI-BASIN-031 calibration fastpath."""

from __future__ import annotations

import json
import statistics
import time

import numpy as np

import ei_basin022_adaptive_fast_quadrature_dev as e22
from folunar.calibration_fastpath import calibration_wash_fast_vector
from folunar.ei_geom002 import _cached_wash_vectors

SAMPLES = {
    "n6": (1800889064, 1800890064, 1800891064),
    "n8": (1700240826, 1700241826, 1700243826),
    "n10": (1900673310, 1900674310, 1900675310),
}


def _seed(regime: str, root: int, index: int) -> int:
    if regime == "n8":
        return e22.e18._calibration_seed(root, index)
    return e22.e19._calibration_seed(root, index, e22.e19._cfg(regime))


def _fastpath(regime: str, root: int, state):
    initial_f = np.asarray(state["selected"]["fast_mid"], dtype=float)
    return np.asarray([
        calibration_wash_fast_vector(
            initial_f,
            _cached_wash_vectors(_seed(regime, root, index)),
            _seed(regime, root, index),
        )
        for index in range(16)
    ])


def _baseline(regime: str, root: int, state):
    if regime == "n8":
        return np.asarray(e22.e18._calibration_fasts(state, root), dtype=float)
    return np.asarray(
        e22.e19._calibration_fasts(root, state, e22.e19._cfg(regime)),
        dtype=float,
    )


def main():
    rows = []
    for regime, roots in SAMPLES.items():
        for root in roots:
            state, _ = e22._restore_state_and_fasts(regime, root)

            t0 = time.perf_counter()
            baseline = _baseline(regime, root, state)
            t1 = time.perf_counter()
            fast = _fastpath(regime, root, state)
            t2 = time.perf_counter()

            if not np.array_equal(baseline, fast):
                raise AssertionError((regime, root, "fastpath mismatch"))

            rows.append({
                "regime": regime,
                "root": root,
                "baseline_seconds": t1 - t0,
                "fastpath_seconds": t2 - t1,
                "speedup": (t1 - t0) / (t2 - t1),
            })

    baseline = [r["baseline_seconds"] for r in rows]
    fast = [r["fastpath_seconds"] for r in rows]
    speed = [r["speedup"] for r in rows]
    summary = {
        "status": "REPORTING_ONLY_TIMING",
        "states": len(rows),
        "proposal_vectors": len(rows) * 16,
        "all_outputs_bitwise_equal": True,
        "baseline_seconds": {
            "mean": statistics.mean(baseline),
            "median": statistics.median(baseline),
        },
        "fastpath_seconds": {
            "mean": statistics.mean(fast),
            "median": statistics.median(fast),
        },
        "speedup": {
            "mean": statistics.mean(speed),
            "median": statistics.median(speed),
            "min": min(speed),
            "max": max(speed),
        },
        "rows": rows,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
