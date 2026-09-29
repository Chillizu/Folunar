#!/usr/bin/env python3
"""EI-BASIN-028 outcome-independent nested k8-prune weighted k=7 development."""

from __future__ import annotations

import argparse
import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import spearmanr

import ei_basin022_adaptive_fast_quadrature_dev as e22

K = 7
REGIMES = ("n6", "n8", "n10")
WORKERS = 20

CACHE = e22.CACHE
ROOT = Path("runs/ei-basin028-nested-k8-prune-k7-dev-v1")
DIRECT_K7 = Path("runs/ei-basin027-adaptive-weighted-k7-dev-v1/summary.json")
K8_DEV = Path("runs/ei-basin023-weighted-adaptive-quadrature-dev-v1.json")

GATE = {
    "worst_coordinate_nrmse_max": 0.132273,
    "mean_coordinate_nrmse_max": 0.127659,
    "worst_probability_cell_rmse_max": 0.038396,
    "mean_probability_cell_rmse_max": 0.029142,
}


def _convex_weights_k7(selected_fasts: np.ndarray, target: np.ndarray):
    selected_fasts = np.asarray(selected_fasts, dtype=float)
    target = np.asarray(target, dtype=float)
    if selected_fasts.shape[0] != K:
        raise AssertionError(selected_fasts.shape)

    a = selected_fasts.T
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
        options={"ftol": 1e-14, "maxiter": 300, "disp": False},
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


def _nested_k7_from_k8(fasts: np.ndarray):
    fasts = np.asarray(fasts, dtype=float)
    if fasts.shape[0] != 16:
        raise AssertionError(fasts.shape)

    parent8, parent_uniform_error = e22._adaptive_subset(fasts)
    parent8 = tuple(int(x) for x in parent8)
    target = np.mean(fasts, axis=0)

    candidates = []
    for dropped in parent8:
        child = tuple(x for x in parent8 if x != dropped)
        weights, residual = _convex_weights_k7(fasts[list(child)], target)
        candidates.append((residual, child, int(dropped), weights))

    best = min(candidates, key=lambda item: (item[0], item[1]))
    residual, child, dropped, weights = best
    if len(child) != 7 or not set(child).issubset(set(parent8)):
        raise AssertionError((parent8, child))
    return parent8, child, dropped, weights, float(residual), float(parent_uniform_error)


def _load_geometry_for_regime(regime: str):
    geometry = json.loads(CACHE.read_text())
    eligibility = e22._load_eligibility()
    return [
        (g, eligibility[regime][int(g["root"])])
        for g in geometry
        if g["regime"] == regime
    ]


def _prepare_one(job):
    g, e = job
    regime = g["regime"]
    root = int(g["root"])
    values = np.asarray(g["values"], dtype=float)
    if values.shape != (16,):
        raise AssertionError((regime, root, values.shape))

    _, fasts = e22._restore_state_and_fasts(regime, root)
    parent8, child7, dropped, weights, weighted_fast_error, parent_uniform_error = (
        _nested_k7_from_k8(fasts)
    )

    b7n = float(weights @ values[list(child7)])
    b16 = float(np.mean(values))

    base = np.asarray([
        math.log(max(float(e["slow_separation"]), 1e-12)),
        float(e["discovery_step"]),
        float(e["owner_divergent_steps_before_selection"]),
    ], dtype=float)
    z = (base - e22.MODEL_MEANS[:3]) / e22.MODEL_SCALES[:3]
    fixed_logit = float(e22.MODEL_BETA[0] + z @ e22.MODEL_BETA[1:4])

    p7n = float(e22._sigmoid(
        fixed_logit
        + e22.MODEL_BETA[4]
        * ((b7n - e22.MODEL_MEANS[3]) / e22.MODEL_SCALES[3])
    ))
    p16 = float(e22._sigmoid(
        fixed_logit
        + e22.MODEL_BETA[4]
        * ((b16 - e22.MODEL_MEANS[3]) / e22.MODEL_SCALES[3])
    ))

    return {
        "regime": regime,
        "block": int(g["block"]),
        "root": root,
        "parent8_subset": list(parent8),
        "subset": list(child7),
        "dropped_parent_context": dropped,
        "weights": weights.tolist(),
        "parent8_uniform_fast_error": parent_uniform_error,
        "weighted_fast_error": weighted_fast_error,
        "effective_sample_size": float(1.0 / np.sum(weights * weights)),
        "max_weight": float(np.max(weights)),
        "b7n": b7n,
        "b16": b16,
        "p7n": p7n,
        "p16": p16,
    }


def _write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as h:
        for row in rows:
            h.write(json.dumps(row, sort_keys=True) + "\n")


def _read_jsonl(path: Path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def _run_regime(regime: str, workers: int):
    if regime not in REGIMES:
        raise ValueError(regime)
    out = ROOT / f"rows_{regime}.jsonl"
    if out.exists():
        raise FileExistsError(out)
    jobs = _load_geometry_for_regime(regime)
    with get_context("fork").Pool(workers) as pool:
        rows = pool.map(_prepare_one, jobs)
    _write_jsonl(out, rows)
    print(json.dumps({
        "status": "REGIME_GEOMETRY_FROZEN",
        "regime": regime,
        "n": len(rows),
        "output": str(out),
    }, indent=2, sort_keys=True))


def _coord_metrics(rows):
    per = {}
    scores = []
    for regime in REGIMES:
        rr = [r for r in rows if r["regime"] == regime]
        target = np.asarray([r["b16"] for r in rr], dtype=float)
        pred = np.asarray([r["b7n"] for r in rr], dtype=float)
        err = pred - target
        sd = float(np.std(target))
        rmse = float(np.sqrt(np.mean(err * err)))
        rho = spearmanr(pred, target)
        per[regime] = {
            "n": len(rr),
            "rmse": rmse,
            "normalized_rmse": rmse / sd,
            "mae": float(np.mean(np.abs(err))),
            "bias": float(np.mean(err)),
            "target_sd": sd,
            "spearman_b7n_b16": float(rho.statistic),
        }
        scores.append(rmse / sd)
    return {
        "per_regime": per,
        "worst_normalized_rmse": float(max(scores)),
        "mean_normalized_rmse": float(np.mean(scores)),
    }


def _prob_metrics(rows):
    per = {}
    scores = []
    for regime in REGIMES:
        for block in range(4):
            rr = [r for r in rows if r["regime"] == regime and r["block"] == block]
            target = np.asarray([r["p16"] for r in rr], dtype=float)
            pred = np.asarray([r["p7n"] for r in rr], dtype=float)
            err = pred - target
            rmse = float(np.sqrt(np.mean(err * err)))
            per[f"{regime}:b{block}"] = {
                "n": len(rr),
                "rmse": rmse,
                "mae": float(np.mean(np.abs(err))),
                "bias": float(np.mean(err)),
            }
            scores.append(rmse)
    return {
        "per_cell": per,
        "worst_cell_rmse": float(max(scores)),
        "mean_cell_rmse": float(np.mean(scores)),
    }


def _weight_summary(rows):
    ess = np.asarray([r["effective_sample_size"] for r in rows], dtype=float)
    wmax = np.asarray([r["max_weight"] for r in rows], dtype=float)
    we = np.asarray([r["weighted_fast_error"] for r in rows], dtype=float)
    drops = np.zeros(16, dtype=int)
    children = {}
    for r in rows:
        drops[int(r["dropped_parent_context"])] += 1
        s = tuple(r["subset"])
        children[s] = children.get(s, 0) + 1
    return {
        "effective_sample_size": {
            "mean": float(np.mean(ess)),
            "median": float(np.median(ess)),
            "q10": float(np.quantile(ess, 0.1)),
            "min": float(np.min(ess)),
        },
        "max_weight": {
            "mean": float(np.mean(wmax)),
            "median": float(np.median(wmax)),
            "q90": float(np.quantile(wmax, 0.9)),
            "max": float(np.max(wmax)),
        },
        "weighted_fast_error": {
            "mean": float(np.mean(we)),
            "median": float(np.median(we)),
        },
        "unique_children": len(children),
        "top_child_count": max(children.values()),
        "dropped_context_fraction": (drops / len(rows)).tolist(),
    }


def _finalize():
    rows = []
    population = {}
    for regime in REGIMES:
        rr = _read_jsonl(ROOT / f"rows_{regime}.jsonl")
        expected = {"n6": 172, "n8": 216, "n10": 203}[regime]
        if len(rr) != expected:
            raise AssertionError((regime, len(rr), expected))
        if any(r["regime"] != regime for r in rr):
            raise AssertionError(f"regime mismatch: {regime}")
        for r in rr:
            if not set(r["subset"]).issubset(set(r["parent8_subset"])):
                raise AssertionError(("non-nested", regime, r["root"]))
            if len(r["subset"]) != 7 or len(r["parent8_subset"]) != 8:
                raise AssertionError(("bad support size", regime, r["root"]))
        population[regime] = len(rr)
        rows.extend(rr)

    coordinate = _coord_metrics(rows)
    probability = _prob_metrics(rows)
    weights = _weight_summary(rows)
    checks = {
        "01_worst_coordinate_nrmse": (
            coordinate["worst_normalized_rmse"] <= GATE["worst_coordinate_nrmse_max"]
        ),
        "02_mean_coordinate_nrmse": (
            coordinate["mean_normalized_rmse"] <= GATE["mean_coordinate_nrmse_max"]
        ),
        "03_worst_probability_cell_rmse": (
            probability["worst_cell_rmse"] <= GATE["worst_probability_cell_rmse_max"]
        ),
        "04_mean_probability_cell_rmse": (
            probability["mean_cell_rmse"] <= GATE["mean_probability_cell_rmse_max"]
        ),
    }
    status = "GO-CANDIDATE" if all(checks.values()) else "DEVELOPMENT-NO-GO"

    direct = json.loads(DIRECT_K7.read_text()) if DIRECT_K7.exists() else None
    k8 = json.loads(K8_DEV.read_text()) if K8_DEV.exists() else None

    summary = {
        "status": status,
        "outcomes_read": False,
        "ei_basin024_outcomes_read": False,
        "ei_basin026_outcomes_read": False,
        "candidate": "nested-k8-prune-k7",
        "k": 7,
        "proposal_count": 16,
        "boundary_evaluation_budget": 7,
        "population": population,
        "gate_thresholds": GATE,
        "gate_checks": checks,
        "coordinate_metrics": coordinate,
        "probability_metrics": probability,
        "weight_summary": weights,
        "direct_k7_reference": (
            {
                "coordinate_metrics": direct["coordinate_metrics"],
                "probability_metrics": direct["probability_metrics"],
            }
            if direct else None
        ),
        "k8_weighted_reference": (
            {
                "coordinate_metrics": k8["coordinate_metrics"]["adaptive_weighted8"],
                "probability_metrics": k8["probability_reconstruction_metrics"]["adaptive_weighted8"],
            }
            if k8 else None
        ),
    }
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (ROOT / "rows.json").write_text(
        json.dumps(rows, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--regime", choices=REGIMES)
    parser.add_argument("--finalize", action="store_true")
    parser.add_argument("--workers", type=int, default=WORKERS)
    args = parser.parse_args()
    if args.finalize:
        if args.regime is not None:
            raise SystemExit("--regime and --finalize are mutually exclusive")
        _finalize()
    else:
        if args.regime is None:
            raise SystemExit("--regime is required unless --finalize")
        _run_regime(args.regime, args.workers)


if __name__ == "__main__":
    main()
