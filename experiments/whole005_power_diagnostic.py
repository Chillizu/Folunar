#!/usr/bin/env python3
"""Reporting-only WHOLE-005 v1 development power diagnostic.

No study world or stored world outcome is read. The calculation uses only the
frozen one-shot probe structure:
- under the mechanism-positive idealization PHI_ONLY succeeds with probability 1;
- after E removal and phi reset, E_ONLY has no target information and its fixed
  first native choice matches the correct one in 1 of 3 independently keyed
  tool-name permutations.
"""
from __future__ import annotations

from math import comb
import json

from scipy.stats import binom

P_E_ONLY = 1.0 / 3.0


def bootstrap_lower_exact(n: int, e_only_successes: int) -> float:
    p_diff = (n - e_only_successes) / n
    return float(binom.ppf(0.025, n, p_diff) / n)


def pass_given(n: int, e_only_successes: int) -> bool:
    e_rate = e_only_successes / n
    lower = bootstrap_lower_exact(n, e_only_successes)
    return e_rate <= 0.50 and lower > 0.20


def power(n: int) -> dict:
    total = 0.0
    accepted = []
    for k in range(n + 1):
        probability = comb(n, k) * (P_E_ONLY ** k) * ((1.0 - P_E_ONLY) ** (n - k))
        if pass_given(n, k):
            total += probability
            accepted.append(k)
    return {
        "n": n,
        "pass_probability": total,
        "accepted_e_only_success_counts": accepted,
        "max_accepted_e_only_success_count": max(accepted) if accepted else None,
    }


def main() -> None:
    result = {
        "status": "REPORTING_ONLY",
        "reads_study_worlds": False,
        "assumed_phi_only_success_probability": 1.0,
        "structural_e_only_first_choice_probability": P_E_ONLY,
        "criterion": "E_ONLY<=0.50 and exact percentile-bootstrap lower95(PHI_ONLY-E_ONLY)>0.20",
        "budgets": [power(n) for n in (8, 12, 16, 20, 24, 32)],
        "v1_observed_configuration_check": {
            "n": 8,
            "e_only_successes": 4,
            "exact_bootstrap_lower95": bootstrap_lower_exact(8, 4),
            "passes": pass_given(8, 4),
        },
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
