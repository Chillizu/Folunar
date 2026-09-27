#!/usr/bin/env python3
"""Spent-population oracle diagnostic for EI-BASIN-019 N10.

Question:
On the exact already-spent N10 primary states, does the full frozen B16
predictor itself clear the historical superiority-over-q50 bootstrap gate?

This is diagnostic only. It changes no frozen experiment or estimator.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

SOURCE = Path("runs/ei-basin019-poolsize-n10-heldout-v1/outcome_rows.jsonl")
OUT = Path("runs/ei-basin023-n10-b16-oracle-diagnostic-v1.json")
BOOTSTRAP_REPS = 100_000
BOOTSTRAP_SEED = 2_023_999


def _load():
    return [
        json.loads(x)
        for x in SOURCE.read_text().splitlines()
        if x.strip()
    ]


def _log_loss(k, p, n=16):
    return -(k * math.log(p) + (n - k) * math.log1p(-p)) / n


def _bootstrap(values, blocks):
    values = np.asarray(values, dtype=float)
    blocks = np.asarray(blocks, dtype=int)
    rng = np.random.default_rng(BOOTSTRAP_SEED)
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
        "mean": float(np.mean(values)),
        "lower95_one_sided": float(np.quantile(means, 0.05)),
        "upper95_one_sided": float(np.quantile(means, 0.95)),
        "two_sided_ci95": [
            float(np.quantile(means, 0.025)),
            float(np.quantile(means, 0.975)),
        ],
        "reps": BOOTSTRAP_REPS,
        "seed": BOOTSTRAP_SEED,
    }


def main():
    rows = [r for r in _load() if r["primary_eligible"]]
    values = []
    qloss = []
    bloss = []
    for r in rows:
        k = int(r["reexpression_count"])
        q = _log_loss(k, float(r["predictions"]["q50"]))
        b = _log_loss(k, float(r["predictions"]["b16"]))
        qloss.append(q)
        bloss.append(b)
        values.append(q - b)

    boot = _bootstrap(values, [r["block"] for r in rows])
    output = {
        "status": "SPENT_DIAGNOSTIC_ONLY",
        "source": str(SOURCE),
        "primary_states": len(rows),
        "by_block": {
            str(b): sum(r["block"] == b for r in rows)
            for b in range(4)
        },
        "mean_log_loss": {
            "q50": float(np.mean(qloss)),
            "b16": float(np.mean(bloss)),
        },
        "q50_minus_b16": boot,
        "historical_superiority_gate_passes": (
            boot["mean"] > 0
            and boot["lower95_one_sided"] > 0
        ),
    }
    OUT.write_text(
        json.dumps(output, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(output, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
