#!/usr/bin/env python3
"""Run frozen EI-BASIN-001 slow owner-gap capture audit."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_basin001 import (
    WORLDS_PER_BLOCK,
    run_calibration_world,
    run_holdout_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-basin001-confirmatory-v1"),
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    calibration_jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]
    holdout_jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        calibration = pool.starmap(
            run_calibration_world,
            calibration_jobs,
        )
        holdout = pool.starmap(
            run_holdout_world,
            holdout_jobs,
        )
    elapsed = time.perf_counter() - started

    artifacts = write_artifacts(
        args.output,
        calibration,
        holdout,
        elapsed,
        Path.cwd(),
    )
    summary = artifacts["summary"]

    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    print(f"capture_law={summary['capture_law']}")
    print(
        "next_same_classifier="
        f"{summary['next_same_classifier']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
