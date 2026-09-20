#!/usr/bin/env python3
"""Run frozen EI-MEAS-001 measurement-resolution audit."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei_meas001 import run_all, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-meas001-confirmatory-v1"),
    )
    args = parser.parse_args()

    rows, elapsed = run_all()
    artifacts = write_artifacts(
        args.output,
        rows,
        elapsed,
        Path.cwd(),
    )
    summary = artifacts["summary"]
    print(f"output={args.output}")
    print(f"worlds={summary['worlds']}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print("ei005_stability=", summary["ei005"]["stability"])
    print("ei007_stability=", summary["ei007"]["stability"])
    print("repair=", summary["repair"])
    print(f"gate_passes={summary['gate']['passes']}")
    print(f"failed_checks={summary['gate']['failed_checks']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
