#!/usr/bin/env python3
"""Run frozen EI-CHOICE-003 future-environment ensemble value audit."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_choice003 import (
    WORLDS_PER_BLOCK,
    run_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-choice003-confirmatory-v1"),
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(run_world, jobs)
    elapsed = time.perf_counter() - started

    artifacts = write_artifacts(
        args.output,
        rows,
        elapsed,
        Path.cwd(),
    )
    summary = artifacts["summary"]

    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    print(
        "expected_future_utility="
        f"{summary['expected_future_utility']}"
    )
    print(
        "environment_robustness="
        f"{summary['environment_robustness']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
