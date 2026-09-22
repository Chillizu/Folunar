#!/usr/bin/env python3
from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_basin003 import (
    WORLDS_PER_BLOCK,
    run_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(run_world, jobs)
    elapsed = time.perf_counter() - started

    summary = write_artifacts(args.output, rows, elapsed, repo)
    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
