#!/usr/bin/env python3
"""Run frozen INT-001 slow-thinking to learned-intuition experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.int001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("mechanics", "confirmatory"), default="mechanics")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"int001-{args.mode}-{stamp}"

    results, elapsed = run_experiment(seeds=seeds)
    artifacts = write_run_artifacts(
        output_dir=output_dir,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )
    s = artifacts["summary"]
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"early-acc={s['metrics']['I1_early']['accuracy']:.3f}")
    print(f"late-acc={s['metrics']['I1_late']['accuracy']:.3f}")
    print(f"early-steps={s['metrics']['I1_early']['mean_steps']:.3f}")
    print(f"late-steps={s['metrics']['I1_late']['mean_steps']:.3f}")
    print(f"reset-steps={s['metrics']['reset_late']['mean_steps']:.3f}")
    print(f"compute-ratio={s['derived']['compute_ratio']:.3f}")
    print(f"automated_gate={s['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
