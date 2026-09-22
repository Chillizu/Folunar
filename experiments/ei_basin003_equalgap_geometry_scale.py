#!/usr/bin/env python3
from __future__ import annotations

import argparse
from multiprocessing import get_context

import folunar.ei_basin003_equalgap as probe


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scale", type=float, required=True)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()

    probe.ORTH_SCALE = args.scale
    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(probe.WORLDS_PER_BLOCK)
    ]
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(probe.run_geometry_world, jobs)
    print(probe.summarize_geometry(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
