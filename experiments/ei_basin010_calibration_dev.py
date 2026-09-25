#!/usr/bin/env python3
"""Development-only fixed probabilistic calibration for EI-BASIN-010.

Fits exactly two binomial logistic models on spent EI-BASIN-008/009 states:
baseline = log(slow separation) + discovery step + divergence-history count
full     = baseline + log(q50)

No feature/model search is performed.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

SOURCES = (
    Path("runs/ei-basin008-naturalistic-heldout-v1/rows.jsonl"),
    Path("runs/ei-basin009-incremental-heldout-v1/rows.jsonl"),
)
TRIALS = 16
CLIP = 1e-12


def load_rows():
    rows = []
    for source_id, path in enumerate(SOURCES):
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            state = row.get("primary_state")
            if (
                state is None
                or row.get("primary_exclusion_reason") is not None
                or not state.get("primary_eligible")
            ):
                continue
            rows.append({
                "source": source_id,
                "root": row["root"],
                "block": row["block"],
                "slow_separation": float(state["slow_separation"]),
                "discovery_step": float(state["discovery_step"]),
                "divergence_count": float(
                    state["owner_divergent_steps_before_selection"]
                ),
                "q50": float(state["primary_X_q50"]),
                "count": int(state["future_reexpression_count"]),
            })
    return rows


def raw_features(rows, include_q50):
    cols = [
        np.log([r["slow_separation"] for r in rows]),
        np.asarray([r["discovery_step"] for r in rows], dtype=float),
        np.asarray([r["divergence_count"] for r in rows], dtype=float),
    ]
    names = ["log_slow_separation", "discovery_step", "divergence_count"]
    if include_q50:
        cols.append(np.log([r["q50"] for r in rows]))
        names.append("log_q50")
    return np.column_stack(cols), names


def fit_scaler(x):
    mean = np.mean(x, axis=0)
    scale = np.std(x, axis=0, ddof=0)
    if np.any(scale <= 1e-12):
        raise AssertionError("training feature has near-zero scale")
    return mean, scale


def apply_scaler(x, mean, scale):
    return (x - mean) / scale


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return out


def objective(beta, design, counts):
    logits = design @ beta
    # Stable binomial negative log likelihood up to count constants.
    return float(np.sum(
        TRIALS * np.logaddexp(0.0, logits)
        - counts * logits
    ))


def gradient(beta, design, counts):
    p = sigmoid(design @ beta)
    return design.T @ (TRIALS * p - counts)


def fit_model(xz, counts):
    design = np.column_stack([np.ones(len(xz)), xz])
    result = minimize(
        objective,
        np.zeros(design.shape[1], dtype=float),
        args=(design, counts),
        jac=gradient,
        method="BFGS",
        options={"gtol": 1e-10, "maxiter": 1000},
    )
    if not result.success and np.linalg.norm(result.jac) > 1e-7:
        raise RuntimeError(f"logistic fit failed: {result.message}")
    beta = np.asarray(result.x, dtype=float)
    return beta, design


def predict(beta, xz):
    design = np.column_stack([np.ones(len(xz)), xz])
    return sigmoid(design @ beta)


def log_loss(counts, p):
    p = np.clip(np.asarray(p, dtype=float), CLIP, 1.0 - CLIP)
    counts = np.asarray(counts, dtype=float)
    return float(np.mean(
        -(counts * np.log(p) + (TRIALS - counts) * np.log1p(-p)) / TRIALS
    ))


def brier_loss(counts, p):
    # Mean Bernoulli Brier score across the 16 rollout outcomes, using
    # aggregated counts.
    counts = np.asarray(counts, dtype=float)
    p = np.asarray(p, dtype=float)
    return float(np.mean(
        (counts / TRIALS) * (1.0 - p) ** 2
        + (1.0 - counts / TRIALS) * p ** 2
    ))


def calibration_bins(counts, p, bins=10):
    order = np.argsort(p, kind="mergesort")
    groups = np.array_split(order, bins)
    out = []
    for group in groups:
        if len(group) == 0:
            continue
        out.append({
            "n_states": int(len(group)),
            "mean_prediction": float(np.mean(p[group])),
            "observed_rate": float(np.sum(counts[group]) / (TRIALS * len(group))),
        })
    return out


def main():
    rows = load_rows()
    counts = np.asarray([r["count"] for r in rows], dtype=float)

    xb, baseline_names = raw_features(rows, include_q50=False)
    xf, full_names = raw_features(rows, include_q50=True)

    # Freeze a separate training scaler for each model. The shared first three
    # columns are numerically identical because both use the same training rows.
    mb, sb = fit_scaler(xb)
    mf, sf = fit_scaler(xf)
    if not np.allclose(mb, mf[:3]) or not np.allclose(sb, sf[:3]):
        raise AssertionError("shared feature scalers disagree")

    xbz = apply_scaler(xb, mb, sb)
    xfz = apply_scaler(xf, mf, sf)

    beta_b, design_b = fit_model(xbz, counts)
    beta_f, design_f = fit_model(xfz, counts)

    pb = predict(beta_b, xbz)
    pf = predict(beta_f, xfz)

    artifact = {
        "training_sources": [str(path) for path in SOURCES],
        "training_states": len(rows),
        "trials_per_state": TRIALS,
        "feature_transform": {
            "slow_separation": "natural_log",
            "discovery_step": "identity",
            "divergence_count": "identity",
            "q50": "natural_log",
            "standardization": "training_population_mean_and_population_sd",
        },
        "baseline": {
            "feature_names": baseline_names,
            "means": mb.tolist(),
            "scales": sb.tolist(),
            "coefficients": beta_b.tolist(),
            "train_log_loss": log_loss(counts, pb),
            "train_brier": brier_loss(counts, pb),
        },
        "full": {
            "feature_names": full_names,
            "means": mf.tolist(),
            "scales": sf.tolist(),
            "coefficients": beta_f.tolist(),
            "train_log_loss": log_loss(counts, pf),
            "train_brier": brier_loss(counts, pf),
        },
        "training_descriptive": {
            "observed_rate": float(np.sum(counts) / (TRIALS * len(rows))),
            "baseline_prediction_range": [float(np.min(pb)), float(np.max(pb))],
            "full_prediction_range": [float(np.min(pf)), float(np.max(pf))],
            "baseline_calibration_bins": calibration_bins(counts, pb),
            "full_calibration_bins": calibration_bins(counts, pf),
        },
    }

    print(json.dumps(artifact, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
