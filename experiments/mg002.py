#!/usr/bin/env python3
"""Run the frozen MG-002 v1 associative memory hardening experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.mg002 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--mode",
        choices=("mechanics", "confirmatory"),
        default="mechanics",
    )
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"mg002-{args.mode}-{stamp}"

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
    for name in ("B0-primary", "B1-primary", "B2-primary", "M1-primary"):
        print(f"{name}={summary['rates'][name]['rate']:.3f}")
    print(
        "B2-target-retrieved="
        f"{summary['rates']['B2-target-retrieved']['rate']:.3f}"
    )
    print(
        "M1-target-retrieved="
        f"{summary['rates']['M1-target-retrieved']['rate']:.3f}"
    )
    print(f"M1-B2-primary={summary['m1_minus_b2_primary']:.3f}")
    print(f"M1-stale={summary['rates']['M1-stale']['rate']:.3f}")
    print(
        "M1-unknown-intrusion="
        f"{summary['rates']['M1-unknown-intrusion']['rate']:.3f}"
    )
    print(f"automated_gate={summary['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
