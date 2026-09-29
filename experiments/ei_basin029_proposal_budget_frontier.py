#!/usr/bin/env python3
"""EI-BASIN-029 outcome-independent adaptive weighted k=8 proposal-budget development.

Candidate runtime at budget M may use only calibration-fast proposals 0..M-1.
Full-16 fast/boundary information is used only by the spent-development
evaluator.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23

REGIMES = ("n6", "n8", "n10")
BUDGETS = tuple(range(8, 17))
CANDIDATE_BUDGETS = tuple(range(8, 16))
WORKERS = 16

CACHE = e22.CACHE
ROOT = Path("runs/ei-basin029-proposal-budget-frontier-v1")

FULL16_METRICS = {
    "worst_coordinate_nrmse": 0.09998486302433728,
    "mean_coordinate_nrmse": 0.09664146760010252,
    "worst_probability_cell_rmse": 0.03149426989139483,
    "mean_probability_cell_rmse": 0.02452675638838783,
}

GATE = {
    "worst_coordinate_nrmse_max": 0.10898814726825296,
    "mean_coordinate_nrmse_max": 0.10599135070007688,
    "worst_probability_cell_rmse_max": 0.033483452418546125,
    "mean_probability_cell_rmse_max": 0.02672106729129087,
}

COMBOS = {}
MASKS = {}
for m in BUDGETS:
    combos = np.asarray(list(itertools.combinations(range(m), 8)), dtype=np.int16)
    masks = np.zeros((len(combos), m), dtype=float)
    for row, combo in enumerate(combos):
        masks[row, combo] = 1.0 / 8.0
    COMBOS[m] = combos
    MASKS[m] = masks


def _candidate_from_prefix(prefix_fasts: np.ndarray):
    """Return weighted adaptive k8 candidate using only the supplied prefix."""
    fasts = np.asarray(prefix_fasts, dtype=float)
    m = int(fasts.shape[0])
    if m not in BUDGETS:
        raise AssertionError(("unsupported proposal budget", m))
    if fasts.ndim != 2:
        raise AssertionError(fasts.shape)

    target = np.mean(fasts, axis=0)
    means = MASKS[m] @ fasts
    d2 = np.sum((means - target) ** 2, axis=1)
    best = int(np.argmin(d2))
    subset = tuple(int(x) for x in COMBOS[m][best])
    uniform_residual = float(math.sqrt(d2[best]))

    selected = fasts[list(subset)]
    weights, weighted_residual = e23._convex_weights(selected, target)
    return subset, weights, uniform_residual, float(weighted_residual)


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

    _, full_fasts = e22._restore_state_and_fasts(regime, root)
    full_fasts = np.asarray(full_fasts, dtype=float)
    if full_fasts.shape[0] != 16:
        raise AssertionError((regime, root, full_fasts.shape))

    full_target = np.mean(full_fasts, axis=0)
    b16 = float(np.mean(values))
    fixed_logit = _fixed_logit(e)
    p16 = _prediction(fixed_logit, b16)

    full_subset, full_weights, _, _ = _candidate_from_prefix(full_fasts)
    rows = []
    for m in BUDGETS:
        prefix = full_fasts[:m]
        subset, weights, uniform_residual, weighted_residual = _candidate_from_prefix(prefix)
        if any(index >= m for index in subset):
            raise AssertionError(("suffix leak", regime, root, m, subset))

        b8w = float(weights @ values[list(subset)])
        p8w = _prediction(fixed_logit, b8w)
        target_m = np.mean(prefix, axis=0)

        rows.append({
            "regime": regime,
            "block": int(g["block"]),
            "root": root,
            "proposal_budget": m,
            "subset": list(subset),
            "weights": weights.tolist(),
            "b8w": b8w,
            "b16": b16,
            "p8w": p8w,
            "p16": p16,
            "uniform_fast_residual_to_m_target": uniform_residual,
            "weighted_fast_residual_to_m_target": weighted_residual,
            "m_target_drift_to_full16": float(np.linalg.norm(target_m - full_target)),
            "effective_sample_size": float(1.0 / np.sum(weights * weights)),
            "max_weight": float(np.max(weights)),
            "full16_subset": list(full_subset),
            "support_overlap_full16": len(set(subset) & set(full_subset)),
        })
    return rows


def _write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as h:
        for row in rows:
            h.write(json.dumps(row, sort_keys=True) + "\n")


def _read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _run_regime(regime: str, workers: int):
    if regime not in REGIMES:
        raise ValueError(regime)
    out = ROOT / f"rows_{regime}.jsonl"
    if out.exists():
        raise FileExistsError(out)

    jobs = _load_geometry_for_regime(regime)
    with get_context("fork").Pool(workers) as pool:
        nested = pool.map(_prepare_one, jobs)
    rows = [row for group in nested for row in group]
    _write_jsonl(out, rows)

    counts = {
        str(m): sum(int(r["proposal_budget"]) == m for r in rows)
        for m in BUDGETS
    }
    print(json.dumps({
        "status": "REGIME_PROPOSAL_FRONTIER_FROZEN",
        "regime": regime,
        "states": len(jobs),
        "rows": len(rows),
        "budget_counts": counts,
        "output": str(out),
    }, indent=2, sort_keys=True))


def _coord_metrics(rows, m: int):
    per = {}
    nrmse = []
    for regime in REGIMES:
        rr = [
            r for r in rows
            if r["regime"] == regime and int(r["proposal_budget"]) == m
        ]
        target = np.asarray([r["b16"] for r in rr], dtype=float)
        pred = np.asarray([r["b8w"] for r in rr], dtype=float)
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
            "spearman_b8w_b16": float(rho.statistic),
        }
        nrmse.append(rmse / sd)
    return {
        "per_regime": per,
        "worst_normalized_rmse": float(max(nrmse)),
        "mean_normalized_rmse": float(np.mean(nrmse)),
    }


def _prob_metrics(rows, m: int):
    per = {}
    scores = []
    for regime in REGIMES:
        for block in range(4):
            rr = [
                r for r in rows
                if r["regime"] == regime
                and int(r["block"]) == block
                and int(r["proposal_budget"]) == m
            ]
            target = np.asarray([r["p16"] for r in rr], dtype=float)
            pred = np.asarray([r["p8w"] for r in rr], dtype=float)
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


def _support_summary(rows, m: int):
    rr = [r for r in rows if int(r["proposal_budget"]) == m]
    ess = np.asarray([r["effective_sample_size"] for r in rr], dtype=float)
    wmax = np.asarray([r["max_weight"] for r in rr], dtype=float)
    wr = np.asarray([r["weighted_fast_residual_to_m_target"] for r in rr], dtype=float)
    drift = np.asarray([r["m_target_drift_to_full16"] for r in rr], dtype=float)
    overlap = np.asarray([r["support_overlap_full16"] for r in rr], dtype=float)
    subsets = {}
    counts = np.zeros(16, dtype=int)
    for r in rr:
        subset = tuple(int(x) for x in r["subset"])
        subsets[subset] = subsets.get(subset, 0) + 1
        counts[list(subset)] += 1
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
        "weighted_fast_residual": {
            "mean": float(np.mean(wr)),
            "median": float(np.median(wr)),
        },
        "m_target_drift_to_full16": {
            "mean": float(np.mean(drift)),
            "median": float(np.median(drift)),
            "q90": float(np.quantile(drift, 0.9)),
        },
        "support_overlap_full16": {
            "mean": float(np.mean(overlap)),
            "median": float(np.median(overlap)),
            "exact_match_count": int(np.sum(overlap == 8)),
        },
        "unique_subsets": len(subsets),
        "top_subset_count": max(subsets.values()),
        "context_inclusion_fraction": (counts / len(rr)).tolist(),
    }


def _gate_checks(coordinate, probability):
    return {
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


def _finalize():
    rows = []
    state_counts = {}
    for regime in REGIMES:
        rr = _read_jsonl(ROOT / f"rows_{regime}.jsonl")
        expected_states = {"n6": 172, "n8": 216, "n10": 203}[regime]
        expected_rows = expected_states * len(BUDGETS)
        if len(rr) != expected_rows:
            raise AssertionError((regime, len(rr), expected_rows))
        for m in BUDGETS:
            n = sum(int(r["proposal_budget"]) == m for r in rr)
            if n != expected_states:
                raise AssertionError((regime, m, n, expected_states))
        state_counts[regime] = expected_states
        rows.extend(rr)

    results = {}
    for m in BUDGETS:
        coordinate = _coord_metrics(rows, m)
        probability = _prob_metrics(rows, m)
        support = _support_summary(rows, m)
        checks = _gate_checks(coordinate, probability) if m < 16 else None
        results[str(m)] = {
            "proposal_budget": m,
            "proposal_ratio_vs_16": m / 16.0,
            "support_search_combinations": int(len(COMBOS[m])),
            "support_search_ratio_vs_16": len(COMBOS[m]) / len(COMBOS[16]),
            "coordinate_metrics": coordinate,
            "probability_metrics": probability,
            "support_summary": support,
            "gate_checks": checks,
            "passes_gate": bool(all(checks.values())) if checks is not None else None,
        }

    m16 = results["16"]
    observed16 = {
        "worst_coordinate_nrmse": m16["coordinate_metrics"]["worst_normalized_rmse"],
        "mean_coordinate_nrmse": m16["coordinate_metrics"]["mean_normalized_rmse"],
        "worst_probability_cell_rmse": m16["probability_metrics"]["worst_cell_rmse"],
        "mean_probability_cell_rmse": m16["probability_metrics"]["mean_cell_rmse"],
    }
    integrity_delta = {
        key: observed16[key] - FULL16_METRICS[key]
        for key in FULL16_METRICS
    }
    integrity_pass = all(abs(delta) <= 1e-12 for delta in integrity_delta.values())
    if not integrity_pass:
        raise AssertionError(("M16 baseline mismatch", integrity_delta))

    passing = [m for m in CANDIDATE_BUDGETS if results[str(m)]["passes_gate"]]
    frontier = min(passing) if passing else None
    status = "GO-CANDIDATE" if frontier is not None else "DEVELOPMENT-NO-GO"

    summary = {
        "status": status,
        "outcomes_read": False,
        "ei_basin024_outcomes_read": False,
        "ei_basin026_outcomes_read": False,
        "candidate_runtime_reads_suffix_proposals": False,
        "candidate_family": "prefix-M adaptive weighted k8",
        "proposal_budgets": list(CANDIDATE_BUDGETS),
        "integrity_baseline_budget": 16,
        "boundary_evaluation_budget": 8,
        "population": state_counts,
        "gate_thresholds": GATE,
        "full16_reference_metrics": FULL16_METRICS,
        "full16_integrity": {
            "passed": integrity_pass,
            "observed": observed16,
            "delta": integrity_delta,
        },
        "frontier_budget": frontier,
        "passing_budgets": passing,
        "results": results,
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
        "frontier_budget": frontier,
        "passing_budgets": passing,
        "full16_integrity": summary["full16_integrity"],
        "gate_thresholds": GATE,
        "budgets": {
            str(m): {
                "proposal_ratio_vs_16": results[str(m)]["proposal_ratio_vs_16"],
                "support_search_combinations": results[str(m)]["support_search_combinations"],
                "support_search_ratio_vs_16": results[str(m)]["support_search_ratio_vs_16"],
                "worst_coordinate_nrmse": results[str(m)]["coordinate_metrics"]["worst_normalized_rmse"],
                "mean_coordinate_nrmse": results[str(m)]["coordinate_metrics"]["mean_normalized_rmse"],
                "worst_probability_cell_rmse": results[str(m)]["probability_metrics"]["worst_cell_rmse"],
                "mean_probability_cell_rmse": results[str(m)]["probability_metrics"]["mean_cell_rmse"],
                "gate_checks": results[str(m)]["gate_checks"],
                "passes_gate": results[str(m)]["passes_gate"],
            }
            for m in BUDGETS
        },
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
