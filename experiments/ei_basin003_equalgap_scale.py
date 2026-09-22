#!/usr/bin/env python3
from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

import folunar.ei_basin003_equalgap as probe


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scale", type=float, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    probe.ORTH_SCALE = args.scale
    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(probe.WORLDS_PER_BLOCK)
    ]
    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(probe.run_equalgap_world, jobs)
    elapsed = time.perf_counter() - started
    summary = probe.write_equalgap_artifacts(args.output, rows)
    print(f"output={args.output}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
