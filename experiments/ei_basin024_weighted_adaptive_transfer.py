#!/usr/bin/env python3
"""EI-BASIN-024 fresh weighted-adaptive B8 transfer validator.

Two-phase execution:
  eligibility: freeze all N6/N8/N10 primary rows without future outcomes.
  outcomes: open future banks only after all three frozen population gates pass.

The formal candidate is the EI-BASIN-023 weighted adaptive eight-boundary
quadrature. Full B16 is computed only as an evaluation oracle.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import time

import numpy as np
from scipy.stats import spearmanr

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9
import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23

MODEL_PATH = Path("docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json")
PREREG_PATH = Path("docs/experiments/EI-BASIN-024-weighted-adaptive-transfer-preregister-v1.md")
E22_PATH = Path("experiments/ei_basin022_adaptive_fast_quadrature_dev.py")
E23_PATH = Path("experiments/ei_basin023_weighted_adaptive_quadrature_dev.py")

MODEL_SHA256 = "eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"
PREREG_SHA256 = "799463d58b63ce50c6b0045f2b9defdd0ab737e484c0500b690fc48341ce24c2"
E22_SHA256 = "72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc"
E23_SHA256 = "90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885"

WORLDS_PER_BLOCK = 64
PRIMARY_MIN_STATES = 128
PRIMARY_MIN_PER_BLOCK = 24
FUTURE_ENVIRONMENTS = 16
FUTURE_HORIZON = 4
BOOTSTRAP_REPS = 100_000
NONINFERIORITY_MARGIN = 0.01
EPS = 1e-12

REGIMES = {
    "n6": {
        "owner_count": 6,
        "block_bases": (20_100_173_421, 20_110_663_907, 20_120_381_559, 20_130_947_283),
        "discovery_namespace": 40_101_337_019,
        "calibration_namespace": 40_201_889_071,
        "future_namespace": 40_301_445_923,
        "superiority_seed": 3_024_006_001,
        "noninferiority_seed": 3_024_006_002,
    },
    "n8": {
        "owner_count": 8,
        "block_bases": (20_200_271_637, 20_210_859_341, 20_220_493_721, 20_230_117_869),
        "discovery_namespace": 41_101_772_031,
        "calibration_namespace": 41_201_296_883,
        "future_namespace": 41_301_944_737,
        "superiority_seed": 3_024_008_001,
        "noninferiority_seed": 3_024_008_002,
    },
    "n10": {
        "owner_count": 10,
        "block_bases": (20_300_761_291, 20_310_349_817, 20_320_925_463, 20_330_538_109),
        "discovery_namespace": 42_101_158_349,
        "calibration_namespace": 42_201_733_103,
        "future_namespace": 42_301_380_657,
        "superiority_seed": 3_024_010_001,
        "noninferiority_seed": 3_024_010_002,
    },
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _hash_guards():
    expected = {
        str(MODEL_PATH): MODEL_SHA256,
        str(PREREG_PATH): PREREG_SHA256,
        str(E22_PATH): E22_SHA256,
        str(E23_PATH): E23_SHA256,
    }
    actual = {path: _sha(Path(path)) for path in expected}
    for path, digest in actual.items():
        if digest != expected[path]:
            raise AssertionError(f"frozen artifact changed: {path}: {digest}")
    return actual


def _cfg(regime: str):
    return REGIMES[regime]


def _selected_candidate(root: int, cfg):
    return e19._selected_candidate(root, cfg)


def _calibration_fasts(root: int, state, cfg):
    return np.asarray(e19._calibration_fasts(root, state, cfg), dtype=float)


def _boundary_value(fast, state, owner0):
    return float(e18.bdev._pair_boundary_distance(
        fast,
        state["old"].s,
        state["new"].s,
        state["life"],
        owner0,
    ))


def _candidate_geometry(root: int, state, cfg):
    fast0 = state["selected"]["fast_mid"].copy()
    owners = e9.e6.observability._decision_pair(
        fast0, state["old"].s, state["new"].s, state["life"]
    )
    if owners[0] != owners[1]:
        raise AssertionError("natural state not dormant")
    owner0 = owners[0]

    t0 = time.perf_counter()
    fasts = _calibration_fasts(root, state, cfg)
    proposal_seconds = time.perf_counter() - t0
    if fasts.shape[0] != 16:
        raise AssertionError(fasts.shape)

    t1 = time.perf_counter()
    subset, uniform_fast_error = e22._adaptive_subset(fasts)
    selected = fasts[list(subset)]
    target = np.mean(fasts, axis=0)
    weights, weighted_fast_error = e23._convex_weights(selected, target)
    selection_weight_seconds = time.perf_counter() - t1

    selected_set = set(subset)
    values = np.empty(16, dtype=float)

    t2 = time.perf_counter()
    for index in subset:
        values[index] = _boundary_value(fasts[index], state, owner0)
    candidate_boundary_seconds = time.perf_counter() - t2

    t3 = time.perf_counter()
    for index in range(16):
        if index not in selected_set:
            values[index] = _boundary_value(fasts[index], state, owner0)
    oracle_extra_boundary_seconds = time.perf_counter() - t3

    if not np.all(np.isfinite(values)):
        return None

    b8w = float(weights @ values[list(subset)])
    b16 = float(np.mean(values))
    return {
        "subset": list(subset),
        "weights": weights.tolist(),
        "b8w": b8w,
        "b16": b16,
        "b8w_b16_abs_diff": abs(b8w - b16),
        "uniform_fast_error": uniform_fast_error,
        "weighted_fast_error": weighted_fast_error,
        "effective_sample_size": float(1.0 / np.sum(weights * weights)),
        "max_weight": float(np.max(weights)),
        "timing": {
            "proposal_seconds": proposal_seconds,
            "selection_weight_seconds": selection_weight_seconds,
            "candidate_boundary_seconds": candidate_boundary_seconds,
            "oracle_extra_boundary_seconds": oracle_extra_boundary_seconds,
        },
    }


def _eligibility_world(job):
    regime, block, seed_index = job
    cfg = _cfg(regime)
    root = cfg["block_bases"][block] + 1000 * seed_index
    t_start = time.perf_counter()

    state, failure = _selected_candidate(root, cfg)
    if state is None:
        return {
            "regime": regime,
            "owner_count": cfg["owner_count"],
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "natural_state_found": False,
            "primary_eligible": False,
            "exclusion_reason": failure["reason"],
            "elapsed_seconds": time.perf_counter() - t_start,
        }

    selected = state["selected"]
    obs = e9._observability(root, state)
    q50 = float(obs["primary_X_q50"])
    q50_ok = bool(obs["primary_eligible"] and math.isfinite(q50) and q50 > EPS)

    geometry = _candidate_geometry(root, state, cfg)
    geometry_ok = geometry is not None

    row = {
        "regime": regime,
        "owner_count": cfg["owner_count"],
        "handle_count": cfg["owner_count"] * 8,
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "natural_state_found": True,
        "primary_eligible": bool(q50_ok and geometry_ok),
        "exclusion_reason": None,
        "pair_index": int(selected["pair_index"]),
        "discovery_step": int(selected["step"]),
        "owner_divergent_steps_before_selection": int(selected["owner_divergent_steps"]),
        "slow_separation": float(selected["slow_separation"]),
        "shared_owner": selected["shared_owner"],
        "q50": q50 if q50_ok else None,
        "elapsed_seconds": time.perf_counter() - t_start,
    }

    if not q50_ok:
        row["exclusion_reason"] = "q50_ineligible"
        return row
    if not geometry_ok:
        row["exclusion_reason"] = "nonfinite_boundary"
        return row

    row.update(geometry)
    row["predictions"] = {
        "q50": e16._predict(row, "q50"),
        "b8w": e18._predict_boundary(row, row["b8w"]),
        "b16": e18._predict_boundary(row, row["b16"]),
    }
    return row


def _population_gate(rows, regime):
    rr = [r for r in rows if r["regime"] == regime and r["primary_eligible"]]
    blocks = {b: sum(r["block"] == b for r in rr) for b in range(4)}
    return {
        "primary_total": len(rr),
        "primary_by_block": blocks,
        "passed": (
            len(rr) >= PRIMARY_MIN_STATES
            and all(blocks[b] >= PRIMARY_MIN_PER_BLOCK for b in range(4))
        ),
    }


def _natural_outcome(root, state, cfg):
    old_ns = e9.FUTURE_NAMESPACE
    old_n = e9.FUTURE_ENVIRONMENTS
    old_h = e9.FUTURE_HORIZON
    e9.FUTURE_NAMESPACE = cfg["future_namespace"]
    e9.FUTURE_ENVIRONMENTS = FUTURE_ENVIRONMENTS
    e9.FUTURE_HORIZON = FUTURE_HORIZON
    try:
        return e9._future_outcome(root, state)
    finally:
        e9.FUTURE_NAMESPACE = old_ns
        e9.FUTURE_ENVIRONMENTS = old_n
        e9.FUTURE_HORIZON = old_h


def _outcome_world(row):
    cfg = _cfg(row["regime"])
    state, failure = _selected_candidate(row["root"], cfg)
    if state is None:
        raise AssertionError((row["root"], failure))
    selected = state["selected"]
    if int(selected["pair_index"]) != int(row["pair_index"]):
        raise AssertionError("pair reconstruction mismatch")
    if int(selected["step"]) != int(row["discovery_step"]):
        raise AssertionError("step reconstruction mismatch")

    outcome = _natural_outcome(row["root"], state, cfg)
    return {
        **row,
        "reexpression_count": int(outcome["reexpression_count"]),
        "reexpression_rate": float(outcome["reexpression_rate"]),
        "mean_first_divergence_step": outcome["mean_first_divergence_step"],
        "rollouts": outcome["rollouts"],
    }


def _log_loss(k, p):
    return -(k * math.log(p) + (FUTURE_ENVIRONMENTS - k) * math.log1p(-p)) / FUTURE_ENVIRONMENTS


def _brier(k, p):
    y = k / FUTURE_ENVIRONMENTS
    return y * (1 - p) ** 2 + (1 - y) * p ** 2


def _bootstrap(values, blocks, seed):
    values = np.asarray(values, dtype=float)
    blocks = np.asarray(blocks, dtype=int)
    rng = np.random.default_rng(seed)
    by_block = {b: np.where(blocks == b)[0] for b in range(4)}
    means = np.empty(BOOTSTRAP_REPS, dtype=float)
    done = 0
    while done < BOOTSTRAP_REPS:
        nrep = min(5000, BOOTSTRAP_REPS - done)
        sums = np.zeros(nrep, dtype=float)
        total = 0
        for b in range(4):
            idx = by_block[b]
            draws = rng.integers(0, len(idx), size=(nrep, len(idx)))
            sums += np.sum(values[idx[draws]], axis=1)
            total += len(idx)
        means[done:done+nrep] = sums / total
        done += nrep
    return {
        "reps": BOOTSTRAP_REPS,
        "seed": seed,
        "mean": float(np.mean(values)),
        "lower95_one_sided": float(np.quantile(means, 0.05)),
        "upper95_one_sided": float(np.quantile(means, 0.95)),
        "two_sided_ci95": [
            float(np.quantile(means, 0.025)),
            float(np.quantile(means, 0.975)),
        ],
    }


def _score_regime(rows, regime):
    rr = [r for r in rows if r["regime"] == regime and r["primary_eligible"]]
    losses = {name: [] for name in ("q50", "b8w", "b16")}
    briers = {name: [] for name in ("q50", "b8w", "b16")}
    for row in rr:
        k = row["reexpression_count"]
        for name, p in row["predictions"].items():
            losses[name].append(_log_loss(k, p))
            briers[name].append(_brier(k, p))
    losses = {k: np.asarray(v, dtype=float) for k, v in losses.items()}
    briers = {k: np.asarray(v, dtype=float) for k, v in briers.items()}
    blocks = np.asarray([r["block"] for r in rr], dtype=int)
    cfg = _cfg(regime)

    d8q = losses["q50"] - losses["b8w"]
    d816 = losses["b8w"] - losses["b16"]
    a = _bootstrap(d8q, blocks, cfg["superiority_seed"])
    b = _bootstrap(d816, blocks, cfg["noninferiority_seed"])
    pass_a = a["mean"] > 0 and a["lower95_one_sided"] > 0
    pass_b = b["upper95_one_sided"] < NONINFERIORITY_MARGIN

    coord = np.asarray([r["b8w"] - r["b16"] for r in rr], dtype=float)
    pred = np.asarray([
        r["predictions"]["b8w"] - r["predictions"]["b16"]
        for r in rr
    ], dtype=float)

    rho_coord = spearmanr([r["b8w"] for r in rr], [r["b16"] for r in rr])
    rho_out = spearmanr([r["b8w"] for r in rr], [r["reexpression_rate"] for r in rr])

    return {
        "n": len(rr),
        "mean_log_loss": {
            name: float(np.mean(losses[name]))
            for name in ("q50", "b8w", "b16")
        },
        "mean_brier": {
            name: float(np.mean(briers[name]))
            for name in ("q50", "b8w", "b16")
        },
        "primary_a_superiority_over_q50": {
            "contrast": "logloss_q50_minus_logloss_b8w",
            "bootstrap": a,
            "pass": pass_a,
        },
        "primary_b_noninferiority_to_b16": {
            "contrast": "logloss_b8w_minus_logloss_b16",
            "margin": NONINFERIORITY_MARGIN,
            "bootstrap": b,
            "pass": pass_b,
        },
        "support": bool(pass_a and pass_b),
        "coordinate_reconstruction": {
            "rmse": float(np.sqrt(np.mean(coord * coord))),
            "mae": float(np.mean(np.abs(coord))),
            "bias": float(np.mean(coord)),
            "spearman_b8w_b16": float(rho_coord.statistic),
        },
        "probability_reconstruction": {
            "rmse": float(np.sqrt(np.mean(pred * pred))),
            "mae": float(np.mean(np.abs(pred))),
            "bias": float(np.mean(pred)),
        },
        "b8w_outcome_spearman": float(rho_out.statistic),
        "weight_summary": {
            "effective_sample_size_mean": float(np.mean([r["effective_sample_size"] for r in rr])),
            "effective_sample_size_min": float(np.min([r["effective_sample_size"] for r in rr])),
            "max_weight_mean": float(np.mean([r["max_weight"] for r in rr])),
            "max_weight_max": float(np.max([r["max_weight"] for r in rr])),
            "unique_subsets": len({tuple(r["subset"]) for r in rr}),
        },
        "by_block": {
            str(block): {
                "n": sum(r["block"] == block for r in rr),
                "mean_log_loss": {
                    name: float(np.mean([
                        _log_loss(r["reexpression_count"], r["predictions"][name])
                        for r in rr if r["block"] == block
                    ]))
                    for name in ("q50", "b8w", "b16")
                },
            }
            for block in range(4)
        },
    }


def _seed_integrity():
    spaces = {}
    for regime, cfg in REGIMES.items():
        roots = {
            base + 1000 * i
            for base in cfg["block_bases"]
            for i in range(WORLDS_PER_BLOCK)
        }
        disc = {
            root + cfg["discovery_namespace"] + pair * 100 + branch * 40 + step
            for root in roots
            for pair in range(4)
            for branch in range(2)
            for step in range(16)
        }
        cal = {
            root + cfg["calibration_namespace"] + context * 20
            for root in roots
            for context in range(16)
        }
        fut = {
            root + cfg["future_namespace"] + env * 20 + step
            for root in roots
            for env in range(16)
            for step in range(4)
        }
        if disc & cal or disc & fut or cal & fut:
            raise AssertionError(f"{regime} internal seed overlap")
        spaces[regime] = (roots, disc, cal, fut)

    names = tuple(REGIMES)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for x in spaces[a]:
                for y in spaces[b]:
                    if x & y:
                        raise AssertionError(f"cross-regime seed overlap: {a} {b}")

    return {
        regime: {
            "roots": len(ss[0]),
            "discovery": len(ss[1]),
            "calibration": len(ss[2]),
            "outcome": len(ss[3]),
            "mutually_disjoint": True,
        }
        for regime, ss in spaces.items()
    }


def _write_jsonl(path, rows):
    with path.open("w", encoding="utf-8") as h:
        for row in rows:
            h.write(json.dumps(row, sort_keys=True) + "\n")


def _read_jsonl(path):
    return [
        json.loads(x)
        for x in path.read_text().splitlines()
        if x.strip()
    ]


def _eligibility_phase(output: Path, workers: int):
    if output.exists():
        raise FileExistsError(output)
    output.mkdir(parents=True)
    hashes = _hash_guards()
    seed_integrity = _seed_integrity()

    jobs = [
        (regime, block, index)
        for regime in REGIMES
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]
    t0 = time.perf_counter()
    with get_context("fork").Pool(workers) as pool:
        rows = pool.map(_eligibility_world, jobs)
    elapsed = time.perf_counter() - t0

    gates = {regime: _population_gate(rows, regime) for regime in REGIMES}
    _write_jsonl(output / "eligibility_rows.jsonl", rows)
    phase = {
        "status": "ELIGIBILITY_FROZEN",
        "gates": gates,
        "all_population_gates_pass": all(g["passed"] for g in gates.values()),
        "elapsed_seconds": elapsed,
        "hash_guards": hashes,
        "seed_integrity": seed_integrity,
    }
    (output / "eligibility_phase.json").write_text(
        json.dumps(phase, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(phase, indent=2, sort_keys=True))


def _outcome_phase(output: Path, workers: int):
    hashes = _hash_guards()
    _seed_integrity()
    phase = json.loads((output / "eligibility_phase.json").read_text())
    rows = _read_jsonl(output / "eligibility_rows.jsonl")
    gates = {regime: _population_gate(rows, regime) for regime in REGIMES}

    if phase.get("gates") != gates:
        raise AssertionError("eligibility gate reconstruction mismatch")
    if not all(g["passed"] for g in gates.values()):
        raise RuntimeError("population gate failed; outcome bank must remain closed")
    if (output / "outcome_rows.jsonl").exists():
        raise FileExistsError(output / "outcome_rows.jsonl")

    primary = [r for r in rows if r["primary_eligible"]]
    t0 = time.perf_counter()
    with get_context("fork").Pool(workers) as pool:
        outcomes = pool.map(_outcome_world, primary)
    elapsed = time.perf_counter() - t0
    _write_jsonl(output / "outcome_rows.jsonl", outcomes)

    scores = {regime: _score_regime(outcomes, regime) for regime in REGIMES}
    regime_statuses = {
        regime: (
            "WEIGHTED-B8-TRANSFER-SUPPORT"
            if scores[regime]["support"]
            else "WEIGHTED-B8-TRANSFER-NO-SUPPORT"
        )
        for regime in REGIMES
    }
    status = (
        "SUPPORT"
        if all(v == "WEIGHTED-B8-TRANSFER-SUPPORT" for v in regime_statuses.values())
        else "NO-SUPPORT"
    )

    summary = {
        "status": status,
        "regime_statuses": regime_statuses,
        "population": {
            regime: {
                **gates[regime],
                "worlds": WORLDS_PER_BLOCK * 4,
                "natural_states": sum(
                    r["regime"] == regime and r["natural_state_found"]
                    for r in rows
                ),
                "exclusion_counts": {
                    reason: sum(
                        r["regime"] == regime
                        and not r["primary_eligible"]
                        and (r.get("exclusion_reason") or "unknown") == reason
                        for r in rows
                    )
                    for reason in sorted({
                        (r.get("exclusion_reason") or "unknown")
                        for r in rows
                        if r["regime"] == regime and not r["primary_eligible"]
                    })
                },
            }
            for regime in REGIMES
        },
        "scores": scores,
        "elapsed_outcome_seconds": elapsed,
        "hash_guards": hashes,
        "frozen_parameters": {
            "worlds_per_block": WORLDS_PER_BLOCK,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_per_block": PRIMARY_MIN_PER_BLOCK,
            "future_environments": FUTURE_ENVIRONMENTS,
            "future_horizon": FUTURE_HORIZON,
            "bootstrap_reps": BOOTSTRAP_REPS,
            "noninferiority_margin": NONINFERIORITY_MARGIN,
            "regimes": REGIMES,
        },
    }
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("eligibility", "outcomes"), required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=12)
    args = parser.parse_args()

    if args.phase == "eligibility":
        _eligibility_phase(args.output, args.workers)
    else:
        _outcome_phase(args.output, args.workers)


if __name__ == "__main__":
    main()
