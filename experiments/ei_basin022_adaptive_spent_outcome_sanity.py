#!/usr/bin/env python3
"""Post-freeze spent outcome sanity for EI-BASIN-022 adaptive B8 quadrature.

The adaptive selector was frozen in commit 7744203 before this script reads
any future re-expression outcome.

This script does not modify or refit the selector or the frozen observational
model. It joins the frozen development predictions to already-spent N6/N8/N10
outcomes and evaluates the old transfer shape:
- adaptive B8 superior to q50;
- adaptive B8 non-inferior to full B16 with margin 0.01.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

DEV = Path("runs/ei-basin022-adaptive-fast-quadrature-dev-v1.json")
OUT = Path("runs/ei-basin022-adaptive-fast-quadrature-spent-sanity-v1.json")

SOURCES = {
    "n6": Path("runs/ei-basin019-poolsize-n6-heldout-v1/outcome_rows.jsonl"),
    "n8": Path("runs/ei-basin018-eight-context-heldout-v1/outcome_rows.jsonl"),
    "n10": Path("runs/ei-basin019-poolsize-n10-heldout-v1/outcome_rows.jsonl"),
}

BOOTSTRAP_REPS = 100_000
NONINFERIORITY_MARGIN = 0.01
SEEDS = {
    "n6": 2_022_006,
    "n8": 2_022_008,
    "n10": 2_022_010,
}


def _load_jsonl(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def _log_loss(k, p, n=16):
    return -(k * math.log(p) + (n - k) * math.log1p(-p)) / n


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


def main():
    dev = json.loads(DEV.read_text())
    if dev.get("outcomes_read") is not False:
        raise AssertionError("development artifact is not outcome-independent")
    if dev.get("selector_reads_boundary_values") is not False:
        raise AssertionError("selector boundary is not frozen as expected")

    dev_by_key = {
        (row["regime"], int(row["root"])): row
        for row in dev["rows"]
    }

    results = {}
    joined_rows = []

    for regime, path in SOURCES.items():
        outcome_rows = [
            row for row in _load_jsonl(path)
            if row["primary_eligible"]
        ]
        local = []
        for row in outcome_rows:
            key = (regime, int(row["root"]))
            d = dev_by_key[key]
            adaptive = float(d["predictions"]["adaptive_fast_mean8"])
            q50 = float(row["predictions"]["q50"])
            b16 = float(row["predictions"]["b16"])
            if abs(b16 - float(d["predictions"]["b16"])) > 1e-12:
                raise AssertionError((key, "b16 prediction mismatch"))

            k = int(row["reexpression_count"])
            losses = {
                "q50": _log_loss(k, q50),
                "adaptive": _log_loss(k, adaptive),
                "b16": _log_loss(k, b16),
            }
            local.append({
                "regime": regime,
                "root": int(row["root"]),
                "block": int(row["block"]),
                "reexpression_count": k,
                "predictions": {
                    "q50": q50,
                    "adaptive": adaptive,
                    "b16": b16,
                },
                "losses": losses,
            })

        blocks = [r["block"] for r in local]
        d_aq = [r["losses"]["q50"] - r["losses"]["adaptive"] for r in local]
        d_a16 = [r["losses"]["adaptive"] - r["losses"]["b16"] for r in local]
        boot_aq = _bootstrap(d_aq, blocks, SEEDS[regime])
        boot_a16 = _bootstrap(d_a16, blocks, SEEDS[regime] + 1)

        superior = (
            boot_aq["mean"] > 0
            and boot_aq["lower95_one_sided"] > 0
        )
        noninferior = (
            boot_a16["upper95_one_sided"] < NONINFERIORITY_MARGIN
        )

        results[regime] = {
            "n": len(local),
            "mean_log_loss": {
                name: float(np.mean([r["losses"][name] for r in local]))
                for name in ("q50", "adaptive", "b16")
            },
            "adaptive_over_q50": boot_aq,
            "adaptive_minus_b16": boot_a16,
            "old_transfer_shape": {
                "superiority_over_q50": superior,
                "noninferiority_to_b16": noninferior,
                "passes": superior and noninferior,
                "noninferiority_margin": NONINFERIORITY_MARGIN,
            },
        }
        joined_rows.extend(local)

    output = {
        "status": "POST_FREEZE_SPENT_SANITY_ONLY",
        "selector_freeze_commit": "7744203",
        "selector_refit": False,
        "model_refit": False,
        "results": results,
        "rows": joined_rows,
    }
    OUT.write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status": output["status"],
        "results": results,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
