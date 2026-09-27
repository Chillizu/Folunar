#!/usr/bin/env python3
"""EI-BASIN-022 spent geometry-only adaptive quadrature development.

This development never reads future re-expression outcomes.

Question:
Can an exactly-eight boundary-evaluation budget approximate frozen B16 more
robustly if the eight contexts are selected per state from cheap calibration
fast proposals, instead of using one fixed context subset?

Selector:
1. Generate the same frozen 16 calibration fast proposals.
2. Among all C(16,8) subsets, choose the lexicographically first subset whose
   fast-vector mean is closest in Euclidean distance to the full 16-fast mean.
3. Evaluate owner-boundary distance only on those eight selected contexts.
4. Estimate B16 by the simple mean of those eight boundary values.

The selector itself sees only calibration fast vectors. It does not see any
boundary value, future outcome, prediction loss, Brier score, or rollout.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9

MODEL_PATH = Path("docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json")
CACHE = Path("runs/ei-basin019-geometry-only-context-selector-geometry-cache-v1.json")
OUT = Path("runs/ei-basin022-adaptive-fast-quadrature-dev-v1.json")

ELIGIBILITY = {
    "n6": Path("runs/ei-basin019-poolsize-n6-heldout-v1/eligibility_rows.jsonl"),
    "n8": Path("runs/ei-basin018-eight-context-heldout-v1/eligibility_rows.jsonl"),
    "n10": Path("runs/ei-basin019-poolsize-n10-heldout-v1/eligibility_rows.jsonl"),
}

REGIMES = ("n6", "n8", "n10")
K = 8
OLD_B8 = (15, 10, 2, 0, 13, 1, 4, 12)
B8G = (0, 1, 2, 3, 4, 7, 10, 11)
B8P = (0, 4, 6, 8, 9, 12, 13, 15)
HASH_SALT = "EI-BASIN-022-HASH8-v1"
WORKERS = 8

_MODEL = json.loads(MODEL_PATH.read_text())["models"]["boundary"]
MODEL_MEANS = np.asarray(_MODEL["means"], dtype=float)
MODEL_SCALES = np.asarray(_MODEL["scales"], dtype=float)
MODEL_BETA = np.asarray(_MODEL["coefficients"], dtype=float)

COMBOS = np.asarray(list(itertools.combinations(range(16), K)), dtype=np.int16)
MASKS = np.zeros((len(COMBOS), 16), dtype=float)
for row, combo in enumerate(COMBOS):
    MASKS[row, combo] = 1.0 / K


def _load_eligibility():
    out = {}
    for regime, path in ELIGIBILITY.items():
        rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
        out[regime] = {
            int(row["root"]): row
            for row in rows
            if row["primary_eligible"]
        }
    return out


def _restore_state_and_fasts(regime: str, root: int):
    if regime == "n8":
        old_ns = e9.DISCOVERY_NAMESPACE
        e9.DISCOVERY_NAMESPACE = e18.DISCOVERY_NAMESPACE
        try:
            state, failure = e9._selected_candidate(root)
        finally:
            e9.DISCOVERY_NAMESPACE = old_ns
        if state is None:
            raise AssertionError((regime, root, failure))
        fasts = e18._calibration_fasts(state, root)
    else:
        cfg = e19._cfg(regime)
        state, failure = e19._selected_candidate(root, cfg)
        if state is None:
            raise AssertionError((regime, root, failure))
        fasts = e19._calibration_fasts(root, state, cfg)
    return state, np.asarray(fasts, dtype=float)


def _hash_subset(root: int):
    scored = []
    for index in range(16):
        digest = hashlib.blake2b(
            f"{HASH_SALT}|{root}|{index}".encode(),
            digest_size=8,
        ).digest()
        scored.append((int.from_bytes(digest, "big"), index))
    return tuple(sorted(index for _, index in sorted(scored)[:K]))


def _adaptive_subset(fasts: np.ndarray):
    target = np.mean(fasts, axis=0)
    means = MASKS @ fasts
    d2 = np.sum((means - target) ** 2, axis=1)
    best = int(np.argmin(d2))
    return tuple(int(x) for x in COMBOS[best]), float(math.sqrt(d2[best]))


def _sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1.0 + ez)
    return np.clip(out, 1e-12, 1 - 1e-12)


def _prepare_one(job):
    g, e = job
    regime = g["regime"]
    root = int(g["root"])
    values = np.asarray(g["values"], dtype=float)
    if values.shape != (16,):
        raise AssertionError((regime, root, values.shape))

    _, fasts = _restore_state_and_fasts(regime, root)
    if fasts.shape[0] != 16:
        raise AssertionError((regime, root, fasts.shape))

    adaptive, fast_mean_error = _adaptive_subset(fasts)
    hashed = _hash_subset(root)

    base = np.asarray([
        math.log(max(float(e["slow_separation"]), 1e-12)),
        float(e["discovery_step"]),
        float(e["owner_divergent_steps_before_selection"]),
    ], dtype=float)
    z = (base - MODEL_MEANS[:3]) / MODEL_SCALES[:3]
    fixed_logit = float(MODEL_BETA[0] + z @ MODEL_BETA[1:4])

    estimators = {
        "old_b8": float(np.mean(values[list(OLD_B8)])),
        "b8g": float(np.mean(values[list(B8G)])),
        "b8p": float(np.mean(values[list(B8P)])),
        "hash8": float(np.mean(values[list(hashed)])),
        "adaptive_fast_mean8": float(np.mean(values[list(adaptive)])),
        "b16": float(np.mean(values)),
    }
    predictions = {
        name: float(_sigmoid(
            fixed_logit
            + MODEL_BETA[4] * ((value - MODEL_MEANS[3]) / MODEL_SCALES[3])
        ))
        for name, value in estimators.items()
    }

    return {
        "regime": regime,
        "block": int(g["block"]),
        "root": root,
        "adaptive_subset": list(adaptive),
        "hash_subset": list(hashed),
        "adaptive_fast_mean_error": fast_mean_error,
        "estimators": estimators,
        "predictions": predictions,
    }


def _prepare_rows():
    geometry = json.loads(CACHE.read_text())
    eligibility = _load_eligibility()
    jobs = [
        (g, eligibility[g["regime"]][int(g["root"])])
        for g in geometry
    ]
    with get_context("fork").Pool(WORKERS) as pool:
        return pool.map(_prepare_one, jobs)


def _coord_metrics(rows, name):
    out = {}
    all_nrmse = []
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
        all_nrmse.append(rmse / sd)
    return {
        "per_regime": out,
        "worst_normalized_rmse": float(max(all_nrmse)),
        "mean_normalized_rmse": float(np.mean(all_nrmse)),
    }


def _prob_metrics(rows, name):
    cells = {}
    rmses = []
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
            rmses.append(rmse)
    return {
        "per_cell": cells,
        "worst_cell_rmse": float(max(rmses)),
        "mean_cell_rmse": float(np.mean(rmses)),
    }


def _subset_stats(rows):
    counts = np.zeros(16, dtype=int)
    unique = {}
    for r in rows:
        s = tuple(r["adaptive_subset"])
        unique[s] = unique.get(s, 0) + 1
        counts[list(s)] += 1
    ranked = sorted(unique.items(), key=lambda kv: (-kv[1], kv[0]))
    return {
        "unique_subsets": len(unique),
        "top20": [
            {"subset": list(s), "count": n}
            for s, n in ranked[:20]
        ],
        "context_inclusion_counts": counts.tolist(),
        "context_inclusion_fraction": (counts / len(rows)).tolist(),
    }


def main():
    rows = _prepare_rows()
    names = ("old_b8", "b8g", "b8p", "hash8", "adaptive_fast_mean8")
    output = {
        "status": "SPENT_GEOMETRY_ONLY_DEVELOPMENT",
        "outcomes_read": False,
        "selector_reads_boundary_values": False,
        "boundary_evaluation_budget": K,
        "proposal_count": 16,
        "selector": (
            "lexicographically first 8-of-16 subset minimizing Euclidean "
            "distance between selected-fast mean and full-fast mean"
        ),
        "comparators": {
            "old_b8": list(OLD_B8),
            "b8g": list(B8G),
            "b8p": list(B8P),
            "hash_salt": HASH_SALT,
        },
        "coordinate_metrics": {
            name: _coord_metrics(rows, name)
            for name in names
        },
        "probability_reconstruction_metrics": {
            name: _prob_metrics(rows, name)
            for name in names
        },
        "adaptive_subset_stats": _subset_stats(rows),
        "adaptive_fast_mean_error": {
            "mean": float(np.mean([r["adaptive_fast_mean_error"] for r in rows])),
            "median": float(np.median([r["adaptive_fast_mean_error"] for r in rows])),
            "q90": float(np.quantile([r["adaptive_fast_mean_error"] for r in rows], 0.9)),
            "max": float(np.max([r["adaptive_fast_mean_error"] for r in rows])),
        },
        "population": {
            regime: {
                "n": sum(r["regime"] == regime for r in rows),
                "by_block": {
                    str(block): sum(
                        r["regime"] == regime and r["block"] == block
                        for r in rows
                    )
                    for block in range(4)
                },
            }
            for regime in REGIMES
        },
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
        "adaptive_subset_stats": output["adaptive_subset_stats"],
        "adaptive_fast_mean_error": output["adaptive_fast_mean_error"],
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
