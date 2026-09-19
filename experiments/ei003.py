#!/usr/bin/env python3
"""Run frozen EI-003 consolidation experiment."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei003 import FROZEN_SEEDS, run_confirmatory, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", type=int, default=FROZEN_SEEDS)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei003-confirmatory-v1"),
    )
    args = parser.parse_args()

    results, elapsed = run_confirmatory(args.worlds)
    artifacts = write_artifacts(
        output_dir=args.output,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )
    summary = artifacts["summary"]
    print(f"output={args.output}")
    print(f"worlds={summary['worlds']}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print("---chapter1---")
    for key, value in summary["chapter1"].items():
        print(f"{key}={value}")
    print("---chapter2---")
    for key, value in summary["chapter2"].items():
        print(f"{key}={value}")
    print("---persistence---")
    for key, value in summary["persistence"].items():
        print(f"{key}={value}")
    for checkpoint, metrics in summary["stress"].items():
        print(f"---stress={checkpoint}---")
        for key, value in metrics.items():
            print(f"{key}={value}")
    print("---deltas---")
    for key, value in summary["deltas"].items():
        print(f"{key}={value}")
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
