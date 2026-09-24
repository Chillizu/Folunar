#!/usr/bin/env python3
"""Exploratory piecewise reaction-chart coverage sweep after EI-BASIN-003.

Uses only the now-spent 240M-243M formal roots. Each lifetime/replay is built
once, then multiple target-gap shifts are evaluated on the same post-replay
bytes. No H=8 future trajectory is instantiated.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from multiprocessing import get_context
from pathlib import Path
import statistics

import numpy as np

from folunar.ei_basin002 import D_NORM_MIN, _apply_s_only, _owner_for_handle, _slow_owner_geometry
from folunar.ei_basin003 import (
    BLOCK_BASES,
    HELD_OUT_DIRECTION_INDICES,
    ORTHO_BASIS_COUNT,
    WORLDS_PER_BLOCK,
)
from folunar.ei_basin003_equalgap import _deterministic_orthobasis
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter
from folunar.ei008 import IntrinsicOperatorConsolidation

G_TOL = 1e-12


def _branch(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
    target_gap: float,
    base_owner_handle: str,
    base_other_handle: str,
    slow_norm: float,
) -> dict:
    state, only_s = _apply_s_only(payload, delta_s)
    gap, owner_handle, other_handle, _, _ = _slow_owner_geometry(
        state,
        life,
        selected_owner,
    )
    return {
        "gap": gap,
        "target_gap_error": gap - target_gap,
        "owner_handle": owner_handle,
        "other_handle": other_handle,
        "stable": (
            owner_handle == base_owner_handle
            and other_handle == base_other_handle
        ),
        "only_s": only_s,
        "perturbation_norm": float(np.linalg.norm(delta_s)),
        "perturbation_slow_ratio": (
            float(np.linalg.norm(delta_s)) / slow_norm
            if slow_norm > 0 else float("inf")
        ),
    }


def _evaluate_shift(
    *,
    block: int,
    seed_index: int,
    root: int,
    life,
    selected_owner: int,
    post: bytes,
    base_gap: float,
    owner_handle: str,
    other_handle: str,
    d: np.ndarray,
    slow_norm: float,
    basis: tuple[np.ndarray, ...],
    shift: float,
    orth_scale: float,
) -> dict:
    target_gap = base_gap + shift
    along = shift * d / float(d @ d)
    along_norm = float(np.linalg.norm(along))

    along_branch = _branch(
        post,
        life,
        selected_owner,
        along,
        target_gap,
        owner_handle,
        other_handle,
        slow_norm,
    )
    along_ok = (
        abs(along_branch["target_gap_error"]) <= G_TOL
        and along_branch["stable"]
    )

    branches = []
    for index in HELD_OUT_DIRECTION_INDICES:
        orth = orth_scale * along_norm * basis[index]
        for sign, delta in (
            ("plus", along + orth),
            ("minus", along - orth),
        ):
            item = _branch(
                post,
                life,
                selected_owner,
                delta,
                target_gap,
                owner_handle,
                other_handle,
                slow_norm,
            )
            item["direction"] = index
            item["sign"] = sign
            branches.append(item)

    orth_ok = all(
        abs(item["target_gap_error"]) <= G_TOL and item["stable"]
        for item in branches
    )

    reason = (
        "along_cell_cross"
        if not along_ok
        else "orth_cell_cross"
        if not orth_ok
        else "ok"
    )

    return {
        "block": block,
        "seed_index": seed_index,
        "root": root,
        "reason": reason,
        "d_norm": float(np.linalg.norm(d)),
        "base_gap": base_gap,
        "target_gap": target_gap,
        "along": along_branch,
        "branches": branches,
    }


def run_world_sweep(
    block: int,
    seed_index: int,
    shifts: tuple[float, ...],
    orth_scale: float,
) -> dict[str, dict]:
    root = BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)

    if selected_owner is None:
        return {
            f"{shift:.6f}": {
                "block": block,
                "seed_index": seed_index,
                "root": root,
                "reason": "no_selected_owner",
            }
            for shift in shifts
        }

    replay = IntrinsicOperatorConsolidation.restore(payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post = replay.serialize()
    base_gap, owner_handle, other_handle, d, _ = _slow_owner_geometry(
        replay,
        life,
        selected_owner,
    )
    d_norm = float(np.linalg.norm(d))

    if d_norm < D_NORM_MIN:
        return {
            f"{shift:.6f}": {
                "block": block,
                "seed_index": seed_index,
                "root": root,
                "reason": "d_norm_gate",
                "d_norm": d_norm,
            }
            for shift in shifts
        }

    slow_norm = float(np.linalg.norm(replay.s))
    basis = _deterministic_orthobasis(d, ORTHO_BASIS_COUNT)

    return {
        f"{shift:.6f}": _evaluate_shift(
            block=block,
            seed_index=seed_index,
            root=root,
            life=life,
            selected_owner=selected_owner,
            post=post,
            base_gap=base_gap,
            owner_handle=owner_handle,
            other_handle=other_handle,
            d=d,
            slow_norm=slow_norm,
            basis=basis,
            shift=shift,
            orth_scale=orth_scale,
        )
        for shift in shifts
    }


def summarize(rows: list[dict], shift: float, orth_scale: float) -> dict:
    active = [r for r in rows if r["reason"] != "no_selected_owner"]
    d_eligible = [r for r in active if r["reason"] != "d_norm_gate"]
    ok = [r for r in rows if r["reason"] == "ok"]
    reason_counts = Counter(r["reason"] for r in rows)

    branch_ratios = [
        b["perturbation_slow_ratio"]
        for r in d_eligible
        for b in r.get("branches", [])
    ]

    block_reports = {}
    for block in range(4):
        local = [r for r in rows if r["block"] == block]
        c = Counter(r["reason"] for r in local)
        block_reports[str(block)] = {
            "ok": c["ok"],
            "along_cell_cross": c["along_cell_cross"],
            "orth_cell_cross": c["orth_cell_cross"],
            "d_norm_gate": c["d_norm_gate"],
            "coverage_active": c["ok"] / len(local),
        }

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "shift": shift,
        "orth_scale": orth_scale,
        "worlds": len(rows),
        "active": len(active),
        "d_norm_eligible": len(d_eligible),
        "ok": len(ok),
        "coverage_active": len(ok) / len(active) if active else 0.0,
        "coverage_after_d_norm": len(ok) / len(d_eligible) if d_eligible else 0.0,
        "reason_counts": dict(reason_counts),
        "mean_branch_perturbation_slow_ratio": (
            statistics.fmean(branch_ratios) if branch_ratios else 0.0
        ),
        "max_branch_perturbation_slow_ratio": max(branch_ratios, default=0.0),
        "blocks": block_reports,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--shifts",
        type=float,
        nargs="+",
        default=[0.005, 0.01, 0.015, 0.02, 0.025, 0.03],
    )
    parser.add_argument("--orth-scale", type=float, default=5.0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    shifts = tuple(args.shifts)
    jobs = [
        (block, seed_index, shifts, args.orth_scale)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    with get_context("fork").Pool(args.workers) as pool:
        world_results = pool.starmap(run_world_sweep, jobs)

    all_rows = {
        f"{shift:.6f}": [
            result[f"{shift:.6f}"]
            for result in world_results
        ]
        for shift in shifts
    }
    summaries = {
        key: summarize(rows, float(key), args.orth_scale)
        for key, rows in all_rows.items()
    }

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summaries, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for shift, rows in all_rows.items():
            for row in rows:
                fh.write(json.dumps({"shift": shift, **row}, sort_keys=True) + "\n")

    for shift, summary in summaries.items():
        print(
            shift,
            "ok=",
            summary["ok"],
            "coverage=",
            f"{100*summary['coverage_active']:.2f}%",
            "reasons=",
            summary["reason_counts"],
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
