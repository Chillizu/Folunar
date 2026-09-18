#!/usr/bin/env python3
"""Run the frozen EX-001 v1 forgetting-pressure externalization experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.ex001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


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
    output_dir = args.output or Path("runs") / f"ex001-{args.mode}-{stamp}"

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
    for name in ("X0", "X1", "X2", "X2-meta-reset"):
        condition = summary["conditions"][name]
        print(
            f"{name}-pressure={condition['pressure_success']:.3f} "
            f"writes={condition['primary_write_rate']:.3f}"
        )
    print(
        "X2-X0-pressure="
        f"{summary['effects']['x2_minus_x0_pressure_success']:.3f}"
    )
    print(
        "X2-reset-pressure="
        f"{summary['effects']['x2_minus_meta_reset_pressure_success']:.3f}"
    )
    print(
        "X2-write-ratio-vs-X1="
        f"{summary['effects']['x2_primary_write_ratio_vs_x1']:.3f}"
    )
    print(f"automated_gate={summary['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
