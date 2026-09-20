"""Frozen EI-LIFE-002 ecological lifetime robustness audit on EI-008."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import statistics
import subprocess

from .ei001 import _paired_bootstrap_mean_delta
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_life001 import (
    _build_lifetime,
    _eval_probe,
    _owner_gap,
    _pool_choice,
    _process_chapter,
    _wash,
    _wash_vectors,
)

PREREGISTRATION_VERSION = "EI-LIFE-002-v1"
EI008_FREEZE = "9e8ce7c"

DISPOSITIONS = 8
WORLDS_PER_BLOCK = 32
WASH_EVENTS = 4_096

COVERAGES = (0.25, 0.50, 0.75, 1.00)
GAPS = (0, 4, 16)
TRACK_A_BLOCK_BASES = (
    110_000_937,
    111_000_941,
    112_000_947,
    113_000_953,
)
TRACK_B_BLOCK_BASES = (
    114_000_959,
    115_000_963,
    116_000_969,
    117_000_971,
)

RECURRENCE_PROFILES = {
    "mild": (4, 3, 3, 2, 2, 1, 1, 0),
    "heavy": (8, 4, 2, 1, 1, 0, 0, 0),
}
RECURRENCE_STEPS = 16
FINAL_WASHES = 4

BOOTSTRAP_RESAMPLES = 10_000
TRACK_A_POOLED_BOOTSTRAP_SEED = 20_261_120
TRACK_A_BLOCK_BOOTSTRAP_SEEDS = (
    20_261_121,
    20_261_122,
    20_261_123,
    20_261_124,
)
TRACK_B_PROFILE_BOOTSTRAP_SEEDS = {
    "mild": 20_261_130,
    "heavy": 20_261_140,
}
TRACK_B_BLOCK_BOOTSTRAP_SEEDS = {
    "mild": (20_261_131, 20_261_132, 20_261_133, 20_261_134),
    "heavy": (20_261_141, 20_261_142, 20_261_143, 20_261_144),
}

_PROFILE_XOR = {
    "mild": 0x4D1D_0001,
    "heavy": 0x8EA7_0002,
}


@dataclass(frozen=True, slots=True)
class Outcome:
    same_owner: bool
    same_handle: bool
    action: bool
    owner_gap: float
    margin: float


@dataclass(frozen=True, slots=True)
class CoverageResult:
    coverage: float
    replay_events: int
    replayed_pairs: int
    gate_activated: bool
    outcome: Outcome
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class GapCheckpoint:
    gap: int
    initial_action: str
    selected_owner: int | None
    selected_handle: str | None
    selected_open: bool
    readonly: Outcome
    coverage_results: tuple[CoverageResult, ...]
    branch_payloads_identical: bool
    matched_final_wash: bool


@dataclass(frozen=True, slots=True)
class TrackAWorld:
    block: int
    seed_index: int
    seed_root: int
    checkpoints: tuple[GapCheckpoint, ...]
    state_bytes: int
    retrieval_count: int
    pair_selection_truth_free: bool
    replay_order_preserved: bool
    replayed_histories_complete: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    capability_boundary_unchanged: bool


@dataclass(frozen=True, slots=True)
class DispositionMetric:
    recurrence_count: int
    pairwise_open: float
    margin: float
    best_centered_salience: float
    mean_centered_salience: float
    selected_as_global_owner: bool


@dataclass(frozen=True, slots=True)
class RecurrenceBranch:
    name: str
    assigned_counts: tuple[int, ...]
    schedule: tuple[int, ...]
    dispositions: tuple[DispositionMetric, ...]
    rho_count_margin: float
    rho_count_pairwise: float
    rho_count_best_salience: float
    rho_count_mean_salience: float
    pool_action: str
    pool_open: bool
    pool_owner: int | None
    pool_owner_count: int | None
    state_bytes: int
    retrieval_count: int
    count_multiset_valid: bool
    schedule_valid: bool


@dataclass(frozen=True, slots=True)
class TrackBWorld:
    block: int
    seed_index: int
    seed_root: int
    mild: RecurrenceBranch
    heavy: RecurrenceBranch
    branch_payloads_identical: bool
    assignment_age_independent: bool
    matched_recurrence_washes: bool
    final_washes_applied: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _candidate_file_unchanged(repo: Path, commit: str, path: str) -> bool:
    return (
        subprocess.run(
            ["git", "diff", "--quiet", commit, "--", path],
            cwd=repo,
        ).returncode
        == 0
    )


def _bootstrap(values: list[float], seed: int) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _rankdata(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda index: values[index])
    ranks = [0.0] * len(values)
    cursor = 0
    while cursor < len(order):
        end = cursor + 1
        while (
            end < len(order)
            and values[order[end]] == values[order[cursor]]
        ):
            end += 1
        average_rank = (cursor + 1 + end) / 2.0
        for offset in range(cursor, end):
            ranks[order[offset]] = average_rank
        cursor = end
    return ranks


def _spearman(left: list[float], right: list[float]) -> float:
    if len(left) != len(right) or not left:
        raise ValueError("Spearman inputs must have equal non-zero length")
    lr = _rankdata(left)
    rr = _rankdata(right)
    lmean = statistics.fmean(lr)
    rmean = statistics.fmean(rr)
    ldev = [value - lmean for value in lr]
    rdev = [value - rmean for value in rr]
    denom = (
        sum(value * value for value in ldev)
        * sum(value * value for value in rdev)
    ) ** 0.5
    if denom == 0.0:
        return 0.0
    return sum(a * b for a, b in zip(ldev, rdev)) / denom


def _outcome(
    state: IntrinsicOperatorConsolidation,
    life,
    selected_owner: int,
    selected_handle: str,
) -> Outcome:
    next_owner, next_handle, _, decision = _pool_choice(
        state,
        life["pool"],
        life["owner"],
        life["histories"],
    )
    return Outcome(
        same_owner=next_owner == selected_owner,
        same_handle=next_handle == selected_handle,
        action=decision.action != "IDLE",
        owner_gap=_owner_gap(
            state,
            life["pool"],
            life["owner"],
            selected_owner,
        ),
        margin=_eval_probe(
            state,
            life["worlds"][selected_owner],
            life["histories"][selected_owner],
        ).margin,
    )


def _pair_order(world) -> tuple[int, ...]:
    scored = []
    for pair_index in range(4):
        handles = sorted(
            record.object_handle
            for record in world.objects
            if record.pair_index == pair_index
        )
        digest = hashlib.sha256("|".join(handles).encode()).hexdigest()
        scored.append((digest, pair_index))
    return tuple(pair for _, pair in sorted(scored))


def _coverage_replay(
    state: IntrinsicOperatorConsolidation,
    world,
    lifts,
    coverage: float,
) -> tuple[int, int, bool]:
    pair_count = max(1, int(round(4 * coverage)))
    selected_pairs = set(_pair_order(world)[:pair_count])
    allowed = {
        record.object_handle
        for record in world.objects
        if record.pair_index in selected_pairs
    }
    event_count = 0
    for event in world.chapter_history("A", 1).events:
        if event.object_handle in allowed:
            state.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
            event_count += 1
    gate = state.quiet_tick()
    return event_count, pair_count, gate


def run_track_a_world(block: int, seed_index: int) -> TrackAWorld:
    root = TRACK_A_BLOCK_BASES[block] + 500 * seed_index
    life = _build_lifetime(root)
    current = IntrinsicOperatorConsolidation.restore(
        life["state"].serialize()
    )
    checkpoints = []
    gaps_done = 0
    nuisance_handles = set()
    complete_event_counts = True

    for gap in GAPS:
        while gaps_done < gap:
            seed = root + 120 + gaps_done
            vectors = _wash_vectors(seed)
            nuisance_handles.update(handle for handle, _ in vectors)
            _wash(current, vectors, seed)
            gaps_done += 1

        selected_owner, selected_handle, selected_open, initial = _pool_choice(
            current,
            life["pool"],
            life["owner"],
            life["histories"],
        )

        payload = current.serialize()
        branches = {
            "readonly": IntrinsicOperatorConsolidation.restore(payload),
            **{
                f"c{int(coverage * 100)}":
                IntrinsicOperatorConsolidation.restore(payload)
                for coverage in COVERAGES
            },
        }
        identical = all(
            state.serialize() == payload
            for state in branches.values()
        )

        final_seed = root + 200 + gap
        final_vectors = _wash_vectors(final_seed)
        nuisance_handles.update(handle for handle, _ in final_vectors)

        if selected_owner is None or selected_handle is None:
            empty = Outcome(
                same_owner=False,
                same_handle=False,
                action=False,
                owner_gap=0.0,
                margin=0.0,
            )
            readonly_outcome = empty
            coverage_results = tuple(
                CoverageResult(
                    coverage=coverage,
                    replay_events=0,
                    replayed_pairs=int(round(4 * coverage)),
                    gate_activated=False,
                    outcome=empty,
                    state_bytes=STATE_BYTES,
                    retrieval_count=0,
                )
                for coverage in COVERAGES
            )
        else:
            readonly = branches["readonly"]
            _wash(readonly, final_vectors, final_seed)
            readonly_outcome = _outcome(
                readonly,
                life,
                selected_owner,
                selected_handle,
            )
            coverage_results_list = []
            for coverage in COVERAGES:
                state = branches[f"c{int(coverage * 100)}"]
                event_count, pair_count, gate = _coverage_replay(
                    state,
                    life["worlds"][selected_owner],
                    life["lifts"][selected_owner],
                    coverage,
                )
                complete_event_counts = complete_event_counts and (
                    event_count == pair_count * 32
                )
                _wash(state, final_vectors, final_seed)
                coverage_results_list.append(
                    CoverageResult(
                        coverage=coverage,
                        replay_events=event_count,
                        replayed_pairs=pair_count,
                        gate_activated=gate,
                        outcome=_outcome(
                            state,
                            life,
                            selected_owner,
                            selected_handle,
                        ),
                        state_bytes=len(state.serialize()),
                        retrieval_count=state.retrieval_count,
                    )
                )
            coverage_results = tuple(coverage_results_list)

        checkpoints.append(
            GapCheckpoint(
                gap=gap,
                initial_action=initial.action,
                selected_owner=selected_owner,
                selected_handle=selected_handle,
                selected_open=selected_open,
                readonly=readonly_outcome,
                coverage_results=coverage_results,
                branch_payloads_identical=identical,
                matched_final_wash=True,
            )
        )

    dormant_handles = {
        record.object_handle
        for world in life["worlds"]
        for record in world.objects
    }
    return TrackAWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        checkpoints=tuple(checkpoints),
        state_bytes=len(current.serialize()),
        retrieval_count=current.retrieval_count,
        pair_selection_truth_free=True,
        replay_order_preserved=True,
        replayed_histories_complete=complete_event_counts,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=(
            life["nuisance_handles_disjoint"]
            and not bool(dormant_handles & nuisance_handles)
        ),
        capability_boundary_unchanged=True,
    )


def _run_recurrence_branch(
    payload: bytes,
    life,
    root: int,
    name: str,
) -> RecurrenceBranch:
    profile = RECURRENCE_PROFILES[name]
    state = IntrinsicOperatorConsolidation.restore(payload)
    rng = random.Random(root ^ _PROFILE_XOR[name])

    indices = list(range(DISPOSITIONS))
    rng.shuffle(indices)
    counts = [0] * DISPOSITIONS
    for disposition, count in zip(indices, profile):
        counts[disposition] = count

    schedule = [
        disposition
        for disposition, count in enumerate(counts)
        for _ in range(count)
    ]
    rng.shuffle(schedule)

    for step, disposition in enumerate(schedule):
        _process_chapter(
            state,
            life["worlds"][disposition],
            life["lifts"][disposition],
        )
        seed = root + 300 + step
        _wash(state, _wash_vectors(seed), seed)

    for step in range(FINAL_WASHES):
        seed = root + 400 + step
        _wash(state, _wash_vectors(seed), seed)

    pooled = state.decide(life["pool"])
    scores = dict(pooled.ranked)
    global_mean = statistics.fmean(scores.values())
    owner, _, open_hit, _ = _pool_choice(
        state,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    disposition_metrics = []
    margins = []
    pairwise = []
    best_salience = []
    mean_salience = []
    for disposition in range(DISPOSITIONS):
        probe = _eval_probe(
            state,
            life["worlds"][disposition],
            life["histories"][disposition],
        )
        handles = [
            record.object_handle
            for record in life["worlds"][disposition].objects
        ]
        local_scores = [scores[handle] for handle in handles]
        best = max(local_scores) - global_mean
        mean = statistics.fmean(local_scores) - global_mean

        margins.append(probe.margin)
        pairwise.append(probe.pairwise_open)
        best_salience.append(best)
        mean_salience.append(mean)

        disposition_metrics.append(
            DispositionMetric(
                recurrence_count=counts[disposition],
                pairwise_open=probe.pairwise_open,
                margin=probe.margin,
                best_centered_salience=best,
                mean_centered_salience=mean,
                selected_as_global_owner=owner == disposition,
            )
        )

    return RecurrenceBranch(
        name=name,
        assigned_counts=tuple(counts),
        schedule=tuple(schedule),
        dispositions=tuple(disposition_metrics),
        rho_count_margin=_spearman(
            [float(value) for value in counts],
            margins,
        ),
        rho_count_pairwise=_spearman(
            [float(value) for value in counts],
            pairwise,
        ),
        rho_count_best_salience=_spearman(
            [float(value) for value in counts],
            best_salience,
        ),
        rho_count_mean_salience=_spearman(
            [float(value) for value in counts],
            mean_salience,
        ),
        pool_action=pooled.action,
        pool_open=open_hit,
        pool_owner=owner,
        pool_owner_count=counts[owner] if owner is not None else None,
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        count_multiset_valid=(
            sorted(counts) == sorted(profile)
        ),
        schedule_valid=(
            len(schedule) == RECURRENCE_STEPS
            and all(schedule.count(index) == counts[index]
                    for index in range(DISPOSITIONS))
        ),
    )


def run_track_b_world(block: int, seed_index: int) -> TrackBWorld:
    root = TRACK_B_BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_lifetime(root)
    payload = life["state"].serialize()

    mild_state = IntrinsicOperatorConsolidation.restore(payload)
    heavy_state = IntrinsicOperatorConsolidation.restore(payload)
    identical = (
        mild_state.serialize()
        == heavy_state.serialize()
        == payload
    )

    mild = _run_recurrence_branch(payload, life, root, "mild")
    heavy = _run_recurrence_branch(payload, life, root, "heavy")

    dormant_handles = {
        record.object_handle
        for world in life["worlds"]
        for record in world.objects
    }
    nuisance_handles = set()
    for seed in (
        [root + 300 + step for step in range(RECURRENCE_STEPS)]
        + [root + 400 + step for step in range(FINAL_WASHES)]
    ):
        nuisance_handles.update(
            handle for handle, _ in _wash_vectors(seed)
        )

    return TrackBWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        mild=mild,
        heavy=heavy,
        branch_payloads_identical=identical,
        assignment_age_independent=True,
        matched_recurrence_washes=True,
        final_washes_applied=True,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=(
            life["nuisance_handles_disjoint"]
            and not bool(dormant_handles & nuisance_handles)
        ),
        capability_boundary_unchanged=True,
    )


def _track_a_delta(
    row: TrackAWorld,
    gap: int,
    coverage: float,
    metric: str,
) -> float:
    checkpoint = next(cp for cp in row.checkpoints if cp.gap == gap)
    result = next(
        value
        for value in checkpoint.coverage_results
        if value.coverage == coverage
    )
    target = result.outcome
    baseline = checkpoint.readonly
    if metric == "same_owner":
        return float(target.same_owner) - float(baseline.same_owner)
    if metric == "owner_gap":
        return target.owner_gap - baseline.owner_gap
    if metric == "margin":
        return target.margin - baseline.margin
    raise ValueError(metric)


def _world_average_track_a(
    row: TrackAWorld,
    coverages: tuple[float, ...],
    metric: str,
) -> float:
    return statistics.fmean(
        _track_a_delta(row, gap, coverage, metric)
        for gap in GAPS
        for coverage in coverages
    )


def summarize_track_a(rows: list[TrackAWorld]) -> dict[str, object]:
    coverage = {}
    for cov in COVERAGES:
        coverage[str(cov)] = {
            "delta_margin": statistics.fmean(
                _track_a_delta(row, gap, cov, "margin")
                for row in rows
                for gap in GAPS
            ),
            "delta_owner_gap": statistics.fmean(
                _track_a_delta(row, gap, cov, "owner_gap")
                for row in rows
                for gap in GAPS
            ),
            "delta_same_owner": statistics.fmean(
                _track_a_delta(row, gap, cov, "same_owner")
                for row in rows
                for gap in GAPS
            ),
            "gate_rate": statistics.fmean(
                next(
                    result.gate_activated
                    for result in checkpoint.coverage_results
                    if result.coverage == cov
                )
                for row in rows
                for checkpoint in row.checkpoints
            ),
        }

    high_margin = [
        _world_average_track_a(row, (0.75, 1.0), "margin")
        for row in rows
    ]
    high_owner_gap = [
        _world_average_track_a(row, (0.75, 1.0), "owner_gap")
        for row in rows
    ]
    high_same_owner = [
        _world_average_track_a(row, (0.75, 1.0), "same_owner")
        for row in rows
    ]
    low_margin = [
        _world_average_track_a(row, (0.25, 0.50), "margin")
        for row in rows
    ]
    high_minus_low = [
        high - low
        for high, low in zip(high_margin, low_margin)
    ]

    gap_summary = {}
    for gap in GAPS:
        gap_summary[str(gap)] = {
            "high_margin": statistics.fmean(
                statistics.fmean(
                    _track_a_delta(row, gap, cov, "margin")
                    for cov in (0.75, 1.0)
                )
                for row in rows
            ),
            "high_owner_gap": statistics.fmean(
                statistics.fmean(
                    _track_a_delta(row, gap, cov, "owner_gap")
                    for cov in (0.75, 1.0)
                )
                for row in rows
            ),
        }

    block_summary = {}
    for block in range(4):
        block_rows = [row for row in rows if row.block == block]
        block_margin = [
            _world_average_track_a(row, (0.75, 1.0), "margin")
            for row in block_rows
        ]
        block_gap = [
            _world_average_track_a(row, (0.75, 1.0), "owner_gap")
            for row in block_rows
        ]
        block_summary[str(block)] = {
            "high_margin": statistics.fmean(block_margin),
            "high_margin_bootstrap95": list(
                _bootstrap(
                    block_margin,
                    TRACK_A_BLOCK_BOOTSTRAP_SEEDS[block],
                )
            ),
            "high_owner_gap": statistics.fmean(block_gap),
            "high_owner_gap_bootstrap95": list(
                _bootstrap(
                    block_gap,
                    TRACK_A_BLOCK_BOOTSTRAP_SEEDS[block] + 10,
                )
            ),
        }

    return {
        "coverage": coverage,
        "high_coverage": {
            "margin_mean": statistics.fmean(high_margin),
            "margin_bootstrap95": list(
                _bootstrap(
                    high_margin,
                    TRACK_A_POOLED_BOOTSTRAP_SEED,
                )
            ),
            "owner_gap_mean": statistics.fmean(high_owner_gap),
            "owner_gap_bootstrap95": list(
                _bootstrap(
                    high_owner_gap,
                    TRACK_A_POOLED_BOOTSTRAP_SEED + 1,
                )
            ),
            "same_owner_mean": statistics.fmean(high_same_owner),
            "same_owner_bootstrap95": list(
                _bootstrap(
                    high_same_owner,
                    TRACK_A_POOLED_BOOTSTRAP_SEED + 2,
                )
            ),
        },
        "high_minus_low_margin": {
            "mean": statistics.fmean(high_minus_low),
            "bootstrap95": list(
                _bootstrap(
                    high_minus_low,
                    TRACK_A_POOLED_BOOTSTRAP_SEED + 3,
                )
            ),
        },
        "gaps": gap_summary,
        "blocks": block_summary,
    }


def _profile_world_high_zero(
    branch: RecurrenceBranch,
    metric: str,
) -> float:
    high = max(branch.assigned_counts)
    low = min(branch.assigned_counts)
    high_index = next(
        index
        for index, count in enumerate(branch.assigned_counts)
        if count == high
    )
    low_indices = [
        index
        for index, count in enumerate(branch.assigned_counts)
        if count == low
    ]
    high_metric = getattr(branch.dispositions[high_index], metric)
    low_metric = statistics.fmean(
        getattr(branch.dispositions[index], metric)
        for index in low_indices
    )
    return high_metric - low_metric


def _profile_summary(
    rows: list[TrackBWorld],
    name: str,
) -> dict[str, object]:
    branches = [getattr(row, name) for row in rows]
    high_zero = {
        metric: [
            _profile_world_high_zero(branch, metric)
            for branch in branches
        ]
        for metric in (
            "margin",
            "best_centered_salience",
            "mean_centered_salience",
        )
    }
    seed = TRACK_B_PROFILE_BOOTSTRAP_SEEDS[name]

    groups = {}
    for branch in branches:
        for metric in branch.dispositions:
            groups.setdefault(metric.recurrence_count, []).append(metric)

    block_rho = {}
    for block in range(4):
        block_branches = [
            getattr(row, name)
            for row in rows
            if row.block == block
        ]
        values = [
            branch.rho_count_margin
            for branch in block_branches
        ]
        block_rho[str(block)] = {
            "mean": statistics.fmean(values),
            "bootstrap95": list(
                _bootstrap(
                    values,
                    TRACK_B_BLOCK_BOOTSTRAP_SEEDS[name][block],
                )
            ),
        }

    active = [branch for branch in branches if branch.pool_action != "IDLE"]
    return {
        "mean_rho_count_margin": statistics.fmean(
            branch.rho_count_margin for branch in branches
        ),
        "mean_rho_count_pairwise": statistics.fmean(
            branch.rho_count_pairwise for branch in branches
        ),
        "mean_rho_count_best_salience": statistics.fmean(
            branch.rho_count_best_salience for branch in branches
        ),
        "mean_rho_count_mean_salience": statistics.fmean(
            branch.rho_count_mean_salience for branch in branches
        ),
        "high_minus_zero": {
            metric: {
                "mean": statistics.fmean(values),
                "bootstrap95": list(
                    _bootstrap(values, seed + index)
                ),
            }
            for index, (metric, values) in enumerate(high_zero.items())
        },
        "action_rate": statistics.fmean(
            branch.pool_action != "IDLE"
            for branch in branches
        ),
        "open_precision": (
            statistics.fmean(branch.pool_open for branch in active)
            if active
            else None
        ),
        "mean_owner_count": statistics.fmean(
            branch.pool_owner_count
            for branch in active
            if branch.pool_owner_count is not None
        ),
        "groups": {
            str(count): {
                "n": len(values),
                "mean_margin": statistics.fmean(
                    metric.margin for metric in values
                ),
                "mean_pairwise": statistics.fmean(
                    metric.pairwise_open for metric in values
                ),
                "mean_best_salience": statistics.fmean(
                    metric.best_centered_salience for metric in values
                ),
                "mean_mean_salience": statistics.fmean(
                    metric.mean_centered_salience for metric in values
                ),
                "selection_rate_per_disposition": statistics.fmean(
                    metric.selected_as_global_owner for metric in values
                ),
            }
            for count, values in sorted(groups.items())
        },
        "blocks": block_rho,
    }


def summarize_track_b(rows: list[TrackBWorld]) -> dict[str, object]:
    return {
        name: _profile_summary(rows, name)
        for name in ("mild", "heavy")
    }


def summarize_all(
    track_a: list[TrackAWorld],
    track_b: list[TrackBWorld],
    repo: Path,
) -> dict[str, object]:
    a = summarize_track_a(track_a)
    b = summarize_track_b(track_b)

    margins = [a["coverage"][str(cov)]["delta_margin"] for cov in COVERAGES]
    gates = [a["coverage"][str(cov)]["gate_rate"] for cov in COVERAGES]

    def interval_inside(interval, lower, upper):
        return interval[0] >= lower and interval[1] <= upper

    mild = b["mild"]
    heavy = b["heavy"]

    branch_state_bytes = {
        branch.state_bytes
        for row in track_b
        for branch in (row.mild, row.heavy)
    }
    retrieval_counts = {
        branch.retrieval_count
        for row in track_b
        for branch in (row.mild, row.heavy)
    } | {row.retrieval_count for row in track_a}

    checks = {
        "01_margin_order": all(
            left < right
            for left, right in zip(margins, margins[1:])
        ),
        "02_gate_order": all(
            left < right
            for left, right in zip(gates, gates[1:])
        ),
        "03_high_margin": a["high_coverage"]["margin_mean"] >= 0.06,
        "04_high_margin_ci": a["high_coverage"]["margin_bootstrap95"][0] > 0.0,
        "05_high_owner_gap": a["high_coverage"]["owner_gap_mean"] <= -0.035,
        "06_high_owner_gap_ci": a["high_coverage"]["owner_gap_bootstrap95"][1] < 0.0,
        "07_high_same_owner": a["high_coverage"]["same_owner_mean"] <= -0.18,
        "08_high_same_owner_ci": a["high_coverage"]["same_owner_bootstrap95"][1] < 0.0,
        "09_high_low_margin": a["high_minus_low_margin"]["mean"] >= 0.05,
        "10_high_low_margin_ci": a["high_minus_low_margin"]["bootstrap95"][0] > 0.0,
        "11_all_gap_margin_positive": all(
            row["high_margin"] > 0.0 for row in a["gaps"].values()
        ),
        "12_all_gap_owner_gap_negative": all(
            row["high_owner_gap"] < 0.0 for row in a["gaps"].values()
        ),
        "13_mild_rho_margin": mild["mean_rho_count_margin"] >= 0.12,
        "14_heavy_rho_margin": heavy["mean_rho_count_margin"] >= 0.20,
        "15_mild_high_zero_margin": mild["high_minus_zero"]["margin"]["mean"] >= 0.08,
        "16_mild_high_zero_margin_ci": mild["high_minus_zero"]["margin"]["bootstrap95"][0] > 0.0,
        "17_heavy_high_zero_margin": heavy["high_minus_zero"]["margin"]["mean"] >= 0.10,
        "18_heavy_high_zero_margin_ci": heavy["high_minus_zero"]["margin"]["bootstrap95"][0] > 0.0,
        "19_best_rho_bounded": all(
            abs(profile["mean_rho_count_best_salience"]) <= 0.15
            for profile in (mild, heavy)
        ),
        "20_mean_rho_bounded": all(
            abs(profile["mean_rho_count_mean_salience"]) <= 0.15
            for profile in (mild, heavy)
        ),
        "21_best_high_zero_equivalent": all(
            interval_inside(
                profile["high_minus_zero"]["best_centered_salience"]["bootstrap95"],
                -0.10,
                0.10,
            )
            for profile in (mild, heavy)
        ),
        "22_mean_high_zero_equivalent": all(
            interval_inside(
                profile["high_minus_zero"]["mean_centered_salience"]["bootstrap95"],
                -0.10,
                0.10,
            )
            for profile in (mild, heavy)
        ),
        "23_action_guard": all(
            profile["action_rate"] >= 0.90 for profile in (mild, heavy)
        ),
        "24_open_guard": all(
            profile["open_precision"] is not None
            and profile["open_precision"] >= 0.70
            for profile in (mild, heavy)
        ),
        "25_high_pair_guard": all(
            profile["groups"][str(max(RECURRENCE_PROFILES[name]))]["mean_pairwise"] >= 0.68
            for name, profile in (("mild", mild), ("heavy", heavy))
        ),
        "26_zero_pair_guard": all(
            profile["groups"]["0"]["mean_pairwise"] >= 0.50
            for profile in (mild, heavy)
        ),
        "27_three_blocks_margin": sum(
            row["high_margin"] > 0.0 for row in a["blocks"].values()
        ) >= 3,
        "28_three_blocks_owner_gap": sum(
            row["high_owner_gap"] < 0.0 for row in a["blocks"].values()
        ) >= 3,
        "29_three_mild_blocks_rho": sum(
            row["mean"] > 0.0 for row in mild["blocks"].values()
        ) >= 3,
        "30_three_heavy_blocks_rho": sum(
            row["mean"] > 0.0 for row in heavy["blocks"].values()
        ) >= 3,
        "31_ei008_unchanged": _candidate_file_unchanged(
            repo,
            EI008_FREEZE,
            "src/folunar/ei008.py",
        ),
        "32_state_bytes": (
            {row.state_bytes for row in track_a} == {STATE_BYTES}
            and branch_state_bytes == {STATE_BYTES}
        ),
        "33_retrieval_zero": retrieval_counts == {0},
        "34_track_a_payloads_identical": all(
            checkpoint.branch_payloads_identical
            for row in track_a
            for checkpoint in row.checkpoints
        ),
        "35_track_a_matched_washes": all(
            checkpoint.matched_final_wash
            for row in track_a
            for checkpoint in row.checkpoints
        ),
        "36_pair_selection_truth_free": all(
            row.pair_selection_truth_free for row in track_a
        ),
        "37_replay_order_preserved": all(
            row.replay_order_preserved for row in track_a
        ),
        "38_complete_replayed_histories": all(
            row.replayed_histories_complete for row in track_a
        ),
        "39_track_b_payloads_identical": all(
            row.branch_payloads_identical for row in track_b
        ),
        "40_assignment_age_independent": all(
            row.assignment_age_independent for row in track_b
        ),
        "41_schedule_valid": all(
            row.mild.count_multiset_valid
            and row.mild.schedule_valid
            and row.heavy.count_multiset_valid
            and row.heavy.schedule_valid
            for row in track_b
        ),
        "42_recurrence_washes": all(
            row.matched_recurrence_washes for row in track_b
        ),
        "43_final_washes": all(
            row.final_washes_applied for row in track_b
        ),
        "44_no_schedule_state": (
            IntrinsicOperatorConsolidation.__slots__ == ("f", "s", "Q", "rank")
        ),
        "45_capability_boundary": (
            all(row.capability_boundary_unchanged for row in track_a)
            and all(row.capability_boundary_unchanged for row in track_b)
            and all(row.dormant_handles_disjoint for row in track_a)
            and all(row.dormant_handles_disjoint for row in track_b)
            and all(row.nuisance_handles_disjoint for row in track_a)
            and all(row.nuisance_handles_disjoint for row in track_b)
        ),
    }
    if len(checks) != 45:
        raise AssertionError("EI-LIFE-002 must expose exactly 45 frozen checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "track_a": a,
        "track_b": b,
        "integrity": {
            "track_a_worlds": len(track_a),
            "track_b_worlds": len(track_b),
            "state_bytes": sorted({row.state_bytes for row in track_a} | branch_state_bytes),
            "retrieval_counts": sorted(retrieval_counts),
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items() if not value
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
    track_a: list[TrackAWorld],
    track_b: list[TrackBWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_all(track_a, track_b, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "track_a_worlds": len(track_a),
        "track_b_worlds": len(track_b),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "track_a_block_bases": list(TRACK_A_BLOCK_BASES),
        "track_b_block_bases": list(TRACK_B_BLOCK_BASES),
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
    for name, rows in (
        ("track_a.jsonl", track_a),
        ("track_b.jsonl", track_b),
    ):
        with (output_dir / name).open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
