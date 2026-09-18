#!/usr/bin/env python3
"""Run frozen IND-001 developmental individualization experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.ind001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("mechanics", "confirmatory"), default="mechanics")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"ind001-{args.mode}-{stamp}"

    results, elapsed = run_experiment(seeds=seeds)
    artifacts = write_run_artifacts(
        output_dir=output_dir,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )
    s = artifacts["summary"]
    m = s["metrics"]
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"primary-disagreement={m['primary_disagreement']:.3f}")
    print(f"A-life-alignment={m['a_life_alignment']:.3f}")
    print(f"B-life-alignment={m['b_life_alignment']:.3f}")
    print(f"A-post-common={m['a_post_common_accuracy']:.3f}")
    print(f"B-post-common={m['b_post_common_accuracy']:.3f}")
    print(f"post-common-disagreement={m['post_common_disagreement']:.3f}")
    print(f"automated_gate={s['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
