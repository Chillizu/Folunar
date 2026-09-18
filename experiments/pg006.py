#!/usr/bin/env python3
"""Run the frozen PG-006 v1 plasticity closure experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.pg006 import FROZEN_SEEDS, run_experiment, write_run_artifacts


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
    output_dir = args.output or Path("runs") / f"pg006-{args.mode}-{stamp}"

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
    for name in ("Z0-C", "K0-C", "S3-A", "S3-B", "S3-C", "R3-C"):
        print(f"{name}={summary['rates'][name]['rate']:.3f}")
    print(f"S3-Z0-C={summary['s3_minus_z0_c']:.3f}")
    print(f"S3-K0-C={summary['s3_minus_k0_c']:.3f}")
    print(
        "restore_action_agreement="
        f"{summary['restore']['action_agreement_rate']:.3f}"
    )
    print(f"automated_gate={summary['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
