#!/usr/bin/env python3
"""EI-BASIN-031 full spent-population calibration fastpath equivalence audit."""

from __future__ import annotations

import argparse
import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23
from folunar.calibration_fastpath import calibration_wash_fast_vector
from folunar.ei_geom002 import _cached_wash_vectors

REGIMES = ("n6", "n8", "n10")
WORKERS = 12
ROOT = Path("runs/ei-basin031-calibration-fastpath-equivalence-v1")


def _seed(regime: str, root: int, index: int) -> int:
    if regime == "n8":
        return e22.e18._calibration_seed(root, index)
    return e22.e19._calibration_seed(root, index, e22.e19._cfg(regime))


def _fastpath_matrix(regime: str, root: int, state) -> np.ndarray:
    initial_f = np.asarray(state["selected"]["fast_mid"], dtype=float)
    rows = []
    for index in range(16):
        seed = _seed(regime, root, index)
        rows.append(
            calibration_wash_fast_vector(
                initial_f,
                _cached_wash_vectors(seed),
                seed,
            )
        )
    return np.asarray(rows, dtype=float)


def _load_jobs(regime: str):
    geometry = json.loads(e22.CACHE.read_text())
    return [
        (regime, int(g["root"]))
        for g in geometry
        if g["regime"] == regime
    ]


def _audit_one(job):
    regime, root = job
    state, baseline = e22._restore_state_and_fasts(regime, root)
    baseline = np.asarray(baseline, dtype=float)
    fast = _fastpath_matrix(regime, root, state)

    if baseline.shape != (16, 49) or fast.shape != baseline.shape:
        raise AssertionError((regime, root, baseline.shape, fast.shape))

    row_equal = np.all(baseline == fast, axis=1)
    maxdiff = float(np.max(np.abs(baseline - fast)))

    b_subset, b_uniform = e22._adaptive_subset(baseline)
    f_subset, f_uniform = e22._adaptive_subset(fast)

    target_b = np.mean(baseline, axis=0)
    target_f = np.mean(fast, axis=0)
    b_weights, b_weighted = e23._convex_weights(
        baseline[list(b_subset)],
        target_b,
    )
    f_weights, f_weighted = e23._convex_weights(
        fast[list(f_subset)],
        target_f,
    )

    return {
        "regime": regime,
        "root": root,
        "proposal_vectors": 16,
        "mismatched_proposals": int(np.sum(~row_equal)),
        "matrix_equal": bool(np.array_equal(baseline, fast)),
        "max_abs_diff": maxdiff,
        "subset_equal": tuple(b_subset) == tuple(f_subset),
        "uniform_residual_equal": b_uniform == f_uniform,
        "weights_equal": bool(np.array_equal(b_weights, f_weights)),
        "weighted_residual_equal": b_weighted == f_weighted,
    }


def _write_jsonl(path: Path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as h:
        for row in rows:
            h.write(json.dumps(row, sort_keys=True) + "\n")


def _read_jsonl(path: Path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def _run_regime(regime: str, workers: int):
    out = ROOT / f"rows_{regime}.jsonl"
    if out.exists():
        raise FileExistsError(out)
    jobs = _load_jobs(regime)
    with get_context("fork").Pool(workers) as pool:
        rows = pool.map(_audit_one, jobs)
    _write_jsonl(out, rows)
    print(json.dumps({
        "status": "REGIME_EQUIVALENCE_AUDITED",
        "regime": regime,
        "states": len(rows),
        "proposal_vectors": 16 * len(rows),
        "mismatched_proposals": sum(r["mismatched_proposals"] for r in rows),
        "max_abs_diff": max(r["max_abs_diff"] for r in rows),
        "matrix_mismatches": sum(not r["matrix_equal"] for r in rows),
        "subset_mismatches": sum(not r["subset_equal"] for r in rows),
        "weight_mismatches": sum(not r["weights_equal"] for r in rows),
    }, indent=2, sort_keys=True))


def _finalize():
    rows = []
    expected = {"n6": 172, "n8": 216, "n10": 203}
    for regime in REGIMES:
        rr = _read_jsonl(ROOT / f"rows_{regime}.jsonl")
        if len(rr) != expected[regime]:
            raise AssertionError((regime, len(rr), expected[regime]))
        rows.extend(rr)

    proposal_vectors = sum(int(r["proposal_vectors"]) for r in rows)
    mismatched_proposals = sum(int(r["mismatched_proposals"]) for r in rows)
    max_abs_diff = max(float(r["max_abs_diff"]) for r in rows)
    matrix_mismatches = sum(not r["matrix_equal"] for r in rows)
    subset_mismatches = sum(not r["subset_equal"] for r in rows)
    uniform_residual_mismatches = sum(
        not r["uniform_residual_equal"] for r in rows
    )
    weight_mismatches = sum(not r["weights_equal"] for r in rows)
    weighted_residual_mismatches = sum(
        not r["weighted_residual_equal"] for r in rows
    )

    passed = (
        proposal_vectors == 591 * 16
        and mismatched_proposals == 0
        and max_abs_diff == 0.0
        and matrix_mismatches == 0
        and subset_mismatches == 0
        and uniform_residual_mismatches == 0
        and weight_mismatches == 0
        and weighted_residual_mismatches == 0
    )
    summary = {
        "status": "EQUIVALENCE-PASS" if passed else "EQUIVALENCE-FAIL",
        "states": len(rows),
        "proposal_vectors": proposal_vectors,
        "mismatched_proposals": mismatched_proposals,
        "max_abs_diff": max_abs_diff,
        "matrix_mismatches": matrix_mismatches,
        "subset_mismatches": subset_mismatches,
        "uniform_residual_mismatches": uniform_residual_mismatches,
        "weight_mismatches": weight_mismatches,
        "weighted_residual_mismatches": weighted_residual_mismatches,
        "scope": "calibration fast vector only; no Q/rank state equivalence claim",
    }
    (ROOT / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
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
            raise SystemExit("--regime required unless --finalize")
        _run_regime(args.regime, args.workers)


if __name__ == "__main__":
    main()
