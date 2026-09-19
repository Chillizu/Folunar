#!/usr/bin/env python3
"""Run frozen EI-004 multi-disposition capacity stress."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei004 import FROZEN_SEEDS, run_confirmatory, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", type=int, default=FROZEN_SEEDS)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei004-confirmatory-v1"),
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
    print("---single---")
    for key, value in summary["single_disposition"].items():
        print(f"{key}={value}")
    print("---coexistence---")
    print(summary["coexistence"])
    print("---selective_revision---")
    print(summary["selective_revision"])
    print("---fast_isolation---")
    print(summary["fast_isolation"])
    print("---order_diagnostics---")
    print(summary["order_diagnostics"])
    print("---bootstrap---")
    print(summary["bootstrap"])
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
