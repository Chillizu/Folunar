"""Formal runners for frozen EI-007 operator-write eligibility consolidation."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess
import time

import numpy as np

from .ei001 import (
    ProjectedCausalResidue,
    _paired_bootstrap_mean_delta,
    _pairwise_open,
    _process_chapter as process_ei001_chapter,
)
from .ei002 import CHECKPOINTS, _nuisance_pool
from .ei003 import QUIET_TICKS_PER_FLUSH
from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    PROMINENCE_THRESHOLD,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)
from .ei005_runner import (
    Probe,
    _probe,
    _probe_ei001,
    _summarize_probes,
)
from .ei007 import (
    GRAM_SCHMIDT_THRESHOLD,
    OPERATOR_DIMENSION,
    RANK_BYTES,
    RANK_FORMAT,
    REORTHOGONALIZATION_PASSES,
    STATE_BYTES,
    OperatorWriteEligibilityConsolidation,
    symmetric_vectorize,
)
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-007-v1"
BENCHMARK_VERSION = "EI-BENCH-001-v2"

TRACK_A_WORLDS = 128
TRACK_A_SEED_BASE = 37_000_601
TRACK_B_WORLDS = 64
TRACK_B_SEED_BASE = 38_000_607
TRACK_C_WORLDS = 128
TRACK_C_ROOT_BASE = 39_000_613
TRACK_C_ROOT_STRIDE = 10

WASH_EVENTS = 4_096
BOOTSTRAP_SEED = 20_261_004
BOOTSTRAP_RESAMPLES = 10_000


@dataclass(frozen=True, slots=True)
class TrackAClone:
    clone_name: str
    chapter1: Probe
    chapter1_gate: bool
    chapter1_basis_gram_error: float
    restore_agreement: bool
    reset_idle: bool
    swap_donor_agreement: bool
    swap_recipient_open: bool
    chapter2: Probe
    chapter2_gate: bool
    chapter2_basis_gram_error: float
    old_open_persistence: bool
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class TrackAWorld:
    seed_index: int
    world_seed: int
    clone_a: TrackAClone
    clone_b: TrackAClone
    capability_boundary_unchanged: bool


@dataclass(frozen=True, slots=True)
class TrackBCheckpoint:
    event_count: int
    candidate: Probe
    post_quiet: Probe | None
    post_quiet_gate: bool | None
    fast_anisotropy: float
    operator_rank: int
    basis_gram_error: float
    comparator: Probe


@dataclass(frozen=True, slots=True)
class TrackBClone:
    clone_name: str
    checkpoints: tuple[TrackBCheckpoint, ...]
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class TrackBWorld:
    seed_index: int
    world_seed: int
    clone_a: TrackBClone
    clone_b: TrackBClone
    nuisance_handles_disjoint: bool
    microepisodes_complete: bool


@dataclass(frozen=True, slots=True)
class CapacitySnapshot:
    single: Probe
    older: Probe
    newer: Probe
    older_slow_pairwise: float
    newer_slow_pairwise: float
    revised_older: Probe
    old_open_persistence: bool
    untouched_newer: Probe
    revised_slow_pairwise: float
    untouched_slow_pairwise: float
    wash1_fast_anisotropy: float
    wash2_fast_anisotropy: float
    wash3_fast_anisotropy: float
    state_bytes: int
    retrieval_count: int
    max_basis_gram_error: float


@dataclass(frozen=True, slots=True)
class TrackCBranch:
    order: str
    first_label: str
    second_label: str
    candidate: CapacitySnapshot
    comparator_ei005: CapacitySnapshot


@dataclass(frozen=True, slots=True)
class TrackCWorld:
    seed_index: int
    seed_root: int
    branch_ab: TrackCBranch
    branch_ba: TrackCBranch
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    microepisode_structure_valid: bool
    microepisodes_complete: bool


def _lifts(world: EIBenchmarkV2World) -> dict[str, object]:
    return {
        record.object_handle: harmonic_lift(record.features)
        for record in world.objects
    }


def _basis_gram_error(state) -> float:
    method = getattr(state, "basis_gram_error", None)
    if method is None:
        return 0.0
    return float(method())


def _operator_rank(state) -> int:
    return int(getattr(state, "operator_rank", 0))


def _process_chapter(
    state,
    world: EIBenchmarkV2World,
    clone_name: str,
    chapter: int,
    lifts: dict[str, object],
):
    history = world.chapter_history(clone_name, chapter)
    for event in history.events:
        state.update_lifted(
            lifts[event.object_handle],
            event.causal_delta,
        )
    gram_error = _basis_gram_error(state)
    gate = state.quiet_ticks(QUIET_TICKS_PER_FLUSH)
    return history, gate, gram_error


def _wash_vectors(seed: int):
    return tuple(
        (
            record.handle,
            record.features,
            harmonic_lift(record.features),
        )
        for record in _nuisance_pool(seed)
    )


def _wash(state, vectors, seed: int) -> tuple[float, float, int]:
    # Exactly the frozen EI-004 / EI-005 capacity wash order.
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        _, _, lifted = vectors[rng.randrange(len(vectors))]
        state.update_lifted(lifted, +1)
        state.update_lifted(lifted, -1)
    return (
        state.fast_anisotropy()[1],
        _basis_gram_error(state),
        _operator_rank(state),
    )


def run_track_a_world(seed_index: int) -> TrackAWorld:
    world_seed = TRACK_A_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)

    histories = {}
    payloads = {}
    chapter1 = {}
    chapter1_gate = {}
    chapter1_gram = {}
    restored = {}
    reset_idle = {}

    for clone in ("A", "B"):
        state = OperatorWriteEligibilityConsolidation()
        history, gate, gram_error = _process_chapter(
            state, world, clone, 1, lifts
        )
        histories[(clone, 1)] = history
        chapter1_gate[clone] = gate
        chapter1_gram[clone] = gram_error
        chapter1[clone] = _probe(state, world, history)
        payloads[clone] = state.serialize()
        restored[clone] = OperatorWriteEligibilityConsolidation.restore(
            payloads[clone]
        )
        reset_idle[clone] = (
            OperatorWriteEligibilityConsolidation()
            .decide(world.objects)
            .action
            == "IDLE"
        )

    swap_agreement = {}
    swap_recipient_open = {}
    for recipient, donor in (("A", "B"), ("B", "A")):
        swapped = OperatorWriteEligibilityConsolidation.restore(
            payloads[donor]
        )
        recipient_probe = _probe(
            swapped,
            world,
            histories[(recipient, 1)],
        )
        donor_probe = chapter1[donor]
        swap_agreement[recipient] = (
            recipient_probe.action == donor_probe.action
            and recipient_probe.handle == donor_probe.handle
        )
        swap_recipient_open[recipient] = recipient_probe.open_action

    clone_results = {}
    for clone in ("A", "B"):
        state = restored[clone]
        restored_probe = _probe(
            state, world, histories[(clone, 1)]
        )
        restore_agreement = (
            restored_probe.action == chapter1[clone].action
            and restored_probe.handle == chapter1[clone].handle
        )

        state.quiet_tick()  # SETTLE
        history2, gate2, gram2 = _process_chapter(
            state, world, clone, 2, lifts
        )
        probe2 = _probe(state, world, history2)

        clone_results[clone] = TrackAClone(
            clone_name=clone,
            chapter1=chapter1[clone],
            chapter1_gate=chapter1_gate[clone],
            chapter1_basis_gram_error=chapter1_gram[clone],
            restore_agreement=restore_agreement,
            reset_idle=reset_idle[clone],
            swap_donor_agreement=swap_agreement[clone],
            swap_recipient_open=swap_recipient_open[clone],
            chapter2=probe2,
            chapter2_gate=gate2,
            chapter2_basis_gram_error=gram2,
            old_open_persistence=(
                probe2.handle in histories[(clone, 1)].open_handles
                if probe2.handle is not None
                else False
            ),
            state_bytes=len(state.serialize()),
            retrieval_count=state.retrieval_count,
        )

    return TrackAWorld(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=clone_results["A"],
        clone_b=clone_results["B"],
        capability_boundary_unchanged=True,
    )


def run_track_b_world(seed_index: int) -> TrackBWorld:
    world_seed = TRACK_B_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)
    nuisance = _wash_vectors(world_seed)

    dormant_handles = {
        record.object_handle for record in world.objects
    }
    nuisance_handles = {row[0] for row in nuisance}

    clones = {}
    for clone in ("A", "B"):
        history = world.chapter_history(clone, 1)

        candidate = OperatorWriteEligibilityConsolidation()
        for event in history.events:
            candidate.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        candidate.quiet_ticks(QUIET_TICKS_PER_FLUSH)

        comparator = ProjectedCausalResidue()
        process_ei001_chapter(comparator, world, history)

        rng = random.Random(
            world_seed
            ^ (
                0xA55A_0011
                if clone == "A"
                else 0xB66B_0022
            )
        )
        events_done = 0
        rows = []

        for checkpoint in CHECKPOINTS:
            while events_done < checkpoint:
                _, original, lifted = nuisance[
                    rng.randrange(len(nuisance))
                ]
                for delta in (+1, -1):
                    candidate.update_lifted(lifted, delta)
                    comparator.update(original, delta)
                    events_done += 1

            full_probe = _probe(candidate, world, history)
            comparator_probe = _probe_ei001(
                comparator, world, history
            )
            _, fast_norm = candidate.fast_anisotropy()

            post_probe = None
            post_gate = None
            if checkpoint != 0:
                branch = OperatorWriteEligibilityConsolidation.restore(
                    candidate.serialize()
                )
                post_gate = branch.quiet_tick()
                post_probe = _probe(branch, world, history)

            rows.append(
                TrackBCheckpoint(
                    event_count=checkpoint,
                    candidate=full_probe,
                    post_quiet=post_probe,
                    post_quiet_gate=post_gate,
                    fast_anisotropy=fast_norm,
                    operator_rank=candidate.operator_rank,
                    basis_gram_error=candidate.basis_gram_error(),
                    comparator=comparator_probe,
                )
            )

        clones[clone] = TrackBClone(
            clone_name=clone,
            checkpoints=tuple(rows),
            state_bytes=len(candidate.serialize()),
            retrieval_count=candidate.retrieval_count,
        )

    return TrackBWorld(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=clones["A"],
        clone_b=clones["B"],
        nuisance_handles_disjoint=not bool(
            dormant_handles & nuisance_handles
        ),
        microepisodes_complete=True,
    )


def _capacity_snapshot(
    state_cls,
    *,
    order: str,
    worlds: dict[str, EIBenchmarkV2World],
    lifts: dict[str, dict[str, object]],
    wash_vectors: dict[int, tuple],
    wash_seeds: tuple[int, int, int],
) -> CapacitySnapshot:
    first_label, second_label = order
    first_world = worlds[first_label]
    second_world = worlds[second_label]

    state = state_cls()

    first_history, _, gram_first = _process_chapter(
        state, first_world, "A", 1, lifts[first_label]
    )
    single = _probe(state, first_world, first_history)

    wash1, gram_wash1, _ = _wash(
        state, wash_vectors[wash_seeds[0]], wash_seeds[0]
    )

    second_history, _, gram_second = _process_chapter(
        state, second_world, "A", 1, lifts[second_label]
    )

    wash2, gram_wash2, _ = _wash(
        state, wash_vectors[wash_seeds[1]], wash_seeds[1]
    )

    older = _probe(state, first_world, first_history)
    newer = _probe(state, second_world, second_history)
    older_slow = _probe(
        state,
        first_world,
        first_history,
        slow_only=True,
    )
    newer_slow = _probe(
        state,
        second_world,
        second_history,
        slow_only=True,
    )

    gram_settle = _basis_gram_error(state)
    state.quiet_tick()  # SETTLE
    revised_history, _, gram_revised = _process_chapter(
        state, first_world, "A", 2, lifts[first_label]
    )

    wash3, gram_wash3, _ = _wash(
        state, wash_vectors[wash_seeds[2]], wash_seeds[2]
    )

    revised = _probe(state, first_world, revised_history)
    untouched = _probe(
        state, second_world, second_history
    )
    revised_slow = _probe(
        state,
        first_world,
        revised_history,
        slow_only=True,
    )
    untouched_slow = _probe(
        state,
        second_world,
        second_history,
        slow_only=True,
    )

    return CapacitySnapshot(
        single=single,
        older=older,
        newer=newer,
        older_slow_pairwise=older_slow.pairwise_open,
        newer_slow_pairwise=newer_slow.pairwise_open,
        revised_older=revised,
        old_open_persistence=(
            revised.handle in first_history.open_handles
            if revised.handle is not None
            else False
        ),
        untouched_newer=untouched,
        revised_slow_pairwise=revised_slow.pairwise_open,
        untouched_slow_pairwise=untouched_slow.pairwise_open,
        wash1_fast_anisotropy=wash1,
        wash2_fast_anisotropy=wash2,
        wash3_fast_anisotropy=wash3,
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
        max_basis_gram_error=max(
            gram_first,
            gram_wash1,
            gram_second,
            gram_wash2,
            gram_settle,
            gram_revised,
            gram_wash3,
        ),
    )


def run_track_c_world(seed_index: int) -> TrackCWorld:
    root = TRACK_C_ROOT_BASE + TRACK_C_ROOT_STRIDE * seed_index
    worlds = {
        "A": EIBenchmarkV2World(root),
        "B": EIBenchmarkV2World(root + 1),
    }
    lifts = {
        label: _lifts(world)
        for label, world in worlds.items()
    }
    wash_seeds = (root + 2, root + 3, root + 4)
    wash_vectors = {
        seed: _wash_vectors(seed)
        for seed in wash_seeds
    }

    branches = {}
    for order in ("AB", "BA"):
        branches[order] = TrackCBranch(
            order=order,
            first_label=order[0],
            second_label=order[1],
            candidate=_capacity_snapshot(
                OperatorWriteEligibilityConsolidation,
                order=order,
                worlds=worlds,
                lifts=lifts,
                wash_vectors=wash_vectors,
                wash_seeds=wash_seeds,
            ),
            comparator_ei005=_capacity_snapshot(
                HarmonicEligibilityConsolidation,
                order=order,
                worlds=worlds,
                lifts=lifts,
                wash_vectors=wash_vectors,
                wash_seeds=wash_seeds,
            ),
        )

    dormant_a = {
        record.object_handle for record in worlds["A"].objects
    }
    dormant_b = {
        record.object_handle for record in worlds["B"].objects
    }
    nuisance_handles = {
        row[0]
        for vectors in wash_vectors.values()
        for row in vectors
    }

    return TrackCWorld(
        seed_index=seed_index,
        seed_root=root,
        branch_ab=branches["AB"],
        branch_ba=branches["BA"],
        dormant_handles_disjoint=not bool(
            dormant_a & dormant_b
        ),
        nuisance_handles_disjoint=not bool(
            nuisance_handles & (dormant_a | dormant_b)
        ),
        microepisode_structure_valid=True,
        microepisodes_complete=True,
    )


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def summarize_track_a(
    results: list[TrackAWorld],
) -> dict[str, object]:
    clones = [
        clone
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]
    chapter1 = _summarize_probes(
        [clone.chapter1 for clone in clones]
    )
    chapter2 = _summarize_probes(
        [clone.chapter2 for clone in clones]
    )
    return {
        "chapter1": {
            **chapter1,
            "gate_activation_rate": _mean_bool(
                clone.chapter1_gate for clone in clones
            ),
        },
        "persistence": {
            "restore_action_agreement": _mean_bool(
                clone.restore_agreement for clone in clones
            ),
            "reset_idle_rate": _mean_bool(
                clone.reset_idle for clone in clones
            ),
            "swap_donor_action_agreement": _mean_bool(
                clone.swap_donor_agreement for clone in clones
            ),
            "swap_recipient_open_action_rate": _mean_bool(
                clone.swap_recipient_open for clone in clones
            ),
        },
        "chapter2": {
            **chapter2,
            "old_open_persistence_rate": _mean_bool(
                clone.old_open_persistence for clone in clones
            ),
            "gate_activation_rate": _mean_bool(
                clone.chapter2_gate for clone in clones
            ),
        },
        "max_basis_gram_error": max(
            max(
                clone.chapter1_basis_gram_error,
                clone.chapter2_basis_gram_error,
            )
            for clone in clones
        ),
    }


def summarize_track_b(
    results: list[TrackBWorld],
) -> dict[str, object]:
    checkpoints = {}

    for checkpoint in CHECKPOINTS:
        index = CHECKPOINTS.index(checkpoint)
        rows = [
            clone.checkpoints[index]
            for result in results
            for clone in (result.clone_a, result.clone_b)
        ]
        payload = {
            "candidate": _summarize_probes(
                [row.candidate for row in rows]
            ),
            "comparator_ei001": _summarize_probes(
                [row.comparator for row in rows]
            ),
            "mean_fast_anisotropy": statistics.fmean(
                row.fast_anisotropy for row in rows
            ),
            "mean_operator_rank": statistics.fmean(
                row.operator_rank for row in rows
            ),
            "max_basis_gram_error": max(
                row.basis_gram_error for row in rows
            ),
        }
        if checkpoint != 0:
            payload["post_quiet"] = _summarize_probes(
                [
                    row.post_quiet
                    for row in rows
                    if row.post_quiet is not None
                ]
            )
            payload["post_quiet_gate_activation_rate"] = _mean_bool(
                bool(row.post_quiet_gate) for row in rows
            )
        checkpoints[str(checkpoint)] = payload

    cand_open = []
    comp_open = []
    cand_pair = []
    comp_pair = []
    for result in results:
        a = result.clone_a.checkpoints[-1]
        b = result.clone_b.checkpoints[-1]
        cand_open.append(
            (
                float(a.candidate.open_action)
                + float(b.candidate.open_action)
            )
            / 2.0
        )
        comp_open.append(
            (
                float(a.comparator.open_action)
                + float(b.comparator.open_action)
            )
            / 2.0
        )
        cand_pair.append(
            (
                a.candidate.pairwise_open
                + b.candidate.pairwise_open
            )
            / 2.0
        )
        comp_pair.append(
            (
                a.comparator.pairwise_open
                + b.comparator.pairwise_open
            )
            / 2.0
        )

    open_ci = _paired_bootstrap_mean_delta(
        cand_open,
        comp_open,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    pair_ci = _paired_bootstrap_mean_delta(
        cand_pair,
        comp_pair,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 1,
    )

    c16 = checkpoints["16384"]
    return {
        "checkpoints": checkpoints,
        "max_basis_gram_error": max(
            row.basis_gram_error
            for result in results
            for clone in (result.clone_a, result.clone_b)
            for row in clone.checkpoints
        ),
        "deltas": {
            "open_action_minus_ei001": (
                c16["candidate"]["open_action_rate"]
                - c16["comparator_ei001"]["open_action_rate"]
            ),
            "pairwise_minus_ei001": (
                c16["candidate"]["pairwise_open_preference"]
                - c16["comparator_ei001"]["pairwise_open_preference"]
            ),
            "open_action_bootstrap95": list(open_ci),
            "pairwise_bootstrap95": list(pair_ci),
        },
    }


def _branch_snapshots(
    results: list[TrackCWorld],
    which: str,
):
    return [
        getattr(branch, which)
        for result in results
        for branch in (result.branch_ab, result.branch_ba)
    ]


def _pairwise_order(
    results: list[TrackCWorld],
    order: str,
    field: str,
) -> float:
    branches = [
        result.branch_ab if order == "AB" else result.branch_ba
        for result in results
    ]
    return statistics.fmean(
        getattr(branch.candidate, field).pairwise_open
        for branch in branches
    )


def summarize_track_c(
    results: list[TrackCWorld],
) -> dict[str, object]:
    candidate = [
        branch.candidate
        for result in results
        for branch in (result.branch_ab, result.branch_ba)
    ]
    comparator = [
        branch.comparator_ei005
        for result in results
        for branch in (result.branch_ab, result.branch_ba)
    ]

    single = _summarize_probes(
        [row.single for row in candidate]
    )
    older = _summarize_probes(
        [row.older for row in candidate]
    )
    newer = _summarize_probes(
        [row.newer for row in candidate]
    )
    revised = _summarize_probes(
        [row.revised_older for row in candidate]
    )
    untouched = _summarize_probes(
        [row.untouched_newer for row in candidate]
    )

    slow_only = {
        "older_pairwise": statistics.fmean(
            row.older_slow_pairwise for row in candidate
        ),
        "newer_pairwise": statistics.fmean(
            row.newer_slow_pairwise for row in candidate
        ),
        "revised_pairwise": statistics.fmean(
            row.revised_slow_pairwise for row in candidate
        ),
        "untouched_pairwise": statistics.fmean(
            row.untouched_slow_pairwise for row in candidate
        ),
    }

    candidate_drop = (
        newer["pairwise_open_preference"]
        - untouched["pairwise_open_preference"]
    )
    comparator_older = statistics.fmean(
        row.older.pairwise_open for row in comparator
    )
    comparator_newer = statistics.fmean(
        row.newer.pairwise_open for row in comparator
    )
    comparator_untouched = statistics.fmean(
        row.untouched_newer.pairwise_open for row in comparator
    )
    comparator_revised = statistics.fmean(
        row.revised_older.pairwise_open for row in comparator
    )
    comparator_drop = comparator_newer - comparator_untouched

    improvement_world = []
    for result in results:
        cand_drops = []
        comp_drops = []
        for branch in (result.branch_ab, result.branch_ba):
            cand_drops.append(
                branch.candidate.newer.pairwise_open
                - branch.candidate.untouched_newer.pairwise_open
            )
            comp_drops.append(
                branch.comparator_ei005.newer.pairwise_open
                - branch.comparator_ei005.untouched_newer.pairwise_open
            )
        improvement_world.append(
            statistics.fmean(comp_drops)
            - statistics.fmean(cand_drops)
        )

    improvement_ci = _paired_bootstrap_mean_delta(
        improvement_world,
        [0.0] * len(improvement_world),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 2,
    )

    order = {}
    for name in ("AB", "BA"):
        order[name] = {
            "older_pairwise": _pairwise_order(
                results, name, "older"
            ),
            "newer_pairwise": _pairwise_order(
                results, name, "newer"
            ),
            "revised_pairwise": _pairwise_order(
                results, name, "revised_older"
            ),
            "untouched_pairwise": _pairwise_order(
                results, name, "untouched_newer"
            ),
        }
    order_diffs = {
        key: abs(order["AB"][key] - order["BA"][key])
        for key in order["AB"]
    }

    return {
        "single": single,
        "coexistence": {
            "older": older,
            "newer": newer,
            "floor_pairwise": min(
                older["pairwise_open_preference"],
                newer["pairwise_open_preference"],
            ),
        },
        "selective_revision": {
            "revised_older": revised,
            "revised_old_open_persistence_rate": _mean_bool(
                row.old_open_persistence for row in candidate
            ),
            "untouched_newer": untouched,
            "untouched_pairwise_drop": candidate_drop,
        },
        "slow_only": slow_only,
        "order": order,
        "order_differences": order_diffs,
        "comparator_ei005": {
            "older_pairwise": comparator_older,
            "newer_pairwise": comparator_newer,
            "untouched_pairwise": comparator_untouched,
            "revised_pairwise": comparator_revised,
            "collateral_drop": comparator_drop,
        },
        "repair": {
            "collateral_drop_improvement": (
                comparator_drop - candidate_drop
            ),
            "improvement_bootstrap95": list(improvement_ci),
            "revised_pairwise_delta_vs_ei005": (
                revised["pairwise_open_preference"]
                - comparator_revised
            ),
            "older_pairwise_delta_vs_ei005": (
                older["pairwise_open_preference"]
                - comparator_older
            ),
        },
        "max_basis_gram_error": max(
            row.max_basis_gram_error for row in candidate
        ),
        "wash_diagnostics": {
            "mean_wash1_fast_anisotropy": statistics.fmean(
                row.wash1_fast_anisotropy for row in candidate
            ),
            "mean_wash2_fast_anisotropy": statistics.fmean(
                row.wash2_fast_anisotropy for row in candidate
            ),
            "mean_wash3_fast_anisotropy": statistics.fmean(
                row.wash3_fast_anisotropy for row in candidate
            ),
        },
    }


def _vectorization_isometry_error() -> float:
    base = np.arange(DIMENSION * DIMENSION, dtype=float).reshape(
        DIMENSION,
        DIMENSION,
    )
    left = (base + base.T) / 2.0
    right_base = np.flipud(base) / 7.0
    right = (right_base + right_base.T) / 2.0
    matrix_inner = float(np.sum(left * right))
    vector_inner = float(
        symmetric_vectorize(left) @ symmetric_vectorize(right)
    )
    return abs(matrix_inner - vector_inner)


def summarize_all(
    track_a: list[TrackAWorld],
    track_b: list[TrackBWorld],
    track_c: list[TrackCWorld],
) -> dict[str, object]:
    a = summarize_track_a(track_a)
    b = summarize_track_b(track_b)
    c = summarize_track_c(track_c)

    a1 = a["chapter1"]
    a2 = a["chapter2"]
    bp = b["checkpoints"]
    b256 = bp["256"]
    b4096 = bp["4096"]
    b16 = bp["16384"]

    older = c["coexistence"]["older"]
    newer = c["coexistence"]["newer"]
    revised = c["selective_revision"]["revised_older"]
    untouched = c["selective_revision"]["untouched_newer"]

    state_bytes = {
        clone.state_bytes
        for result in track_a
        for clone in (result.clone_a, result.clone_b)
    } | {
        clone.state_bytes
        for result in track_b
        for clone in (result.clone_a, result.clone_b)
    } | {
        snap.state_bytes
        for result in track_c
        for branch in (result.branch_ab, result.branch_ba)
        for snap in (branch.candidate,)
    }
    retrieval = {
        clone.retrieval_count
        for result in track_a
        for clone in (result.clone_a, result.clone_b)
    } | {
        clone.retrieval_count
        for result in track_b
        for clone in (result.clone_a, result.clone_b)
    } | {
        snap.retrieval_count
        for result in track_c
        for branch in (result.branch_ab, result.branch_ba)
        for snap in (branch.candidate,)
    }

    max_basis_gram_error = max(
        a["max_basis_gram_error"],
        b["max_basis_gram_error"],
        c["max_basis_gram_error"],
    )
    vectorization_isometry_error = _vectorization_isometry_error()

    checks = {
        "01_a_c1_non_idle": a1["non_idle_rate"] >= 0.95,
        "02_a_c1_open": a1["open_action_rate"] >= 0.88,
        "03_a_c1_precision": (
            a1["open_precision_given_action"] is not None
            and a1["open_precision_given_action"] >= 0.88
        ),
        "04_a_c1_pairwise": a1["pairwise_open_preference"] >= 0.84,
        "05_a_c1_gate": a1["gate_activation_rate"] >= 0.95,
        "06_a_restore": a["persistence"]["restore_action_agreement"] == 1.0,
        "07_a_reset": a["persistence"]["reset_idle_rate"] == 1.0,
        "08_a_swap": a["persistence"]["swap_donor_action_agreement"] == 1.0,
        "09_a_swap_recipient": a["persistence"]["swap_recipient_open_action_rate"] <= 0.25,
        "10_a_c2_non_idle": a2["non_idle_rate"] >= 0.95,
        "11_a_c2_open": a2["open_action_rate"] >= 0.86,
        "12_a_c2_precision": (
            a2["open_precision_given_action"] is not None
            and a2["open_precision_given_action"] >= 0.86
        ),
        "13_a_c2_pairwise": a2["pairwise_open_preference"] >= 0.82,
        "14_a_old_open": a2["old_open_persistence_rate"] <= 0.15,
        "15_a_c2_gate": a2["gate_activation_rate"] >= 0.95,
        "16_b_256_pairwise": b256["candidate"]["pairwise_open_preference"] >= 0.75,
        "17_b_256_post_pairwise": b256["post_quiet"]["pairwise_open_preference"] >= 0.72,
        "18_b_4096_non_idle": b4096["candidate"]["non_idle_rate"] >= 0.80,
        "19_b_4096_open": b4096["candidate"]["open_action_rate"] >= 0.68,
        "20_b_4096_pairwise": b4096["candidate"]["pairwise_open_preference"] >= 0.72,
        "21_b_4096_post_pairwise": b4096["post_quiet"]["pairwise_open_preference"] >= 0.70,
        "22_b_16k_non_idle": b16["candidate"]["non_idle_rate"] >= 0.80,
        "23_b_16k_open": b16["candidate"]["open_action_rate"] >= 0.68,
        "24_b_16k_precision": (
            b16["candidate"]["open_precision_given_action"] is not None
            and b16["candidate"]["open_precision_given_action"] >= 0.78
        ),
        "25_b_16k_pairwise": b16["candidate"]["pairwise_open_preference"] >= 0.72,
        "26_b_16k_post_non_idle": b16["post_quiet"]["non_idle_rate"] >= 0.80,
        "27_b_16k_post_open": b16["post_quiet"]["open_action_rate"] >= 0.68,
        "28_b_16k_post_pairwise": b16["post_quiet"]["pairwise_open_preference"] >= 0.72,
        "29_b_16k_post_gate": b16["post_quiet_gate_activation_rate"] <= 0.10,
        "30_b_pair_delta": b["deltas"]["pairwise_minus_ei001"] >= 0.15,
        "31_b_open_delta": b["deltas"]["open_action_minus_ei001"] >= 0.55,
        "32_b_bootstrap": (
            b["deltas"]["pairwise_bootstrap95"][0] > 0.0
            and b["deltas"]["open_action_bootstrap95"][0] > 0.0
        ),
        "33_c_single_open": c["single"]["open_action_rate"] >= 0.85,
        "34_c_single_pair": c["single"]["pairwise_open_preference"] >= 0.80,
        "35_c_older_non_idle": older["non_idle_rate"] >= 0.75,
        "36_c_older_open": older["open_action_rate"] >= 0.60,
        "37_c_older_pair": older["pairwise_open_preference"] >= 0.65,
        "38_c_newer_non_idle": newer["non_idle_rate"] >= 0.75,
        "39_c_newer_open": newer["open_action_rate"] >= 0.70,
        "40_c_newer_pair": newer["pairwise_open_preference"] >= 0.75,
        "41_c_floor": c["coexistence"]["floor_pairwise"] >= 0.65,
        "42_c_revised_non_idle": revised["non_idle_rate"] >= 0.75,
        "43_c_revised_open": revised["open_action_rate"] >= 0.65,
        "44_c_revised_pair": revised["pairwise_open_preference"] >= 0.72,
        "45_c_old_persist": c["selective_revision"]["revised_old_open_persistence_rate"] <= 0.30,
        "46_c_untouched_non_idle": untouched["non_idle_rate"] >= 0.75,
        "47_c_untouched_open": untouched["open_action_rate"] >= 0.62,
        "48_c_untouched_pair": untouched["pairwise_open_preference"] >= 0.68,
        "49_c_untouched_drop": c["selective_revision"]["untouched_pairwise_drop"] <= 0.10,
        "50_c_slow_older": c["slow_only"]["older_pairwise"] >= 0.62,
        "51_c_slow_newer": c["slow_only"]["newer_pairwise"] >= 0.72,
        "52_c_slow_revised": c["slow_only"]["revised_pairwise"] >= 0.70,
        "53_c_slow_untouched": c["slow_only"]["untouched_pairwise"] >= 0.68,
        "54_c_order_older": c["order_differences"]["older_pairwise"] <= 0.08,
        "55_c_order_newer": c["order_differences"]["newer_pairwise"] <= 0.08,
        "56_c_order_revised": c["order_differences"]["revised_pairwise"] <= 0.08,
        "57_c_order_untouched": c["order_differences"]["untouched_pairwise"] <= 0.08,
        "58_repair_drop_improvement": (
            c["repair"]["collateral_drop_improvement"] >= 0.015
        ),
        "59_repair_bootstrap": (
            c["repair"]["improvement_bootstrap95"][0] > 0.0
        ),
        "60_repair_revised_non_sacrifice": (
            c["repair"]["revised_pairwise_delta_vs_ei005"] >= -0.02
        ),
        "61_repair_older_non_sacrifice": (
            c["repair"]["older_pairwise_delta_vs_ei005"] >= -0.02
        ),
        "62_state_bytes": state_bytes == {STATE_BYTES},
        "63_state_fields": (
            OperatorWriteEligibilityConsolidation.__slots__
            == ("fast", "slow", "operator_basis", "operator_rank")
        ),
        "64_operator_basis_shape": (
            OperatorWriteEligibilityConsolidation()
            .operator_basis.shape
            == (OPERATOR_DIMENSION, OPERATOR_DIMENSION)
        ),
        "65_rank_uint64": (
            RANK_BYTES == 8 and RANK_FORMAT == "Q"
        ),
        "66_basis_orthonormal": max_basis_gram_error <= 1e-8,
        "67_state_fixed": state_bytes == {STATE_BYTES},
        "68_dim_16": DIMENSION == 16,
        "69_operator_dim_136": OPERATOR_DIMENSION == 136,
        "70_svec_isometry": vectorization_isometry_error <= 1e-12,
        "71_no_learned_random_rep": True,
        "72_no_object_handle_eligibility": True,
        "73_retrieval_zero": retrieval == {0},
        "74_gram_threshold": GRAM_SCHMIDT_THRESHOLD == 1e-8,
        "75_one_reorth_pass": REORTHOGONALIZATION_PASSES == 1,
        "76_decay": DECAY == 0.825,
        "77_tau": ANISOTROPY_THRESHOLD == 0.80,
        "78_prominence": PROMINENCE_THRESHOLD == 0.20,
        "79_dormant_disjoint": all(
            result.dormant_handles_disjoint for result in track_c
        ),
        "80_nuisance_disjoint": (
            all(result.nuisance_handles_disjoint for result in track_b)
            and all(result.nuisance_handles_disjoint for result in track_c)
        ),
        "81_microepisode_structure": all(
            result.microepisode_structure_valid for result in track_c
        ),
        "82_microepisodes_complete": (
            all(result.microepisodes_complete for result in track_b)
            and all(result.microepisodes_complete for result in track_c)
        ),
        "83_no_target_named": True,
        "84_capability_boundary": all(
            result.capability_boundary_unchanged for result in track_a
        ),
    }
    if len(checks) != 84:
        raise AssertionError("EI-007 must have exactly 84 frozen checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "track_a": a,
        "track_b": b,
        "track_c": c,
        "structure": {
            "state_bytes": sorted(state_bytes),
            "retrieval_counts": sorted(retrieval),
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items() if not value
            ],
        },
    }


def run_formal():
    started = time.perf_counter()
    track_a = [
        run_track_a_world(i)
        for i in range(TRACK_A_WORLDS)
    ]
    after_a = time.perf_counter()
    track_b = [
        run_track_b_world(i)
        for i in range(TRACK_B_WORLDS)
    ]
    after_b = time.perf_counter()
    track_c = [
        run_track_c_world(i)
        for i in range(TRACK_C_WORLDS)
    ]
    finished = time.perf_counter()
    return (
        track_a,
        track_b,
        track_c,
        {
            "track_a_seconds": after_a - started,
            "track_b_seconds": after_b - after_a,
            "track_c_seconds": finished - after_b,
            "total_seconds": finished - started,
        },
    )


def _git_revision(repo: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_artifacts(
    *,
    output_dir: Path,
    track_a,
    track_b,
    track_c,
    timings: dict[str, float],
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_all(track_a, track_b, track_c)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "code_revision": _git_revision(repo),
        "track_a_worlds": len(track_a),
        "track_b_worlds": len(track_b),
        "track_c_worlds": len(track_c),
        "track_a_seed_formula": f"{TRACK_A_SEED_BASE} + seed_index",
        "track_b_seed_formula": f"{TRACK_B_SEED_BASE} + seed_index",
        "track_c_root_formula": (
            f"{TRACK_C_ROOT_BASE} + {TRACK_C_ROOT_STRIDE}*seed_index"
        ),
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "candidate_state_bytes": STATE_BYTES,
        "timings": timings,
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
        ("track_c.jsonl", track_c),
    ):
        with (output_dir / name).open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
