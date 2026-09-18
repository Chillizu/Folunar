#!/usr/bin/env python3
"""Run frozen ROOM-001 v2 productive autonomy experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.room001_v2 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("mechanics", "confirmatory"), default="mechanics")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"room001-v2-{args.mode}-{stamp}"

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
    s = artifacts["summary"]
    a2 = s["conditions"]["A2"]
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"A2-capture={a2['capture_rate']:.3f}")
    print(f"A2-late-capture={a2['late_capture_rate']:.3f}")
    print(f"A2-productivity={a2['productive_autonomy']:.3f}")
    print(f"A2-churn={a2['churn_rate']:.3f}")
    print(f"A2-noise-idle={a2['noise_idle_rate']:.3f}")
    print(
        "selected-enriched="
        f"{s['value_learning']['selected_enriched_world_rate']:.3f}"
    )
    print(f"automated_gate={s['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
