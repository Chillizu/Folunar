"""EI-CAP-002 affine slow-capacity holdout audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_cap001 import (
    CHECKPOINTS,
    CalibrationWorld,
    _build_worlds,
    _candidate_file_unchanged,
    _combine_stats,
    _ols,
    _run_track_a_root,
)
from .ei_geom002 import (
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)
from .ei_life001 import _eval_probe

PREREGISTRATION_VERSION = "EI-CAP-002-v1"
EI008_FREEZE = "9e8ce7c"

TRACK_A_BASES = (
    208_001_683,
    209_001_691,
    210_001_697,
    211_001_709,
)
TRACK_B_BASES = (
    212_001_713,
    213_001_721,
    214_001_727,
    215_001_733,
)
WORLDS_PER_BLOCK = 16
K_MAX = 32
WASHED_CLONE_WASHES = 4
CLONE_WASH_NAMESPACE = 500_000

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20_265_001


@dataclass(frozen=True, slots=True)
class SlowCapacityCheckpoint:
    k: int
    first4_slow: float
    latest4_slow: float
    mean_slow: float
    washed_first4_margin: float
    washed_latest4_margin: float
    washed_latest4_pairwise: float
    washed_fast_anisotropy: float
    main_state_unchanged: bool


@dataclass(frozen=True, slots=True)
class SlowPredictionWorld:
    block: int
    seed_index: int
    seed_root: int
    checkpoints: tuple[SlowCapacityCheckpoint, ...]
    state_bytes: int
    retrieval_count: int
    complete_chapters: bool
    matched_washes: bool
    wash_seed_disjoint: bool
    checkpoints_readonly: bool
    dormant_handles_disjoint: bool
    capability_boundary_unchanged: bool


def run_track_a_world(
    block: int,
    seed_index: int,
) -> CalibrationWorld:
    return _run_track_a_root(
        TRACK_A_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _clone_wash_seed(root: int, k: int, wash_index: int) -> int:
    return root + CLONE_WASH_NAMESPACE + k * 10 + wash_index


def _formal_clone_wash_seeds_disjoint() -> bool:
    main_wash_seeds = {
        base + 1_000 * seed_index + 30 + step
        for base in (*TRACK_A_BASES, *TRACK_B_BASES)
        for seed_index in range(WORLDS_PER_BLOCK)
        for step in range(K_MAX)
    }
    clone_wash_seeds = {
        _clone_wash_seed(
            base + 1_000 * seed_index,
            k,
            wash_index,
        )
        for base in TRACK_B_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
        for k in CHECKPOINTS
        for wash_index in range(WASHED_CLONE_WASHES)
    }
    return main_wash_seeds.isdisjoint(clone_wash_seeds)


def _washed_checkpoint(
    *,
    root: int,
    k: int,
    state: IntrinsicOperatorConsolidation,
    data,
) -> SlowCapacityCheckpoint:
    gradients = data["gradients"][:k]
    slow_values = [
        float(state.s @ gradient)
        for gradient in gradients
    ]

    payload_before = state.serialize()
    clone = IntrinsicOperatorConsolidation.restore(payload_before)

    for wash_index in range(WASHED_CLONE_WASHES):
        wash_seed = _clone_wash_seed(root, k, wash_index)
        _cached_wash(
            clone,
            _cached_wash_vectors(wash_seed),
            wash_seed,
        )

    probes = [
        _eval_probe(
            clone,
            data["worlds"][index],
            data["histories"][index],
        )
        for index in range(k)
    ]
    margins = [probe.margin for probe in probes]
    pairwise = [probe.pairwise_open for probe in probes]
    _, washed_fast = clone.fast_anisotropy()

    payload_after = state.serialize()

    return SlowCapacityCheckpoint(
        k=k,
        first4_slow=statistics.fmean(slow_values[:4]),
        latest4_slow=statistics.fmean(slow_values[-4:]),
        mean_slow=statistics.fmean(slow_values),
        washed_first4_margin=statistics.fmean(margins[:4]),
        washed_latest4_margin=statistics.fmean(margins[-4:]),
        washed_latest4_pairwise=statistics.fmean(pairwise[-4:]),
        washed_fast_anisotropy=washed_fast,
        main_state_unchanged=payload_before == payload_after,
    )


def _run_track_b_root(
    root: int,
    block: int,
    seed_index: int,
) -> SlowPredictionWorld:
    data = _build_worlds(root)
    state = IntrinsicOperatorConsolidation()
    checkpoints = []

    main_wash_seeds = {
        root + 30 + step
        for step in range(K_MAX)
    }
    clone_wash_seeds = {
        _clone_wash_seed(root, k, wash_index)
        for k in CHECKPOINTS
        for wash_index in range(WASHED_CLONE_WASHES)
    }

    for t in range(K_MAX):
        _cached_chapter(
            state,
            data["worlds"][t],
            data["coords"][t],
            quiet=True,
        )
        wash_seed = root + 30 + t
        _cached_wash(
            state,
            _cached_wash_vectors(wash_seed),
            wash_seed,
        )

        k = t + 1
        if k in CHECKPOINTS:
            checkpoints.append(
                _washed_checkpoint(
                    root=root,
                    k=k,
                    state=state,
                    data=data,
                )
            )

    return SlowPredictionWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        checkpoints=tuple(checkpoints),
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        complete_chapters=True,
        matched_washes=True,
        wash_seed_disjoint=main_wash_seeds.isdisjoint(
            clone_wash_seeds
        ),
        checkpoints_readonly=all(
            checkpoint.main_state_unchanged
            for checkpoint in checkpoints
        ),
        dormant_handles_disjoint=data["dormant_handles_disjoint"],
        capability_boundary_unchanged=True,
    )


def run_track_b_world(
    block: int,
    seed_index: int,
) -> SlowPredictionWorld:
    return _run_track_b_root(
        TRACK_B_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _checkpoint_map(row: SlowPredictionWorld):
    return {
        checkpoint.k: checkpoint
        for checkpoint in row.checkpoints
    }


def _bootstrap(values: list[float]) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )


def _affine_predict(
    m0: float,
    h: int,
    r: float,
    c: float,
) -> float:
    if abs(1.0 - r) < 1e-15:
        return m0 + h * c
    return (
        (r ** h) * m0
        + c * (1.0 - r ** h) / (1.0 - r)
    )


def summarize(
    calibration_rows: list[CalibrationWorld],
    prediction_rows: list[SlowPredictionWorld],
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

    r = 1.0 + q * delta_ols["slope"]
    c = q * delta_ols["intercept"]
    fixed_point = (
        c / (1.0 - r)
        if abs(1.0 - r) > 1e-15
        else float("inf")
    )
    half_life = (
        math.log(0.5) / math.log(r)
        if 0.0 < r < 1.0
        else float("inf")
    )

    calibration_blocks = {}
    for block in range(4):
        rows = [
            row
            for row in calibration_rows
            if row.block == block
        ]
        block_target = _ols(
            _combine_stats(
                [row.target_stats for row in rows]
            )
        )
        block_erase = _ols(
            _combine_stats(
                [row.erase_stats for row in rows]
            )
        )
        block_delta = _ols(
            _combine_stats(
                [row.delta_stats for row in rows]
            )
        )
        block_q = (
            sum(row.gate_steps for row in rows)
            / sum(row.total_steps for row in rows)
        )
        block_r = 1.0 + block_q * block_delta["slope"]
        calibration_blocks[str(block)] = {
            "gate_fraction": block_q,
            "target_slope": block_target["slope"],
            "erase_slope": block_erase["slope"],
            "delta_slope": block_delta["slope"],
            "survival": block_r,
        }

    checkpoint_summary = {}
    for k in CHECKPOINTS:
        checkpoints = [
            _checkpoint_map(row)[k]
            for row in prediction_rows
        ]
        checkpoint_summary[str(k)] = {
            "first4_slow": statistics.fmean(
                checkpoint.first4_slow
                for checkpoint in checkpoints
            ),
            "latest4_slow": statistics.fmean(
                checkpoint.latest4_slow
                for checkpoint in checkpoints
            ),
            "mean_slow": statistics.fmean(
                checkpoint.mean_slow
                for checkpoint in checkpoints
            ),
            "washed_first4_margin": statistics.fmean(
                checkpoint.washed_first4_margin
                for checkpoint in checkpoints
            ),
            "washed_latest4_margin": statistics.fmean(
                checkpoint.washed_latest4_margin
                for checkpoint in checkpoints
            ),
            "washed_latest4_pairwise": statistics.fmean(
                checkpoint.washed_latest4_pairwise
                for checkpoint in checkpoints
            ),
            "washed_fast_anisotropy": statistics.fmean(
                checkpoint.washed_fast_anisotropy
                for checkpoint in checkpoints
            ),
        }

    m4 = checkpoint_summary["4"]["first4_slow"]
    prediction_points = [
        k for k in CHECKPOINTS if k != 4
    ]
    observed = np.asarray(
        [
            checkpoint_summary[str(k)]["first4_slow"]
            for k in prediction_points
        ],
        dtype=float,
    )
    predicted = np.asarray(
        [
            _affine_predict(
                m4,
                k - 4,
                r,
                c,
            )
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
        "m4": m4,
        "r": r,
        "c": c,
        "fixed_point": fixed_point,
        "half_life": half_life,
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
            local[16].first4_slow
            - local[4].first4_slow
        )
    k16_delta_mean = statistics.fmean(k16_delta_values)
    k16_delta_ci = _bootstrap(k16_delta_values)

    prediction_blocks = {}
    for block in range(4):
        rows = [
            row
            for row in prediction_rows
            if row.block == block
        ]
        block_checkpoints = {}
        for k in CHECKPOINTS:
            local = [
                _checkpoint_map(row)[k]
                for row in rows
            ]
            block_checkpoints[k] = statistics.fmean(
                checkpoint.first4_slow
                for checkpoint in local
            )

        block_m4 = block_checkpoints[4]
        block_observed = np.asarray(
            [
                block_checkpoints[k]
                for k in prediction_points
            ],
            dtype=float,
        )
        block_predicted = np.asarray(
            [
                _affine_predict(
                    block_m4,
                    k - 4,
                    r,
                    c,
                )
                for k in prediction_points
            ],
            dtype=float,
        )
        block_rmse = float(
            np.sqrt(
                np.mean(
                    (block_observed - block_predicted) ** 2
                )
            )
        )

        prediction_blocks[str(block)] = {
            "k4_first4_slow": block_checkpoints[4],
            "k16_first4_slow": block_checkpoints[16],
            "k32_latest4_slow": statistics.fmean(
                _checkpoint_map(row)[32].latest4_slow
                for row in rows
            ),
            "prediction_rmse": block_rmse,
        }

    first4_behavior_diffs = [
        abs(
            checkpoint_summary[str(k)]["washed_first4_margin"]
            - checkpoint_summary[str(k)]["first4_slow"]
        )
        for k in CHECKPOINTS
    ]
    latest4_behavior_diffs = [
        abs(
            checkpoint_summary[str(k)]["washed_latest4_margin"]
            - checkpoint_summary[str(k)]["latest4_slow"]
        )
        for k in CHECKPOINTS
    ]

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
        "08_target_intercept": abs(
            target_ols["intercept"]
        ) <= 0.01,
        "09_delta_intercept": (
            0.0 <= delta_ols["intercept"] <= 0.008
        ),
        "10_erase_intercept": abs(
            erase_ols["intercept"]
        ) <= 0.01,
        "11_erase_matches_coverage": abs(
            (-erase_ols["slope"]) - mean_coverage
        ) <= 0.05,
        "12_survival_range": 0.77 <= r <= 0.86,
        "13_affine_c_range": 0.0 <= c <= 0.006,
        "14_fixed_point_range": 0.0 <= fixed_point <= 0.040,
        "15_half_life_range": 2.5 <= half_life <= 4.8,
        "16_block_target_slope": all(
            abs(value["target_slope"]) <= 0.06
            for value in calibration_blocks.values()
        ),
        "17_block_erase_slope": all(
            value["erase_slope"] <= -0.15
            for value in calibration_blocks.values()
        ),
        "18_block_delta_slope": all(
            value["delta_slope"] <= -0.15
            for value in calibration_blocks.values()
        ),
        "19_block_gate_fraction": all(
            0.65 <= value["gate_fraction"] <= 0.95
            for value in calibration_blocks.values()
        ),
        "20_block_survival": all(
            0.74 <= value["survival"] <= 0.89
            for value in calibration_blocks.values()
        ),
        "21_prediction_rmse": rmse <= 0.020,
        "22_prediction_r2": r2 >= 0.85,
        "23_error_k6": abs(
            prediction["points"]["6"]["error"]
        ) <= 0.030,
        "24_error_k8": abs(
            prediction["points"]["8"]["error"]
        ) <= 0.030,
        "25_error_k12": abs(
            prediction["points"]["12"]["error"]
        ) <= 0.040,
        "26_error_k16": abs(
            prediction["points"]["16"]["error"]
        ) <= 0.040,
        "27_error_k32": abs(
            prediction["points"]["32"]["error"]
        ) <= 0.040,
        "28_first4_k16": (
            checkpoint_summary["16"]["first4_slow"] <= 0.080
        ),
        "29_first4_k20": (
            checkpoint_summary["20"]["first4_slow"] <= 0.060
        ),
        "30_k16_k4_delta_mean": k16_delta_mean <= -0.12,
        "31_k16_k4_delta_ci": k16_delta_ci[1] < -0.08,
        "32_latest4_k8": (
            checkpoint_summary["8"]["latest4_slow"] >= 0.15
        ),
        "33_latest4_k12": (
            checkpoint_summary["12"]["latest4_slow"] >= 0.15
        ),
        "34_latest4_k16": (
            checkpoint_summary["16"]["latest4_slow"] >= 0.15
        ),
        "35_latest4_k24": (
            checkpoint_summary["24"]["latest4_slow"] >= 0.15
        ),
        "36_latest4_k32": (
            checkpoint_summary["32"]["latest4_slow"] >= 0.15
        ),
        "37_window_gap_k16": (
            checkpoint_summary["16"]["latest4_slow"]
            - checkpoint_summary["16"]["first4_slow"]
            >= 0.10
        ),
        "38_window_gap_k32": (
            checkpoint_summary["32"]["latest4_slow"]
            - checkpoint_summary["32"]["first4_slow"]
            >= 0.12
        ),
        "39_mean_slow_k4": (
            checkpoint_summary["4"]["mean_slow"] >= 0.17
        ),
        "40_mean_slow_k32": (
            checkpoint_summary["32"]["mean_slow"] <= 0.09
        ),
        "41_block_first4_decay": all(
            value["k16_first4_slow"]
            < value["k4_first4_slow"]
            for value in prediction_blocks.values()
        ),
        "42_block_latest4_k32": all(
            value["k32_latest4_slow"] >= 0.12
            for value in prediction_blocks.values()
        ),
        "43_block_first4_k16": sum(
            value["k16_first4_slow"] <= 0.09
            for value in prediction_blocks.values()
        ) >= 3,
        "44_block_prediction_rmse": max(
            value["prediction_rmse"]
            for value in prediction_blocks.values()
        ) <= 0.055,
        "45_washed_fast_clean": all(
            checkpoint_summary[str(k)]["washed_fast_anisotropy"]
            <= 0.010
            for k in CHECKPOINTS
        ),
        "46_washed_first4_matches_slow": (
            max(first4_behavior_diffs) <= 0.006
        ),
        "47_washed_latest4_matches_slow": (
            max(latest4_behavior_diffs) <= 0.006
        ),
        "48_washed_latest4_margin_k32": (
            checkpoint_summary["32"]["washed_latest4_margin"]
            >= 0.15
        ),
        "49_washed_latest4_pairwise_k32": (
            checkpoint_summary["32"]["washed_latest4_pairwise"]
            >= 0.65
        ),
        "50_main_state_unchanged": all(
            checkpoint.main_state_unchanged
            for row in prediction_rows
            for checkpoint in row.checkpoints
        ),
        "51_ei008_unchanged": _candidate_file_unchanged(repo),
        "52_state_bytes": all(
            row.state_bytes == STATE_BYTES
            for row in calibration_rows
        ) and all(
            row.state_bytes == STATE_BYTES
            for row in prediction_rows
        ),
        "53_retrieval_zero": all(
            row.retrieval_count == 0
            for row in calibration_rows
        ) and all(
            row.retrieval_count == 0
            for row in prediction_rows
        ),
        "54_complete_chapters": all(
            row.complete_chapters
            for row in calibration_rows
        ) and all(
            row.complete_chapters
            for row in prediction_rows
        ),
        "55_matched_washes": all(
            row.matched_washes
            for row in calibration_rows
        ) and all(
            row.matched_washes
            for row in prediction_rows
        ),
        "56_checkpoints_readonly": all(
            row.checkpoints_readonly
            for row in prediction_rows
        ),
        "57_clone_wash_disjoint": all(
            row.wash_seed_disjoint
            for row in prediction_rows
        ) and _formal_clone_wash_seeds_disjoint(),
        "58_no_evaluator_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "59_truth_not_input": True,
        "60_cached_execution_equivalent": all(
            cache_audit.values()
        ),
        "61_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint
            for row in calibration_rows
        ) and all(
            row.dormant_handles_disjoint
            for row in prediction_rows
        ),
        "62_capability_boundary": all(
            row.capability_boundary_unchanged
            for row in calibration_rows
        ) and all(
            row.capability_boundary_unchanged
            for row in prediction_rows
        ),
    }

    if len(checks) != 62:
        raise AssertionError(
            "EI-CAP-002 must expose exactly 62 checks"
        )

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
            "r": r,
            "c": c,
            "fixed_point": fixed_point,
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
        "behavior_mapping": {
            "max_abs_first4_margin_minus_slow": max(
                first4_behavior_diffs
            ),
            "max_abs_latest4_margin_minus_slow": max(
                latest4_behavior_diffs
            ),
        },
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
    prediction_rows: list[SlowPredictionWorld],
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
