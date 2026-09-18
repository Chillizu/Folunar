#!/usr/bin/env python3
"""Run the frozen MM-001 v1 grounded metamemory experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.mm001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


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
    output_dir = args.output or Path("runs") / f"mm001-{args.mode}-{stamp}"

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
    print(f"M0-accuracy={summary['classification']['m0_accuracy']:.3f}")
    print(f"M1-accuracy={summary['classification']['m1_accuracy']:.3f}")
    print(f"M1-macro-recall={summary['classification']['m1_macro_recall']:.3f}")
    print(
        "forgotten-vs-unknown-auroc="
        f"{summary['forgotten_vs_unknown']['familiarity_auroc']:.3f}"
    )
    print(f"brier={summary['calibration']['brier']:.3f}")
    print(f"ece={summary['calibration']['ece_10_bin']:.3f}")
    print(
        "forgotten-search="
        f"{summary['behavior']['forgotten_search_rate']:.3f}"
    )
    print(f"automated_gate={summary['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
