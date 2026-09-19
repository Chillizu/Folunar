#!/usr/bin/env python3
"""Run frozen EI-001 confirmatory experiment."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei001 import FROZEN_SEEDS, run_confirmatory, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", type=int, default=FROZEN_SEEDS)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei001-confirmatory-v1"),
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
    for phase in ("chapter1", "persistence", "chapter2", "structure"):
        print(f"---{phase}---")
        for key, value in summary["metrics"][phase].items():
            print(f"{key}={value}")
    print("---deltas---")
    for key, value in summary["deltas"].items():
        print(f"{key}={value}")
    print(f"gate_passes={summary['gate']['passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
