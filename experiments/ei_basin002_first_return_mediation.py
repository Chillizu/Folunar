#!/usr/bin/env python3
"""Run spent-root EI-BASIN-002 first-return mediation feasibility."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_basin002_mediation import WORLDS_PER_BLOCK, run_world, write


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-basin002-first-return-mediation-spent-v1"),
    )
    parser.add_argument("--workers", type=int, default=4)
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
    summary = write(args.output, rows)

    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
