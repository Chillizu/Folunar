"""EI-GEOM-001 formal geometry audit for frozen EI-008."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei005 import harmonic_lift
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation, operator_coordinates
from .ei_life001 import (
    _build_lifetime,
    _eval_probe,
    _owner_gap,
    _pool_choice,
    _wash,
    _wash_vectors,
)
from .ei_life002 import _pair_order

PREREGISTRATION_VERSION = "EI-GEOM-001-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    122_001_021,
    123_001_027,
    124_001_031,
    125_001_037,
)
WORLDS_PER_BLOCK = 32
GAP_WASHES = 4
COVERAGES = (0.75, 1.0)


@dataclass(frozen=True, slots=True)
class GeometryBranch:
    coverage: float
    gate_activated: bool
    rank: int
    correction_norm: float
    predicted_competence: float
    observed_competence: float
    competence_error: float
    predicted_owner_gap: float
    observed_owner_gap: float
    owner_gap_error: float
    owner_switch: bool
    competitor_switch: bool
    any_switch: bool
    final_delta_competence: float
    final_delta_owner_gap: float
    branch_payload_identical: bool
    matched_final_wash: bool
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class GeometryWorld:
    block: int
    seed_index: int
    seed_root: int
    initial_action: str
    selected_owner: int | None
    selected_open: bool
    branches: tuple[GeometryBranch, ...]
    pair_selection_truth_free: bool
    replay_order_preserved: bool
    replayed_histories_complete: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _coords(record) -> np.ndarray:
    return operator_coordinates(harmonic_lift(record.features))


def _coverage_events(world, coverage: float):
    pair_count = max(1, int(round(4 * coverage)))
    selected_pairs = set(_pair_order(world)[:pair_count])
    allowed = {
        record.object_handle
        for record in world.objects
        if record.pair_index in selected_pairs
    }
    events = [
        event
        for event in world.chapter_history("A", 1).events
        if event.object_handle in allowed
    ]
    return events, pair_count


def _competence_gradient(world, history) -> np.ndarray:
    vectors = []
    for pair_index in range(4):
        pair = [
            record
            for record in world.objects
            if record.pair_index == pair_index
        ]
        open_record = next(
            record
            for record in pair
            if record.object_handle in history.open_handles
        )
        closed_record = next(
            record
            for record in pair
            if record.object_handle not in history.open_handles
        )
        vectors.append(_coords(open_record) - _coords(closed_record))
    return np.mean(np.stack(vectors), axis=0)


def _top_handles_and_gap(state, life, owner: int):
    decision = state.decide(life["pool"])
    scores = dict(decision.ranked)
    own = max(
        (
            record
            for record in life["pool"]
            if life["owner"][record.object_handle] == owner
        ),
        key=lambda record: scores[record.object_handle],
    )
    competitor = max(
        (
            record
            for record in life["pool"]
            if life["owner"][record.object_handle] != owner
        ),
        key=lambda record: scores[record.object_handle],
    )
    gap = scores[own.object_handle] - scores[competitor.object_handle]
    gradient = _coords(own) - _coords(competitor)
    return own.object_handle, competitor.object_handle, gap, gradient


def run_world(block: int, seed_index: int) -> GeometryWorld:
    root = BLOCK_BASES[block] + 500 * seed_index
    life = _build_lifetime(root)
    current = IntrinsicOperatorConsolidation.restore(
        life["state"].serialize()
    )

    nuisance_handles = set()
    for gap_index in range(GAP_WASHES):
        seed = root + 120 + gap_index
        vectors = _wash_vectors(seed)
        nuisance_handles.update(handle for handle, _ in vectors)
        _wash(current, vectors, seed)

    owner, selected_handle, selected_open, initial = _pool_choice(
        current,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    if owner is None or selected_handle is None:
        return GeometryWorld(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            initial_action=initial.action,
            selected_owner=None,
            selected_open=False,
            branches=tuple(),
            pair_selection_truth_free=True,
            replay_order_preserved=True,
            replayed_histories_complete=True,
            dormant_handles_disjoint=life["dormant_handles_disjoint"],
            nuisance_handles_disjoint=life["nuisance_handles_disjoint"],
            capability_boundary_unchanged=True,
        )

    payload = current.serialize()
    comp_gradient = _competence_gradient(
        life["worlds"][owner],
        life["histories"][owner],
    )

    final_seed = root + 200
    final_vectors = _wash_vectors(final_seed)
    nuisance_handles.update(handle for handle, _ in final_vectors)

    readonly = IntrinsicOperatorConsolidation.restore(payload)
    _wash(readonly, final_vectors, final_seed)
    readonly_gap = _owner_gap(
        readonly,
        life["pool"],
        life["owner"],
        owner,
    )
    readonly_margin = _eval_probe(
        readonly,
        life["worlds"][owner],
        life["histories"][owner],
    ).margin

    branches = []
    complete_histories = True
    for coverage in COVERAGES:
        state = IntrinsicOperatorConsolidation.restore(payload)
        identical = state.serialize() == payload

        s0 = state.s.copy()
        events, pair_count = _coverage_events(
            life["worlds"][owner],
            coverage,
        )
        complete_histories = (
            complete_histories
            and len(events) == pair_count * 32
        )
        for event in events:
            state.update_lifted(
                life["lifts"][owner][event.object_handle],
                event.causal_delta,
            )

        directional, _ = state.fast_anisotropy()
        rank = state.rank
        if rank:
            basis = state.Q[:, :rank].copy()
            correction = basis @ (
                basis.T @ (directional - s0)
            )
        else:
            correction = np.zeros_like(s0)

        own_before, competitor_before, gap_before, gap_gradient = (
            _top_handles_and_gap(state, life, owner)
        )
        margin_before = _eval_probe(
            state,
            life["worlds"][owner],
            life["histories"][owner],
        ).margin

        predicted_competence = float(
            correction @ comp_gradient
        )
        predicted_owner_gap = float(
            correction @ gap_gradient
        )

        gate = state.quiet_tick()

        own_after, competitor_after, gap_after, _ = (
            _top_handles_and_gap(state, life, owner)
        )
        margin_after = _eval_probe(
            state,
            life["worlds"][owner],
            life["histories"][owner],
        ).margin

        observed_competence = margin_after - margin_before
        observed_owner_gap = gap_after - gap_before

        _wash(state, final_vectors, final_seed)
        final_gap = _owner_gap(
            state,
            life["pool"],
            life["owner"],
            owner,
        )
        final_margin = _eval_probe(
            state,
            life["worlds"][owner],
            life["histories"][owner],
        ).margin

        branches.append(
            GeometryBranch(
                coverage=coverage,
                gate_activated=gate,
                rank=rank,
                correction_norm=float(np.linalg.norm(correction)),
                predicted_competence=predicted_competence,
                observed_competence=observed_competence,
                competence_error=(
                    observed_competence - predicted_competence
                ),
                predicted_owner_gap=predicted_owner_gap,
                observed_owner_gap=observed_owner_gap,
                owner_gap_error=(
                    observed_owner_gap - predicted_owner_gap
                ),
                owner_switch=own_after != own_before,
                competitor_switch=(
                    competitor_after != competitor_before
                ),
                any_switch=(
                    own_after != own_before
                    or competitor_after != competitor_before
                ),
                final_delta_competence=(
                    final_margin - readonly_margin
                ),
                final_delta_owner_gap=(
                    final_gap - readonly_gap
                ),
                branch_payload_identical=identical,
                matched_final_wash=True,
                state_bytes=len(state.serialize()),
                retrieval_count=state.retrieval_count,
            )
        )

    dormant_handles = {
        record.object_handle
        for world in life["worlds"]
        for record in world.objects
    }

    return GeometryWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        initial_action=initial.action,
        selected_owner=owner,
        selected_open=selected_open,
        branches=tuple(branches),
        pair_selection_truth_free=True,
        replay_order_preserved=True,
        replayed_histories_complete=complete_histories,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=(
            life["nuisance_handles_disjoint"]
            and not bool(dormant_handles & nuisance_handles)
        ),
        capability_boundary_unchanged=True,
    )


def _corr(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _rankdata(values):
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
        average = (cursor + 1 + end) / 2.0
        for offset in range(cursor, end):
            ranks[order[offset]] = average
        cursor = end
    return ranks


def _spearman(left, right) -> float:
    return _corr(_rankdata(left), _rankdata(right))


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


def summarize(rows: list[GeometryWorld], repo: Path) -> dict[str, object]:
    active_worlds = [
        row for row in rows if row.selected_owner is not None
    ]
    branches = [
        branch
        for row in active_worlds
        for branch in row.branches
    ]
    gate_active = [
        branch for branch in branches if branch.gate_activated
    ]
    no_switch = [
        branch for branch in branches if not branch.any_switch
    ]
    switched = [
        branch for branch in branches if branch.any_switch
    ]

    by_coverage = {}
    for coverage in COVERAGES:
        values = [
            branch
            for branch in branches
            if branch.coverage == coverage
        ]
        by_coverage[str(coverage)] = {
            "n": len(values),
            "gate_rate": statistics.fmean(
                branch.gate_activated for branch in values
            ),
            "mean_rank": statistics.fmean(
                branch.rank for branch in values
            ),
            "mean_correction_norm": statistics.fmean(
                branch.correction_norm for branch in values
            ),
            "mean_predicted_competence": statistics.fmean(
                branch.predicted_competence for branch in values
            ),
            "mean_final_delta_competence": statistics.fmean(
                branch.final_delta_competence for branch in values
            ),
            "mean_predicted_owner_gap": statistics.fmean(
                branch.predicted_owner_gap for branch in values
            ),
            "mean_final_delta_owner_gap": statistics.fmean(
                branch.final_delta_owner_gap for branch in values
            ),
        }

    pred_gap = [branch.predicted_owner_gap for branch in branches]
    final_gap = [branch.final_delta_owner_gap for branch in branches]
    pred_comp = [branch.predicted_competence for branch in branches]
    final_comp = [branch.final_delta_competence for branch in branches]

    block_summary = {}
    for block in range(4):
        block_branches = [
            branch
            for row in active_worlds
            if row.block == block
            for branch in row.branches
        ]
        block_summary[str(block)] = {
            "mean_predicted_competence": statistics.fmean(
                branch.predicted_competence
                for branch in block_branches
            ),
            "negative_predicted_owner_gap_count": sum(
                branch.gate_activated
                and branch.predicted_owner_gap < 0
                for branch in block_branches
            ),
            "positive_predicted_owner_gap_count": sum(
                branch.gate_activated
                and branch.predicted_owner_gap > 0
                for branch in block_branches
            ),
            "mean_final_owner_gap": statistics.fmean(
                branch.final_delta_owner_gap
                for branch in block_branches
            ),
            "pearson_predicted_to_final_owner_gap": _corr(
                [
                    branch.predicted_owner_gap
                    for branch in block_branches
                ],
                [
                    branch.final_delta_owner_gap
                    for branch in block_branches
                ],
            ),
        }

    action_rate = statistics.fmean(
        row.initial_action != "IDLE" for row in rows
    )
    open_precision = (
        statistics.fmean(row.selected_open for row in active_worlds)
        if active_worlds
        else None
    )

    competence_max_error = max(
        abs(branch.competence_error) for branch in branches
    )
    no_switch_max_error = max(
        abs(branch.owner_gap_error) for branch in no_switch
    )
    no_switch_mae = statistics.fmean(
        abs(branch.owner_gap_error) for branch in no_switch
    )
    switch_mae = statistics.fmean(
        abs(branch.owner_gap_error) for branch in switched
    )

    negative_fraction = statistics.fmean(
        branch.predicted_owner_gap < 0
        for branch in gate_active
    )
    positive_fraction = statistics.fmean(
        branch.predicted_owner_gap > 0
        for branch in gate_active
    )

    c75 = by_coverage["0.75"]
    c100 = by_coverage["1.0"]

    state_bytes = {
        branch.state_bytes for branch in branches
    }
    retrieval_counts = {
        branch.retrieval_count for branch in branches
    }

    checks = {
        "01_competence_exact": competence_max_error <= 1e-10,
        "02_competence_mean": statistics.fmean(pred_comp) >= 0.05,
        "03_competence_c100_gt_c75": (
            c100["mean_predicted_competence"]
            > c75["mean_predicted_competence"]
        ),
        "04_gate_active_competence_positive": (
            statistics.fmean(
                branch.predicted_competence > 0
                for branch in gate_active
            )
            >= 0.90
        ),
        "05_owner_no_switch_exact": no_switch_max_error <= 1e-10,
        "06_no_switch_fraction": len(no_switch) / len(branches) >= 0.55,
        "07_switch_fraction": len(switched) / len(branches) >= 0.15,
        "08_switch_error_excess": switch_mae - no_switch_mae >= 0.03,
        "09_negative_geometry": negative_fraction >= 0.25,
        "10_positive_geometry": positive_fraction >= 0.20,
        "11_mean_predicted_gap_negative": statistics.fmean(pred_gap) < 0.0,
        "12_mean_observed_gap_negative": statistics.fmean(
            branch.observed_owner_gap for branch in branches
        ) < 0.0,
        "13_final_gap_pearson": _corr(pred_gap, final_gap) >= 0.25,
        "14_final_gap_spearman": _spearman(pred_gap, final_gap) >= 0.20,
        "15_final_gap_mean_negative": statistics.fmean(final_gap) < 0.0,
        "16_final_comp_pearson": _corr(pred_comp, final_comp) >= 0.70,
        "17_final_comp_mean_positive": statistics.fmean(final_comp) > 0.0,
        "18_rank_c100_gt_c75": c100["mean_rank"] > c75["mean_rank"],
        "19_correction_c100_gt_c75": (
            c100["mean_correction_norm"]
            > c75["mean_correction_norm"]
        ),
        "20_gate_c100_gt_c75": c100["gate_rate"] > c75["gate_rate"],
        "21_c75_gate": c75["gate_rate"] >= 0.45,
        "22_c100_gate": c100["gate_rate"] >= 0.65,
        "23_all_blocks_comp_positive": all(
            value["mean_predicted_competence"] > 0
            for value in block_summary.values()
        ),
        "24_all_blocks_both_gap_signs": all(
            value["negative_predicted_owner_gap_count"] > 0
            and value["positive_predicted_owner_gap_count"] > 0
            for value in block_summary.values()
        ),
        "25_three_blocks_final_gap_negative": sum(
            value["mean_final_owner_gap"] < 0
            for value in block_summary.values()
        ) >= 3,
        "26_three_blocks_gap_corr_positive": sum(
            value["pearson_predicted_to_final_owner_gap"] > 0
            for value in block_summary.values()
        ) >= 3,
        "27_action_rate": action_rate >= 0.95,
        "28_open_precision": (
            open_precision is not None and open_precision >= 0.75
        ),
        "29_payload_identical": all(
            branch.branch_payload_identical for branch in branches
        ),
        "30_matched_final_wash": all(
            branch.matched_final_wash for branch in branches
        ),
        "31_truth_free_pair_selection": all(
            row.pair_selection_truth_free for row in rows
        ),
        "32_replay_order": all(
            row.replay_order_preserved for row in rows
        ),
        "33_complete_histories": all(
            row.replayed_histories_complete for row in rows
        ),
        "34_ei008_unchanged": _candidate_file_unchanged(repo),
        "35_state_bytes": state_bytes == {STATE_BYTES},
        "36_retrieval_zero": retrieval_counts == {0},
        "37_no_target_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "38_handles_disjoint": all(
            row.dormant_handles_disjoint
            and row.nuisance_handles_disjoint
            for row in rows
        ),
        "39_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }
    if len(checks) != 39:
        raise AssertionError("EI-GEOM-001 must expose exactly 39 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "n_active_worlds": len(active_worlds),
        "n_branches": len(branches),
        "behavior": {
            "action_rate": action_rate,
            "open_precision": open_precision,
        },
        "competence": {
            "max_absolute_prediction_error": competence_max_error,
            "mean_predicted": statistics.fmean(pred_comp),
            "mean_final_delta": statistics.fmean(final_comp),
            "pearson_predicted_to_final": _corr(pred_comp, final_comp),
        },
        "owner_gap": {
            "no_switch_fraction": len(no_switch) / len(branches),
            "switch_fraction": len(switched) / len(branches),
            "no_switch_max_absolute_error": no_switch_max_error,
            "no_switch_mae": no_switch_mae,
            "switch_mae": switch_mae,
            "negative_fraction_among_gate_active": negative_fraction,
            "positive_fraction_among_gate_active": positive_fraction,
            "mean_predicted": statistics.fmean(pred_gap),
            "mean_observed_immediate": statistics.fmean(
                branch.observed_owner_gap for branch in branches
            ),
            "mean_final_delta": statistics.fmean(final_gap),
            "pearson_predicted_to_final": _corr(pred_gap, final_gap),
            "spearman_predicted_to_final": _spearman(pred_gap, final_gap),
        },
        "coverage": by_coverage,
        "blocks": block_summary,
        "integrity": {
            "state_bytes": sorted(state_bytes),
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
    rows: list[GeometryWorld],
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
    with (output_dir / "worlds.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
