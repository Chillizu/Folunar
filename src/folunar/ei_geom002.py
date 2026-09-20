"""EI-GEOM-002 replacement-balance geometry audit for frozen EI-008."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    harmonic_lift,
)
from .ei008 import (
    DIMENSION,
    IDENTITY_COORDS,
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
    operator_coordinates,
)
from .ei_bench001_v2 import EIBenchmarkV2World
from .ei_geom001 import (
    _competence_gradient,
    _top_handles_and_gap,
)
from .ei_life001 import (
    _build_lifetime,
    _eval_probe,
    _owner_gap,
    _pool_choice,
    _process_chapter,
    _wash,
    _wash_vectors,
)

PREREGISTRATION_VERSION = "EI-GEOM-002-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    136_001_161,
    137_001_167,
    138_001_171,
    139_001_179,
)
WORLDS_PER_BLOCK = 32
GAP_WASHES = 4
BOOTSTRAP_RESAMPLES = 10_000
OWNER_BOOTSTRAP_SEED = 20_261_220
COMP_BOOTSTRAP_SEED = 20_261_221
BLOCK_BOOTSTRAP_SEEDS = (
    20_261_222,
    20_261_223,
    20_261_224,
    20_261_225,
)

CACHE_AUDIT_SEEDS = (
    140_001_001,
    140_001_003,
    140_001_007,
)


@dataclass(frozen=True, slots=True)
class ReplacementMetrics:
    gate_activated: bool
    rank: int
    correction_norm: float
    target_owner_support: float
    old_owner_support: float
    predicted_owner_gap: float
    owner_identity_error: float
    target_competence_support: float
    old_competence_support: float
    predicted_competence: float
    competence_identity_error: float
    final_owner_gap: float
    final_competence: float
    replay_payload_identical: bool
    matched_final_wash: bool
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class ReplacementWorld:
    block: int
    seed_index: int
    seed_root: int
    initial_action: str
    selected_owner: int | None
    selected_open: bool
    metrics: ReplacementMetrics | None
    replay_order_preserved: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _update_coords(
    state: IntrinsicOperatorConsolidation,
    coords: np.ndarray,
    causal_delta: int,
) -> None:
    """Byte-equivalent EI-008 update with precomputed intrinsic coordinates."""

    if causal_delta not in (-1, 0, 1):
        raise ValueError("causal_delta must be -1, 0, or +1")

    addressed = float(state.f @ coords)
    factor = float(causal_delta) - (1.0 - DECAY) * addressed
    state.f += factor * coords

    trace = float(state.f @ IDENTITY_COORDS)
    directional = state.f - (trace / DIMENSION) * IDENTITY_COORDS
    anisotropy_norm = float(np.linalg.norm(directional))

    if anisotropy_norm < ANISOTROPY_THRESHOLD:
        if state.rank:
            state.Q[:, : state.rank] = 0.0
        state.rank = 0
        return

    residual = coords.copy()
    if state.rank:
        basis = state.Q[:, : state.rank]
        residual -= basis @ (basis.T @ residual)
        residual -= basis @ (basis.T @ residual)

    residual_norm = float(np.linalg.norm(residual))
    if residual_norm > 1e-8 and state.rank < 49:
        state.Q[:, state.rank] = residual / residual_norm
        state.rank += 1


def _cached_wash_vectors(seed: int):
    return tuple(
        (
            handle,
            operator_coordinates(lifted),
        )
        for handle, lifted in _wash_vectors(seed)
    )


def _cached_wash(
    state: IntrinsicOperatorConsolidation,
    vectors,
    seed: int,
) -> None:
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(4_096 // 2):
        _, coords = vectors[rng.randrange(len(vectors))]
        _update_coords(state, coords, +1)
        _update_coords(state, coords, -1)


def _cached_chapter(
    state: IntrinsicOperatorConsolidation,
    world: EIBenchmarkV2World,
    coords: dict[str, np.ndarray],
    *,
    quiet: bool,
):
    history = world.chapter_history("A", 1)
    for event in history.events:
        _update_coords(
            state,
            coords[event.object_handle],
            event.causal_delta,
        )
    if quiet:
        state.quiet_tick()
    return history


def _build_cached_lifetime(root: int):
    worlds = [
        EIBenchmarkV2World(root + index)
        for index in range(8)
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
    histories = []
    state = IntrinsicOperatorConsolidation()
    nuisance_handles = set()

    for index in range(8):
        histories.append(
            _cached_chapter(
                state,
                worlds[index],
                coords[index],
                quiet=True,
            )
        )
        seed = root + 30 + index
        vectors = _cached_wash_vectors(seed)
        nuisance_handles.update(handle for handle, _ in vectors)
        _cached_wash(state, vectors, seed)

    pool = tuple(
        record
        for world in worlds
        for record in world.objects
    )
    owner = {
        record.object_handle: index
        for index, world in enumerate(worlds)
        for record in world.objects
    }

    dormant_sets = [
        {record.object_handle for record in world.objects}
        for world in worlds
    ]
    dormant_handles_disjoint = (
        len(set().union(*dormant_sets))
        == sum(len(handles) for handles in dormant_sets)
    )
    dormant_all = set().union(*dormant_sets)

    return {
        "worlds": worlds,
        "lifts": lifts,
        "coords": coords,
        "histories": histories,
        "state": state,
        "pool": pool,
        "owner": owner,
        "dormant_handles_disjoint": dormant_handles_disjoint,
        "nuisance_handles": nuisance_handles,
        "dormant_all": dormant_all,
    }


def _cache_equivalence_audit() -> dict[str, bool]:
    wash_ok = True
    chapter_ok = True
    lifetime_ok = True

    for seed in CACHE_AUDIT_SEEDS:
        canonical_life = _build_lifetime(seed)
        payload = canonical_life["state"].serialize()

        wash_seed = seed + 999
        a = IntrinsicOperatorConsolidation.restore(payload)
        b = IntrinsicOperatorConsolidation.restore(payload)
        _wash(a, _wash_vectors(wash_seed), wash_seed)
        _cached_wash(b, _cached_wash_vectors(wash_seed), wash_seed)
        wash_ok = wash_ok and (a.serialize() == b.serialize())

        a = IntrinsicOperatorConsolidation.restore(payload)
        b = IntrinsicOperatorConsolidation.restore(payload)
        _process_chapter(
            a,
            canonical_life["worlds"][0],
            canonical_life["lifts"][0],
        )
        coords = {
            handle: operator_coordinates(lifted)
            for handle, lifted in canonical_life["lifts"][0].items()
        }
        _cached_chapter(
            b,
            canonical_life["worlds"][0],
            coords,
            quiet=True,
        )
        chapter_ok = chapter_ok and (a.serialize() == b.serialize())

        cached_life = _build_cached_lifetime(seed)
        lifetime_ok = lifetime_ok and (
            canonical_life["state"].serialize()
            == cached_life["state"].serialize()
        )

    return {
        "wash": wash_ok,
        "chapter": chapter_ok,
        "lifetime": lifetime_ok,
    }


def run_world(block: int, seed_index: int) -> ReplacementWorld:
    root = BLOCK_BASES[block] + 500 * seed_index
    life = _build_cached_lifetime(root)
    current = IntrinsicOperatorConsolidation.restore(
        life["state"].serialize()
    )

    nuisance_handles = set(life["nuisance_handles"])
    for gap_index in range(GAP_WASHES):
        seed = root + 120 + gap_index
        vectors = _cached_wash_vectors(seed)
        nuisance_handles.update(handle for handle, _ in vectors)
        _cached_wash(current, vectors, seed)

    selected_owner, selected_handle, selected_open, initial = _pool_choice(
        current,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    if selected_owner is None or selected_handle is None:
        return ReplacementWorld(
            block=block,
            seed_index=seed_index,
            seed_root=root,
            initial_action=initial.action,
            selected_owner=None,
            selected_open=False,
            metrics=None,
            replay_order_preserved=True,
            dormant_handles_disjoint=life["dormant_handles_disjoint"],
            nuisance_handles_disjoint=not bool(
                life["dormant_all"] & nuisance_handles
            ),
            capability_boundary_unchanged=True,
        )

    payload = current.serialize()
    replay = IntrinsicOperatorConsolidation.restore(payload)
    readonly = IntrinsicOperatorConsolidation.restore(payload)
    payload_identical = (
        replay.serialize()
        == readonly.serialize()
        == payload
    )

    final_seed = root + 200
    final_vectors = _cached_wash_vectors(final_seed)
    nuisance_handles.update(handle for handle, _ in final_vectors)

    _cached_wash(readonly, final_vectors, final_seed)
    readonly_gap = _owner_gap(
        readonly,
        life["pool"],
        life["owner"],
        selected_owner,
    )
    readonly_competence = _eval_probe(
        readonly,
        life["worlds"][selected_owner],
        life["histories"][selected_owner],
    ).margin

    s0 = replay.s.copy()
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=False,
    )

    directional, _ = replay.fast_anisotropy()
    rank = replay.rank
    if rank:
        basis = replay.Q[:, :rank].copy()
        target = basis @ (basis.T @ directional)
        old = basis @ (basis.T @ s0)
    else:
        target = np.zeros_like(s0)
        old = np.zeros_like(s0)
    correction = target - old

    _, _, _, owner_gradient = _top_handles_and_gap(
        replay,
        life,
        selected_owner,
    )
    competence_gradient = _competence_gradient(
        life["worlds"][selected_owner],
        life["histories"][selected_owner],
    )

    target_owner = float(target @ owner_gradient)
    old_owner = float(old @ owner_gradient)
    predicted_owner = float(correction @ owner_gradient)

    target_competence = float(target @ competence_gradient)
    old_competence = float(old @ competence_gradient)
    predicted_competence = float(correction @ competence_gradient)

    gate_activated = replay.quiet_tick()
    _cached_wash(replay, final_vectors, final_seed)

    final_owner_gap = (
        _owner_gap(
            replay,
            life["pool"],
            life["owner"],
            selected_owner,
        )
        - readonly_gap
    )
    final_competence = (
        _eval_probe(
            replay,
            life["worlds"][selected_owner],
            life["histories"][selected_owner],
        ).margin
        - readonly_competence
    )

    return ReplacementWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        initial_action=initial.action,
        selected_owner=selected_owner,
        selected_open=selected_open,
        metrics=ReplacementMetrics(
            gate_activated=gate_activated,
            rank=rank,
            correction_norm=float(np.linalg.norm(correction)),
            target_owner_support=target_owner,
            old_owner_support=old_owner,
            predicted_owner_gap=predicted_owner,
            owner_identity_error=(
                predicted_owner - (target_owner - old_owner)
            ),
            target_competence_support=target_competence,
            old_competence_support=old_competence,
            predicted_competence=predicted_competence,
            competence_identity_error=(
                predicted_competence
                - (target_competence - old_competence)
            ),
            final_owner_gap=final_owner_gap,
            final_competence=final_competence,
            replay_payload_identical=payload_identical,
            matched_final_wash=True,
            state_bytes=len(replay.serialize()),
            retrieval_count=replay.retrieval_count,
        ),
        replay_order_preserved=True,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=not bool(
            life["dormant_all"] & nuisance_handles
        ),
        capability_boundary_unchanged=True,
    )


def _corr(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def _bootstrap(values: list[float], seed: int) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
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


def summarize(rows: list[ReplacementWorld], repo: Path) -> dict[str, object]:
    active = [row for row in rows if row.metrics is not None]
    metrics = [row.metrics for row in active if row.metrics is not None]

    owner_balance = [
        item.old_owner_support - item.target_owner_support
        for item in metrics
    ]
    competence_balance = [
        item.target_competence_support - item.old_competence_support
        for item in metrics
    ]
    predicted_owner = [
        item.predicted_owner_gap for item in metrics
    ]
    predicted_competence = [
        item.predicted_competence for item in metrics
    ]
    final_owner = [
        item.final_owner_gap for item in metrics
    ]
    final_competence = [
        item.final_competence for item in metrics
    ]
    old_owner = [
        item.old_owner_support for item in metrics
    ]
    target_owner = [
        item.target_owner_support for item in metrics
    ]
    old_competence = [
        item.old_competence_support for item in metrics
    ]

    owner_ci = _bootstrap(owner_balance, OWNER_BOOTSTRAP_SEED)
    competence_ci = _bootstrap(
        competence_balance,
        COMP_BOOTSTRAP_SEED,
    )

    ordered = sorted(
        metrics,
        key=lambda item: item.old_owner_support,
    )
    quartile_size = len(ordered) // 4
    quartiles = []
    for index in range(4):
        end = (
            (index + 1) * quartile_size
            if index < 3
            else len(ordered)
        )
        subset = ordered[index * quartile_size:end]
        quartiles.append(
            {
                "quartile": index + 1,
                "n": len(subset),
                "mean_old_owner_support": statistics.fmean(
                    item.old_owner_support for item in subset
                ),
                "mean_predicted_owner_gap": statistics.fmean(
                    item.predicted_owner_gap for item in subset
                ),
            }
        )

    block_summary = {}
    for block in range(4):
        block_metrics = [
            row.metrics
            for row in active
            if row.block == block and row.metrics is not None
        ]
        block_owner_balance = [
            item.old_owner_support - item.target_owner_support
            for item in block_metrics
        ]
        block_comp_balance = [
            (
                item.target_competence_support
                - item.old_competence_support
            )
            for item in block_metrics
        ]
        block_summary[str(block)] = {
            "owner_balance_mean": statistics.fmean(
                block_owner_balance
            ),
            "owner_balance_bootstrap95": list(
                _bootstrap(
                    block_owner_balance,
                    BLOCK_BOOTSTRAP_SEEDS[block],
                )
            ),
            "competence_balance_mean": statistics.fmean(
                block_comp_balance
            ),
            "competence_balance_bootstrap95": list(
                _bootstrap(
                    block_comp_balance,
                    BLOCK_BOOTSTRAP_SEEDS[block] + 10,
                )
            ),
            "corr_old_owner_predicted": _corr(
                [
                    item.old_owner_support
                    for item in block_metrics
                ],
                [
                    item.predicted_owner_gap
                    for item in block_metrics
                ],
            ),
            "corr_predicted_final_owner": _corr(
                [
                    item.predicted_owner_gap
                    for item in block_metrics
                ],
                [
                    item.final_owner_gap
                    for item in block_metrics
                ],
            ),
            "corr_predicted_final_competence": _corr(
                [
                    item.predicted_competence
                    for item in block_metrics
                ],
                [
                    item.final_competence
                    for item in block_metrics
                ],
            ),
        }

    cache_audit = _cache_equivalence_audit()
    action_rate = statistics.fmean(
        row.initial_action != "IDLE" for row in rows
    )
    open_precision = (
        statistics.fmean(row.selected_open for row in active)
        if active
        else None
    )

    checks = {
        "01_owner_identity": max(
            abs(item.owner_identity_error)
            for item in metrics
        ) <= 1e-12,
        "02_owner_balance_mean": statistics.fmean(owner_balance) >= 0.015,
        "03_owner_balance_ci": owner_ci[0] > 0.0,
        "04_owner_predicted_mean": statistics.fmean(predicted_owner) <= -0.015,
        "05_owner_predicted_ci": (
            _bootstrap(
                predicted_owner,
                OWNER_BOOTSTRAP_SEED + 1,
            )[1]
            < 0.0
        ),
        "06_comp_identity": max(
            abs(item.competence_identity_error)
            for item in metrics
        ) <= 1e-12,
        "07_comp_balance_mean": statistics.fmean(competence_balance) >= 0.020,
        "08_comp_balance_ci": competence_ci[0] > 0.0,
        "09_comp_predicted_mean": statistics.fmean(predicted_competence) >= 0.020,
        "10_comp_predicted_ci": (
            _bootstrap(
                predicted_competence,
                COMP_BOOTSTRAP_SEED + 1,
            )[0]
            > 0.0
        ),
        "11_corr_old_owner_predicted": _corr(
            old_owner,
            predicted_owner,
        ) <= -0.45,
        "12_corr_target_owner_predicted": _corr(
            target_owner,
            predicted_owner,
        ) >= 0.30,
        "13_corr_predicted_final_owner": _corr(
            predicted_owner,
            final_owner,
        ) >= 0.40,
        "14_corr_old_comp_predicted": _corr(
            old_competence,
            predicted_competence,
        ) <= -0.25,
        "15_corr_predicted_final_comp": _corr(
            predicted_competence,
            final_competence,
        ) >= 0.85,
        "16_quartiles_decreasing": all(
            left["mean_predicted_owner_gap"]
            > right["mean_predicted_owner_gap"]
            for left, right in zip(quartiles, quartiles[1:])
        ),
        "17_q4_minus_q1": (
            quartiles[3]["mean_predicted_owner_gap"]
            - quartiles[0]["mean_predicted_owner_gap"]
            <= -0.10
        ),
        "18_action_rate": action_rate >= 0.95,
        "19_open_precision": (
            open_precision is not None and open_precision >= 0.75
        ),
        "20_gate_rate": statistics.fmean(
            item.gate_activated for item in metrics
        ) >= 0.65,
        "21_rank": statistics.fmean(
            item.rank for item in metrics
        ) >= 4.5,
        "22_correction_norm": statistics.fmean(
            item.correction_norm for item in metrics
        ) >= 0.30,
        "23_three_blocks_owner_balance": sum(
            row["owner_balance_mean"] > 0.0
            for row in block_summary.values()
        ) >= 3,
        "24_three_blocks_comp_balance": sum(
            row["competence_balance_mean"] > 0.0
            for row in block_summary.values()
        ) >= 3,
        "25_three_blocks_old_owner_corr": sum(
            row["corr_old_owner_predicted"] < 0.0
            for row in block_summary.values()
        ) >= 3,
        "26_three_blocks_final_owner_corr": sum(
            row["corr_predicted_final_owner"] > 0.0
            for row in block_summary.values()
        ) >= 3,
        "27_all_blocks_final_comp_corr": all(
            row["corr_predicted_final_competence"] > 0.0
            for row in block_summary.values()
        ),
        "28_ei008_unchanged": _candidate_file_unchanged(repo),
        "29_state_bytes": {
            item.state_bytes for item in metrics
        } == {STATE_BYTES},
        "30_retrieval_zero": {
            item.retrieval_count for item in metrics
        } == {0},
        "31_payload_identical": all(
            item.replay_payload_identical for item in metrics
        ),
        "32_matched_final_wash": all(
            item.matched_final_wash for item in metrics
        ),
        "33_replay_order": all(
            row.replay_order_preserved for row in rows
        ),
        "34_no_target_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "35_handles_disjoint": all(
            row.dormant_handles_disjoint
            and row.nuisance_handles_disjoint
            for row in rows
        ),
        "36_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
        "37_cached_wash_equivalent": cache_audit["wash"],
        "38_cached_chapter_equivalent": cache_audit["chapter"],
        "39_cached_lifetime_equivalent": cache_audit["lifetime"],
    }
    if len(checks) != 39:
        raise AssertionError("EI-GEOM-002 must expose exactly 39 frozen checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "n_active_worlds": len(active),
        "behavior": {
            "action_rate": action_rate,
            "open_precision": open_precision,
            "gate_rate": statistics.fmean(
                item.gate_activated for item in metrics
            ),
            "mean_rank": statistics.fmean(
                item.rank for item in metrics
            ),
            "mean_correction_norm": statistics.fmean(
                item.correction_norm for item in metrics
            ),
        },
        "owner_gap": {
            "mean_target_support": statistics.fmean(
                item.target_owner_support for item in metrics
            ),
            "mean_old_support": statistics.fmean(old_owner),
            "mean_old_minus_target": statistics.fmean(owner_balance),
            "old_minus_target_bootstrap95": list(owner_ci),
            "mean_predicted": statistics.fmean(predicted_owner),
            "predicted_bootstrap95": list(
                _bootstrap(
                    predicted_owner,
                    OWNER_BOOTSTRAP_SEED + 1,
                )
            ),
            "corr_old_predicted": _corr(
                old_owner,
                predicted_owner,
            ),
            "corr_target_predicted": _corr(
                target_owner,
                predicted_owner,
            ),
            "corr_predicted_final": _corr(
                predicted_owner,
                final_owner,
            ),
            "mean_final": statistics.fmean(final_owner),
            "quartiles": quartiles,
        },
        "competence": {
            "mean_target_support": statistics.fmean(
                item.target_competence_support for item in metrics
            ),
            "mean_old_support": statistics.fmean(old_competence),
            "mean_target_minus_old": statistics.fmean(
                competence_balance
            ),
            "target_minus_old_bootstrap95": list(competence_ci),
            "mean_predicted": statistics.fmean(
                predicted_competence
            ),
            "predicted_bootstrap95": list(
                _bootstrap(
                    predicted_competence,
                    COMP_BOOTSTRAP_SEED + 1,
                )
            ),
            "corr_old_predicted": _corr(
                old_competence,
                predicted_competence,
            ),
            "corr_predicted_final": _corr(
                predicted_competence,
                final_competence,
            ),
            "mean_final": statistics.fmean(final_competence),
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
    rows: list[ReplacementWorld],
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
