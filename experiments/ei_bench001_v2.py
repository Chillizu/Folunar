#!/usr/bin/env python3
"""Run exploratory EI-BENCH-001 v2 null/identifiability audit."""

from __future__ import annotations

import argparse
from pathlib import Path

from folunar.ei_bench001_v2 import DEFAULT_WORLDS, run_exploratory, write_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worlds", type=int, default=DEFAULT_WORLDS)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("runs/ei-bench001-v2-null"),
    )
    args = parser.parse_args()

    results, elapsed = run_exploratory(args.worlds)
    artifacts = write_artifacts(
        output_dir=args.output,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )
    summary = artifacts["summary"]
    print(f"output={args.output}")
    print(f"worlds={summary['worlds']}")
    print(f"sequence_library_size={summary['sequence_library_size']}")
    print(f"elapsed_seconds={elapsed:.3f}")
    for chapter in ("chapter1", "chapter2"):
        print(f"---{chapter}---")
        for name, metrics in summary[chapter]["baselines"].items():
            print(
                f"{name}: top1={metrics['top1_open_rate']:.4f} "
                f"pairwise={metrics['pairwise_open_rate']:.4f} "
                f"clone_switch={metrics['clone_switch_rate']:.4f}"
            )
    print(f"benchmark_acceptance={summary['acceptance']['passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
