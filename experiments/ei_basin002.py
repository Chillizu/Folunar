#!/usr/bin/env python3
"""Run frozen EI-BASIN-002 causal slow-gap intervention audit."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_basin002 import (
    WORLDS_PER_BLOCK,
    run_world,
    summarize,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-basin002-confirmatory-v1"),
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

    repo = Path.cwd()
    write_artifacts(args.output, rows, elapsed, repo)
    summary = summarize(rows, repo)

    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    print(f"population={summary['population']}")
    print(f"geometry={summary['geometry']}")
    print(f"causal={summary['causal']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
