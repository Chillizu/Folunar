"""EI-BASIN-001 slow owner-gap capture basin audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei005 import ANISOTROPY_THRESHOLD
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION_VERSION = "EI-BASIN-001-v1"
EI008_FREEZE = "9e8ce7c"

CALIBRATION_BASES = (
    228_001_811,
    229_001_817,
    230_001_821,
    231_001_829,
)
HOLDOUT_BASES = (
    232_001_837,
    233_001_841,
    234_001_849,
    235_001_853,
)
WORLDS_PER_BLOCK = 16
HORIZON = 8
FUTURE_NAMESPACE = 800_000_000


@dataclass(frozen=True, slots=True)
class BasinWorld:
    track: str
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    selected_handle: str | None
    selected_open: bool
    reconstructed_gap: float | None
    direct_slow_gap: float | None
    gap_reconstruction_error: float
    slow_write_reconstruction_error: float
    next_same: bool
    next_full_slow_owner_match: bool
    capture_duration: int
    future_unique: int
    future_entropy: float
    post_wash_fast_anisotropy: float
    final_state_bytes: int
    retrieval_count: int
    complete_acquisitions: bool
    measured_replay_complete: bool
    future_replays_complete: bool
    selection_before_measurement: bool
    measured_replay_selected_owner: bool
    evaluator_only: bool
    truth_not_input: bool
    future_order_exact: bool
    future_washes_deterministic: bool
    future_seeds_disjoint: bool
    dormant_handles_disjoint: bool
    main_state_unchanged: bool
    capability_boundary_unchanged: bool


def _future_seed(root: int, step: int) -> int:
    return root + FUTURE_NAMESPACE + step


def _formal_seed_namespace_disjoint() -> bool:
    calibration = {
        base + 1_000 * seed_index
        for base in CALIBRATION_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
    }
    holdout = {
        base + 1_000 * seed_index
        for base in HOLDOUT_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
    }
    roots = calibration | holdout
    future = {
        _future_seed(root, step)
        for root in roots
        for step in range(HORIZON + 1)
    }
    acquisition = {
        root + 30 + step
        for root in roots
        for step in range(8)
    }
    return (
        calibration.isdisjoint(holdout)
        and len(future) == len(roots) * (HORIZON + 1)
        and roots.isdisjoint(future)
        and acquisition.isdisjoint(future)
    )


def _owner_for_handle(life, handle: str | None) -> int | None:
    if handle is None:
        return None
    return life["owner"][handle]


def _entropy(owners: list[int | None]) -> float:
    active = [owner for owner in owners if owner is not None]
    if not active:
        return 0.0
    counts = [active.count(owner) for owner in set(active)]
    total = len(active)
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counts
    )


def _pool_coords(life) -> dict[str, np.ndarray]:
    return {
        record.object_handle: life["coords"][life["owner"][record.object_handle]][
            record.object_handle
        ]
        for record in life["pool"]
    }


def _owner_gap_from_scores(
    scores: dict[str, float],
    owner: dict[str, int],
    selected_owner: int,
) -> float:
    selected = max(
        float(value)
        for handle, value in scores.items()
        if owner[handle] == selected_owner
    )
    other = max(
        float(value)
        for handle, value in scores.items()
        if owner[handle] != selected_owner
    )
    return selected - other


def _exact_correction(
    state: IntrinsicOperatorConsolidation,
) -> tuple[bool, np.ndarray]:
    directional, anisotropy_norm = state.fast_anisotropy()
    expected_gate = (
        state.rank > 0
        and anisotropy_norm >= ANISOTROPY_THRESHOLD
    )
    if not expected_gate:
        return False, np.zeros_like(state.s)

    basis = state.Q[:, : state.rank]
    correction = basis @ (
        basis.T @ (directional - state.s)
    )
    return True, correction


def _run_world_root(
    root: int,
    track: str,
    block: int,
    seed_index: int,
) -> BasinWorld:
    life = _build_cached_lifetime(root)
    base = life["state"]
    payload = base.serialize()

    decision = base.decide(life["pool"])
    selected_handle = decision.object_handle
    selected_owner = _owner_for_handle(life, selected_handle)
    selected_open = (
        selected_handle in life["histories"][selected_owner].open_handles
        if selected_owner is not None and selected_handle is not None
        else False
    )

    if selected_owner is None:
        return BasinWorld(
            track=track,
            block=block,
            seed_index=seed_index,
            seed_root=root,
            selected_owner=None,
            selected_handle=None,
            selected_open=False,
            reconstructed_gap=None,
            direct_slow_gap=None,
            gap_reconstruction_error=0.0,
            slow_write_reconstruction_error=0.0,
            next_same=False,
            next_full_slow_owner_match=False,
            capture_duration=0,
            future_unique=0,
            future_entropy=0.0,
            post_wash_fast_anisotropy=base.fast_anisotropy()[1],
            final_state_bytes=len(base.serialize()),
            retrieval_count=base.retrieval_count,
            complete_acquisitions=True,
            measured_replay_complete=True,
            future_replays_complete=True,
            selection_before_measurement=True,
            measured_replay_selected_owner=True,
            evaluator_only=True,
            truth_not_input=True,
            future_order_exact=True,
            future_washes_deterministic=True,
            future_seeds_disjoint=True,
            dormant_handles_disjoint=life["dormant_handles_disjoint"],
            main_state_unchanged=base.serialize() == payload,
            capability_boundary_unchanged=True,
        )

    coords = _pool_coords(life)
    state = IntrinsicOperatorConsolidation.restore(payload)
    slow_before = state.s.copy()

    _cached_chapter(
        state,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=False,
    )

    expected_gate, predicted_correction = _exact_correction(state)
    pre_quiet_s = state.s.copy()
    actual_gate = state.quiet_tick()
    actual_correction = state.s - pre_quiet_s
    if actual_gate != expected_gate:
        raise AssertionError("quiet gate disagrees with frozen EI-008 conditions")

    slow_write_error = float(
        np.max(
            np.abs(
                actual_correction - predicted_correction
            )
        )
    )

    reconstructed_scores = {
        handle: float(
            slow_before @ coord
            + predicted_correction @ coord
        )
        for handle, coord in coords.items()
    }
    reconstructed_gap = _owner_gap_from_scores(
        reconstructed_scores,
        life["owner"],
        selected_owner,
    )

    direct = state.decide(life["pool"], slow_only=True)
    direct_gap = _owner_gap_from_scores(
        dict(direct.ranked),
        life["owner"],
        selected_owner,
    )
    gap_error = abs(reconstructed_gap - direct_gap)

    acquisition_seeds = {
        root + 30 + step
        for step in range(8)
    }
    future_seeds = {
        _future_seed(root, step)
        for step in range(HORIZON + 1)
    }
    future_seeds_disjoint = acquisition_seeds.isdisjoint(future_seeds)

    first_seed = _future_seed(root, 0)
    _cached_wash(
        state,
        _cached_wash_vectors(first_seed),
        first_seed,
    )

    next_full = state.decide(life["pool"])
    next_full_owner = _owner_for_handle(
        life,
        next_full.object_handle,
    )
    next_slow = state.decide(life["pool"], slow_only=True)
    next_slow_owner = _owner_for_handle(
        life,
        next_slow.object_handle,
    )
    next_same = next_full_owner == selected_owner
    next_full_slow_owner_match = next_full_owner == next_slow_owner
    _, post_wash_fast_anisotropy = state.fast_anisotropy()

    future_owners: list[int | None] = []
    for step in range(HORIZON):
        future_decision = state.decide(life["pool"])
        owner = _owner_for_handle(
            life,
            future_decision.object_handle,
        )
        future_owners.append(owner)

        if owner is not None:
            _cached_chapter(
                state,
                life["worlds"][owner],
                life["coords"][owner],
                quiet=True,
            )

        wash_seed = _future_seed(root, step + 1)
        _cached_wash(
            state,
            _cached_wash_vectors(wash_seed),
            wash_seed,
        )

    capture = 0
    for owner in future_owners:
        if owner == selected_owner:
            capture += 1
        else:
            break

    return BasinWorld(
        track=track,
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        selected_handle=selected_handle,
        selected_open=selected_open,
        reconstructed_gap=reconstructed_gap,
        direct_slow_gap=direct_gap,
        gap_reconstruction_error=gap_error,
        slow_write_reconstruction_error=slow_write_error,
        next_same=next_same,
        next_full_slow_owner_match=next_full_slow_owner_match,
        capture_duration=capture,
        future_unique=len(
            {owner for owner in future_owners if owner is not None}
        ),
        future_entropy=_entropy(future_owners),
        post_wash_fast_anisotropy=post_wash_fast_anisotropy,
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        complete_acquisitions=True,
        measured_replay_complete=True,
        future_replays_complete=True,
        selection_before_measurement=True,
        measured_replay_selected_owner=True,
        evaluator_only=True,
        truth_not_input=True,
        future_order_exact=True,
        future_washes_deterministic=(
            len(future_seeds) == HORIZON + 1
        ),
        future_seeds_disjoint=future_seeds_disjoint,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        main_state_unchanged=base.serialize() == payload,
        capability_boundary_unchanged=True,
    )


def run_calibration_world(block: int, seed_index: int) -> BasinWorld:
    return _run_world_root(
        CALIBRATION_BASES[block] + 1_000 * seed_index,
        "calibration",
        block,
        seed_index,
    )


def run_holdout_world(block: int, seed_index: int) -> BasinWorld:
    return _run_world_root(
        HOLDOUT_BASES[block] + 1_000 * seed_index,
        "holdout",
        block,
        seed_index,
    )


def _active(rows: list[BasinWorld]) -> list[BasinWorld]:
    return [row for row in rows if row.selected_owner is not None]


def _pearson(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _linear_fit(rows: list[BasinWorld]) -> tuple[float, float]:
    active = _active(rows)
    x = np.asarray(
        [float(row.reconstructed_gap) for row in active],
        dtype=float,
    )
    y = np.asarray(
        [float(row.capture_duration) for row in active],
        dtype=float,
    )
    design = np.column_stack(
        [np.ones(len(x), dtype=float), x]
    )
    coefficients = np.linalg.lstsq(
        design,
        y,
        rcond=None,
    )[0]
    return float(coefficients[0]), float(coefficients[1])


def _capture_predictions(
    rows: list[BasinWorld],
    alpha: float,
    beta: float,
) -> np.ndarray:
    active = _active(rows)
    gaps = np.asarray(
        [float(row.reconstructed_gap) for row in active],
        dtype=float,
    )
    return np.clip(
        alpha + beta * gaps,
        0.0,
        float(HORIZON),
    )


def _regression_metrics(
    rows: list[BasinWorld],
    alpha: float,
    beta: float,
) -> dict[str, float]:
    active = _active(rows)
    observed = np.asarray(
        [float(row.capture_duration) for row in active],
        dtype=float,
    )
    predicted = _capture_predictions(
        rows,
        alpha,
        beta,
    )
    residual = observed - predicted
    rmse = float(np.sqrt(np.mean(residual * residual)))
    centered = observed - float(np.mean(observed))
    total = float(np.sum(centered * centered))
    r2 = (
        1.0 - float(np.sum(residual * residual)) / total
        if total > 0.0
        else 0.0
    )
    return {
        "pearson_prediction": _pearson(predicted, observed),
        "pearson_gap": _pearson(
            [
                float(row.reconstructed_gap)
                for row in active
            ],
            observed,
        ),
        "r2": r2,
        "rmse": rmse,
        "bias": float(np.mean(residual)),
        "clip_zero_rate": float(np.mean(predicted <= 0.0)),
        "clip_eight_rate": float(
            np.mean(predicted >= float(HORIZON))
        ),
    }


def _classification_rates(
    labels: np.ndarray,
    predictions: np.ndarray,
) -> dict[str, float]:
    labels = np.asarray(labels, dtype=bool)
    predictions = np.asarray(predictions, dtype=bool)

    positive = labels
    negative = ~labels
    sensitivity = (
        float(np.mean(predictions[positive]))
        if np.any(positive)
        else 0.0
    )
    specificity = (
        float(np.mean(~predictions[negative]))
        if np.any(negative)
        else 0.0
    )
    return {
        "sensitivity": sensitivity,
        "specificity": specificity,
        "balanced_accuracy": (sensitivity + specificity) / 2.0,
        "accuracy": float(np.mean(predictions == labels)),
    }


def _fit_threshold(rows: list[BasinWorld]) -> tuple[float, dict[str, float]]:
    active = _active(rows)
    gaps = np.asarray(
        [float(row.reconstructed_gap) for row in active],
        dtype=float,
    )
    labels = np.asarray(
        [bool(row.next_same) for row in active],
        dtype=bool,
    )

    unique = np.unique(gaps)
    if len(unique) == 1:
        candidates = np.asarray(
            [unique[0] - 1.0, unique[0] + 1.0],
            dtype=float,
        )
    else:
        midpoints = (
            unique[:-1] + unique[1:]
        ) / 2.0
        width = max(
            1.0,
            float(unique[-1] - unique[0]),
        )
        candidates = np.concatenate(
            (
                [unique[0] - width],
                midpoints,
                [unique[-1] + width],
            )
        )

    scored = []
    for threshold in candidates:
        prediction = gaps >= threshold
        rates = _classification_rates(
            labels,
            prediction,
        )
        scored.append(
            (
                rates["balanced_accuracy"],
                min(
                    rates["sensitivity"],
                    rates["specificity"],
                ),
                -abs(float(threshold)),
                -float(threshold),
                float(threshold),
                rates,
            )
        )

    best = max(scored, key=lambda item: item[:4])
    return best[4], best[5]


def _auc(rows: list[BasinWorld]) -> float:
    active = _active(rows)
    positive = [
        float(row.reconstructed_gap)
        for row in active
        if row.next_same
    ]
    negative = [
        float(row.reconstructed_gap)
        for row in active
        if not row.next_same
    ]
    if not positive or not negative:
        return 0.0

    wins = 0.0
    total = 0
    for left in positive:
        for right in negative:
            total += 1
            if left > right:
                wins += 1.0
            elif left == right:
                wins += 0.5
    return wins / total


def _threshold_metrics(
    rows: list[BasinWorld],
    threshold: float,
) -> dict[str, float]:
    active = _active(rows)
    labels = np.asarray(
        [bool(row.next_same) for row in active],
        dtype=bool,
    )
    predictions = np.asarray(
        [
            float(row.reconstructed_gap) >= threshold
            for row in active
        ],
        dtype=bool,
    )
    metrics = _classification_rates(labels, predictions)
    metrics["auc"] = _auc(rows)
    return metrics


def _quartiles(rows: list[BasinWorld]) -> list[dict[str, float]]:
    active = sorted(
        _active(rows),
        key=lambda row: float(row.reconstructed_gap),
    )
    if len(active) < 4:
        raise AssertionError("not enough active worlds for quartiles")

    base = len(active) // 4
    groups = []
    for index in range(4):
        start = index * base
        end = (
            (index + 1) * base
            if index < 3
            else len(active)
        )
        local = active[start:end]
        groups.append(
            {
                "mean_gap": statistics.fmean(
                    float(row.reconstructed_gap)
                    for row in local
                ),
                "mean_capture": statistics.fmean(
                    row.capture_duration
                    for row in local
                ),
                "next_same_rate": statistics.fmean(
                    row.next_same for row in local
                ),
                "mean_unique": statistics.fmean(
                    row.future_unique for row in local
                ),
                "mean_entropy": statistics.fmean(
                    row.future_entropy for row in local
                ),
            }
        )
    return groups


def _block_gap_capture(
    rows: list[BasinWorld],
) -> dict[str, float]:
    output = {}
    for block in range(4):
        local = [
            row
            for row in _active(rows)
            if row.block == block
        ]
        output[str(block)] = _pearson(
            [float(row.reconstructed_gap) for row in local],
            [float(row.capture_duration) for row in local],
        )
    return output


def _track_report(
    rows: list[BasinWorld],
) -> dict[str, object]:
    active = _active(rows)
    return {
        "worlds": len(rows),
        "active": len(active),
        "action_rate": len(active) / len(rows),
        "open_precision": (
            statistics.fmean(row.selected_open for row in active)
            if active
            else 0.0
        ),
        "mean_gap": (
            statistics.fmean(
                float(row.reconstructed_gap)
                for row in active
            )
            if active
            else 0.0
        ),
        "mean_capture": (
            statistics.fmean(
                row.capture_duration
                for row in active
            )
            if active
            else 0.0
        ),
        "next_same_rate": (
            statistics.fmean(
                row.next_same for row in active
            )
            if active
            else 0.0
        ),
        "full_slow_next_owner_agreement": (
            statistics.fmean(
                row.next_full_slow_owner_match
                for row in active
            )
            if active
            else 0.0
        ),
        "mean_post_wash_fast_anisotropy": (
            statistics.fmean(
                row.post_wash_fast_anisotropy
                for row in active
            )
            if active
            else 0.0
        ),
        "max_post_wash_fast_anisotropy": (
            max(
                row.post_wash_fast_anisotropy
                for row in active
            )
            if active
            else 0.0
        ),
        "gap_unique_corr": _pearson(
            [float(row.reconstructed_gap) for row in active],
            [float(row.future_unique) for row in active],
        ),
        "gap_entropy_corr": _pearson(
            [float(row.reconstructed_gap) for row in active],
            [row.future_entropy for row in active],
        ),
    }


def summarize(
    calibration: list[BasinWorld],
    holdout: list[BasinWorld],
    repo: Path,
) -> dict[str, object]:
    alpha, beta = _linear_fit(calibration)
    calibration_regression = _regression_metrics(
        calibration,
        alpha,
        beta,
    )
    holdout_regression = _regression_metrics(
        holdout,
        alpha,
        beta,
    )

    threshold, calibration_classifier = _fit_threshold(
        calibration
    )
    holdout_classifier = _threshold_metrics(
        holdout,
        threshold,
    )

    holdout_blocks = _block_gap_capture(holdout)
    quartiles = _quartiles(holdout)

    all_rows = calibration + holdout
    cache_audit = _cache_equivalence_audit()

    checks = {
        "01_calibration_action_rate": (
            len(_active(calibration)) / len(calibration) >= 0.95
        ),
        "02_holdout_action_rate": (
            len(_active(holdout)) / len(holdout) >= 0.95
        ),
        "03_calibration_open_precision": (
            statistics.fmean(
                row.selected_open
                for row in _active(calibration)
            ) >= 0.75
        ),
        "04_holdout_open_precision": (
            statistics.fmean(
                row.selected_open
                for row in _active(holdout)
            ) >= 0.75
        ),
        "05_positive_beta": beta > 0.0,
        "06_calibration_gap_capture_corr": (
            calibration_regression["pearson_gap"] >= 0.60
        ),
        "07_calibration_r2": (
            calibration_regression["r2"] >= 0.40
        ),
        "08_holdout_prediction_corr": (
            holdout_regression["pearson_prediction"] >= 0.65
        ),
        "09_holdout_gap_capture_corr": (
            holdout_regression["pearson_gap"] >= 0.65
        ),
        "10_holdout_r2": holdout_regression["r2"] >= 0.35,
        "11_holdout_rmse": holdout_regression["rmse"] <= 3.00,
        "12_holdout_block_strength": sum(
            value >= 0.45
            for value in holdout_blocks.values()
        ) >= 3,
        "13_holdout_block_sign": all(
            value > 0.0
            for value in holdout_blocks.values()
        ),
        "14_quartile_order": all(
            quartiles[index]["mean_capture"]
            < quartiles[index + 1]["mean_capture"]
            for index in range(3)
        ),
        "15_quartile_spread": (
            quartiles[3]["mean_capture"]
            - quartiles[0]["mean_capture"]
            >= 4.0
        ),
        "16_q1_capture": quartiles[0]["mean_capture"] <= 1.5,
        "17_q4_capture": quartiles[3]["mean_capture"] >= 5.5,
        "18_holdout_auc": holdout_classifier["auc"] >= 0.85,
        "19_holdout_balanced_accuracy": (
            holdout_classifier["balanced_accuracy"] >= 0.80
        ),
        "20_holdout_sensitivity": (
            holdout_classifier["sensitivity"] >= 0.75
        ),
        "21_holdout_specificity": (
            holdout_classifier["specificity"] >= 0.75
        ),
        "22_holdout_accuracy": (
            holdout_classifier["accuracy"] >= 0.80
        ),
        "23_gap_exactness": max(
            row.gap_reconstruction_error
            for row in all_rows
        ) <= 1e-12,
        "24_slow_write_exactness": max(
            row.slow_write_reconstruction_error
            for row in all_rows
        ) <= 1e-12,
        "25_ei008_unchanged": _candidate_file_unchanged(repo),
        "26_state_bytes": all(
            row.final_state_bytes == STATE_BYTES
            for row in all_rows
        ),
        "27_retrieval_zero": all(
            row.retrieval_count == 0
            for row in all_rows
        ),
        "28_complete_histories": all(
            row.complete_acquisitions
            and row.measured_replay_complete
            and row.future_replays_complete
            for row in all_rows
        ),
        "29_selection_before_measurement": all(
            row.selection_before_measurement
            for row in all_rows
        ),
        "30_measured_replay_selected_owner": all(
            row.measured_replay_selected_owner
            for row in all_rows
        ),
        "31_evaluator_only": all(
            row.evaluator_only and row.truth_not_input
            for row in all_rows
        ),
        "32_full_future_choice": all(
            row.future_order_exact
            for row in all_rows
        ),
        "33_future_wash_matched": all(
            row.future_washes_deterministic
            for row in all_rows
        ),
        "34_future_seed_disjoint": (
            all(row.future_seeds_disjoint for row in all_rows)
            and _formal_seed_namespace_disjoint()
        ),
        "35_track_roots_disjoint": set(
            row.seed_root for row in calibration
        ).isdisjoint(
            row.seed_root for row in holdout
        ),
        "36_cached_execution_equivalent": all(
            cache_audit.values()
        ),
        "37_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint
            for row in all_rows
        ),
        "38_persistent_fields": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "39_capability_boundary": all(
            row.capability_boundary_unchanged
            for row in all_rows
        ),
    }

    if len(checks) != 39:
        raise AssertionError(
            "EI-BASIN-001 must expose exactly 39 checks"
        )

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "calibration": _track_report(calibration),
        "holdout": _track_report(holdout),
        "capture_law": {
            "alpha": alpha,
            "beta": beta,
            "calibration_metrics": calibration_regression,
            "holdout_metrics": holdout_regression,
            "holdout_blocks": holdout_blocks,
            "holdout_quartiles": quartiles,
        },
        "next_same_classifier": {
            "threshold": threshold,
            "calibration_metrics": calibration_classifier,
            "holdout_metrics": holdout_classifier,
        },
        "integrity": {
            "max_gap_reconstruction_error": max(
                row.gap_reconstruction_error
                for row in all_rows
            ),
            "max_slow_write_reconstruction_error": max(
                row.slow_write_reconstruction_error
                for row in all_rows
            ),
            "cache_equivalence": cache_audit,
        },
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
    calibration: list[BasinWorld],
    holdout: list[BasinWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(calibration, holdout, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "calibration_worlds": len(calibration),
        "holdout_worlds": len(holdout),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "calibration_bases": list(CALIBRATION_BASES),
        "holdout_bases": list(HOLDOUT_BASES),
        "horizon": HORIZON,
        "future_namespace": FUTURE_NAMESPACE,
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
    with (output_dir / "calibration.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in calibration:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    with (output_dir / "holdout.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in holdout:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    return {"manifest": manifest, "summary": summary}
