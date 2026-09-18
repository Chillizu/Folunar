#!/usr/bin/env python3
"""Run the frozen PG-001 v1 confirmatory experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.pg001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("mechanics", "confirmatory"), default="mechanics")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"pg001-{args.mode}-{stamp}"

    results, elapsed = run_experiment(
        seeds=seeds,
        trace_path=output_dir / "trace.jsonl",
    )
    artifacts = write_run_artifacts(
        output_dir=output_dir,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )

    summary = artifacts["summary"]
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    for name, payload in summary["primary_rates"].items():
        print(f"{name}={payload['rate']:.3f}")
    print(f"P2-P0={summary['p2_minus_p0']:.3f}")
    print(f"P2-P2reset={summary['p2_minus_reset']:.3f}")
    print(f"primary_gate={summary['gate']['passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
