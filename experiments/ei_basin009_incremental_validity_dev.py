#!/usr/bin/env python3
"""Development-only incremental-validity audit on spent EI-BASIN-008 states.

The primary model form is fixed before inspecting any incremental q50 result:
block-adjusted partial Spearman with baseline covariates
(slow separation, discovery step, owner-divergent discovery-step count).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

ROWS = Path("runs/ei-basin008-naturalistic-heldout-v1/rows.jsonl")
PERMUTATIONS = 100_000
PERMUTATION_SEED = 1_990_708_833


def average_ranks(values):
    values = np.asarray(values, dtype=float)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=float)
    i = 0
    while i < len(values):
        j = i + 1
        while j < len(values) and values[order[j]] == values[order[i]]:
            j += 1
        rank = 0.5 * ((i + 1) + j)
        ranks[order[i:j]] = rank
        i = j
    return ranks


def design_matrix(rows):
    slow = average_ranks([r["primary_state"]["slow_separation"] for r in rows])
    step = average_ranks([r["primary_state"]["discovery_step"] for r in rows])
    div = average_ranks([
        r["primary_state"]["owner_divergent_steps_before_selection"]
        for r in rows
    ])
    blocks = np.asarray([r["block"] for r in rows], dtype=int)

    cols = [
        np.ones(len(rows), dtype=float),
        slow,
        step,
        div,
    ]
    # Reference block 0; add block 1..3 fixed effects.
    for block in (1, 2, 3):
        cols.append((blocks == block).astype(float))
    return np.column_stack(cols), blocks


def residualize(values, design):
    beta, *_ = np.linalg.lstsq(design, values, rcond=None)
    fitted = design @ beta
    return values - fitted, fitted


def corr(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    denom = float(np.linalg.norm(x) * np.linalg.norm(y))
    if denom <= 1e-18:
        return math.nan
    return float((x @ y) / denom)


def main():
    rows = [
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    rows = [
        r for r in rows
        if r.get("primary_state") is not None
        and r.get("primary_exclusion_reason") is None
        and r["primary_state"].get("primary_eligible")
    ]

    design, blocks = design_matrix(rows)
    y_rank = average_ranks([
        r["primary_state"]["primary_Y_reexpression_rate"]
        for r in rows
    ])
    q_rank = average_ranks([
        r["primary_state"]["primary_X_q50"]
        for r in rows
    ])

    y_resid, y_fit = residualize(y_rank, design)
    q_resid, _ = residualize(q_rank, design)
    observed = corr(q_resid, y_resid)

    rank = int(np.linalg.matrix_rank(design))
    condition = float(np.linalg.cond(design))
    q_resid_fraction = float(
        np.linalg.norm(q_resid) / np.linalg.norm(q_rank - np.mean(q_rank))
    )

    # Development diagnostic only. This value must not be used to change
    # covariates, statistic, direction, or future population plan.
    rng = np.random.default_rng(PERMUTATION_SEED)
    groups = {
        block: np.flatnonzero(blocks == block)
        for block in sorted(set(blocks.tolist()))
    }
    extreme = 0
    for _ in range(PERMUTATIONS):
        permuted = y_resid.copy()
        for indices in groups.values():
            permuted[indices] = rng.permutation(y_resid[indices])
        y_star = y_fit + permuted
        y_star_resid, _ = residualize(y_star, design)
        stat = corr(q_resid, y_star_resid)
        if math.isfinite(stat) and stat <= observed:
            extreme += 1

    print("n", len(rows))
    print("design_shape", design.shape)
    print("design_rank", rank)
    print("design_condition", condition)
    print("q50_residual_fraction", q_resid_fraction)
    print("observed_partial_spearman", observed)
    print("freedman_lane_extreme", extreme)
    print("freedman_lane_p", (1 + extreme) / (1 + PERMUTATIONS))


if __name__ == "__main__":
    main()
