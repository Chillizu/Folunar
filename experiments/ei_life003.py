#!/usr/bin/env python3
"""Run frozen EI-LIFE-003 mixed-ecology capacity audit."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei_life003 import (
    WORLDS_PER_BLOCK,
    run_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-life003-confirmatory-v1"),
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(
            run_world,
            [
                (block, seed_index)
                for block in range(4)
                for seed_index in range(WORLDS_PER_BLOCK)
            ],
        )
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
    print(f"track_a={summary['track_a']}")
    print(f"slow_necessity={summary['slow_necessity']}")
    print(f"capacity={summary['capacity']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
