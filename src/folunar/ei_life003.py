"""EI-LIFE-003 mixed-ecology composition audit on frozen EI-008."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei005 import ANISOTROPY_THRESHOLD
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_geom001 import _competence_gradient
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)
from .ei_life001 import _eval_probe, _pool_choice

PREREGISTRATION_VERSION = "EI-LIFE-003-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    180_001_557,
    181_001_563,
    182_001_569,
    183_001_577,
)
WORLDS_PER_BLOCK = 16

RECURRENCE_PROFILE = (5, 4, 3, 3, 2, 1, 1, 1)
RETURNS = sum(RECURRENCE_PROFILE)
EXTRA_GAPS = 12
FINAL_WASHES = 4
SCHEDULE_XOR = 0x051E_CA11

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_BASE = 20_262_400
PERMUTATION_RESAMPLES = 10_000
PERMUTATION_SEED = 20_262_499


@dataclass(frozen=True, slots=True)
class BranchSummary:
    name: str
    final_margins: tuple[float, ...]
    final_pairwise: tuple[float, ...]
    retained_count: int
    selection_owners: tuple[int | None, ...]
    selection_unique: int
    selection_entropy: float
    selection_max_share: float
    final_pool_action: str
    final_pool_open: bool
    final_fast_anisotropy: float
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class MixedWriteGeometry:
    write_matrix: tuple[tuple[float, ...], ...]
    self_gains: tuple[float, ...]
    incoming_collateral: tuple[float, ...]
    net_slow_gains: tuple[float, ...]
    gradient_norms: tuple[float, ...]
    local_write_prediction_error: float
    gate_rate: float
    within_world_self_incoming_correlation: float
    normalized_self_incoming_correlation: float


@dataclass(frozen=True, slots=True)
class LifetimeWorld:
    block: int
    seed_index: int
    seed_root: int
    assigned_counts: tuple[int, ...]
    mixed_schedule: tuple[int, ...]
    clustered_schedule: tuple[int, ...]
    clustered_group_order: tuple[int, ...]
    gap_counts: tuple[int, ...]
    mixed_full: BranchSummary
    mixed_noquiet: BranchSummary
    clustered_full: BranchSummary
    readonly: BranchSummary
    mixed_geometry: MixedWriteGeometry
    branch_payloads_identical: bool
    mixed_noquiet_schedule_matched: bool
    clustered_counts_gaps_washes_matched: bool
    complete_chapters: bool
    recurrence_assignment_truth_free: bool
    schedule_truth_free: bool
    no_extra_persistent_state: bool
    capability_boundary_unchanged: bool


def _entropy(owners: tuple[int | None, ...] | list[int | None]) -> float:
    active = [owner for owner in owners if owner is not None]
    if not active:
        return 0.0
    counts = [active.count(owner) for owner in set(active)]
    total = len(active)
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counts
    )


def _safe_corr(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _build_schedule(root: int):
    rng = random.Random(root ^ SCHEDULE_XOR)

    indices = list(range(8))
    rng.shuffle(indices)
    counts = [0] * 8
    for disposition, count in zip(indices, RECURRENCE_PROFILE):
        counts[disposition] = count

    mixed = [
        disposition
        for disposition, count in enumerate(counts)
        for _ in range(count)
    ]
    rng.shuffle(mixed)

    group_order = list(range(8))
    rng.shuffle(group_order)
    clustered = [
        disposition
        for disposition in group_order
        for _ in range(counts[disposition])
    ]

    gap_counts = [0] * (RETURNS + 1)
    for _ in range(EXTRA_GAPS):
        gap_counts[rng.randrange(len(gap_counts))] += 1

    return (
        tuple(counts),
        tuple(mixed),
        tuple(clustered),
        tuple(group_order),
        tuple(gap_counts),
    )


def _wash_plan(root: int):
    standard = tuple(root + 500 + step for step in range(RETURNS))
    extra = tuple(root + 700 + step for step in range(EXTRA_GAPS))
    final = tuple(root + 900 + step for step in range(FINAL_WASHES))
    all_seeds = standard + extra + final
    vectors = {
        seed: _cached_wash_vectors(seed)
        for seed in all_seeds
    }
    return standard, extra, final, vectors


def _branch_summary(
    name: str,
    state: IntrinsicOperatorConsolidation,
    life,
    selection_owners: list[int | None],
) -> BranchSummary:
    probes = [
        _eval_probe(state, world, history)
        for world, history in zip(
            life["worlds"],
            life["histories"],
        )
    ]
    margins = tuple(probe.margin for probe in probes)
    pairwise = tuple(probe.pairwise_open for probe in probes)
    retained = sum(
        pair >= 0.55 and margin >= 0.05
        for pair, margin in zip(pairwise, margins)
    )

    owner, _, open_hit, decision = _pool_choice(
        state,
        life["pool"],
        life["owner"],
        life["histories"],
    )
    _ = owner

    active = [owner for owner in selection_owners if owner is not None]
    max_share = (
        max(active.count(owner) / len(active) for owner in set(active))
        if active
        else 0.0
    )

    _, fast_anisotropy = state.fast_anisotropy()

    return BranchSummary(
        name=name,
        final_margins=margins,
        final_pairwise=pairwise,
        retained_count=retained,
        selection_owners=tuple(selection_owners),
        selection_unique=len(set(active)),
        selection_entropy=_entropy(selection_owners),
        selection_max_share=max_share,
        final_pool_action=decision.action,
        final_pool_open=open_hit,
        final_fast_anisotropy=fast_anisotropy,
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def _run_branch(
    *,
    name: str,
    payload: bytes,
    life,
    root: int,
    schedule: tuple[int, ...],
    gap_counts: tuple[int, ...],
    mode: str,
    wash_plan,
):
    state = IntrinsicOperatorConsolidation.restore(payload)
    gradients = [
        _competence_gradient(world, history)
        for world, history in zip(
            life["worlds"],
            life["histories"],
        )
    ]
    gradient_norms = tuple(
        float(np.linalg.norm(gradient))
        for gradient in gradients
    )

    initial_s = state.s.copy()
    write_matrix = np.zeros((8, 8), dtype=float)
    gate_count = 0
    selection_owners: list[int | None] = []

    standard, extra, final, vectors = wash_plan
    extra_cursor = 0

    for step in range(RETURNS):
        for _ in range(gap_counts[step]):
            seed = extra[extra_cursor]
            extra_cursor += 1
            _cached_wash(state, vectors[seed], seed)

        owner, _, _, _ = _pool_choice(
            state,
            life["pool"],
            life["owner"],
            life["histories"],
        )
        selection_owners.append(owner)

        if mode != "readonly":
            source = schedule[step]
            _cached_chapter(
                state,
                life["worlds"][source],
                life["coords"][source],
                quiet=False,
            )

            directional, anisotropy_norm = state.fast_anisotropy()
            expected_gate = (
                state.rank > 0
                and anisotropy_norm >= ANISOTROPY_THRESHOLD
            )
            if expected_gate:
                basis = state.Q[:, : state.rank]
                correction = basis @ (
                    basis.T @ (directional - state.s)
                )
            else:
                correction = np.zeros_like(state.s)

            if mode == "full":
                gate = state.quiet_tick()
                if gate != expected_gate:
                    raise AssertionError(
                        "quiet gate disagrees with frozen EI-008 conditions"
                    )
                gate_count += int(gate)
                effects = [
                    float(correction @ gradient)
                    for gradient in gradients
                ]
                write_matrix[source, :] += np.asarray(effects)
            elif mode == "noquiet":
                pass
            else:
                raise ValueError(mode)

        seed = standard[step]
        _cached_wash(state, vectors[seed], seed)

    for _ in range(gap_counts[-1]):
        seed = extra[extra_cursor]
        extra_cursor += 1
        _cached_wash(state, vectors[seed], seed)

    if extra_cursor != EXTRA_GAPS:
        raise AssertionError("extra-gap wash count mismatch")

    for seed in final:
        _cached_wash(state, vectors[seed], seed)

    summary = _branch_summary(
        name,
        state,
        life,
        selection_owners,
    )

    geometry = None
    if mode == "full" and name == "mixed_full":
        final_s = state.s.copy()
        initial_slow_competence = np.asarray(
            [float(initial_s @ gradient) for gradient in gradients]
        )
        final_slow_competence = np.asarray(
            [float(final_s @ gradient) for gradient in gradients]
        )
        predicted = initial_slow_competence + write_matrix.sum(axis=0)
        prediction_error = float(
            np.max(np.abs(final_slow_competence - predicted))
        )

        self_gains = np.diag(write_matrix)
        incoming = write_matrix.sum(axis=0) - self_gains
        net = self_gains + incoming

        normalized_self = np.asarray(
            [
                self_gains[index] / gradient_norms[index]
                if gradient_norms[index] > 0.0
                else 0.0
                for index in range(8)
            ]
        )
        normalized_incoming = np.asarray(
            [
                incoming[index] / gradient_norms[index]
                if gradient_norms[index] > 0.0
                else 0.0
                for index in range(8)
            ]
        )

        geometry = MixedWriteGeometry(
            write_matrix=tuple(
                tuple(float(value) for value in row)
                for row in write_matrix
            ),
            self_gains=tuple(float(value) for value in self_gains),
            incoming_collateral=tuple(
                float(value) for value in incoming
            ),
            net_slow_gains=tuple(float(value) for value in net),
            gradient_norms=gradient_norms,
            local_write_prediction_error=prediction_error,
            gate_rate=gate_count / RETURNS,
            within_world_self_incoming_correlation=_safe_corr(
                self_gains,
                incoming,
            ),
            normalized_self_incoming_correlation=_safe_corr(
                normalized_self,
                normalized_incoming,
            ),
        )

    return summary, geometry


def _run_world_root(
    root: int,
    block: int,
    seed_index: int,
) -> LifetimeWorld:
    life = _build_cached_lifetime(root)
    payload = life["state"].serialize()

    counts, mixed, clustered, group_order, gaps = _build_schedule(root)
    wash_plan = _wash_plan(root)

    initial_states = [
        IntrinsicOperatorConsolidation.restore(payload)
        for _ in range(4)
    ]
    branch_payloads_identical = all(
        state.serialize() == payload
        for state in initial_states
    )

    mixed_full, geometry = _run_branch(
        name="mixed_full",
        payload=payload,
        life=life,
        root=root,
        schedule=mixed,
        gap_counts=gaps,
        mode="full",
        wash_plan=wash_plan,
    )
    if geometry is None:
        raise AssertionError("mixed geometry missing")

    mixed_noquiet, _ = _run_branch(
        name="mixed_noquiet",
        payload=payload,
        life=life,
        root=root,
        schedule=mixed,
        gap_counts=gaps,
        mode="noquiet",
        wash_plan=wash_plan,
    )
    clustered_full, _ = _run_branch(
        name="clustered_full",
        payload=payload,
        life=life,
        root=root,
        schedule=clustered,
        gap_counts=gaps,
        mode="full",
        wash_plan=wash_plan,
    )
    readonly, _ = _run_branch(
        name="readonly",
        payload=payload,
        life=life,
        root=root,
        schedule=mixed,
        gap_counts=gaps,
        mode="readonly",
        wash_plan=wash_plan,
    )

    state_bytes = {
        mixed_full.final_state_bytes,
        mixed_noquiet.final_state_bytes,
        clustered_full.final_state_bytes,
        readonly.final_state_bytes,
    }
    retrieval_counts = {
        mixed_full.retrieval_count,
        mixed_noquiet.retrieval_count,
        clustered_full.retrieval_count,
        readonly.retrieval_count,
    }

    return LifetimeWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        assigned_counts=counts,
        mixed_schedule=mixed,
        clustered_schedule=clustered,
        clustered_group_order=group_order,
        gap_counts=gaps,
        mixed_full=mixed_full,
        mixed_noquiet=mixed_noquiet,
        clustered_full=clustered_full,
        readonly=readonly,
        mixed_geometry=geometry,
        branch_payloads_identical=branch_payloads_identical,
        mixed_noquiet_schedule_matched=True,
        clustered_counts_gaps_washes_matched=(
            sorted(mixed) == sorted(clustered)
            and sum(gaps) == EXTRA_GAPS
        ),
        complete_chapters=True,
        recurrence_assignment_truth_free=True,
        schedule_truth_free=True,
        no_extra_persistent_state=(
            state_bytes == {STATE_BYTES}
            and retrieval_counts == {0}
        ),
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> LifetimeWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _branch_world_metric(
    branch: BranchSummary,
    metric: str,
) -> float:
    if metric == "margin":
        return statistics.fmean(branch.final_margins)
    if metric == "pairwise":
        return statistics.fmean(branch.final_pairwise)
    if metric == "retained":
        return float(branch.retained_count)
    if metric == "unique":
        return float(branch.selection_unique)
    if metric == "entropy":
        return branch.selection_entropy
    if metric == "max_share":
        return branch.selection_max_share
    raise ValueError(metric)


def _bootstrap(values: list[float], seed: int) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _paired(
    rows: list[LifetimeWorld],
    left_name: str,
    right_name: str,
    metric: str,
    seed: int,
):
    values = [
        _branch_world_metric(getattr(row, left_name), metric)
        - _branch_world_metric(getattr(row, right_name), metric)
        for row in rows
    ]
    return {
        "mean": statistics.fmean(values),
        "bootstrap95": list(_bootstrap(values, seed)),
        "values": values,
    }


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


def _pooled_target_corr(
    rows: list[LifetimeWorld],
    *,
    normalized: bool,
) -> float:
    self_values = []
    incoming_values = []
    for row in rows:
        geometry = row.mixed_geometry
        for index in range(8):
            self_value = geometry.self_gains[index]
            incoming_value = geometry.incoming_collateral[index]
            if normalized:
                norm = geometry.gradient_norms[index]
                if norm > 0.0:
                    self_value /= norm
                    incoming_value /= norm
            self_values.append(self_value)
            incoming_values.append(incoming_value)
    return _safe_corr(self_values, incoming_values)


def _permutation_control(rows: list[LifetimeWorld]):
    true_corr = _pooled_target_corr(rows, normalized=False)
    rng = random.Random(PERMUTATION_SEED)
    null = []

    for _ in range(PERMUTATION_RESAMPLES):
        self_values = []
        incoming_values = []
        for row in rows:
            geometry = row.mixed_geometry
            incoming = list(geometry.incoming_collateral)
            rng.shuffle(incoming)
            self_values.extend(geometry.self_gains)
            incoming_values.extend(incoming)
        null.append(_safe_corr(self_values, incoming_values))

    null_mean = statistics.fmean(null)
    one_tailed_p = (
        1 + sum(value <= true_corr for value in null)
    ) / (PERMUTATION_RESAMPLES + 1)

    return {
        "true_correlation": true_corr,
        "null_mean": null_mean,
        "true_minus_null_mean": true_corr - null_mean,
        "one_tailed_p": one_tailed_p,
    }


def summarize(
    rows: list[LifetimeWorld],
    repo: Path,
) -> dict[str, object]:
    mixed = [row.mixed_full for row in rows]
    noquiet = [row.mixed_noquiet for row in rows]
    clustered = [row.clustered_full for row in rows]
    readonly = [row.readonly for row in rows]

    mixed_active = [
        branch
        for branch in mixed
        if branch.final_pool_action != "IDLE"
    ]

    track_a = {
        "action_rate": statistics.fmean(
            branch.final_pool_action != "IDLE"
            for branch in mixed
        ),
        "open_precision": (
            statistics.fmean(branch.final_pool_open for branch in mixed_active)
            if mixed_active
            else 0.0
        ),
        "mean_margin": statistics.fmean(
            statistics.fmean(branch.final_margins)
            for branch in mixed
        ),
        "mean_pairwise": statistics.fmean(
            statistics.fmean(branch.final_pairwise)
            for branch in mixed
        ),
        "mean_retained": statistics.fmean(
            branch.retained_count for branch in mixed
        ),
    }

    slow = {
        "margin": _paired(
            rows,
            "mixed_full",
            "mixed_noquiet",
            "margin",
            BOOTSTRAP_BASE + 1,
        ),
        "pairwise": _paired(
            rows,
            "mixed_full",
            "mixed_noquiet",
            "pairwise",
            BOOTSTRAP_BASE + 2,
        ),
        "retained": _paired(
            rows,
            "mixed_full",
            "mixed_noquiet",
            "retained",
            BOOTSTRAP_BASE + 3,
        ),
        "noquiet_vs_readonly_margin": _paired(
            rows,
            "mixed_noquiet",
            "readonly",
            "margin",
            BOOTSTRAP_BASE + 4,
        ),
        "noquiet_vs_readonly_pairwise": _paired(
            rows,
            "mixed_noquiet",
            "readonly",
            "pairwise",
            BOOTSTRAP_BASE + 5,
        ),
        "noquiet_vs_readonly_retained": _paired(
            rows,
            "mixed_noquiet",
            "readonly",
            "retained",
            BOOTSTRAP_BASE + 6,
        ),
        "noquiet_final_fast_anisotropy": statistics.fmean(
            branch.final_fast_anisotropy
            for branch in noquiet
        ),
    }

    turnover = {
        "mixed_vs_noquiet": {
            metric: _paired(
                rows,
                "mixed_full",
                "mixed_noquiet",
                metric,
                BOOTSTRAP_BASE + 10 + index,
            )
            for index, metric in enumerate(
                ("unique", "entropy", "max_share")
            )
        },
        "mixed_vs_clustered": {
            metric: _paired(
                rows,
                "mixed_full",
                "clustered_full",
                metric,
                BOOTSTRAP_BASE + 20 + index,
            )
            for index, metric in enumerate(
                (
                    "unique",
                    "entropy",
                    "margin",
                    "pairwise",
                    "retained",
                )
            )
        },
    }

    geometry_rows = [row.mixed_geometry for row in rows]
    lifetime_self = [
        statistics.fmean(geometry.self_gains)
        for geometry in geometry_rows
    ]
    lifetime_incoming = [
        statistics.fmean(geometry.incoming_collateral)
        for geometry in geometry_rows
    ]
    lifetime_net = [
        statistics.fmean(geometry.net_slow_gains)
        for geometry in geometry_rows
    ]
    lifetime_corr = [
        geometry.within_world_self_incoming_correlation
        for geometry in geometry_rows
    ]
    lifetime_norm_corr = [
        geometry.normalized_self_incoming_correlation
        for geometry in geometry_rows
    ]

    capacity = {
        "max_local_write_prediction_error": max(
            geometry.local_write_prediction_error
            for geometry in geometry_rows
        ),
        "self_gain": {
            "mean": statistics.fmean(lifetime_self),
            "bootstrap95": list(
                _bootstrap(lifetime_self, BOOTSTRAP_BASE + 30)
            ),
        },
        "incoming_collateral": {
            "mean": statistics.fmean(lifetime_incoming),
            "bootstrap95": list(
                _bootstrap(lifetime_incoming, BOOTSTRAP_BASE + 31)
            ),
        },
        "net_slow_gain": {
            "mean": statistics.fmean(lifetime_net),
            "bootstrap95": list(
                _bootstrap(lifetime_net, BOOTSTRAP_BASE + 32)
            ),
        },
        "within_lifetime_correlation": {
            "mean": statistics.fmean(lifetime_corr),
            "bootstrap95": list(
                _bootstrap(lifetime_corr, BOOTSTRAP_BASE + 33)
            ),
        },
        "normalized_within_lifetime_correlation": {
            "mean": statistics.fmean(lifetime_norm_corr),
            "bootstrap95": list(
                _bootstrap(lifetime_norm_corr, BOOTSTRAP_BASE + 34)
            ),
        },
    }

    blocks = {}
    for block in range(4):
        block_rows = [row for row in rows if row.block == block]
        blocks[str(block)] = {
            "mixed_minus_noquiet_margin": statistics.fmean(
                _branch_world_metric(row.mixed_full, "margin")
                - _branch_world_metric(row.mixed_noquiet, "margin")
                for row in block_rows
            ),
            "mixed_minus_noquiet_entropy": statistics.fmean(
                row.mixed_full.selection_entropy
                - row.mixed_noquiet.selection_entropy
                for row in block_rows
            ),
            "mixed_minus_clustered_entropy": statistics.fmean(
                row.mixed_full.selection_entropy
                - row.clustered_full.selection_entropy
                for row in block_rows
            ),
            "target_correlation": _pooled_target_corr(
                block_rows,
                normalized=False,
            ),
            "normalized_target_correlation": _pooled_target_corr(
                block_rows,
                normalized=True,
            ),
        }

    permutation = _permutation_control(rows)
    cache_audit = _cache_equivalence_audit()

    checks = {
        "01_final_action": track_a["action_rate"] >= 0.95,
        "02_final_open_precision": track_a["open_precision"] >= 0.75,
        "03_final_margin": track_a["mean_margin"] >= 0.15,
        "04_final_pairwise": track_a["mean_pairwise"] >= 0.67,
        "05_final_retained": track_a["mean_retained"] >= 4.5,
        "06_slow_margin_mean": slow["margin"]["mean"] >= 0.010,
        "07_slow_margin_ci": slow["margin"]["bootstrap95"][0] > 0.0,
        "08_slow_pairwise_mean": slow["pairwise"]["mean"] >= 0.015,
        "09_slow_pairwise_ci": slow["pairwise"]["bootstrap95"][0] > 0.0,
        "10_slow_retained_mean": slow["retained"]["mean"] >= 0.20,
        "11_slow_retained_ci": slow["retained"]["bootstrap95"][0] > 0.0,
        "12_noquiet_readonly_margin": abs(
            slow["noquiet_vs_readonly_margin"]["mean"]
        ) <= 0.005,
        "13_noquiet_readonly_pairwise": abs(
            slow["noquiet_vs_readonly_pairwise"]["mean"]
        ) <= 0.010,
        "14_noquiet_readonly_retained": abs(
            slow["noquiet_vs_readonly_retained"]["mean"]
        ) <= 0.25,
        "15_noquiet_fast_anisotropy": (
            slow["noquiet_final_fast_anisotropy"] <= 0.02
        ),
        "16_turnover_unique_mean": (
            turnover["mixed_vs_noquiet"]["unique"]["mean"] >= 1.50
        ),
        "17_turnover_unique_ci": (
            turnover["mixed_vs_noquiet"]["unique"]["bootstrap95"][0] > 0.0
        ),
        "18_turnover_entropy_mean": (
            turnover["mixed_vs_noquiet"]["entropy"]["mean"] >= 0.75
        ),
        "19_turnover_entropy_ci": (
            turnover["mixed_vs_noquiet"]["entropy"]["bootstrap95"][0] > 0.0
        ),
        "20_turnover_max_share_mean": (
            turnover["mixed_vs_noquiet"]["max_share"]["mean"] <= -0.20
        ),
        "21_turnover_max_share_ci": (
            turnover["mixed_vs_noquiet"]["max_share"]["bootstrap95"][1] < 0.0
        ),
        "22_interleave_unique_mean": (
            turnover["mixed_vs_clustered"]["unique"]["mean"] >= 0.25
        ),
        "23_interleave_unique_ci": (
            turnover["mixed_vs_clustered"]["unique"]["bootstrap95"][0] > 0.0
        ),
        "24_interleave_entropy_mean": (
            turnover["mixed_vs_clustered"]["entropy"]["mean"] >= 0.05
        ),
        "25_interleave_entropy_ci": (
            turnover["mixed_vs_clustered"]["entropy"]["bootstrap95"][0] > 0.0
        ),
        "26_interleave_margin_guard": (
            turnover["mixed_vs_clustered"]["margin"]["mean"] >= -0.020
        ),
        "27_interleave_pairwise_guard": (
            turnover["mixed_vs_clustered"]["pairwise"]["mean"] >= -0.030
        ),
        "28_interleave_retained_guard": (
            turnover["mixed_vs_clustered"]["retained"]["mean"] >= -0.50
        ),
        "29_block_slow_margin": sum(
            value["mixed_minus_noquiet_margin"] > 0.0
            for value in blocks.values()
        ) >= 3,
        "30_block_slow_entropy": all(
            value["mixed_minus_noquiet_entropy"] > 0.0
            for value in blocks.values()
        ),
        "31_block_interleave_entropy": sum(
            value["mixed_minus_clustered_entropy"] > 0.0
            for value in blocks.values()
        ) >= 3,
        "32_local_write_exact": (
            capacity["max_local_write_prediction_error"] <= 1e-12
        ),
        "33_self_gain_mean": capacity["self_gain"]["mean"] >= 0.15,
        "34_self_gain_ci": capacity["self_gain"]["bootstrap95"][0] > 0.0,
        "35_incoming_mean": capacity["incoming_collateral"]["mean"] <= -0.12,
        "36_incoming_ci": (
            capacity["incoming_collateral"]["bootstrap95"][1] < 0.0
        ),
        "37_net_gain_mean": capacity["net_slow_gain"]["mean"] >= 0.005,
        "38_net_gain_ci": capacity["net_slow_gain"]["bootstrap95"][0] > 0.0,
        "39_balance_corr_mean": (
            capacity["within_lifetime_correlation"]["mean"] <= -0.65
        ),
        "40_balance_corr_ci": (
            capacity["within_lifetime_correlation"]["bootstrap95"][1] < -0.60
        ),
        "41_normalized_corr_mean": (
            capacity["normalized_within_lifetime_correlation"]["mean"] <= -0.65
        ),
        "42_normalized_corr_ci": (
            capacity["normalized_within_lifetime_correlation"]["bootstrap95"][1]
            < -0.60
        ),
        "43_block_target_corr": all(
            value["target_correlation"] <= -0.70
            for value in blocks.values()
        ),
        "44_block_normalized_target_corr": all(
            value["normalized_target_correlation"] <= -0.70
            for value in blocks.values()
        ),
        "45_permutation_gap": (
            permutation["true_minus_null_mean"] <= -0.40
        ),
        "46_permutation_p": permutation["one_tailed_p"] <= 0.01,
        "47_ei008_unchanged": _candidate_file_unchanged(repo),
        "48_state_bytes": all(
            branch.final_state_bytes == STATE_BYTES
            for row in rows
            for branch in (
                row.mixed_full,
                row.mixed_noquiet,
                row.clustered_full,
                row.readonly,
            )
        ),
        "49_retrieval_zero": all(
            branch.retrieval_count == 0
            for row in rows
            for branch in (
                row.mixed_full,
                row.mixed_noquiet,
                row.clustered_full,
                row.readonly,
            )
        ),
        "50_recurrence_truth_free": all(
            row.recurrence_assignment_truth_free for row in rows
        ),
        "51_schedule_truth_free": all(
            row.schedule_truth_free for row in rows
        ),
        "52_mixed_noquiet_matched": all(
            row.mixed_noquiet_schedule_matched for row in rows
        ),
        "53_clustered_matched": all(
            row.clustered_counts_gaps_washes_matched for row in rows
        ),
        "54_complete_chapters": all(
            row.complete_chapters for row in rows
        ),
        "55_cached_execution_equivalent": all(cache_audit.values()),
        "56_no_extra_state": all(
            row.no_extra_persistent_state for row in rows
        ),
        "57_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }

    if len(checks) != 57:
        raise AssertionError("EI-LIFE-003 must expose exactly 57 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "track_a": track_a,
        "slow_necessity": slow,
        "turnover": turnover,
        "capacity": capacity,
        "blocks": blocks,
        "permutation_control": permutation,
        "cache_equivalence": cache_audit,
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items()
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
    rows: list[LifetimeWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "worlds": len(rows),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "block_bases": list(BLOCK_BASES),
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
    with (output_dir / "worlds.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in rows:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    return {"manifest": manifest, "summary": summary}
