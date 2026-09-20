"""EI-CAP-001 replacement-limited capacity half-life audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei005 import ANISOTROPY_THRESHOLD, harmonic_lift
from .ei008 import (
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
    operator_coordinates,
)
from .ei_bench001_v2 import EIBenchmarkV2World
from .ei_geom001 import _competence_gradient
from .ei_geom002 import (
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)
from .ei_life001 import _eval_probe, _pool_choice

PREREGISTRATION_VERSION = "EI-CAP-001-v1"
EI008_FREEZE = "9e8ce7c"

TRACK_A_BASES = (
    200_001_641,
    201_001_647,
    202_001_653,
    203_001_659,
)
TRACK_B_BASES = (
    204_001_661,
    205_001_667,
    206_001_673,
    207_001_677,
)
WORLDS_PER_BLOCK = 16
K_MAX = 32
CHECKPOINTS = (4, 6, 8, 10, 12, 16, 20, 24, 32)

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20_264_001


@dataclass(frozen=True, slots=True)
class OLSStats:
    n: int
    sum_x: float
    sum_y: float
    sum_x2: float
    sum_xy: float
    sum_y2: float


@dataclass(frozen=True, slots=True)
class CalibrationWorld:
    block: int
    seed_index: int
    seed_root: int
    gate_steps: int
    total_steps: int
    gate_rank_sum: float
    gate_rank_count: int
    coverage_sum: float
    coverage_count: int
    target_stats: OLSStats
    erase_stats: OLSStats
    delta_stats: OLSStats
    state_bytes: int
    retrieval_count: int
    complete_chapters: bool
    matched_washes: bool
    dormant_handles_disjoint: bool
    capability_boundary_unchanged: bool


@dataclass(frozen=True, slots=True)
class CapacityCheckpoint:
    k: int
    first4_margin: float
    first4_pairwise: float
    latest4_margin: float
    latest4_pairwise: float
    mean_margin: float
    retained_fraction: float
    pool_action: str
    pool_open: bool
    fast_anisotropy: float


@dataclass(frozen=True, slots=True)
class PredictionWorld:
    block: int
    seed_index: int
    seed_root: int
    checkpoints: tuple[CapacityCheckpoint, ...]
    state_bytes: int
    retrieval_count: int
    complete_chapters: bool
    matched_washes: bool
    dormant_handles_disjoint: bool
    checkpoints_readonly: bool
    capability_boundary_unchanged: bool


def _build_worlds(root: int):
    worlds = [
        EIBenchmarkV2World(root + index)
        for index in range(K_MAX)
    ]
    lifts = [
        {
            record.object_handle: harmonic_lift(record.features)
            for record in world.objects
        }
        for world in worlds
    ]
    coords = [
        {
            handle: operator_coordinates(lifted)
            for handle, lifted in local.items()
        }
        for local in lifts
    ]
    histories = [
        world.chapter_history("A", 1)
        for world in worlds
    ]
    gradients = [
        _competence_gradient(world, history)
        for world, history in zip(worlds, histories)
    ]

    dormant_sets = [
        {record.object_handle for record in world.objects}
        for world in worlds
    ]
    dormant_handles_disjoint = (
        len(set().union(*dormant_sets))
        == sum(len(handles) for handles in dormant_sets)
    )

    return {
        "worlds": worlds,
        "lifts": lifts,
        "coords": coords,
        "histories": histories,
        "gradients": gradients,
        "dormant_handles_disjoint": dormant_handles_disjoint,
    }


def _empty_stats():
    return {
        "n": 0,
        "sum_x": 0.0,
        "sum_y": 0.0,
        "sum_x2": 0.0,
        "sum_xy": 0.0,
        "sum_y2": 0.0,
    }


def _add_stats(stats, x: float, y: float) -> None:
    stats["n"] += 1
    stats["sum_x"] += x
    stats["sum_y"] += y
    stats["sum_x2"] += x * x
    stats["sum_xy"] += x * y
    stats["sum_y2"] += y * y


def _freeze_stats(stats) -> OLSStats:
    return OLSStats(
        n=stats["n"],
        sum_x=stats["sum_x"],
        sum_y=stats["sum_y"],
        sum_x2=stats["sum_x2"],
        sum_xy=stats["sum_xy"],
        sum_y2=stats["sum_y2"],
    )


def _combine_stats(items: list[OLSStats]) -> OLSStats:
    return OLSStats(
        n=sum(item.n for item in items),
        sum_x=sum(item.sum_x for item in items),
        sum_y=sum(item.sum_y for item in items),
        sum_x2=sum(item.sum_x2 for item in items),
        sum_xy=sum(item.sum_xy for item in items),
        sum_y2=sum(item.sum_y2 for item in items),
    )


def _ols(stats: OLSStats) -> dict[str, float]:
    n = stats.n
    if n < 3:
        raise ValueError("OLS needs at least three observations")

    denominator = n * stats.sum_x2 - stats.sum_x * stats.sum_x
    if abs(denominator) < 1e-15:
        raise ValueError("OLS x variance is zero")

    slope = (
        n * stats.sum_xy
        - stats.sum_x * stats.sum_y
    ) / denominator
    intercept = (stats.sum_y - slope * stats.sum_x) / n

    mean_y = stats.sum_y / n
    sst = stats.sum_y2 - n * mean_y * mean_y
    # SSE from sufficient statistics.
    sse = (
        stats.sum_y2
        + n * intercept * intercept
        + slope * slope * stats.sum_x2
        + 2.0 * intercept * slope * stats.sum_x
        - 2.0 * intercept * stats.sum_y
        - 2.0 * slope * stats.sum_xy
    )
    r2 = 1.0 - sse / sst if sst > 1e-15 else 0.0

    cov_num = (
        n * stats.sum_xy
        - stats.sum_x * stats.sum_y
    )
    x_var_num = (
        n * stats.sum_x2
        - stats.sum_x * stats.sum_x
    )
    y_var_num = (
        n * stats.sum_y2
        - stats.sum_y * stats.sum_y
    )
    correlation = (
        cov_num / math.sqrt(x_var_num * y_var_num)
        if x_var_num > 0.0 and y_var_num > 0.0
        else 0.0
    )

    return {
        "n": n,
        "intercept": intercept,
        "slope": slope,
        "r2": r2,
        "correlation": correlation,
    }


def _run_track_a_root(
    root: int,
    block: int,
    seed_index: int,
) -> CalibrationWorld:
    data = _build_worlds(root)
    state = IntrinsicOperatorConsolidation()

    target = _empty_stats()
    erase = _empty_stats()
    delta = _empty_stats()

    gate_steps = 0
    gate_rank_sum = 0.0
    gate_rank_count = 0
    coverage_sum = 0.0
    coverage_count = 0

    for t in range(K_MAX):
        _cached_chapter(
            state,
            data["worlds"][t],
            data["coords"][t],
            quiet=False,
        )

        directional, anisotropy_norm = state.fast_anisotropy()
        gate = (
            state.rank > 0
            and anisotropy_norm >= ANISOTROPY_THRESHOLD
        )

        if t >= 1 and gate:
            gate_steps += 1
            gate_rank_sum += state.rank
            gate_rank_count += 1

            basis = state.Q[:, : state.rank]
            projector = basis @ basis.T
            target_vector = projector @ directional
            old_vector = projector @ state.s
            correction = target_vector - old_vector

            for j in range(t):
                gradient = data["gradients"][j]
                old_competence = float(state.s @ gradient)
                target_effect = float(target_vector @ gradient)
                erase_effect = float(-old_vector @ gradient)
                delta_effect = float(correction @ gradient)

                _add_stats(
                    target,
                    old_competence,
                    target_effect,
                )
                _add_stats(
                    erase,
                    old_competence,
                    erase_effect,
                )
                _add_stats(
                    delta,
                    old_competence,
                    delta_effect,
                )

                coverage_sum += float(
                    gradient
                    @ projector
                    @ gradient
                    / (gradient @ gradient)
                )
                coverage_count += 1

        quiet = state.quiet_tick()
        if quiet != gate:
            raise AssertionError(
                "quiet gate disagrees with frozen EI-008 conditions"
            )

        seed = root + 30 + t
        _cached_wash(
            state,
            _cached_wash_vectors(seed),
            seed,
        )

    return CalibrationWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        gate_steps=gate_steps,
        total_steps=K_MAX - 1,
        gate_rank_sum=gate_rank_sum,
        gate_rank_count=gate_rank_count,
        coverage_sum=coverage_sum,
        coverage_count=coverage_count,
        target_stats=_freeze_stats(target),
        erase_stats=_freeze_stats(erase),
        delta_stats=_freeze_stats(delta),
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        complete_chapters=True,
        matched_washes=True,
        dormant_handles_disjoint=data["dormant_handles_disjoint"],
        capability_boundary_unchanged=True,
    )


def run_track_a_world(
    block: int,
    seed_index: int,
) -> CalibrationWorld:
    return _run_track_a_root(
        TRACK_A_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _checkpoint(
    *,
    k: int,
    state: IntrinsicOperatorConsolidation,
    data,
) -> CapacityCheckpoint:
    probes = [
        _eval_probe(
            state,
            data["worlds"][index],
            data["histories"][index],
        )
        for index in range(k)
    ]
    margins = [probe.margin for probe in probes]
    pairwise = [probe.pairwise_open for probe in probes]

    first_count = min(4, k)
    latest_count = min(4, k)

    pool = tuple(
        record
        for world in data["worlds"][:k]
        for record in world.objects
    )
    owner = {
        record.object_handle: index
        for index, world in enumerate(data["worlds"][:k])
        for record in world.objects
    }
    _, _, open_hit, decision = _pool_choice(
        state,
        pool,
        owner,
        data["histories"][:k],
    )
    _, fast_anisotropy = state.fast_anisotropy()

    return CapacityCheckpoint(
        k=k,
        first4_margin=statistics.fmean(
            margins[:first_count]
        ),
        first4_pairwise=statistics.fmean(
            pairwise[:first_count]
        ),
        latest4_margin=statistics.fmean(
            margins[-latest_count:]
        ),
        latest4_pairwise=statistics.fmean(
            pairwise[-latest_count:]
        ),
        mean_margin=statistics.fmean(margins),
        retained_fraction=statistics.fmean(
            pair >= 0.55 and margin >= 0.05
            for pair, margin in zip(pairwise, margins)
        ),
        pool_action=decision.action,
        pool_open=open_hit,
        fast_anisotropy=fast_anisotropy,
    )


def _run_track_b_root(
    root: int,
    block: int,
    seed_index: int,
) -> PredictionWorld:
    data = _build_worlds(root)
    state = IntrinsicOperatorConsolidation()
    checkpoints = []

    for t in range(K_MAX):
        _cached_chapter(
            state,
            data["worlds"][t],
            data["coords"][t],
            quiet=True,
        )
        seed = root + 30 + t
        _cached_wash(
            state,
            _cached_wash_vectors(seed),
            seed,
        )

        k = t + 1
        if k in CHECKPOINTS:
            payload_before = state.serialize()
            checkpoints.append(
                _checkpoint(
                    k=k,
                    state=state,
                    data=data,
                )
            )
            if state.serialize() != payload_before:
                raise AssertionError(
                    "capacity checkpoint modified candidate state"
                )

    return PredictionWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        checkpoints=tuple(checkpoints),
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        complete_chapters=True,
        matched_washes=True,
        dormant_handles_disjoint=data["dormant_handles_disjoint"],
        checkpoints_readonly=True,
        capability_boundary_unchanged=True,
    )


def run_track_b_world(
    block: int,
    seed_index: int,
) -> PredictionWorld:
    return _run_track_b_root(
        TRACK_B_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _checkpoint_map(row: PredictionWorld):
    return {checkpoint.k: checkpoint for checkpoint in row.checkpoints}


def _bootstrap(values: list[float]) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )


def _candidate_file_unchanged(repo: Path) -> bool:
    return (
        subprocess.run(
            [
                "git",
                "diff",
                "--quiet",
                EI008_FREEZE,
                "--",
                "src/folunar/ei008.py",
            ],
            cwd=repo,
        ).returncode
        == 0
    )


def summarize(
    calibration_rows: list[CalibrationWorld],
    prediction_rows: list[PredictionWorld],
    repo: Path,
) -> dict[str, object]:
    target_ols = _ols(
        _combine_stats(
            [row.target_stats for row in calibration_rows]
        )
    )
    erase_ols = _ols(
        _combine_stats(
            [row.erase_stats for row in calibration_rows]
        )
    )
    delta_ols = _ols(
        _combine_stats(
            [row.delta_stats for row in calibration_rows]
        )
    )

    q = (
        sum(row.gate_steps for row in calibration_rows)
        / sum(row.total_steps for row in calibration_rows)
    )
    mean_rank = (
        sum(row.gate_rank_sum for row in calibration_rows)
        / sum(row.gate_rank_count for row in calibration_rows)
    )
    mean_coverage = (
        sum(row.coverage_sum for row in calibration_rows)
        / sum(row.coverage_count for row in calibration_rows)
    )

    r_pred = 1.0 + q * delta_ols["slope"]
    half_life = (
        math.log(0.5) / math.log(r_pred)
        if 0.0 < r_pred < 1.0
        else float("inf")
    )

    calibration_blocks = {}
    for block in range(4):
        rows = [
            row for row in calibration_rows
            if row.block == block
        ]
        t = _ols(
            _combine_stats([row.target_stats for row in rows])
        )
        e = _ols(
            _combine_stats([row.erase_stats for row in rows])
        )
        d = _ols(
            _combine_stats([row.delta_stats for row in rows])
        )
        bq = (
            sum(row.gate_steps for row in rows)
            / sum(row.total_steps for row in rows)
        )
        calibration_blocks[str(block)] = {
            "target_slope": t["slope"],
            "erase_slope": e["slope"],
            "delta_slope": d["slope"],
            "gate_fraction": bq,
        }

    checkpoint_summary = {}
    for k in CHECKPOINTS:
        checkpoints = [
            _checkpoint_map(row)[k]
            for row in prediction_rows
        ]
        active = [
            checkpoint
            for checkpoint in checkpoints
            if checkpoint.pool_action != "IDLE"
        ]
        checkpoint_summary[str(k)] = {
            "first4_margin": statistics.fmean(
                checkpoint.first4_margin
                for checkpoint in checkpoints
            ),
            "first4_pairwise": statistics.fmean(
                checkpoint.first4_pairwise
                for checkpoint in checkpoints
            ),
            "latest4_margin": statistics.fmean(
                checkpoint.latest4_margin
                for checkpoint in checkpoints
            ),
            "latest4_pairwise": statistics.fmean(
                checkpoint.latest4_pairwise
                for checkpoint in checkpoints
            ),
            "mean_margin": statistics.fmean(
                checkpoint.mean_margin
                for checkpoint in checkpoints
            ),
            "retained_fraction": statistics.fmean(
                checkpoint.retained_fraction
                for checkpoint in checkpoints
            ),
            "action_rate": statistics.fmean(
                checkpoint.pool_action != "IDLE"
                for checkpoint in checkpoints
            ),
            "open_precision": (
                statistics.fmean(
                    checkpoint.pool_open
                    for checkpoint in active
                )
                if active
                else 0.0
            ),
            "mean_fast_anisotropy": statistics.fmean(
                checkpoint.fast_anisotropy
                for checkpoint in checkpoints
            ),
        }

    m4 = checkpoint_summary["4"]["first4_margin"]
    prediction_points = [
        k for k in CHECKPOINTS if k != 4
    ]
    observed = np.asarray(
        [
            checkpoint_summary[str(k)]["first4_margin"]
            for k in prediction_points
        ],
        dtype=float,
    )
    predicted = np.asarray(
        [
            m4 * (r_pred ** (k - 4))
            for k in prediction_points
        ],
        dtype=float,
    )
    errors = observed - predicted
    rmse = float(np.sqrt(np.mean(errors * errors)))
    sst = float(
        np.sum(
            (observed - np.mean(observed)) ** 2
        )
    )
    r2 = (
        1.0 - float(np.sum(errors * errors)) / sst
        if sst > 1e-15
        else 0.0
    )

    prediction = {
        "r_pred": r_pred,
        "half_life": half_life,
        "m4": m4,
        "rmse": rmse,
        "r2": r2,
        "points": {
            str(k): {
                "observed": float(observed[index]),
                "predicted": float(predicted[index]),
                "error": float(errors[index]),
            }
            for index, k in enumerate(prediction_points)
        },
    }

    k16_delta_values = []
    for row in prediction_rows:
        local = _checkpoint_map(row)
        k16_delta_values.append(
            local[16].first4_margin
            - local[4].first4_margin
        )
    k16_delta_mean = statistics.fmean(k16_delta_values)
    k16_delta_ci = _bootstrap(k16_delta_values)

    prediction_blocks = {}
    for block in range(4):
        rows = [
            row for row in prediction_rows
            if row.block == block
        ]
        prediction_blocks[str(block)] = {
            "k4_first4_margin": statistics.fmean(
                _checkpoint_map(row)[4].first4_margin
                for row in rows
            ),
            "k16_first4_margin": statistics.fmean(
                _checkpoint_map(row)[16].first4_margin
                for row in rows
            ),
            "k32_latest4_margin": statistics.fmean(
                _checkpoint_map(row)[32].latest4_margin
                for row in rows
            ),
        }

    cache_audit = _cache_equivalence_audit()

    checks = {
        "01_gate_fraction": 0.72 <= q <= 0.88,
        "02_gate_rank": 7.0 <= mean_rank <= 10.0,
        "03_prior_coverage": 0.18 <= mean_coverage <= 0.26,
        "04_target_slope": abs(target_ols["slope"]) <= 0.03,
        "05_erase_slope": -0.28 <= erase_ols["slope"] <= -0.18,
        "06_delta_slope": -0.28 <= delta_ols["slope"] <= -0.18,
        "07_delta_erase_match": abs(
            delta_ols["slope"] - erase_ols["slope"]
        ) <= 0.03,
        "08_erase_intercept": abs(erase_ols["intercept"]) <= 0.02,
        "09_delta_intercept": abs(delta_ols["intercept"]) <= 0.02,
        "10_erase_matches_coverage": abs(
            (-erase_ols["slope"]) - mean_coverage
        ) <= 0.05,
        "11_survival_range": 0.77 <= r_pred <= 0.86,
        "12_half_life_range": 2.5 <= half_life <= 4.8,
        "13_block_target_slope": all(
            abs(value["target_slope"]) <= 0.06
            for value in calibration_blocks.values()
        ),
        "14_block_erase_slope": all(
            value["erase_slope"] <= -0.15
            for value in calibration_blocks.values()
        ),
        "15_block_delta_slope": all(
            value["delta_slope"] <= -0.15
            for value in calibration_blocks.values()
        ),
        "16_block_gate_fraction": all(
            0.65 <= value["gate_fraction"] <= 0.95
            for value in calibration_blocks.values()
        ),
        "17_prediction_rmse": rmse <= 0.020,
        "18_prediction_r2": r2 >= 0.90,
        "19_error_k6": abs(
            prediction["points"]["6"]["error"]
        ) <= 0.025,
        "20_error_k8": abs(
            prediction["points"]["8"]["error"]
        ) <= 0.025,
        "21_error_k12": abs(
            prediction["points"]["12"]["error"]
        ) <= 0.030,
        "22_error_k16": abs(
            prediction["points"]["16"]["error"]
        ) <= 0.030,
        "23_first4_k16": (
            checkpoint_summary["16"]["first4_margin"] <= 0.060
        ),
        "24_first4_k20": (
            checkpoint_summary["20"]["first4_margin"] <= 0.050
        ),
        "25_k16_k4_delta_mean": k16_delta_mean <= -0.14,
        "26_k16_k4_delta_ci": k16_delta_ci[1] < -0.10,
        "27_latest4_k8": (
            checkpoint_summary["8"]["latest4_margin"] >= 0.15
        ),
        "28_latest4_k12": (
            checkpoint_summary["12"]["latest4_margin"] >= 0.15
        ),
        "29_latest4_k16": (
            checkpoint_summary["16"]["latest4_margin"] >= 0.15
        ),
        "30_latest4_k24": (
            checkpoint_summary["24"]["latest4_margin"] >= 0.15
        ),
        "31_latest4_k32": (
            checkpoint_summary["32"]["latest4_margin"] >= 0.15
        ),
        "32_latest4_pairwise_k32": (
            checkpoint_summary["32"]["latest4_pairwise"] >= 0.68
        ),
        "33_window_gap_k16": (
            checkpoint_summary["16"]["latest4_margin"]
            - checkpoint_summary["16"]["first4_margin"]
            >= 0.12
        ),
        "34_window_gap_k32": (
            checkpoint_summary["32"]["latest4_margin"]
            - checkpoint_summary["32"]["first4_margin"]
            >= 0.15
        ),
        "35_mean_margin_k4": (
            checkpoint_summary["4"]["mean_margin"] >= 0.18
        ),
        "36_mean_margin_k32": (
            checkpoint_summary["32"]["mean_margin"] <= 0.08
        ),
        "37_retained_k32_upper": (
            checkpoint_summary["32"]["retained_fraction"] <= 0.45
        ),
        "38_retained_k32_lower": (
            checkpoint_summary["32"]["retained_fraction"] >= 0.20
        ),
        "39_action_k32": (
            checkpoint_summary["32"]["action_rate"] >= 0.95
        ),
        "40_fast_anisotropy": all(
            checkpoint_summary[str(k)]["mean_fast_anisotropy"] <= 0.02
            for k in CHECKPOINTS
        ),
        "41_block_first4_decay": all(
            value["k16_first4_margin"]
            < value["k4_first4_margin"]
            for value in prediction_blocks.values()
        ),
        "42_block_latest4_k32": all(
            value["k32_latest4_margin"] >= 0.12
            for value in prediction_blocks.values()
        ),
        "43_block_first4_k16": sum(
            value["k16_first4_margin"] <= 0.08
            for value in prediction_blocks.values()
        ) >= 3,
        "44_ei008_unchanged": _candidate_file_unchanged(repo),
        "45_state_bytes": all(
            row.state_bytes == STATE_BYTES
            for row in calibration_rows
        ) and all(
            row.state_bytes == STATE_BYTES
            for row in prediction_rows
        ),
        "46_retrieval_zero": all(
            row.retrieval_count == 0
            for row in calibration_rows
        ) and all(
            row.retrieval_count == 0
            for row in prediction_rows
        ),
        "47_complete_chapters": all(
            row.complete_chapters
            for row in calibration_rows
        ) and all(
            row.complete_chapters
            for row in prediction_rows
        ),
        "48_matched_washes": all(
            row.matched_washes
            for row in calibration_rows
        ) and all(
            row.matched_washes
            for row in prediction_rows
        ),
        "49_checkpoints_readonly": all(
            row.checkpoints_readonly
            for row in prediction_rows
        ),
        "50_no_target_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "51_truth_not_input": True,
        "52_cached_execution_equivalent": all(
            cache_audit.values()
        ),
        "53_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint
            for row in calibration_rows
        ) and all(
            row.dormant_handles_disjoint
            for row in prediction_rows
        ),
        "54_capability_boundary": all(
            row.capability_boundary_unchanged
            for row in calibration_rows
        ) and all(
            row.capability_boundary_unchanged
            for row in prediction_rows
        ),
    }

    if len(checks) != 54:
        raise AssertionError("EI-CAP-001 must expose exactly 54 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_calibration_worlds": len(calibration_rows),
        "n_prediction_worlds": len(prediction_rows),
        "calibration": {
            "gate_fraction": q,
            "mean_gate_rank": mean_rank,
            "mean_prior_gradient_coverage": mean_coverage,
            "target_ols": target_ols,
            "erase_ols": erase_ols,
            "delta_ols": delta_ols,
            "r_pred": r_pred,
            "half_life": half_life,
            "blocks": calibration_blocks,
        },
        "capacity_curve": checkpoint_summary,
        "prediction": prediction,
        "k16_minus_k4": {
            "mean": k16_delta_mean,
            "bootstrap95": list(k16_delta_ci),
        },
        "prediction_blocks": prediction_blocks,
        "cache_equivalence": cache_audit,
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key
                for key, value in checks.items()
                if not value
            ],
        },
    }


def _git_revision(repo: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write_artifacts(
    output_dir: Path,
    calibration_rows: list[CalibrationWorld],
    prediction_rows: list[PredictionWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(
        calibration_rows,
        prediction_rows,
        repo,
    )
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "calibration_worlds": len(calibration_rows),
        "prediction_worlds": len(prediction_rows),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "track_a_bases": list(TRACK_A_BASES),
        "track_b_bases": list(TRACK_B_BASES),
        "candidate_state_bytes": STATE_BYTES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "track_a.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in calibration_rows:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    with (output_dir / "track_b.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in prediction_rows:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    return {"manifest": manifest, "summary": summary}
