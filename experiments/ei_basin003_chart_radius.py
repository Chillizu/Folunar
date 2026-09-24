#!/usr/bin/env python3
"""Analytic piecewise reaction-chart radius probe for spent EI-BASIN-003 roots.

Exploratory only. Uses the now-spent 240M-243M formal roots. No H=8 future
trajectory is instantiated.

For a fixed slow-state direction p and dormant object coordinate z_h,

    score_h(t) = <s + t p, z_h>
               = score_h(0) + t <p, z_h>.

Therefore the current max identity within an owner set changes only at an
affine pairwise crossing. This script computes the first positive crossing
radius exactly for the selected-owner max and strongest-other max, then takes
the minimum across the ALONG branch and all held-out orthogonal +/- branches.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics

import numpy as np

from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import D_NORM_MIN, _owner_for_handle, _slow_owner_geometry
from folunar.ei_basin003 import (
    BLOCK_BASES,
    HELD_OUT_DIRECTION_INDICES,
    ORTHO_BASIS_COUNT,
    ORTH_SCALE,
    WORLDS_PER_BLOCK,
)
from folunar.ei_basin003_equalgap import _deterministic_orthobasis
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter

EPS = 1e-14
DEFAULT_SHIFTS = (0.005, 0.01, 0.015, 0.02, 0.025, 0.03)


@dataclass(frozen=True, slots=True)
class BranchRadius:
    name: str
    radius: float
    crossing_group: str | None
    incumbent: str | None
    challenger: str | None


@dataclass(frozen=True, slots=True)
class ChartRadiusWorld:
    block: int
    seed_index: int
    root: int
    active: bool
    d_norm_eligible: bool
    selected_owner: int | None
    base_gap: float | None
    d_norm: float
    along_radius: float
    chart_radius: float
    limiting_branch: str | None
    limiting_group: str | None
    limiting_incumbent: str | None
    limiting_challenger: str | None
    branches: tuple[BranchRadius, ...]


def _coords_for_handle(life, handle: str) -> np.ndarray:
    owner = life["owner"][handle]
    return life["coords"][owner][handle]


def _leader_crossing_radius(
    *,
    scores: dict[str, float],
    handles: list[str],
    leader: str,
    life,
    p: np.ndarray,
    group: str,
) -> tuple[float, str | None, str | None, str | None]:
    z_leader = _coords_for_handle(life, leader)
    leader_score = float(scores[leader])
    best_radius = math.inf
    best_challenger: str | None = None

    for challenger in handles:
        if challenger == leader:
            continue
        z_challenger = _coords_for_handle(life, challenger)
        margin = leader_score - float(scores[challenger])
        catchup_rate = float(p @ (z_challenger - z_leader))

        if catchup_rate <= EPS:
            continue

        # Baseline max selection guarantees margin >= 0 up to numerical noise.
        radius = max(0.0, margin) / catchup_rate
        if radius < best_radius:
            best_radius = radius
            best_challenger = challenger

    if best_challenger is None:
        return math.inf, None, None, None
    return best_radius, group, leader, best_challenger


def _branch_radius(
    *,
    name: str,
    p: np.ndarray,
    scores: dict[str, float],
    owner_handles: list[str],
    other_handles: list[str],
    owner_handle: str,
    other_handle: str,
    life,
) -> BranchRadius:
    owner_radius = _leader_crossing_radius(
        scores=scores,
        handles=owner_handles,
        leader=owner_handle,
        life=life,
        p=p,
        group="selected_owner",
    )
    other_radius = _leader_crossing_radius(
        scores=scores,
        handles=other_handles,
        leader=other_handle,
        life=life,
        p=p,
        group="other_owner_pool",
    )
    winner = min((owner_radius, other_radius), key=lambda item: item[0])
    return BranchRadius(
        name=name,
        radius=float(winner[0]),
        crossing_group=winner[1],
        incumbent=winner[2],
        challenger=winner[3],
    )


def run_world(block: int, seed_index: int) -> ChartRadiusWorld:
    root = BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)

    if selected_owner is None:
        return ChartRadiusWorld(
            block, seed_index, root, False, False, None, None, 0.0,
            0.0, 0.0, None, None, None, None, (),
        )

    replay = IntrinsicOperatorConsolidation.restore(payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    base_gap, owner_handle, other_handle, d, scores = _slow_owner_geometry(
        replay,
        life,
        selected_owner,
    )
    d_norm = float(np.linalg.norm(d))

    if d_norm < D_NORM_MIN:
        return ChartRadiusWorld(
            block, seed_index, root, True, False, selected_owner,
            base_gap, d_norm, 0.0, 0.0, None, None, None, None, (),
        )

    owner_handles = [
        record.object_handle
        for record in life["pool"]
        if life["owner"][record.object_handle] == selected_owner
    ]
    other_handles = [
        record.object_handle
        for record in life["pool"]
        if life["owner"][record.object_handle] != selected_owner
    ]

    unit_d = d / float(d @ d)
    basis = _deterministic_orthobasis(d, ORTHO_BASIS_COUNT)
    # For positive target-gap shift t:
    # ||t*d/||d||^2|| = t/||d||.
    orth_per_unit_shift = ORTH_SCALE / d_norm

    branch_dirs: list[tuple[str, np.ndarray]] = [("along", unit_d)]
    for index in HELD_OUT_DIRECTION_INDICES:
        orth = orth_per_unit_shift * basis[index]
        branch_dirs.append((f"orth{index}_plus", unit_d + orth))
        branch_dirs.append((f"orth{index}_minus", unit_d - orth))

    branches = tuple(
        _branch_radius(
            name=name,
            p=p,
            scores=scores,
            owner_handles=owner_handles,
            other_handles=other_handles,
            owner_handle=owner_handle,
            other_handle=other_handle,
            life=life,
        )
        for name, p in branch_dirs
    )
    by_name = {branch.name: branch for branch in branches}
    along_radius = by_name["along"].radius
    limiting = min(branches, key=lambda branch: branch.radius)

    return ChartRadiusWorld(
        block=block,
        seed_index=seed_index,
        root=root,
        active=True,
        d_norm_eligible=True,
        selected_owner=selected_owner,
        base_gap=base_gap,
        d_norm=d_norm,
        along_radius=along_radius,
        chart_radius=limiting.radius,
        limiting_branch=limiting.name,
        limiting_group=limiting.crossing_group,
        limiting_incumbent=limiting.incumbent,
        limiting_challenger=limiting.challenger,
        branches=branches,
    )


def _predicted_reason(row: ChartRadiusWorld, shift: float) -> str:
    if not row.active:
        return "no_selected_owner"
    if not row.d_norm_eligible:
        return "d_norm_gate"

    # Equality is a cell boundary. Treat it as outside the open local chart.
    if shift + EPS >= row.along_radius:
        return "along_cell_cross"
    if shift + EPS >= row.chart_radius:
        return "orth_cell_cross"
    return "ok"


def _load_observed(path: Path) -> dict[tuple[float, int], str]:
    observed: dict[tuple[float, int], str] = {}
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            row = json.loads(line)
            shift = float(row["shift"])
            observed[(shift, int(row["root"]))] = str(row["reason"])
    return observed


def summarize(
    rows: list[ChartRadiusWorld],
    shifts: tuple[float, ...],
    observed: dict[tuple[float, int], str] | None,
) -> dict:
    eligible = [row for row in rows if row.d_norm_eligible]
    finite = [row.chart_radius for row in eligible if math.isfinite(row.chart_radius)]

    shift_reports = {}
    exact_matches = 0
    exact_total = 0
    mismatch_examples = []

    for shift in shifts:
        reasons = [_predicted_reason(row, shift) for row in rows]
        report = {
            "predicted_ok": reasons.count("ok"),
            "predicted_coverage_active": reasons.count("ok") / 128.0,
            "predicted_along_cell_cross": reasons.count("along_cell_cross"),
            "predicted_orth_cell_cross": reasons.count("orth_cell_cross"),
            "predicted_d_norm_gate": reasons.count("d_norm_gate"),
        }

        if observed is not None:
            local_matches = 0
            local_total = 0
            for row, predicted in zip(rows, reasons):
                actual = observed.get((shift, row.root))
                if actual is None:
                    continue
                local_total += 1
                exact_total += 1
                if actual == predicted:
                    local_matches += 1
                    exact_matches += 1
                elif len(mismatch_examples) < 25:
                    mismatch_examples.append(
                        {
                            "shift": shift,
                            "root": row.root,
                            "predicted": predicted,
                            "actual": actual,
                            "along_radius": row.along_radius,
                            "chart_radius": row.chart_radius,
                            "limiting_branch": row.limiting_branch,
                        }
                    )
            report["observed_comparisons"] = local_total
            report["reason_accuracy"] = (
                local_matches / local_total if local_total else None
            )

        shift_reports[f"{shift:.6f}"] = report

    limiting_counts: dict[str, int] = {}
    limiting_group_counts: dict[str, int] = {}
    for row in eligible:
        if row.limiting_branch is not None:
            limiting_counts[row.limiting_branch] = (
                limiting_counts.get(row.limiting_branch, 0) + 1
            )
        if row.limiting_group is not None:
            limiting_group_counts[row.limiting_group] = (
                limiting_group_counts.get(row.limiting_group, 0) + 1
            )

    quantiles = {}
    if finite:
        arr = np.asarray(finite, dtype=float)
        for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95):
            quantiles[f"{q:.2f}"] = float(np.quantile(arr, q))

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "worlds": len(rows),
        "active": sum(row.active for row in rows),
        "d_norm_eligible": len(eligible),
        "finite_chart_radius": len(finite),
        "chart_radius_mean": statistics.fmean(finite) if finite else None,
        "chart_radius_quantiles": quantiles,
        "limiting_branch_counts": dict(sorted(limiting_counts.items())),
        "limiting_group_counts": dict(sorted(limiting_group_counts.items())),
        "shifts": shift_reports,
        "observed_reason_accuracy": (
            exact_matches / exact_total if exact_total else None
        ),
        "observed_comparisons": exact_total,
        "mismatch_examples": mismatch_examples,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument(
        "--shifts",
        nargs="+",
        type=float,
        default=list(DEFAULT_SHIFTS),
    )
    parser.add_argument(
        "--observed-rows",
        type=Path,
        default=None,
        help="Optional chart_sweep rows.jsonl for exact reason validation.",
    )
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.starmap(run_world, jobs)

    shifts = tuple(args.shifts)
    observed = (
        _load_observed(args.observed_rows)
        if args.observed_rows is not None
        else None
    )
    summary = summarize(rows, shifts, observed)

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(asdict(row), sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
