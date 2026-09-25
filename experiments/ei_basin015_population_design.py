#!/usr/bin/env python3
"""Eligibility-only population design for EI-BASIN-015.

Uses only EI-BASIN-014 calibration eligibility counts. No outcome effect sizes
or re-expression outcomes are used.
"""

from __future__ import annotations

import json
from pathlib import Path

from scipy.stats import beta, binom

ROWS = Path("runs/ei-basin014-boundary-coordinate-heldout-v1/rows.jsonl")

FORMAL_MIN_TOTAL = 48
FORMAL_MIN_PER_BLOCK = 10
STAGE1_PER_BLOCK = 64
STAGE2_TOTAL_PER_BLOCK = 112
CP_ONE_SIDED_CONFIDENCE = 0.90


def pass_prob(n_worlds: int, p: float) -> float:
    return float(1.0 - binom.cdf(FORMAL_MIN_PER_BLOCK - 1, n_worlds, p))


def main():
    rows = [json.loads(x) for x in ROWS.read_text().splitlines() if x.strip()]
    by_block = {}
    for block in range(4):
        block_rows = [r for r in rows if r["block"] == block]
        eligible = sum(
            r.get("primary_state") is not None
            and r.get("primary_exclusion_reason") is None
            for r in block_rows
        )
        by_block[block] = {
            "worlds": len(block_rows),
            "eligible": eligible,
            "yield": eligible / len(block_rows),
        }

    worst = min(by_block.values(), key=lambda r: r["yield"])
    k = worst["eligible"]
    n = worst["worlds"]
    alpha = 1.0 - CP_ONE_SIDED_CONFIDENCE
    lower = float(beta.ppf(alpha, k, n - k + 1))

    stage1_each_obs = pass_prob(STAGE1_PER_BLOCK, worst["yield"])
    stage1_joint_obs = stage1_each_obs ** 4
    stage1_each_lb = pass_prob(STAGE1_PER_BLOCK, lower)
    stage1_joint_lb = stage1_each_lb ** 4

    stage2_each_obs = pass_prob(STAGE2_TOTAL_PER_BLOCK, worst["yield"])
    stage2_joint_obs = stage2_each_obs ** 4
    stage2_each_lb = pass_prob(STAGE2_TOTAL_PER_BLOCK, lower)
    stage2_joint_lb = stage2_each_lb ** 4

    result = {
        "basis": "EI-BASIN-014 eligibility only; no outcome effect size used",
        "ei_basin014_by_block": by_block,
        "worst_observed_block_yield": worst["yield"],
        "worst_block_exact_one_sided_90pct_lower_bound": lower,
        "formal_gate": {
            "min_total": FORMAL_MIN_TOTAL,
            "min_per_block": FORMAL_MIN_PER_BLOCK,
        },
        "stage1": {
            "worlds_per_block": STAGE1_PER_BLOCK,
            "total_worlds": 4 * STAGE1_PER_BLOCK,
            "each_block_pass_prob_at_observed_worst_yield": stage1_each_obs,
            "joint_four_block_pass_prob_at_observed_worst_yield": stage1_joint_obs,
            "each_block_pass_prob_at_90pct_lower_yield": stage1_each_lb,
            "joint_four_block_pass_prob_at_90pct_lower_yield": stage1_joint_lb,
        },
        "stage2": {
            "total_worlds_per_block": STAGE2_TOTAL_PER_BLOCK,
            "additional_worlds_per_block": STAGE2_TOTAL_PER_BLOCK - STAGE1_PER_BLOCK,
            "total_worlds": 4 * STAGE2_TOTAL_PER_BLOCK,
            "each_block_pass_prob_at_observed_worst_yield": stage2_each_obs,
            "joint_four_block_pass_prob_at_observed_worst_yield": stage2_joint_obs,
            "each_block_pass_prob_at_90pct_lower_yield": stage2_each_lb,
            "joint_four_block_pass_prob_at_90pct_lower_yield": stage2_joint_lb,
        },
        "stopping_rule": (
            "After Stage 1 eligibility only, stop accrual iff the frozen formal "
            "population gate is already satisfied. Otherwise open Stage 2 to "
            "112 worlds/block. No outcome seeds may be generated or read before "
            "the final accrued population is frozen."
        ),
    }

    print(json.dumps(result, indent=2, sort_keys=True))
    Path(
        "runs/ei-basin014-boundary-coordinate-heldout-v1/"
        "ei_basin015_population_design_v1.json"
    ).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
