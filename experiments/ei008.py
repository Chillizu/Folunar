#!/usr/bin/env python3
"""Run frozen EI-008 intrinsic operator-manifold confirmatory tracks."""

from __future__ import annotations

import argparse
from multiprocessing import get_context
from pathlib import Path
import time

from folunar.ei008_runner import (
    TRACK_A_WORLDS,
    TRACK_B_WORLDS,
    TRACK_C_WORLDS_PER_BLOCK,
    run_track_a_world,
    run_track_b_world,
    run_track_c_world,
    write_artifacts,
)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei008-confirmatory-v1"),
    )
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        track_a = pool.map(
            run_track_a_world,
            range(TRACK_A_WORLDS),
        )
        track_b = pool.map(
            run_track_b_world,
            range(TRACK_B_WORLDS),
        )
        track_c = pool.starmap(
            run_track_c_world,
            [
                (block, seed_index)
                for block in range(4)
                for seed_index in range(TRACK_C_WORLDS_PER_BLOCK)
            ],
        )
    elapsed = time.perf_counter() - started

    artifacts = write_artifacts(
        args.output,
        track_a,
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
    print(f"state={summary['state']}")
    print(f"track_a_equivalence={summary['track_a']['equivalence']}")
    print(f"track_b_16384={summary['track_b']['checkpoints']['16384']}")
    print(f"track_c_repair={summary['track_c']['continuous_repair']}")
    print(f"track_c_equivalence={summary['track_c']['equivalence_ei007']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
