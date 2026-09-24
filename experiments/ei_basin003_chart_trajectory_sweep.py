#!/usr/bin/env python3
"""Spent-root H=8 trajectory sweep over local chart radius after EI-BASIN-003.

This is exploratory only. It reuses the now-spent 240M-243M formal roots and
their already-spent future environments. It does not open a fresh namespace,
modify EI-008, or alter the frozen EI-BASIN-003 formal result.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from multiprocessing import get_context
from pathlib import Path
import time

import folunar.ei_basin003 as formal
import folunar.ei_basin003_equalgap as equalgap


def _run_shift(
    shift: float,
    workers: int,
    repo: Path,
) -> tuple[list[formal.Basin003World], dict[str, object], float]:
    # Exploratory parameterization on spent roots only. fork workers inherit
    # this value before any world is constructed.
    formal.TARGET_G_SHIFT = shift
    # _branch_geometry lives in ei_basin003_equalgap and computes the
    # reporting-only orthogonal_dot using that module's TARGET_G_SHIFT.
    # Keep the exploratory parameterization synchronized across both modules.
    equalgap.TARGET_G_SHIFT = shift
    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(formal.WORLDS_PER_BLOCK)
    ]
    started = time.perf_counter()
    with get_context("fork").Pool(workers) as pool:
        rows = pool.starmap(formal.run_world, jobs)
    elapsed = time.perf_counter() - started
    summary = formal.summarize(rows, repo)
    return rows, summary, elapsed


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--shifts",
        nargs="+",
        type=float,
        default=[0.01, 0.02],
    )
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    args.output.mkdir(parents=True, exist_ok=False)

    summaries: dict[str, object] = {}
    row_payloads: dict[str, list[formal.Basin003World]] = {}

    for shift in args.shifts:
        rows, summary, elapsed = _run_shift(shift, args.workers, repo)
        key = f"{shift:.6f}"
        summaries[key] = {
            "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
            "shift": shift,
            "elapsed_seconds": elapsed,
            "diagnostic_summary": summary,
        }
        row_payloads[key] = rows
        print(
            key,
            "eligible=",
            summary["population"]["eligible"],
            "coverage=",
            f"{100*summary['population']['eligibility_rate']:.2f}%",
            "mean_capture_abs_diff=",
            f"{summary['equivalence']['mean_capture_abs_diff']:.6f}",
            "formal_gate_shape_only=",
            summary["gate"]["passes"],
        )

    (args.output / "summary.json").write_text(
        json.dumps(summaries, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for shift, rows in row_payloads.items():
            for row in rows:
                fh.write(
                    json.dumps(
                        {"shift": shift, **asdict(row)},
                        sort_keys=True,
                    )
                    + "\n"
                )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
