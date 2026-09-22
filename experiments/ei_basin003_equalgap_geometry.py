#!/usr/bin/env python3
"""Run spent-root equal-gap geometry feasibility only."""

from __future__ import annotations

import argparse
from multiprocessing import get_context

from folunar.ei_basin003_equalgap import (
    WORLDS_PER_BLOCK,
    run_geometry_world,
    summarize_geometry,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(run_geometry_world, jobs)

    summary = summarize_geometry(rows)
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
