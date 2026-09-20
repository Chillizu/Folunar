#!/usr/bin/env python3
"""Run frozen EI-LIFE-001 lifetime-dynamics experiment."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_life001 import (
    WORLDS_PER_BLOCK,
    run_track_b_world,
    run_track_c_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-life001-confirmatory-v1"),
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    track_b_jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]
    track_c_jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        track_b = pool.starmap(run_track_b_world, track_b_jobs)
        track_c = pool.starmap(run_track_c_world, track_c_jobs)
    elapsed = time.perf_counter() - started

    artifacts = write_artifacts(
        args.output,
        track_b,
        track_c,
        elapsed,
        Path.cwd(),
    )
    summary = artifacts["summary"]
    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    print(f"track_b={summary['track_b']}")
    print(f"track_c={summary['track_c']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
