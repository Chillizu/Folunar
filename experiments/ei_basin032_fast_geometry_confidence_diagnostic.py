#!/usr/bin/env python3
"""Reporting-only fast-geometry confidence feasibility diagnostic.

Uses only EI-BASIN-025 k6 and EI-BASIN-023 k8 spent development rows.
No future outcome artifact is read.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

K6_ROOT = Path("runs/ei-basin025-adaptive-weighted-k6-dev-v1")
K8_PATH = Path("runs/ei-basin023-weighted-adaptive-quadrature-dev-v1.json")
OUT = Path("runs/ei-basin032-fast-geometry-confidence-diagnostic-v1.json")
REGIMES = ("n6", "n8", "n10")


def _load_rows():
    k6 = []
    for regime in REGIMES:
        path = K6_ROOT / f"rows_{regime}.jsonl"
        k6.extend(
            json.loads(x)
            for x in path.read_text().splitlines()
            if x.strip()
        )
    k8_doc = json.loads(K8_PATH.read_text())
    if k8_doc.get("outcomes_read") is not False:
        raise AssertionError("EI-BASIN-023 artifact not clean")
    k8 = {
        (row["regime"], int(row["root"])): row
        for row in k8_doc["rows"]
    }
    return k6, k8


def _features(k6row, k8row):
    s6 = tuple(int(x) for x in k6row["subset"])
    s8 = tuple(int(x) for x in k8row["subset"])
    w6 = np.zeros(16, dtype=float)
    w8 = np.zeros(16, dtype=float)
    for index, weight in zip(s6, k6row["weights"]):
        w6[index] = float(weight)
    for index, weight in zip(s8, k8row["weights"]):
        w8[index] = float(weight)
    overlap = len(set(s6) & set(s8))
    cosine = float((w6 @ w8) / (np.linalg.norm(w6) * np.linalg.norm(w8)))
    return {
        "weighted_fast_error": float(k6row["weighted_fast_error"]),
        "uniform_fast_error": float(k6row["uniform_fast_error"]),
        "effective_sample_size": float(k6row["effective_sample_size"]),
        "max_weight": float(k6row["max_weight"]),
        "support_overlap_k8": overlap,
        "k6_contained_in_k8": bool(set(s6).issubset(set(s8))),
        "weighted_fast_error_delta_vs_k8": float(
            k6row["weighted_fast_error"] - k8row["weighted_fast_mean_error"]
        ),
        "weighted_fast_error_ratio_vs_k8": float(
            k6row["weighted_fast_error"]
            / max(float(k8row["weighted_fast_mean_error"]), 1e-15)
        ),
        "uniform_fast_error_ratio_vs_k8": float(
            k6row["uniform_fast_error"]
            / max(float(k8row["uniform_fast_mean_error"]), 1e-15)
        ),
        "ess_delta_vs_k8": float(
            k6row["effective_sample_size"] - k8row["effective_sample_size"]
        ),
        "max_weight_delta_vs_k8": float(
            k6row["max_weight"] - k8row["weight_max"]
        ),
        "weight_l1_vs_k8": float(np.sum(np.abs(w6 - w8))),
        "weight_cosine_vs_k8": cosine,
    }


def main():
    k6, k8 = _load_rows()
    rows = []
    for a in k6:
        b = k8[(a["regime"], int(a["root"]))]
        row = {
            "regime": a["regime"],
            "block": int(a["block"]),
            "root": int(a["root"]),
            "abs_boundary_error": abs(float(a["b6w"]) - float(a["b16"])),
            "abs_probability_error": abs(float(a["p6w"]) - float(a["p16"])),
            **_features(a, b),
        }
        rows.append(row)

    feature_names = [
        "weighted_fast_error",
        "uniform_fast_error",
        "effective_sample_size",
        "max_weight",
        "support_overlap_k8",
        "k6_contained_in_k8",
        "weighted_fast_error_delta_vs_k8",
        "weighted_fast_error_ratio_vs_k8",
        "uniform_fast_error_ratio_vs_k8",
        "ess_delta_vs_k8",
        "max_weight_delta_vs_k8",
        "weight_l1_vs_k8",
        "weight_cosine_vs_k8",
    ]

    correlations = {}
    for target in ("abs_boundary_error", "abs_probability_error"):
        y = np.asarray([r[target] for r in rows], dtype=float)
        correlations[target] = {}
        for feature in feature_names:
            x = np.asarray([float(r[feature]) for r in rows], dtype=float)
            rho = spearmanr(x, y).statistic
            correlations[target][feature] = float(rho)

    contained = {}
    for flag in (False, True):
        rr = [r for r in rows if r["k6_contained_in_k8"] is flag]
        p = np.asarray([r["abs_probability_error"] for r in rr], dtype=float)
        b = np.asarray([r["abs_boundary_error"] for r in rr], dtype=float)
        contained[str(flag).lower()] = {
            "n": len(rr),
            "mean_abs_probability_error": float(np.mean(p)),
            "q90_abs_probability_error": float(np.quantile(p, 0.9)),
            "mean_abs_boundary_error": float(np.mean(b)),
        }

    best = {}
    for target, mapping in correlations.items():
        feature, rho = max(mapping.items(), key=lambda kv: abs(kv[1]))
        best[target] = {"feature": feature, "spearman": rho}

    output = {
        "status": "REPORTING_ONLY_NO_STRONG_SIGNAL",
        "outcomes_read": False,
        "ei_basin024_outcomes_read": False,
        "ei_basin026_outcomes_read": False,
        "population": len(rows),
        "best_single_feature": best,
        "correlations": correlations,
        "contained_support_summary": contained,
        "interpretation": (
            "basic runtime fast-geometry diagnostics do not provide a strong "
            "monotonic confidence signal for k6 reconstruction error"
        ),
    }
    OUT.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n")
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
