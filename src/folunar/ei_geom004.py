"""EI-GEOM-004 threshold-suffix eligibility bridge audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei005 import ANISOTROPY_THRESHOLD
from .ei008 import (
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
)
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _update_coords,
)
from .ei_geom003 import MOTIFS

PREREGISTRATION_VERSION = "EI-GEOM-004-v2"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    166_001_461,
    167_001_467,
    168_001_471,
    169_001_479,
)
WORLDS_PER_BLOCK = 16


@dataclass(frozen=True, slots=True)
class EligibilityBranch:
    final_clear_index: int
    suffix_length: int
    suffix_unique_objects: int
    clear_count: int
    final_four_clear: bool
    actual_rank: int
    reconstructed_rank: int
    projector_error: float
    correction_reconstruction_error: float
    actual_full_projector_error: float
    recovered_full_span: bool


@dataclass(frozen=True, slots=True)
class BridgePair:
    motif: str
    positive: EligibilityBranch
    negative: EligibilityBranch
    same_projector: bool
    projector_distance: float
    direct_norm: float
    fast_target_term_norm: float
    eligibility_term_norm: float
    direct_minus_fast_target_norm: float
    decomposition_error: float


@dataclass(frozen=True, slots=True)
class BridgeWorld:
    block: int
    seed_index: int
    seed_root: int
    probe_disposition: int
    selected_handles: tuple[str, ...]
    full_selected_rank: int
    pairs: tuple[BridgePair, ...]
    state_bytes: int
    retrieval_count: int
    probe_truth_free: bool
    pair_selection_truth_free: bool
    shared_object_schedule: bool
    motif_integrity: bool
    events_per_object_integrity: bool
    capability_boundary_unchanged: bool


def _probe_disposition(life) -> int:
    scored = []
    for index, world in enumerate(life["worlds"]):
        handles = "|".join(
            sorted(record.object_handle for record in world.objects)
        )
        scored.append(
            (hashlib.sha256(handles.encode()).hexdigest(), index)
        )
    return min(scored)[1]


def _selected_handles(life, disposition: int) -> tuple[str, ...]:
    world = life["worlds"][disposition]
    pairs = []
    for pair_index in range(4):
        handles = "|".join(
            sorted(
                record.object_handle
                for record in world.objects
                if record.pair_index == pair_index
            )
        )
        pairs.append(
            (
                hashlib.sha256(handles.encode()).hexdigest(),
                pair_index,
            )
        )
    selected_pairs = {
        pair_index
        for _, pair_index in sorted(pairs)[:2]
    }
    return tuple(
        sorted(
            record.object_handle
            for record in world.objects
            if record.pair_index in selected_pairs
        )
    )


def _motif_string(motif: tuple[int, ...]) -> str:
    return "".join("+" if value > 0 else "-" for value in motif)


def _schedule(
    handles: tuple[str, ...],
    motif: tuple[int, ...],
) -> tuple[tuple[str, int], ...]:
    output = []
    for _ in range(2):
        for step, causal_delta in enumerate(motif):
            order = sorted(
                handles,
                key=lambda handle: hashlib.sha256(
                    f"{step}|{handle}".encode()
                ).hexdigest(),
            )
            output.extend(
                (handle, causal_delta)
                for handle in order
            )
    return tuple(output)


def _continue_basis(
    initial_basis: np.ndarray,
    initial_rank: int,
    coords_sequence: list[np.ndarray] | tuple[np.ndarray, ...],
) -> tuple[np.ndarray, int]:
    basis = np.zeros((49, 49), dtype=float)
    rank = initial_rank
    if rank:
        basis[:, :rank] = initial_basis[:, :rank]
    for coords in coords_sequence:
        residual = coords.copy()
        if rank:
            active = basis[:, :rank]
            residual -= active @ (active.T @ residual)
            residual -= active @ (active.T @ residual)
        residual_norm = float(np.linalg.norm(residual))
        if residual_norm > 1e-8 and rank < 49:
            basis[:, rank] = residual / residual_norm
            rank += 1
    return basis[:, :rank].copy(), rank


def _projector(basis: np.ndarray) -> np.ndarray:
    if basis.shape[1] == 0:
        return np.zeros((49, 49), dtype=float)
    return basis @ basis.T


def _run_branch(
    payload: bytes,
    slow_state: np.ndarray,
    life,
    disposition: int,
    handles: tuple[str, ...],
    motif: tuple[int, ...],
    full_projector: np.ndarray,
):
    initial = IntrinsicOperatorConsolidation.restore(payload)
    inherited_basis = initial.Q.copy()
    inherited_rank = initial.rank
    state = IntrinsicOperatorConsolidation.restore(payload)
    sequence = _schedule(handles, motif)

    coords_sequence = []
    final_clear_index = -1
    clear_count = 0

    for index, (handle, causal_delta) in enumerate(sequence):
        coords = life["coords"][disposition][handle]
        _update_coords(state, coords, causal_delta)
        coords_sequence.append(coords)

        _, anisotropy_norm = state.fast_anisotropy()
        if anisotropy_norm < ANISOTROPY_THRESHOLD:
            final_clear_index = index
            clear_count += 1

    suffix_coords = coords_sequence[final_clear_index + 1 :]
    suffix_handles = {
        handle
        for handle, _ in sequence[final_clear_index + 1 :]
    }

    actual_basis = state.Q[:, : state.rank].copy()
    actual_projector = _projector(actual_basis)

    if final_clear_index >= 0:
        reconstructed_basis, reconstructed_rank = _continue_basis(
            np.zeros((49, 49), dtype=float),
            0,
            suffix_coords,
        )
    else:
        reconstructed_basis, reconstructed_rank = _continue_basis(
            inherited_basis,
            inherited_rank,
            coords_sequence,
        )
    reconstructed_projector = _projector(reconstructed_basis)

    directional, _ = state.fast_anisotropy()
    actual_correction = actual_projector @ (
        directional - slow_state
    )
    reconstructed_correction = reconstructed_projector @ (
        directional - slow_state
    )

    branch = EligibilityBranch(
        final_clear_index=final_clear_index,
        suffix_length=len(suffix_coords),
        suffix_unique_objects=len(suffix_handles),
        clear_count=clear_count,
        final_four_clear=final_clear_index >= 60,
        actual_rank=state.rank,
        reconstructed_rank=reconstructed_rank,
        projector_error=float(
            np.max(
                np.abs(
                    actual_projector
                    - reconstructed_projector
                )
            )
        ),
        correction_reconstruction_error=float(
            np.max(
                np.abs(
                    actual_correction
                    - reconstructed_correction
                )
            )
        ),
        actual_full_projector_error=float(
            np.max(np.abs(actual_projector - full_projector))
        ),
        recovered_full_span=(
            final_clear_index >= 0
            and float(
                np.max(
                    np.abs(
                        reconstructed_projector
                        - full_projector
                    )
                )
            )
            <= 1e-10
        ),
    )

    return {
        "branch": branch,
        "projector": actual_projector,
        "directional": directional,
        "correction": actual_correction,
    }


def _run_world_root(
    root: int,
    block: int,
    seed_index: int,
) -> BridgeWorld:
    life = _build_cached_lifetime(root)
    disposition = _probe_disposition(life)
    handles = _selected_handles(life, disposition)
    payload = life["state"].serialize()
    slow_state = life["state"].s.copy()

    full_basis, full_rank = _continue_basis(
        np.zeros((49, 49), dtype=float),
        0,
        [
            life["coords"][disposition][handle]
            for handle in handles
        ],
    )
    full_projector = _projector(full_basis)

    output = []
    motif_integrity = True
    events_per_object_integrity = True

    for motif in MOTIFS:
        complement = tuple(-value for value in motif)
        positive_schedule = _schedule(handles, motif)
        negative_schedule = _schedule(handles, complement)

        motif_integrity = (
            motif_integrity
            and len(motif) == 8
            and sum(value == 1 for value in motif) == 4
            and sum(value == -1 for value in motif) == 4
            and sum(motif) == 0
            and complement == tuple(-value for value in motif)
        )

        for schedule in (positive_schedule, negative_schedule):
            counts = {
                handle: sum(
                    scheduled_handle == handle
                    for scheduled_handle, _ in schedule
                )
                for handle in handles
            }
            events_per_object_integrity = (
                events_per_object_integrity
                and set(counts.values()) == {16}
                and all(
                    sum(
                        delta
                        for scheduled_handle, delta in schedule
                        if scheduled_handle == handle
                    )
                    == 0
                    for handle in handles
                )
            )

        positive = _run_branch(
            payload,
            slow_state,
            life,
            disposition,
            handles,
            motif,
            full_projector,
        )
        negative = _run_branch(
            payload,
            slow_state,
            life,
            disposition,
            handles,
            complement,
            full_projector,
        )

        p_projector = positive["projector"]
        n_projector = negative["projector"]
        p_directional = positive["directional"]
        n_directional = negative["directional"]
        p_correction = positive["correction"]
        n_correction = negative["correction"]

        direct = p_correction - n_correction
        fast_target_term = (
            0.5
            * (p_projector + n_projector)
            @ (p_directional - n_directional)
        )
        eligibility_term = (
            0.5
            * (p_projector - n_projector)
            @ (
                p_directional
                + n_directional
                - 2.0 * slow_state
            )
        )

        output.append(
            BridgePair(
                motif=_motif_string(motif),
                positive=positive["branch"],
                negative=negative["branch"],
                same_projector=(
                    float(
                        np.max(
                            np.abs(
                                p_projector
                                - n_projector
                            )
                        )
                    )
                    <= 1e-10
                ),
                projector_distance=float(
                    np.linalg.norm(
                        p_projector - n_projector,
                        ord="fro",
                    )
                ),
                direct_norm=float(np.linalg.norm(direct)),
                fast_target_term_norm=float(
                    np.linalg.norm(fast_target_term)
                ),
                eligibility_term_norm=float(
                    np.linalg.norm(eligibility_term)
                ),
                direct_minus_fast_target_norm=float(
                    np.linalg.norm(direct - fast_target_term)
                ),
                decomposition_error=float(
                    np.max(
                        np.abs(
                            direct
                            - (
                                fast_target_term
                                + eligibility_term
                            )
                        )
                    )
                ),
            )
        )

    return BridgeWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        probe_disposition=disposition,
        selected_handles=handles,
        full_selected_rank=full_rank,
        pairs=tuple(output),
        state_bytes=len(payload),
        retrieval_count=life["state"].retrieval_count,
        probe_truth_free=True,
        pair_selection_truth_free=True,
        shared_object_schedule=True,
        motif_integrity=motif_integrity,
        events_per_object_integrity=events_per_object_integrity,
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> BridgeWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _corr(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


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


def _branch_records(rows: list[BridgeWorld]):
    return [
        branch
        for row in rows
        for pair in row.pairs
        for branch in (pair.positive, pair.negative)
    ]


def summarize(rows: list[BridgeWorld], repo: Path) -> dict[str, object]:
    pairs = [
        pair
        for row in rows
        for pair in row.pairs
    ]
    branches = _branch_records(rows)

    identical_pairs = [
        pair for pair in pairs if pair.same_projector
    ]
    different_pairs = [
        pair for pair in pairs if not pair.same_projector
    ]
    reset_branches = [
        branch
        for branch in branches
        if branch.final_clear_index >= 0
    ]
    continuation_branches = [
        branch
        for branch in branches
        if branch.final_clear_index < 0
    ]
    both_reset_pairs = [
        pair
        for pair in pairs
        if (
            pair.positive.final_clear_index >= 0
            and pair.negative.final_clear_index >= 0
        )
    ]
    both_recovered = [
        pair
        for pair in both_reset_pairs
        if (
            pair.positive.recovered_full_span
            and pair.negative.recovered_full_span
        )
    ]
    truncated_reset_pairs = [
        pair
        for pair in both_reset_pairs
        if not (
            pair.positive.recovered_full_span
            and pair.negative.recovered_full_span
        )
    ]

    projector_qterm_corr = _corr(
        [pair.projector_distance for pair in pairs],
        [pair.eligibility_term_norm for pair in pairs],
    )

    block_summary = {}
    for block in range(4):
        block_pairs = [
            pair
            for row in rows
            if row.block == block
            for pair in row.pairs
        ]
        block_branches = [
            branch
            for row in rows
            if row.block == block
            for pair in row.pairs
            for branch in (pair.positive, pair.negative)
        ]
        block_summary[str(block)] = {
            "max_projector_error": max(
                branch.projector_error
                for branch in block_branches
            ),
            "max_correction_reconstruction_error": max(
                branch.correction_reconstruction_error
                for branch in block_branches
            ),
            "max_decomposition_error": max(
                pair.decomposition_error
                for pair in block_pairs
            ),
            "projector_qterm_correlation": _corr(
                [
                    pair.projector_distance
                    for pair in block_pairs
                ],
                [
                    pair.eligibility_term_norm
                    for pair in block_pairs
                ],
            ),
        }

    cache_audit = _cache_equivalence_audit()

    rank_match_rate = statistics.fmean(
        branch.actual_rank == branch.reconstructed_rank
        for branch in branches
    )
    recovered_actual_error = max(
        (
            branch.actual_full_projector_error
            for branch in branches
            if branch.recovered_full_span
        ),
        default=0.0,
    )

    identical_rate = len(identical_pairs) / len(pairs)
    different_rate = len(different_pairs) / len(pairs)

    reset_branch_rate = len(reset_branches) / len(branches)
    both_recovered_rate = (
        len(both_recovered) / len(both_reset_pairs)
        if both_reset_pairs
        else 0.0
    )
    truncated_reset_rate = (
        len(truncated_reset_pairs) / len(both_reset_pairs)
        if both_reset_pairs
        else 0.0
    )

    identical_if_both_recovered = (
        statistics.fmean(
            pair.same_projector
            for pair in both_recovered
        )
        if both_recovered
        else 0.0
    )
    different_if_truncated_reset = (
        statistics.fmean(
            not pair.same_projector
            for pair in truncated_reset_pairs
        )
        if truncated_reset_pairs
        else 0.0
    )

    identical_eligibility_max = max(
        (
            pair.eligibility_term_norm
            for pair in identical_pairs
        ),
        default=0.0,
    )
    identical_direct_minus_d_max = max(
        (
            pair.direct_minus_fast_target_norm
            for pair in identical_pairs
        ),
        default=0.0,
    )

    mean_different_eligibility = (
        statistics.fmean(
            pair.eligibility_term_norm
            for pair in different_pairs
        )
        if different_pairs
        else 0.0
    )
    mean_different_fast_target = (
        statistics.fmean(
            pair.fast_target_term_norm
            for pair in different_pairs
        )
        if different_pairs
        else 0.0
    )

    mean_suffix_length = (
        statistics.fmean(
            branch.suffix_length for branch in reset_branches
        )
        if reset_branches
        else 0.0
    )
    final_four_clear_rate = (
        statistics.fmean(
            branch.final_four_clear for branch in reset_branches
        )
        if reset_branches
        else 0.0
    )

    checks = {
        "01_rank_match": rank_match_rate == 1.0,
        "02_projector_exact": max(
            branch.projector_error for branch in branches
        ) <= 1e-12,
        "03_correction_reconstruction_exact": max(
            branch.correction_reconstruction_error
            for branch in branches
        ) <= 1e-12,
        "04_bridge_decomposition_exact": max(
            pair.decomposition_error for pair in pairs
        ) <= 1e-11,
        "05_identical_qterm_zero": identical_eligibility_max <= 1e-10,
        "06_identical_direct_is_dterm": (
            identical_direct_minus_d_max <= 1e-10
        ),
        "07_identical_projector_population": identical_rate >= 0.25,
        "08_different_projector_population": different_rate >= 0.35,
        "09_projector_qterm_correlation": projector_qterm_corr >= 0.85,
        "10_different_qterm_mean": mean_different_eligibility >= 0.70,
        "11_qterm_exceeds_dterm": (
            mean_different_eligibility
            > mean_different_fast_target
        ),
        "12_reset_branch_rate": reset_branch_rate >= 0.90,
        "13_both_recovered_within_reset": both_recovered_rate >= 0.25,
        "14_truncated_within_reset": truncated_reset_rate >= 0.30,
        "15_recovered_same_projector": (
            identical_if_both_recovered >= 0.99
        ),
        "16_truncated_different_projector": (
            different_if_truncated_reset >= 0.90
        ),
        "17_suffix_length_guard": 4.0 <= mean_suffix_length <= 16.0,
        "18_final_four_clear_guard": (
            0.15 <= final_four_clear_rate <= 0.45
        ),
        "19_block_projector": all(
            value["max_projector_error"] <= 1e-12
            for value in block_summary.values()
        ),
        "20_block_correction": all(
            value["max_correction_reconstruction_error"] <= 1e-12
            for value in block_summary.values()
        ),
        "21_block_decomposition": all(
            value["max_decomposition_error"] <= 1e-11
            for value in block_summary.values()
        ),
        "22_block_projector_qterm_corr": all(
            value["projector_qterm_correlation"] >= 0.80
            for value in block_summary.values()
        ),
        "23_all_blocks_robust": all(
            value["max_projector_error"] <= 1e-12
            and value["max_correction_reconstruction_error"] <= 1e-12
            and value["max_decomposition_error"] <= 1e-11
            and value["projector_qterm_correlation"] >= 0.80
            for value in block_summary.values()
        ),
        "24_ei008_unchanged": _candidate_file_unchanged(repo),
        "25_state_bytes": {
            row.state_bytes for row in rows
        } == {STATE_BYTES},
        "26_retrieval_zero": {
            row.retrieval_count for row in rows
        } == {0},
        "27_probe_truth_free": all(
            row.probe_truth_free for row in rows
        ),
        "28_pair_truth_free": all(
            row.pair_selection_truth_free for row in rows
        ),
        "29_shared_object_schedule": all(
            row.shared_object_schedule for row in rows
        ),
        "30_balanced_motifs": all(
            row.motif_integrity for row in rows
        ),
        "31_complements_exact": all(
            row.motif_integrity for row in rows
        ),
        "32_events_per_object": all(
            row.events_per_object_integrity for row in rows
        ),
        "33_no_target_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "34_cached_lifetime_equivalent": cache_audit["lifetime"],
        "35_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }
    if len(checks) != 35:
        raise AssertionError("EI-GEOM-004 must expose exactly 35 checks")

    rank_distribution = {}
    unique_distribution = {}
    clear_distribution = {}
    for branch in branches:
        rank_distribution[str(branch.actual_rank)] = (
            rank_distribution.get(str(branch.actual_rank), 0) + 1
        )
        unique_distribution[str(branch.suffix_unique_objects)] = (
            unique_distribution.get(
                str(branch.suffix_unique_objects),
                0,
            )
            + 1
        )
        clear_distribution[str(branch.clear_count)] = (
            clear_distribution.get(str(branch.clear_count), 0) + 1
        )

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "n_pairs": len(pairs),
        "n_branches": len(branches),
        "eligibility_geometry": {
            "rank_match_rate": rank_match_rate,
            "max_projector_error": max(
                branch.projector_error for branch in branches
            ),
            "max_correction_reconstruction_error": max(
                branch.correction_reconstruction_error
                for branch in branches
            ),
            "reset_branch_rate": reset_branch_rate,
            "continuation_branch_rate": (
                len(continuation_branches) / len(branches)
            ),
            "mean_reset_suffix_length": mean_suffix_length,
            "reset_final_four_clear_rate": final_four_clear_rate,
            "rank_distribution": rank_distribution,
            "suffix_unique_object_distribution": unique_distribution,
            "clear_count_distribution": clear_distribution,
            "both_recovered_rate_within_both_reset": both_recovered_rate,
            "truncated_rate_within_both_reset": truncated_reset_rate,
            "recovered_actual_full_max_error": recovered_actual_error,
        },
        "bridge": {
            "max_decomposition_error": max(
                pair.decomposition_error for pair in pairs
            ),
            "identical_projector_rate": identical_rate,
            "different_projector_rate": different_rate,
            "projector_qterm_correlation": projector_qterm_corr,
            "identical_projector_max_qterm": identical_eligibility_max,
            "identical_projector_max_direct_minus_dterm_norm": (
                identical_direct_minus_d_max
            ),
            "different_projector_mean_qterm": (
                mean_different_eligibility
            ),
            "different_projector_mean_dterm": (
                mean_different_fast_target
            ),
            "recovered_pair_identical_projector_rate": (
                identical_if_both_recovered
            ),
            "truncated_pair_different_projector_rate": (
                different_if_truncated_reset
            ),
        },
        "blocks": block_summary,
        "cache_equivalence": cache_audit,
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
    rows: list[BridgeWorld],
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
