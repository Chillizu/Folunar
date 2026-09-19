#!/usr/bin/env python3
"""Run frozen EI-005 formal tracks A/B/C."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei005_runner import run_formal, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei005-confirmatory-v1"),
    )
    args = parser.parse_args()

    track_a, track_b, track_c, timings = run_formal()
    artifacts = write_artifacts(
        output_dir=args.output,
        track_a=track_a,
        track_b=track_b,
        track_c=track_c,
        timings=timings,
        repo=Path.cwd(),
    )
    summary = artifacts["summary"]

    print(f"output={args.output}")
    print(f"timings={timings}")
    print("---track_a---")
    print(summary["track_a"])
    print("---track_b_16384---")
    print(summary["track_b"]["checkpoints"]["16384"])
    print("---track_b_deltas---")
    print(summary["track_b"]["deltas"])
    print("---track_c---")
    print(summary["track_c"])
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
