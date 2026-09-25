#!/usr/bin/env python3
"""EI-BASIN-010 frozen-score probability validation runner."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics
import time

import numpy as np
from scipy.optimize import minimize

import ei_basin009_incremental_validity as e9

PREREGISTRATION = "EI-BASIN-010-probability-calibration-v1"

BLOCK_BASES = (900_504_256, 910_856_999, 920_759_462, 930_131_859)
WORLDS_PER_BLOCK = 32

PAIR_COUNT = 4
DISCOVERY_HORIZON = 16
DISCOVERY_NAMESPACE = 3_036_846_895

FUTURE_ENVIRONMENTS = 16
FUTURE_HORIZON = 4
FUTURE_NAMESPACE = 3_113_468_650

PRIMARY_MIN_STATES = 80
PRIMARY_MIN_PER_BLOCK = 18
PRIMARY_PERMUTATIONS = 100_000
PRIMARY_PERMUTATION_SEED = 1_628_796_489

SCORE_ARTIFACT = Path(
    "docs/experiments/EI-BASIN-010-fixed-score-v1.json"
)
SCORE_ARTIFACT_SHA256 = (
    "5ac48a1ab75f733ddc10c58c1548a5813bbc5153ad2cfbc08b06594b6a232288"
)
PROB_CLIP = 1e-12
LOG_FLOOR = 1e-12


# Preserve the original EI-BASIN-009 namespaces for integrity checks.
E9_BLOCK_BASES = tuple(e9.BLOCK_BASES)
E9_DISCOVERY_NAMESPACE = int(e9.DISCOVERY_NAMESPACE)
E9_FUTURE_NAMESPACE = int(e9.FUTURE_NAMESPACE)


def _sha256(path: Path | str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _with_discovery_namespace(root: int):
    old = e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE = DISCOVERY_NAMESPACE
    try:
        return e9._selected_candidate(root)
    finally:
        e9.DISCOVERY_NAMESPACE = old


def _with_future_namespace(root: int, state):
    old = e9.FUTURE_NAMESPACE
    e9.FUTURE_NAMESPACE = FUTURE_NAMESPACE
    try:
        return e9._future_outcome(root, state)
    finally:
        e9.FUTURE_NAMESPACE = old


def _load_score_artifact():
    actual = _sha256(SCORE_ARTIFACT)
    if actual != SCORE_ARTIFACT_SHA256:
        raise AssertionError(
            f"score artifact hash mismatch: {actual} != {SCORE_ARTIFACT_SHA256}"
        )
    artifact = json.loads(SCORE_ARTIFACT.read_text())
    return artifact


def _sigmoid(x: float) -> float:
    if x >= 0.0:
        return 1.0 / (1.0 + math.exp(-x))
    ex = math.exp(x)
    return ex / (1.0 + ex)


def _model_probability(model, values):
    means = np.asarray(model["means"], dtype=float)
    scales = np.asarray(model["scales"], dtype=float)
    beta = np.asarray(model["coefficients"], dtype=float)
    values = np.asarray(values, dtype=float)

    if len(values) != len(means) or len(means) != len(scales):
        raise AssertionError("score feature dimension mismatch")
    if len(beta) != len(values) + 1:
        raise AssertionError("score coefficient dimension mismatch")
    if np.any(scales <= 0.0):
        raise AssertionError("score artifact has nonpositive scale")

    z = (values - means) / scales
    logit = float(beta[0] + z @ beta[1:])
    p = _sigmoid(logit)
    if not (math.isfinite(p) and 0.0 < p < 1.0):
        raise AssertionError("invalid frozen-score probability")
    return p


def _predict_scores(state, artifact):
    primary = state["primary_state"] if "primary_state" in state else state
    slow = max(float(primary["slow_separation"]), LOG_FLOOR)
    q50 = max(float(primary["primary_X_q50"]), LOG_FLOOR)
    step = float(primary["discovery_step"])
    divergence = float(primary["owner_divergent_steps_before_selection"])

    baseline_values = [
        math.log(slow),
        step,
        divergence,
    ]
    full_values = [
        math.log(slow),
        step,
        divergence,
        math.log(q50),
    ]

    p_baseline = _model_probability(
        artifact["baseline"], baseline_values
    )
    p_full = _model_probability(
        artifact["full"], full_values
    )
    return p_baseline, p_full


def _run_world(job):
    block, seed_index = job
    root = BLOCK_BASES[block] + 1000 * seed_index

    state, failure = _with_discovery_namespace(root)
    if state is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "primary_state": None,
            "primary_exclusion_reason": failure["reason"],
        }

    obs = e9._observability(root, state)
    selected = state["selected"]

    primary = {
        "pair_index": selected["pair_index"],
        "discovery_step": selected["step"],
        "owner_divergent_steps_before_selection": selected[
            "owner_divergent_steps"
        ],
        "slow_separation": selected["slow_separation"],
        "shared_owner": selected["shared_owner"],
        "R_ctx": obs["R_ctx"],
        "R_ctx_raw": obs["R_ctx_raw"],
        "R_ctx_valid": obs["R_ctx_valid"],
        "observability": obs["profile"],
        "primary_X_q50": obs["primary_X_q50"],
        "primary_eligible": obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "primary_state": primary,
            "primary_exclusion_reason": "insufficient_finite_probe_rays",
        }

    artifact = _load_score_artifact()

    # Predictions are frozen before future outcomes are generated.
    p_baseline, p_full = _predict_scores(primary, artifact)
    primary["p_baseline"] = p_baseline
    primary["p_full"] = p_full

    future = _with_future_namespace(root, state)
    primary["future_reexpression_count"] = future["reexpression_count"]
    primary["primary_Y_reexpression_rate"] = future["reexpression_rate"]
    primary["future_mean_first_divergence_step"] = future[
        "mean_first_divergence_step"
    ]
    primary["future_rollouts"] = future["rollouts"]

    return {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "primary_state": primary,
        "primary_exclusion_reason": None,
    }


def _state_log_loss(count: int, p: float) -> float:
    p = min(max(float(p), PROB_CLIP), 1.0 - PROB_CLIP)
    return -(
        count * math.log(p)
        + (FUTURE_ENVIRONMENTS - count) * math.log1p(-p)
    ) / FUTURE_ENVIRONMENTS


def _state_brier(count: int, p: float) -> float:
    y = count / FUTURE_ENVIRONMENTS
    return y * (1.0 - p) ** 2 + (1.0 - y) * p ** 2


def _paired_randomization(deltas):
    deltas = np.asarray(deltas, dtype=float)
    observed = float(np.mean(deltas))
    rng = np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme = 0

    # Chunk to avoid allocating a 100000 x N matrix at once.
    remaining = PRIMARY_PERMUTATIONS
    chunk = 10_000
    while remaining:
        n = min(chunk, remaining)
        signs = rng.integers(0, 2, size=(n, len(deltas)), dtype=np.int8)
        signs = 2.0 * signs - 1.0
        permuted_means = np.mean(signs * deltas, axis=1)
        extreme += int(np.sum(permuted_means >= observed))
        remaining -= n

    return {
        "mean_log_loss_improvement": observed,
        "permutations": PRIMARY_PERMUTATIONS,
        "extreme_count": extreme,
        "p_one_sided": (1 + extreme) / (1 + PRIMARY_PERMUTATIONS),
    }


def _calibration_fit(counts, probabilities):
    counts = np.asarray(counts, dtype=float)
    p = np.clip(
        np.asarray(probabilities, dtype=float),
        PROB_CLIP,
        1.0 - PROB_CLIP,
    )
    logit_p = np.log(p) - np.log1p(-p)
    design = np.column_stack([np.ones(len(p)), logit_p])

    def objective(beta):
        z = design @ beta
        return float(np.sum(
            FUTURE_ENVIRONMENTS * np.logaddexp(0.0, z)
            - counts * z
        ))

    def gradient(beta):
        z = design @ beta
        pred = np.empty_like(z)
        pos = z >= 0
        pred[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
        ez = np.exp(z[~pos])
        pred[~pos] = ez / (1.0 + ez)
        return design.T @ (
            FUTURE_ENVIRONMENTS * pred - counts
        )

    start = np.array([0.0, 1.0], dtype=float)
    result = minimize(
        objective,
        start,
        jac=gradient,
        method="BFGS",
        options={"gtol": 1e-10, "maxiter": 1000},
    )

    method = "BFGS"
    if not result.success or not np.all(np.isfinite(result.x)):
        fallback = minimize(
            objective,
            np.asarray(result.x if np.all(np.isfinite(result.x)) else start),
            jac=gradient,
            method="L-BFGS-B",
            options={"maxiter": 2000, "ftol": 1e-15, "gtol": 1e-10},
        )
        if fallback.success and np.all(np.isfinite(fallback.x)):
            result = fallback
            method = "L-BFGS-B"

    if not np.all(np.isfinite(result.x)):
        return {
            "fit_status": "failed",
            "method": method,
            "intercept": None,
            "slope": None,
            "message": str(result.message),
        }

    return {
        "fit_status": "ok" if result.success else "approximate",
        "method": method,
        "intercept": float(result.x[0]),
        "slope": float(result.x[1]),
        "message": str(result.message),
    }


def _calibration_bins(counts, probabilities):
    edges = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
    counts = np.asarray(counts, dtype=float)
    p = np.asarray(probabilities, dtype=float)
    rows = []

    for left, right in zip(edges[:-1], edges[1:]):
        if right < 1.0:
            mask = (p >= left) & (p < right)
        else:
            mask = (p >= left) & (p <= right)
        idx = np.flatnonzero(mask)
        rows.append({
            "range": [left, right],
            "n_states": int(len(idx)),
            "mean_prediction": (
                float(np.mean(p[idx])) if len(idx) else None
            ),
            "observed_rate": (
                float(np.sum(counts[idx]) / (
                    FUTURE_ENVIRONMENTS * len(idx)
                ))
                if len(idx) else None
            ),
        })
    return rows


def _seed_integrity():
    fresh = {
        base + 1000 * index
        for base in BLOCK_BASES
        for index in range(WORLDS_PER_BLOCK)
    }

    prior_roots = e9._prior_roots()
    prior_roots |= {
        base + 1000 * index
        for base in E9_BLOCK_BASES
        for index in range(e9.WORLDS_PER_BLOCK)
    }
    if fresh & prior_roots:
        raise AssertionError("fresh roots overlap prior roots")

    discovery = {
        root + DISCOVERY_NAMESPACE + pair * 100 + branch * 40 + step
        for root in fresh
        for pair in range(PAIR_COUNT)
        for branch in range(2)
        for step in range(DISCOVERY_HORIZON)
    }
    future = {
        root + FUTURE_NAMESPACE + environment * 20 + step
        for root in fresh
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(FUTURE_HORIZON)
    }

    if len(discovery) != len(fresh) * PAIR_COUNT * 2 * DISCOVERY_HORIZON:
        raise AssertionError("fresh discovery seed collision")
    if len(future) != len(fresh) * FUTURE_ENVIRONMENTS * FUTURE_HORIZON:
        raise AssertionError("fresh future seed collision")
    if discovery & future:
        raise AssertionError("fresh discovery/future seed overlap")

    prior009_roots = {
        base + 1000 * index
        for base in E9_BLOCK_BASES
        for index in range(e9.WORLDS_PER_BLOCK)
    }
    prior009_discovery = {
        root + E9_DISCOVERY_NAMESPACE + pair * 100 + branch * 40 + step
        for root in prior009_roots
        for pair in range(e9.PAIR_COUNT)
        for branch in range(2)
        for step in range(e9.DISCOVERY_HORIZON)
    }
    prior009_future = {
        root + E9_FUTURE_NAMESPACE + environment * 20 + step
        for root in prior009_roots
        for environment in range(e9.FUTURE_ENVIRONMENTS)
        for step in range(e9.FUTURE_HORIZON)
    }

    # EI-BASIN-009 directly checks its spaces against EI-BASIN-004..008.
    # Current spaces are separately checked against EI-BASIN-009 here.
    if discovery & (prior009_discovery | prior009_future):
        raise AssertionError("fresh discovery overlaps EI-BASIN-009")
    if future & (prior009_discovery | prior009_future):
        raise AssertionError("fresh future overlaps EI-BASIN-009")

    return {
        "fresh_root_count": len(fresh),
        "fresh_roots_disjoint_prior": True,
        "discovery_seed_count": len(discovery),
        "future_seed_count": len(future),
        "discovery_future_disjoint": True,
        "fresh_seeds_disjoint_ei_basin009": True,
        "score_artifact_sha256": _sha256(SCORE_ARTIFACT),
    }


def _raw_spearman(x, y):
    return e9._raw_spearman(x, y)


def summarize(rows, elapsed, hashes):
    primary = [
        row for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]

    block_counts = {
        block: sum(row["block"] == block for row in primary)
        for block in range(4)
    }

    population_gate = (
        len(primary) >= PRIMARY_MIN_STATES
        and all(
            block_counts[block] >= PRIMARY_MIN_PER_BLOCK
            for block in range(4)
        )
    )

    primary_result = None
    if population_gate:
        deltas = []
        counts = []
        p_baseline = []
        p_full = []
        baseline_losses = []
        full_losses = []
        baseline_briers = []
        full_briers = []

        for row in primary:
            state = row["primary_state"]
            count = int(state["future_reexpression_count"])
            pb = float(state["p_baseline"])
            pf = float(state["p_full"])
            lb = _state_log_loss(count, pb)
            lf = _state_log_loss(count, pf)
            bb = _state_brier(count, pb)
            bf = _state_brier(count, pf)

            counts.append(count)
            p_baseline.append(pb)
            p_full.append(pf)
            baseline_losses.append(lb)
            full_losses.append(lf)
            baseline_briers.append(bb)
            full_briers.append(bf)
            deltas.append(lb - lf)

        paired = _paired_randomization(deltas)
        primary_result = {
            **paired,
            "baseline_mean_log_loss": float(np.mean(baseline_losses)),
            "full_mean_log_loss": float(np.mean(full_losses)),
            "baseline_mean_brier": float(np.mean(baseline_briers)),
            "full_mean_brier": float(np.mean(full_briers)),
            "mean_brier_improvement": float(
                np.mean(np.asarray(baseline_briers) - np.asarray(full_briers))
            ),
        }

        status = (
            "SUPPORT"
            if (
                paired["mean_log_loss_improvement"] > 0.0
                and paired["p_one_sided"] <= 0.05
            )
            else "NO-SUPPORT"
        )

        secondary = {
            "baseline_calibration": _calibration_fit(
                counts, p_baseline
            ),
            "full_calibration": _calibration_fit(
                counts, p_full
            ),
            "baseline_bins": _calibration_bins(
                counts, p_baseline
            ),
            "full_bins": _calibration_bins(
                counts, p_full
            ),
            "baseline_prediction_summary": {
                "mean": float(np.mean(p_baseline)),
                "sd": float(np.std(p_baseline, ddof=0)),
                "min": float(np.min(p_baseline)),
                "max": float(np.max(p_baseline)),
            },
            "full_prediction_summary": {
                "mean": float(np.mean(p_full)),
                "sd": float(np.std(p_full, ddof=0)),
                "min": float(np.min(p_full)),
                "max": float(np.max(p_full)),
            },
            "raw_q50_spearman": _raw_spearman(
                [r["primary_state"]["primary_X_q50"] for r in primary],
                [r["primary_state"]["primary_Y_reexpression_rate"] for r in primary],
            ),
            "raw_slow_separation_spearman": _raw_spearman(
                [r["primary_state"]["slow_separation"] for r in primary],
                [r["primary_state"]["primary_Y_reexpression_rate"] for r in primary],
            ),
        }
    else:
        status = "INCONCLUSIVE"
        secondary = {}

    exclusions = {}
    discovery_steps = []
    outcome_rates = []
    for row in rows:
        exclusion = row.get("primary_exclusion_reason")
        if exclusion is not None:
            exclusions[exclusion] = exclusions.get(exclusion, 0) + 1
        state = row.get("primary_state")
        if state is not None:
            discovery_steps.append(state["discovery_step"])
        if (
            state is not None
            and row.get("primary_exclusion_reason") is None
            and state.get("primary_eligible")
        ):
            outcome_rates.append(state["primary_Y_reexpression_rate"])

    return {
        "status": status,
        "preregistration": PREREGISTRATION,
        "interpretation_guard": (
            "Frozen-score held-out probability validation only; prior basin "
            "statuses remain unchanged."
        ),
        "contract_hashes": hashes,
        "elapsed_seconds": elapsed,
        "population": {
            "fresh_worlds": len(rows),
            "natural_dormant_states_found": sum(
                row.get("primary_state") is not None for row in rows
            ),
            "primary_states": len(primary),
            "primary_by_block": block_counts,
            "population_gate_pass": population_gate,
            "primary_exclusion_counts": exclusions,
            "operational_occurrence_rate": (
                sum(row.get("primary_state") is not None for row in rows)
                / len(rows)
            ),
        },
        "primary": primary_result,
        "secondary": secondary,
        "outcome_rate_summary": (
            {
                "min": min(outcome_rates),
                "median": statistics.median(outcome_rates),
                "mean": statistics.fmean(outcome_rates),
                "max": max(outcome_rates),
            }
            if outcome_rates else None
        ),
        "discovery_step_summary": (
            {
                "min": min(discovery_steps),
                "median": statistics.median(discovery_steps),
                "mean": statistics.fmean(discovery_steps),
                "max": max(discovery_steps),
            }
            if discovery_steps else None
        ),
        "seed_integrity": _seed_integrity(),
        "frozen_parameters": {
            "block_bases": list(BLOCK_BASES),
            "worlds_per_block": WORLDS_PER_BLOCK,
            "pair_count": PAIR_COUNT,
            "discovery_horizon": DISCOVERY_HORIZON,
            "discovery_namespace": DISCOVERY_NAMESPACE,
            "future_environments": FUTURE_ENVIRONMENTS,
            "future_horizon": FUTURE_HORIZON,
            "future_namespace": FUTURE_NAMESPACE,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_per_block": PRIMARY_MIN_PER_BLOCK,
            "primary_permutations": PRIMARY_PERMUTATIONS,
            "primary_permutation_seed": PRIMARY_PERMUTATION_SEED,
            "score_artifact_sha256": SCORE_ARTIFACT_SHA256,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--smoke-root", type=int)
    args = parser.parse_args()

    artifact = _load_score_artifact()

    if args.smoke_root is not None:
        state, failure = _with_discovery_namespace(args.smoke_root)
        if state is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)

        obs = e9._observability(args.smoke_root, state)
        selected = state["selected"]
        primary = {
            "discovery_step": selected["step"],
            "owner_divergent_steps_before_selection": selected[
                "owner_divergent_steps"
            ],
            "slow_separation": selected["slow_separation"],
            "primary_X_q50": obs["primary_X_q50"],
        }

        if not obs["primary_eligible"]:
            print(json.dumps({
                "reason": "insufficient_finite_probe_rays"
            }, indent=2))
            raise SystemExit(1)

        p_baseline, p_full = _predict_scores(primary, artifact)
        future = _with_future_namespace(args.smoke_root, state)

        print(json.dumps({
            "root": args.smoke_root,
            "discovery_step": selected["step"],
            "slow_separation": selected["slow_separation"],
            "q50": obs["primary_X_q50"],
            "p_baseline": p_baseline,
            "p_full": p_full,
            "future_reexpression_rate": future["reexpression_rate"],
        }, indent=2, sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity = _seed_integrity()
    hashes = {
        "probe_contract_sha256": _sha256(
            "docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md"
        ),
        "preregister_sha256": _sha256(
            "docs/experiments/EI-BASIN-010-probability-preregister-v1.md"
        ),
        "score_artifact_sha256": _sha256(SCORE_ARTIFACT),
    }

    jobs = [
        (block, index)
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(_run_world, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows, elapsed, hashes)
    summary["seed_integrity"] = integrity

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
