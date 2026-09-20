#!/usr/bin/env python3
"""Run frozen EI-CAP-002 affine slow-capacity audit."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_cap002 import (
    WORLDS_PER_BLOCK,
    run_track_a_world,
    run_track_b_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-cap002-confirmatory-v1"),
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
        calibration = pool.starmap(
            run_track_a_world,
            jobs,
        )
    with get_context("fork").Pool(args.workers) as pool:
        prediction = pool.starmap(
            run_track_b_world,
            jobs,
        )
    elapsed = time.perf_counter() - started

    artifacts = write_artifacts(
        args.output,
        calibration,
        prediction,
        elapsed,
        Path.cwd(),
    )
    summary = artifacts["summary"]

    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    print(f"calibration={summary['calibration']}")
    print(f"prediction={summary['prediction']}")
    print(f"behavior_mapping={summary['behavior_mapping']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
