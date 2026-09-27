#!/usr/bin/env python3
"""EI-BASIN-023 spent geometry-only weighted adaptive quadrature development.

This development is outcome-independent.

It inherits the frozen EI-BASIN-022 state-adaptive eight-context selector and
changes only aggregation. For the already-selected eight calibration-fast
contexts, choose nonnegative weights summing to one that make their weighted
fast barycenter as close as possible to the full sixteen-context fast
barycenter. Apply the same weights to the eight owner-boundary values.

No future outcome is read or used.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

import ei_basin022_adaptive_fast_quadrature_dev as e22

CACHE = e22.CACHE
DEV022 = Path("runs/ei-basin022-adaptive-fast-quadrature-dev-v1.json")
OUT = Path("runs/ei-basin023-weighted-adaptive-quadrature-dev-v1.json")
REGIMES = e22.REGIMES
K = e22.K
WORKERS = 8


def _convex_weights(selected_fasts: np.ndarray, target: np.ndarray):
    a = np.asarray(selected_fasts, dtype=float).T
    target = np.asarray(target, dtype=float)
    x0 = np.full(K, 1.0 / K, dtype=float)

    def objective(w):
        r = a @ w - target
        return float(r @ r)

    def jac(w):
        r = a @ w - target
        return 2.0 * (a.T @ r)

    res = minimize(
        objective,
        x0,
        jac=jac,
        method="SLSQP",
        bounds=[(0.0, 1.0)] * K,
        constraints=[{
            "type": "eq",
            "fun": lambda w: float(np.sum(w) - 1.0),
            "jac": lambda w: np.ones(K, dtype=float),
        }],
        options={
            "ftol": 1e-14,
            "maxiter": 300,
            "disp": False,
        },
    )
    if not res.success:
        raise AssertionError(f"weight solver failed: {res.message}")

    w = np.asarray(res.x, dtype=float)
    if abs(float(np.sum(w)) - 1.0) > 1e-9:
        raise AssertionError("weight sum drift")
    if float(np.min(w)) < -1e-10:
        raise AssertionError("negative convex weight")
    w = np.clip(w, 0.0, 1.0)
    w /= np.sum(w)

    residual = float(np.linalg.norm(a @ w - target))
    return w, residual


def _prepare_one(job):
    g, e, expected_subset = job
    regime = g["regime"]
    root = int(g["root"])
    values = np.asarray(g["values"], dtype=float)

    _, fasts = e22._restore_state_and_fasts(regime, root)
    subset, uniform_fast_error = e22._adaptive_subset(fasts)
    if list(subset) != list(expected_subset):
        raise AssertionError((regime, root, "EI-BASIN-022 subset mismatch"))

    selected = fasts[list(subset)]
    target = np.mean(fasts, axis=0)
    weights, weighted_fast_error = _convex_weights(selected, target)

    uniform_b8 = float(np.mean(values[list(subset)]))
    weighted_b8 = float(weights @ values[list(subset)])
    b16 = float(np.mean(values))

    base = np.asarray([
        math.log(max(float(e["slow_separation"]), 1e-12)),
        float(e["discovery_step"]),
        float(e["owner_divergent_steps_before_selection"]),
    ], dtype=float)
    z = (base - e22.MODEL_MEANS[:3]) / e22.MODEL_SCALES[:3]
    fixed_logit = float(e22.MODEL_BETA[0] + z @ e22.MODEL_BETA[1:4])

    estimators = {
        "adaptive_uniform8": uniform_b8,
        "adaptive_weighted8": weighted_b8,
        "b16": b16,
    }
    predictions = {
        name: float(e22._sigmoid(
            fixed_logit
            + e22.MODEL_BETA[4]
            * ((value - e22.MODEL_MEANS[3]) / e22.MODEL_SCALES[3])
        ))
        for name, value in estimators.items()
    }

    return {
        "regime": regime,
        "block": int(g["block"]),
        "root": root,
        "subset": list(subset),
        "weights": weights.tolist(),
        "uniform_fast_mean_error": uniform_fast_error,
        "weighted_fast_mean_error": weighted_fast_error,
        "weight_max": float(np.max(weights)),
        "weight_min": float(np.min(weights)),
        "effective_sample_size": float(1.0 / np.sum(weights * weights)),
        "estimators": estimators,
        "predictions": predictions,
    }


def _load_jobs():
    geometry = json.loads(CACHE.read_text())
    eligibility = e22._load_eligibility()
    dev = json.loads(DEV022.read_text())
    if dev.get("outcomes_read") is not False:
        raise AssertionError("EI-BASIN-022 development artifact not clean")
    subsets = {
        (r["regime"], int(r["root"])): r["adaptive_subset"]
        for r in dev["rows"]
    }
    return [
        (
            g,
            eligibility[g["regime"]][int(g["root"])],
            subsets[(g["regime"], int(g["root"]))],
        )
        for g in geometry
    ]


def _coord_metrics(rows, name):
    out = {}
    scores = []
    for regime in REGIMES:
        rr = [r for r in rows if r["regime"] == regime]
        target = np.asarray([r["estimators"]["b16"] for r in rr], dtype=float)
        pred = np.asarray([r["estimators"][name] for r in rr], dtype=float)
        err = pred - target
        sd = float(np.std(target))
        rmse = float(np.sqrt(np.mean(err * err)))
        out[regime] = {
            "n": len(rr),
            "rmse": rmse,
            "normalized_rmse": rmse / sd,
            "mae": float(np.mean(np.abs(err))),
            "bias": float(np.mean(err)),
            "target_sd": sd,
        }
        scores.append(rmse / sd)
    return {
        "per_regime": out,
        "worst_normalized_rmse": float(max(scores)),
        "mean_normalized_rmse": float(np.mean(scores)),
    }


def _prob_metrics(rows, name):
    cells = {}
    scores = []
    for regime in REGIMES:
        for block in range(4):
            rr = [
                r for r in rows
                if r["regime"] == regime and r["block"] == block
            ]
            target = np.asarray([r["predictions"]["b16"] for r in rr], dtype=float)
            pred = np.asarray([r["predictions"][name] for r in rr], dtype=float)
            err = pred - target
            rmse = float(np.sqrt(np.mean(err * err)))
            cells[f"{regime}:b{block}"] = {
                "n": len(rr),
                "rmse": rmse,
                "mae": float(np.mean(np.abs(err))),
                "bias": float(np.mean(err)),
            }
            scores.append(rmse)
    return {
        "per_cell": cells,
        "worst_cell_rmse": float(max(scores)),
        "mean_cell_rmse": float(np.mean(scores)),
    }


def _weight_summary(rows):
    eff = np.asarray([r["effective_sample_size"] for r in rows], dtype=float)
    wmax = np.asarray([r["weight_max"] for r in rows], dtype=float)
    ue = np.asarray([r["uniform_fast_mean_error"] for r in rows], dtype=float)
    we = np.asarray([r["weighted_fast_mean_error"] for r in rows], dtype=float)
    return {
        "effective_sample_size": {
            "mean": float(np.mean(eff)),
            "median": float(np.median(eff)),
            "q10": float(np.quantile(eff, 0.1)),
            "min": float(np.min(eff)),
        },
        "max_weight": {
            "mean": float(np.mean(wmax)),
            "median": float(np.median(wmax)),
            "q90": float(np.quantile(wmax, 0.9)),
            "max": float(np.max(wmax)),
        },
        "fast_barycenter_error": {
            "uniform_mean": float(np.mean(ue)),
            "weighted_mean": float(np.mean(we)),
            "uniform_median": float(np.median(ue)),
            "weighted_median": float(np.median(we)),
            "mean_ratio_weighted_over_uniform": float(np.mean(we / np.maximum(ue, 1e-15))),
        },
    }


def main():
    jobs = _load_jobs()
    with get_context("fork").Pool(WORKERS) as pool:
        rows = pool.map(_prepare_one, jobs)

    names = ("adaptive_uniform8", "adaptive_weighted8")
    output = {
        "status": "SPENT_GEOMETRY_ONLY_DEVELOPMENT",
        "outcomes_read": False,
        "inherits_selector_from": "EI-BASIN-022 / commit 7744203",
        "selector_refit": False,
        "weight_rule": (
            "nonnegative weights summing to one minimizing Euclidean distance "
            "between selected-eight weighted fast barycenter and full-sixteen "
            "fast barycenter"
        ),
        "hyperparameters_tuned": False,
        "boundary_evaluation_budget": 8,
        "proposal_count": 16,
        "coordinate_metrics": {
            name: _coord_metrics(rows, name)
            for name in names
        },
        "probability_reconstruction_metrics": {
            name: _prob_metrics(rows, name)
            for name in names
        },
        "weight_summary": _weight_summary(rows),
        "rows": rows,
    }
    OUT.write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": output["status"],
        "coordinate_metrics": output["coordinate_metrics"],
        "probability_reconstruction_metrics": output["probability_reconstruction_metrics"],
        "weight_summary": output["weight_summary"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
