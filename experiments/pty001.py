#!/usr/bin/env python3
"""Run the frozen PTY-001 v1 raw affordance experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.pty001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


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
    output_dir = args.output or Path("runs") / f"pty001-{args.mode}-{stamp}"

    results, elapsed = run_experiment(seeds=seeds)
    artifacts = write_run_artifacts(
        output_dir=output_dir,
        results=results,
        elapsed_seconds=elapsed,
        repo=Path.cwd(),
    )
    summary = artifacts["summary"]
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(
        "B-mapped="
        f"{summary['affordance']['mapped_all_rate']:.3f} "
        f"mean-probes={summary['affordance']['mean_probes_to_affordance']:.3f}"
    )
    print(
        "unseen-tool "
        f"A={summary['unseen_tool']['A']:.3f} "
        f"B0={summary['unseen_tool']['B0']:.3f} "
        f"B={summary['unseen_tool']['B']:.3f}"
    )
    print(
        "prediction-B="
        f"{summary['action_effect_prediction']['B']:.3f}"
    )
    print(
        "self-causality "
        f"B0={summary['self_causality']['B0_combined']:.3f} "
        f"B={summary['self_causality']['B_combined']:.3f}"
    )
    print(f"automated_gate={summary['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
