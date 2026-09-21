#!/usr/bin/env python3
"""Analyze existing spent-root first-return mediation rows without rerunning worlds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics

from folunar.ei001 import _paired_bootstrap_mean_delta


PREFIXES = ("uncontrolled", "base_owner", "selected_owner", "competitor_owner")
METRICS = (
    "capture_from_t0",
    "selected_occupancy",
    "tail_capture_from_t1",
    "tail_selected_occupancy",
)


def _contrast(env: dict, prefix: str, metric: str) -> float:
    return float(env[f"{prefix}_up"][metric] - env[f"{prefix}_down"][metric])


def _world_values(rows: list[dict], prefix: str, metric: str) -> list[float]:
    return [
        statistics.fmean(_contrast(env, prefix, metric) for env in row["environments"])
        for row in rows
    ]


def _ci(values: list[float], seed: int) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=10_000,
        seed=seed,
    )


def analyze(rows: list[dict]) -> dict:
    eligible = [row for row in rows if row["eligible"] and row["environments"]]
    effects: dict[str, dict[str, dict[str, object]]] = {}
    for prefix_index, prefix in enumerate(PREFIXES):
        effects[prefix] = {}
        for metric_index, metric in enumerate(METRICS):
            values = _world_values(eligible, prefix, metric)
            effects[prefix][metric] = {
                "mean": statistics.fmean(values),
                "bootstrap_95": _ci(
                    values,
                    20_266_940 + 100 * prefix_index + metric_index,
                ),
            }

    uncontrolled_tail = _world_values(
        eligible, "uncontrolled", "tail_selected_occupancy"
    )
    base_tail = _world_values(
        eligible, "base_owner", "tail_selected_occupancy"
    )
    removed = [u - b for u, b in zip(uncontrolled_tail, base_tail)]
    mean_uncontrolled_tail = statistics.fmean(uncontrolled_tail)
    mean_base_tail = statistics.fmean(base_tail)

    by_block = {}
    for block in range(4):
        local = [row for row in eligible if row["block"] == block]
        by_block[str(block)] = {
            prefix: statistics.fmean(
                statistics.fmean(
                    _contrast(env, prefix, "tail_selected_occupancy")
                    for env in row["environments"]
                )
                for row in local
            )
            for prefix in PREFIXES
        }

    by_environment = {}
    for environment in range(4):
        by_environment[str(environment)] = {
            prefix: statistics.fmean(
                _contrast(
                    row["environments"][environment],
                    prefix,
                    "tail_selected_occupancy",
                )
                for row in eligible
            )
            for prefix in PREFIXES
        }

    env_count = sum(len(row["environments"]) for row in eligible)
    uncontrolled_first_mismatch = sum(
        env["uncontrolled_up"]["first_owner"]
        != env["uncontrolled_down"]["first_owner"]
        for row in eligible
        for env in row["environments"]
    )
    base_first_selected = sum(
        env["base_first_owner"] == row["selected_owner"]
        for row in eligible
        for env in row["environments"]
    )

    return {
        "population": {
            "eligible_worlds": len(eligible),
            "environment_branches": env_count,
        },
        "effects": effects,
        "first_return_mediation": {
            "metric": "tail_selected_occupancy",
            "uncontrolled_tail_effect": mean_uncontrolled_tail,
            "base_first_owner_matched_tail_effect": mean_base_tail,
            "absolute_removed": statistics.fmean(removed),
            "absolute_removed_bootstrap_95": _ci(removed, 20_266_950),
            "fraction_removed_point": (
                1.0 - mean_base_tail / mean_uncontrolled_tail
                if abs(mean_uncontrolled_tail) > 1e-15
                else None
            ),
            "fraction_remaining_point": (
                mean_base_tail / mean_uncontrolled_tail
                if abs(mean_uncontrolled_tail) > 1e-15
                else None
            ),
        },
        "by_block_tail_selected_occupancy": by_block,
        "by_environment_tail_selected_occupancy": by_environment,
        "first_return_diagnostics": {
            "uncontrolled_up_down_first_owner_mismatch": uncontrolled_first_mismatch,
            "uncontrolled_up_down_first_owner_mismatch_rate": (
                uncontrolled_first_mismatch / env_count if env_count else 0.0
            ),
            "base_first_owner_is_selected": base_first_selected,
            "base_first_owner_is_selected_rate": (
                base_first_selected / env_count if env_count else 0.0
            ),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("runs/ei-basin002-first-return-mediation-spent-v1/rows.jsonl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-basin002-first-return-mediation-spent-v1/analysis.json"),
    )
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in args.input.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    result = analyze(rows)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
