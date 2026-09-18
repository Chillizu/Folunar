#!/usr/bin/env python3
"""Run frozen SK-001 v1 skill-to-tool emergence experiment."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from folunar.sk001 import FROZEN_SEEDS, run_experiment, write_run_artifacts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("mechanics", "confirmatory"), default="mechanics")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    seeds = 1 if args.mode == "mechanics" else FROZEN_SEEDS
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    output_dir = args.output or Path("runs") / f"sk001-{args.mode}-{stamp}"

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
    print(f"output={output_dir}")
    print(f"elapsed_seconds={elapsed:.3f}")
    print(f"S0-success={s['success']['S0']:.3f}")
    print(f"S1-success={s['success']['S1']:.3f}")
    print(f"S2-success={s['success']['S2']:.3f}")
    print(f"S2-cost={s['cost']['S2_mean_transfer_cost']:.3f}")
    print(f"compression={s['cost']['compression_ratio']:.3f}")
    print(f"stale-reuse={s['skill_tool']['stale_reuse_rate']:.3f}")
    print(f"automated_gate={s['gate']['automated_passes']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
