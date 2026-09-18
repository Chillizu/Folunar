#!/usr/bin/env python3
"""Run the MG-001 frozen baseline ladder."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.mg001 import (
    FROZEN_DELAYS,
    FROZEN_SEEDS_PER_DELAY,
    run_experiment,
    write_run_artifacts,
)


def parse_delays(value: str) -> tuple[int, ...]:
    return tuple(int(part.strip()) for part in value.split(",") if part.strip())


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("smoke", "confirmatory"), default="smoke")
    parser.add_argument("--seeds", type=int, default=8)
    parser.add_argument("--delays", type=parse_delays, default=(100, 1_000))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    if args.mode == "confirmatory":
        if args.seeds != 8 or args.delays != (100, 1_000):
            parser.error(
                "confirmatory mode uses the frozen configuration; do not pass "
                "--seeds or --delays"
            )
        seeds = FROZEN_SEEDS_PER_DELAY
        delays = FROZEN_DELAYS
    else:
        seeds = args.seeds
        delays = args.delays

    if seeds <= 0:
        parser.error("--seeds must be > 0")
    if any(delay < 100 for delay in delays):
        parser.error("MG-001 v1 requires delays >= 100")

    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"mg001-{args.mode}-{stamp}"
    trace_path = output_dir / "trace.jsonl"

    results, elapsed = run_experiment(
        delays=delays,
        seeds_per_delay=seeds,
        trace_path=trace_path,
    )
    artifacts = write_run_artifacts(
        output_dir=output_dir,
        results=results,
        elapsed_seconds=elapsed,
        mode=args.mode,
        repo=Path.cwd(),
        seeds_per_delay=seeds,
        delays=delays,
    )

    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    for delay, payload in artifacts["summary"]["by_delay"].items():
        rates = payload["baselines"]
        print(
            f"delay={delay} "
            f"B0={rates['B0']['rate']:.3f} "
            f"B1={rates['B1']['rate']:.3f} "
            f"B2={rates['B2']['rate']:.3f} "
            f"delta={payload['b2_delta']:.3f}"
        )
    if artifacts["summary"]["primary_gate"] is not None:
        print(
            "primary_numeric_gate="
            f"{artifacts['summary']['primary_gate']['passes_numeric_and_leakage_checks']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
