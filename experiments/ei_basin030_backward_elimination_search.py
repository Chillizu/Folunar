#!/usr/bin/env python3
"""EI-BASIN-030 outcome-independent backward-elimination k=8 search development."""

from __future__ import annotations

import argparse
import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23

REGIMES = ("n6", "n8", "n10")
WORKERS = 16
ROOT = Path("runs/ei-basin030-backward-elimination-search-v1")
CACHE = e22.CACHE

EXHAUSTIVE_METRICS = {
    "worst_coordinate_nrmse": 0.09998486302433728,
    "mean_coordinate_nrmse": 0.09664146760010252,
    "worst_probability_cell_rmse": 0.03149426989139483,
    "mean_probability_cell_rmse": 0.02452675638838783,
}

GATE = {
    "worst_coordinate_nrmse_max": 0.10358617672190355,
    "mean_coordinate_nrmse_max": 0.10038142084009227,
    "worst_probability_cell_rmse_max": 0.03228994290225535,
    "mean_probability_cell_rmse_max": 0.025404480749549048,
}

SEARCH_EVALUATIONS = sum(range(9, 17))
EXHAUSTIVE_COMBINATIONS = math.comb(16, 8)


def _backward_elimination_subset(fasts: np.ndarray):
    fasts = np.asarray(fasts, dtype=float)
    if fasts.ndim != 2 or fasts.shape[0] != 16:
        raise AssertionError(fasts.shape)

    target = np.mean(fasts, axis=0)
    active = tuple(range(16))
    trajectory = []
    evaluations = 0

    while len(active) > 8:
        candidates = []
        for dropped in active:
            child = tuple(index for index in active if index != dropped)
            mean = np.mean(fasts[list(child)], axis=0)
            residual = float(np.linalg.norm(mean - target))
            candidates.append((residual, child, int(dropped)))
            evaluations += 1

        best = min(candidates, key=lambda item: (item[0], item[1]))
        residual, child, dropped = best
        trajectory.append({
            "parent_size": len(active),
            "dropped": dropped,
            "child": list(child),
            "unweighted_residual": residual,
        })
        active = child

    if evaluations != SEARCH_EVALUATIONS:
        raise AssertionError((evaluations, SEARCH_EVALUATIONS))
    return active, trajectory, evaluations


def _candidate(fasts: np.ndarray):
    fasts = np.asarray(fasts, dtype=float)
    subset, trajectory, evaluations = _backward_elimination_subset(fasts)
    target = np.mean(fasts, axis=0)
    selected = fasts[list(subset)]
    weights, weighted_residual = e23._convex_weights(selected, target)
    final_unweighted_residual = float(
        np.linalg.norm(np.mean(selected, axis=0) - target)
    )
    return (
        subset,
        weights,
        final_unweighted_residual,
        float(weighted_residual),
        trajectory,
        evaluations,
    )


def _load_geometry_for_regime(regime: str):
    geometry = json.loads(CACHE.read_text())
    eligibility = e22._load_eligibility()
    return [
        (g, eligibility[regime][int(g["root"])])
        for g in geometry
        if g["regime"] == regime
    ]


def _fixed_logit(e):
    base = np.asarray([
        math.log(max(float(e["slow_separation"]), 1e-12)),
        float(e["discovery_step"]),
        float(e["owner_divergent_steps_before_selection"]),
    ], dtype=float)
    z = (base - e22.MODEL_MEANS[:3]) / e22.MODEL_SCALES[:3]
    return float(e22.MODEL_BETA[0] + z @ e22.MODEL_BETA[1:4])


def _prediction(fixed_logit: float, boundary: float):
    return float(e22._sigmoid(
        fixed_logit
        + e22.MODEL_BETA[4]
        * ((boundary - e22.MODEL_MEANS[3]) / e22.MODEL_SCALES[3])
    ))


def _prepare_one(job):
    g, e = job
    regime = g["regime"]
    root = int(g["root"])
    values = np.asarray(g["values"], dtype=float)
    if values.shape != (16,):
        raise AssertionError((regime, root, values.shape))

    _, fasts = e22._restore_state_and_fasts(regime, root)
    fasts = np.asarray(fasts, dtype=float)
    if fasts.shape[0] != 16:
        raise AssertionError((regime, root, fasts.shape))

    subset, weights, unweighted_residual, weighted_residual, trajectory, evaluations = (
        _candidate(fasts)
    )

    exhaustive_subset, _ = e22._adaptive_subset(fasts)
    b8be = float(weights @ values[list(subset)])
    b16 = float(np.mean(values))
    fixed_logit = _fixed_logit(e)

    return {
        "regime": regime,
        "block": int(g["block"]),
        "root": root,
        "subset": list(subset),
        "weights": weights.tolist(),
        "b8be": b8be,
        "b16": b16,
        "p8be": _prediction(fixed_logit, b8be),
        "p16": _prediction(fixed_logit, b16),
        "unweighted_fast_residual": unweighted_residual,
        "weighted_fast_residual": weighted_residual,
        "effective_sample_size": float(1.0 / np.sum(weights * weights)),
        "max_weight": float(np.max(weights)),
        "exhaustive_subset": list(exhaustive_subset),
        "support_overlap_exhaustive": len(set(subset) & set(exhaustive_subset)),
        "exact_support_match": tuple(subset) == tuple(exhaustive_subset),
        "search_evaluations": evaluations,
        "trajectory": trajectory,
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
        "status": "REGIME_BACKWARD_ELIMINATION_FROZEN",
        "regime": regime,
        "n": len(rows),
        "search_evaluations_per_state": SEARCH_EVALUATIONS,
        "output": str(out),
    }, indent=2, sort_keys=True))


def _coord_metrics(rows):
    per = {}
    scores = []
    for regime in REGIMES:
        rr = [r for r in rows if r["regime"] == regime]
        target = np.asarray([r["b16"] for r in rr], dtype=float)
        pred = np.asarray([r["b8be"] for r in rr], dtype=float)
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
            "spearman_b8be_b16": float(rho.statistic),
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
            rr = [
                r for r in rows
                if r["regime"] == regime and int(r["block"]) == block
            ]
            target = np.asarray([r["p16"] for r in rr], dtype=float)
            pred = np.asarray([r["p8be"] for r in rr], dtype=float)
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


def _support_summary(rows):
    ess = np.asarray([r["effective_sample_size"] for r in rows], dtype=float)
    wmax = np.asarray([r["max_weight"] for r in rows], dtype=float)
    ures = np.asarray([r["unweighted_fast_residual"] for r in rows], dtype=float)
    wres = np.asarray([r["weighted_fast_residual"] for r in rows], dtype=float)
    overlap = np.asarray([r["support_overlap_exhaustive"] for r in rows], dtype=float)
    subsets = {}
    counts = np.zeros(16, dtype=int)
    for r in rows:
        subset = tuple(r["subset"])
        subsets[subset] = subsets.get(subset, 0) + 1
        counts[list(subset)] += 1

    trajectory_by_size = {}
    for parent_size in range(16, 8, -1):
        vals = [
            step["unweighted_residual"]
            for row in rows
            for step in row["trajectory"]
            if int(step["parent_size"]) == parent_size
        ]
        trajectory_by_size[str(parent_size)] = {
            "mean_selected_child_residual": float(np.mean(vals)),
            "median_selected_child_residual": float(np.median(vals)),
        }

    return {
        "effective_sample_size": {
            "mean": float(np.mean(ess)),
            "median": float(np.median(ess)),
            "min": float(np.min(ess)),
        },
        "max_weight": {
            "mean": float(np.mean(wmax)),
            "q90": float(np.quantile(wmax, 0.9)),
            "max": float(np.max(wmax)),
        },
        "unweighted_fast_residual": {
            "mean": float(np.mean(ures)),
            "median": float(np.median(ures)),
        },
        "weighted_fast_residual": {
            "mean": float(np.mean(wres)),
            "median": float(np.median(wres)),
        },
        "support_overlap_exhaustive": {
            "mean": float(np.mean(overlap)),
            "median": float(np.median(overlap)),
            "exact_match_count": int(sum(bool(r["exact_support_match"]) for r in rows)),
        },
        "unique_subsets": len(subsets),
        "top_subset_count": max(subsets.values()),
        "context_inclusion_fraction": (counts / len(rows)).tolist(),
        "trajectory_by_parent_size": trajectory_by_size,
    }


def _finalize():
    rows = []
    population = {}
    for regime in REGIMES:
        rr = _read_jsonl(ROOT / f"rows_{regime}.jsonl")
        expected = {"n6": 172, "n8": 216, "n10": 203}[regime]
        if len(rr) != expected:
            raise AssertionError((regime, len(rr), expected))
        if any(int(r["search_evaluations"]) != SEARCH_EVALUATIONS for r in rr):
            raise AssertionError(("search evaluation drift", regime))
        population[regime] = expected
        rows.extend(rr)

    coordinate = _coord_metrics(rows)
    probability = _prob_metrics(rows)
    support = _support_summary(rows)

    checks = {
        "01_worst_coordinate_nrmse": (
            coordinate["worst_normalized_rmse"]
            <= GATE["worst_coordinate_nrmse_max"]
        ),
        "02_mean_coordinate_nrmse": (
            coordinate["mean_normalized_rmse"]
            <= GATE["mean_coordinate_nrmse_max"]
        ),
        "03_worst_probability_cell_rmse": (
            probability["worst_cell_rmse"]
            <= GATE["worst_probability_cell_rmse_max"]
        ),
        "04_mean_probability_cell_rmse": (
            probability["mean_cell_rmse"]
            <= GATE["mean_probability_cell_rmse_max"]
        ),
    }
    status = "GO-CANDIDATE" if all(checks.values()) else "DEVELOPMENT-NO-GO"

    summary = {
        "status": status,
        "outcomes_read": False,
        "ei_basin024_outcomes_read": False,
        "ei_basin026_outcomes_read": False,
        "selector_reads_boundary_values": False,
        "candidate": "backward-elimination-adaptive-weighted-k8",
        "proposal_count": 16,
        "boundary_evaluation_budget": 8,
        "search_evaluations_per_state": SEARCH_EVALUATIONS,
        "exhaustive_combinations": EXHAUSTIVE_COMBINATIONS,
        "search_ratio_vs_exhaustive": SEARCH_EVALUATIONS / EXHAUSTIVE_COMBINATIONS,
        "population": population,
        "gate_thresholds": GATE,
        "gate_checks": checks,
        "coordinate_metrics": coordinate,
        "probability_metrics": probability,
        "support_summary": support,
        "exhaustive_reference_metrics": EXHAUSTIVE_METRICS,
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

    compact = {
        "status": status,
        "search_evaluations_per_state": SEARCH_EVALUATIONS,
        "exhaustive_combinations": EXHAUSTIVE_COMBINATIONS,
        "search_ratio_vs_exhaustive": summary["search_ratio_vs_exhaustive"],
        "gate_thresholds": GATE,
        "gate_checks": checks,
        "coordinate": {
            "worst_normalized_rmse": coordinate["worst_normalized_rmse"],
            "mean_normalized_rmse": coordinate["mean_normalized_rmse"],
        },
        "probability": {
            "worst_cell_rmse": probability["worst_cell_rmse"],
            "mean_cell_rmse": probability["mean_cell_rmse"],
        },
        "support_overlap_exhaustive": support["support_overlap_exhaustive"],
        "weighted_fast_residual": support["weighted_fast_residual"],
    }
    print(json.dumps(compact, indent=2, sort_keys=True))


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
            raise SystemExit("--regime required unless --finalize")
        _run_regime(args.regime, args.workers)


if __name__ == "__main__":
    main()
