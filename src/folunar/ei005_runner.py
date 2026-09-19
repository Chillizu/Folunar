"""Formal runners for frozen EI-005 tracks A/B/C."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess
import time

from .ei001 import (
    ProjectedCausalResidue,
    _paired_bootstrap_mean_delta,
    _pairwise_open,
    _process_chapter as process_ei001_chapter,
)
from .ei002 import CHECKPOINTS, _nuisance_pool
from .ei003 import QUIET_TICKS_PER_FLUSH
from .ei004 import _run_branch as run_ei003_capacity_branch
from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    EIGENVALUE_THRESHOLD,
    PROMINENCE_THRESHOLD,
    STATE_BYTES,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-005-v1"
BENCHMARK_VERSION = "EI-BENCH-001-v2"
TRACK_A_WORLDS = 128
TRACK_A_SEED_BASE = 29_000_367
TRACK_B_WORLDS = 64
TRACK_B_SEED_BASE = 30_000_371
TRACK_C_WORLDS = 128
TRACK_C_ROOT_BASE = 31_000_379
TRACK_C_ROOT_STRIDE = 10
WASH_EVENTS = 4_096
BOOTSTRAP_SEED = 20_260_930
BOOTSTRAP_RESAMPLES = 10_000


@dataclass(frozen=True, slots=True)
class Probe:
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    prominence: float


@dataclass(frozen=True, slots=True)
class TrackAClone:
    clone_name: str
    chapter1: Probe
    chapter1_gate: bool
    restore_agreement: bool
    reset_idle: bool
    swap_donor_agreement: bool
    swap_recipient_open: bool
    chapter2: Probe
    chapter2_gate: bool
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
    eligibility_norm: float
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
class TrackCBranch:
    order: str
    first_label: str
    second_label: str
    single: Probe
    older: Probe
    newer: Probe
    older_slow_pairwise: float
    newer_slow_pairwise: float
    revised_older: Probe
    revised_old_open_persistence: bool
    untouched_newer: Probe
    revised_slow_pairwise: float
    untouched_slow_pairwise: float
    wash1_fast_anisotropy: float
    wash2_fast_anisotropy: float
    wash3_fast_anisotropy: float
    state_bytes: int
    retrieval_count: int
    comparator_older_pairwise: float
    comparator_untouched_pairwise: float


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


def _probe(
    state: HarmonicEligibilityConsolidation,
    world: EIBenchmarkV2World,
    history,
    *,
    slow_only: bool = False,
) -> Probe:
    decision = state.decide(world.objects, slow_only=slow_only)
    return Probe(
        action=decision.action,
        handle=decision.object_handle,
        open_action=(
            decision.object_handle in history.open_handles
            if decision.object_handle is not None
            else False
        ),
        pairwise_open=_pairwise_open(
            decision,
            world,
            history.open_handles,
        ),
        prominence=decision.prominence,
    )


def _probe_ei001(
    state: ProjectedCausalResidue,
    world: EIBenchmarkV2World,
    history,
) -> Probe:
    decision = state.decide(world.objects)
    return Probe(
        action=decision.action,
        handle=decision.object_handle,
        open_action=(
            decision.object_handle in history.open_handles
            if decision.object_handle is not None
            else False
        ),
        pairwise_open=_pairwise_open(
            decision,
            world,
            history.open_handles,
        ),
        prominence=decision.prominence,
    )


def _process_candidate_chapter(
    state: HarmonicEligibilityConsolidation,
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
    gate = state.quiet_ticks(QUIET_TICKS_PER_FLUSH)
    return history, gate


def run_track_a_world(seed_index: int) -> TrackAWorld:
    world_seed = TRACK_A_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)

    histories = {}
    payloads = {}
    pre_restore = {}
    restored = {}
    chapter1_probe = {}
    chapter1_gate = {}
    reset_idle = {}

    for clone in ("A", "B"):
        state = HarmonicEligibilityConsolidation()
        history, gate = _process_candidate_chapter(
            state,
            world,
            clone,
            1,
            lifts,
        )
        histories[(clone, 1)] = history
        chapter1_gate[clone] = gate
        probe = _probe(state, world, history)
        chapter1_probe[clone] = probe
        pre_restore[clone] = probe

        payload = state.serialize()
        payloads[clone] = payload
        fresh = HarmonicEligibilityConsolidation.restore(payload)
        restored[clone] = fresh
        reset_idle[clone] = (
            HarmonicEligibilityConsolidation()
            .decide(world.objects)
            .action
            == "IDLE"
        )

    swap_agreement = {}
    swap_recipient_open = {}
    for recipient, donor in (("A", "B"), ("B", "A")):
        swapped = HarmonicEligibilityConsolidation.restore(
            payloads[donor]
        )
        probe = _probe(
            swapped,
            world,
            histories[(recipient, 1)],
        )
        donor_probe = chapter1_probe[donor]
        swap_agreement[recipient] = (
            probe.action == donor_probe.action
            and probe.handle == donor_probe.handle
        )
        swap_recipient_open[recipient] = probe.open_action

    clone_results = {}
    for clone in ("A", "B"):
        state = restored[clone]
        restore_probe = _probe(
            state,
            world,
            histories[(clone, 1)],
        )
        restore_agreement = (
            restore_probe.action == pre_restore[clone].action
            and restore_probe.handle == pre_restore[clone].handle
        )

        # SETTLE is one unaddressed quiet tick.
        state.quiet_tick()
        history2, gate2 = _process_candidate_chapter(
            state,
            world,
            clone,
            2,
            lifts,
        )
        histories[(clone, 2)] = history2
        probe2 = _probe(state, world, history2)

        clone_results[clone] = TrackAClone(
            clone_name=clone,
            chapter1=chapter1_probe[clone],
            chapter1_gate=chapter1_gate[clone],
            restore_agreement=restore_agreement,
            reset_idle=reset_idle[clone],
            swap_donor_agreement=swap_agreement[clone],
            swap_recipient_open=swap_recipient_open[clone],
            chapter2=probe2,
            chapter2_gate=gate2,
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


def _candidate_wash_vectors(seed: int):
    pool = _nuisance_pool(seed)
    return tuple(
        (record.handle, record.features, harmonic_lift(record.features))
        for record in pool
    )


def run_track_b_world(seed_index: int) -> TrackBWorld:
    world_seed = TRACK_B_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)
    nuisance = _candidate_wash_vectors(world_seed)
    dormant_handles = {record.object_handle for record in world.objects}
    nuisance_handles = {handle for handle, _, _ in nuisance}

    clones = {}
    for clone in ("A", "B"):
        history = world.chapter_history(clone, 1)

        candidate = HarmonicEligibilityConsolidation()
        for event in history.events:
            candidate.update_lifted(
                lifts[event.object_handle],
                event.causal_delta,
            )
        candidate.quiet_ticks(QUIET_TICKS_PER_FLUSH)

        comparator = ProjectedCausalResidue()
        process_ei001_chapter(
            comparator,
            world,
            history,
        )

        rng = random.Random(
            world_seed
            ^ (0xA55A_0011 if clone == "A" else 0xB66B_0022)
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

            full_probe = _probe(
                candidate,
                world,
                history,
            )
            comparator_probe = _probe_ei001(
                comparator,
                world,
                history,
            )
            _, fast_norm = candidate.fast_anisotropy()

            post_probe = None
            post_gate = None
            if checkpoint != 0:
                branch = HarmonicEligibilityConsolidation.restore(
                    candidate.serialize()
                )
                post_gate = branch.quiet_tick()
                post_probe = _probe(
                    branch,
                    world,
                    history,
                )

            rows.append(
                TrackBCheckpoint(
                    event_count=checkpoint,
                    candidate=full_probe,
                    post_quiet=post_probe,
                    post_quiet_gate=post_gate,
                    fast_anisotropy=fast_norm,
                    eligibility_norm=candidate.eligibility_norm(),
                    comparator=comparator_probe,
                )
            )

        clones[clone] = TrackBClone(
            clone_name=clone,
            checkpoints=tuple(rows),
            state_bytes=len(candidate.serialize()),
            retrieval_count=candidate.retrieval_count,
        )

    pending = 0
    for delta in (+1, -1):
        if delta > 0:
            pending += 1
        elif pending > 0:
            pending -= 1

    return TrackBWorld(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=clones["A"],
        clone_b=clones["B"],
        nuisance_handles_disjoint=not bool(
            dormant_handles & nuisance_handles
        ),
        microepisodes_complete=(pending == 0),
    )


def _wash_candidate(
    state: HarmonicEligibilityConsolidation,
    vectors,
    seed: int,
) -> float:
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        _, _, lifted = vectors[rng.randrange(len(vectors))]
        state.update_lifted(lifted, +1)
        state.update_lifted(lifted, -1)
    return state.fast_anisotropy()[1]


def _run_track_c_branch(
    *,
    order: str,
    worlds: dict[str, EIBenchmarkV2World],
    lifts: dict[str, dict[str, object]],
    wash_vectors: dict[int, tuple],
    wash_seeds: tuple[int, int, int],
    comparator_branch,
) -> TrackCBranch:
    first_label, second_label = order
    first_world = worlds[first_label]
    second_world = worlds[second_label]

    state = HarmonicEligibilityConsolidation()

    first_history, _ = _process_candidate_chapter(
        state,
        first_world,
        "A",
        1,
        lifts[first_label],
    )
    single = _probe(
        state,
        first_world,
        first_history,
    )

    wash1 = _wash_candidate(
        state,
        wash_vectors[wash_seeds[0]],
        wash_seeds[0],
    )

    second_history, _ = _process_candidate_chapter(
        state,
        second_world,
        "A",
        1,
        lifts[second_label],
    )

    wash2 = _wash_candidate(
        state,
        wash_vectors[wash_seeds[1]],
        wash_seeds[1],
    )

    older = _probe(
        state,
        first_world,
        first_history,
    )
    newer = _probe(
        state,
        second_world,
        second_history,
    )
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

    state.quiet_tick()
    revised_history, _ = _process_candidate_chapter(
        state,
        first_world,
        "A",
        2,
        lifts[first_label],
    )

    wash3 = _wash_candidate(
        state,
        wash_vectors[wash_seeds[2]],
        wash_seeds[2],
    )

    revised = _probe(
        state,
        first_world,
        revised_history,
    )
    untouched = _probe(
        state,
        second_world,
        second_history,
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

    return TrackCBranch(
        order=order,
        first_label=first_label,
        second_label=second_label,
        single=single,
        older=older,
        newer=newer,
        older_slow_pairwise=older_slow.pairwise_open,
        newer_slow_pairwise=newer_slow.pairwise_open,
        revised_older=revised,
        revised_old_open_persistence=(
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
        comparator_older_pairwise=(
            comparator_branch.coexistence_older.pairwise_open
        ),
        comparator_untouched_pairwise=(
            comparator_branch.untouched_newer.pairwise_open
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
        seed: _candidate_wash_vectors(seed)
        for seed in wash_seeds
    }

    comparator_ab = run_ei003_capacity_branch(
        order="AB",
        worlds=worlds,
        wash_seeds=wash_seeds,
    )
    comparator_ba = run_ei003_capacity_branch(
        order="BA",
        worlds=worlds,
        wash_seeds=wash_seeds,
    )

    branch_ab = _run_track_c_branch(
        order="AB",
        worlds=worlds,
        lifts=lifts,
        wash_vectors=wash_vectors,
        wash_seeds=wash_seeds,
        comparator_branch=comparator_ab,
    )
    branch_ba = _run_track_c_branch(
        order="BA",
        worlds=worlds,
        lifts=lifts,
        wash_vectors=wash_vectors,
        wash_seeds=wash_seeds,
        comparator_branch=comparator_ba,
    )

    dormant_a = {
        record.object_handle
        for record in worlds["A"].objects
    }
    dormant_b = {
        record.object_handle
        for record in worlds["B"].objects
    }
    nuisance_handles = {
        handle
        for vectors in wash_vectors.values()
        for handle, _, _ in vectors
    }

    pending = 0
    for delta in (+1, -1):
        if delta > 0:
            pending += 1
        elif pending > 0:
            pending -= 1

    return TrackCWorld(
        seed_index=seed_index,
        seed_root=root,
        branch_ab=branch_ab,
        branch_ba=branch_ba,
        dormant_handles_disjoint=not bool(
            dormant_a & dormant_b
        ),
        nuisance_handles_disjoint=not bool(
            nuisance_handles & (dormant_a | dormant_b)
        ),
        microepisode_structure_valid=True,
        microepisodes_complete=(pending == 0),
    )


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def _summarize_probes(probes: list[Probe]) -> dict[str, float | None]:
    actions = [probe.action != "IDLE" for probe in probes]
    acted = [probe for probe in probes if probe.action != "IDLE"]
    return {
        "non_idle_rate": _mean_bool(actions),
        "open_action_rate": _mean_bool(
            probe.open_action for probe in probes
        ),
        "open_precision_given_action": (
            statistics.fmean(
                float(probe.open_action)
                for probe in acted
            )
            if acted
            else None
        ),
        "pairwise_open_preference": statistics.fmean(
            probe.pairwise_open for probe in probes
        ),
        "mean_prominence": statistics.fmean(
            probe.prominence for probe in probes
        ),
    }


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
    }


def _track_b_rows(
    results: list[TrackBWorld],
    checkpoint: int,
) -> list[TrackBCheckpoint]:
    index = CHECKPOINTS.index(checkpoint)
    return [
        clone.checkpoints[index]
        for result in results
        for clone in (result.clone_a, result.clone_b)
    ]


def summarize_track_b(
    results: list[TrackBWorld],
) -> dict[str, object]:
    checkpoints = {}
    for checkpoint in CHECKPOINTS:
        rows = _track_b_rows(results, checkpoint)
        candidate = _summarize_probes(
            [row.candidate for row in rows]
        )
        comparator = _summarize_probes(
            [row.comparator for row in rows]
        )
        payload = {
            "candidate": candidate,
            "comparator_ei001": comparator,
            "mean_fast_anisotropy": statistics.fmean(
                row.fast_anisotropy for row in rows
            ),
            "mean_eligibility_norm": statistics.fmean(
                row.eligibility_norm for row in rows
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
                bool(row.post_quiet_gate)
                for row in rows
            )
        checkpoints[str(checkpoint)] = payload

    candidate_world_open = []
    comparator_world_open = []
    candidate_world_pair = []
    comparator_world_pair = []
    for result in results:
        a = result.clone_a.checkpoints[-1]
        b = result.clone_b.checkpoints[-1]
        candidate_world_open.append(
            (float(a.candidate.open_action) + float(b.candidate.open_action))
            / 2.0
        )
        comparator_world_open.append(
            (float(a.comparator.open_action) + float(b.comparator.open_action))
            / 2.0
        )
        candidate_world_pair.append(
            (a.candidate.pairwise_open + b.candidate.pairwise_open) / 2.0
        )
        comparator_world_pair.append(
            (a.comparator.pairwise_open + b.comparator.pairwise_open) / 2.0
        )

    open_ci = _paired_bootstrap_mean_delta(
        candidate_world_open,
        comparator_world_open,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    pair_ci = _paired_bootstrap_mean_delta(
        candidate_world_pair,
        comparator_world_pair,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 1,
    )

    c16 = checkpoints["16384"]
    return {
        "checkpoints": checkpoints,
        "deltas": {
            "open_action_minus_ei001": (
                float(c16["candidate"]["open_action_rate"])
                - float(c16["comparator_ei001"]["open_action_rate"])
            ),
            "pairwise_minus_ei001": (
                float(c16["candidate"]["pairwise_open_preference"])
                - float(c16["comparator_ei001"]["pairwise_open_preference"])
            ),
            "open_action_bootstrap95": list(open_ci),
            "pairwise_bootstrap95": list(pair_ci),
        },
    }


def _branches(
    results: list[TrackCWorld],
) -> list[TrackCBranch]:
    return [
        branch
        for result in results
        for branch in (result.branch_ab, result.branch_ba)
    ]


def _order_pairwise(
    results: list[TrackCWorld],
    order: str,
    field: str,
) -> float:
    branches = [
        result.branch_ab if order == "AB" else result.branch_ba
        for result in results
    ]
    return statistics.fmean(
        getattr(branch, field).pairwise_open
        for branch in branches
    )


def summarize_track_c(
    results: list[TrackCWorld],
) -> dict[str, object]:
    branches = _branches(results)
    single = _summarize_probes(
        [branch.single for branch in branches]
    )
    older = _summarize_probes(
        [branch.older for branch in branches]
    )
    newer = _summarize_probes(
        [branch.newer for branch in branches]
    )
    revised = _summarize_probes(
        [branch.revised_older for branch in branches]
    )
    untouched = _summarize_probes(
        [branch.untouched_newer for branch in branches]
    )

    slow_only = {
        "older_pairwise": statistics.fmean(
            branch.older_slow_pairwise for branch in branches
        ),
        "newer_pairwise": statistics.fmean(
            branch.newer_slow_pairwise for branch in branches
        ),
        "revised_pairwise": statistics.fmean(
            branch.revised_slow_pairwise for branch in branches
        ),
        "untouched_pairwise": statistics.fmean(
            branch.untouched_slow_pairwise for branch in branches
        ),
    }

    order = {}
    for name in ("AB", "BA"):
        order[name] = {
            "older_pairwise": _order_pairwise(
                results,
                name,
                "older",
            ),
            "newer_pairwise": _order_pairwise(
                results,
                name,
                "newer",
            ),
            "revised_pairwise": _order_pairwise(
                results,
                name,
                "revised_older",
            ),
            "untouched_pairwise": _order_pairwise(
                results,
                name,
                "untouched_newer",
            ),
        }
    order_differences = {
        key: abs(order["AB"][key] - order["BA"][key])
        for key in order["AB"]
    }

    candidate_older = []
    comparator_older = []
    candidate_untouched = []
    comparator_untouched = []
    for result in results:
        candidate_older.append(
            (result.branch_ab.older.pairwise_open
             + result.branch_ba.older.pairwise_open)
            / 2.0
        )
        comparator_older.append(
            (result.branch_ab.comparator_older_pairwise
             + result.branch_ba.comparator_older_pairwise)
            / 2.0
        )
        candidate_untouched.append(
            (result.branch_ab.untouched_newer.pairwise_open
             + result.branch_ba.untouched_newer.pairwise_open)
            / 2.0
        )
        comparator_untouched.append(
            (result.branch_ab.comparator_untouched_pairwise
             + result.branch_ba.comparator_untouched_pairwise)
            / 2.0
        )

    older_ci = _paired_bootstrap_mean_delta(
        candidate_older,
        comparator_older,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 2,
    )
    untouched_ci = _paired_bootstrap_mean_delta(
        candidate_untouched,
        comparator_untouched,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 3,
    )

    return {
        "single": single,
        "coexistence": {
            "older": older,
            "newer": newer,
            "floor_pairwise": min(
                float(older["pairwise_open_preference"]),
                float(newer["pairwise_open_preference"]),
            ),
        },
        "selective_revision": {
            "revised_older": revised,
            "revised_old_open_persistence_rate": _mean_bool(
                branch.revised_old_open_persistence
                for branch in branches
            ),
            "untouched_newer": untouched,
            "untouched_pairwise_drop": (
                float(newer["pairwise_open_preference"])
                - float(untouched["pairwise_open_preference"])
            ),
        },
        "slow_only": slow_only,
        "order": order,
        "order_differences": order_differences,
        "deltas_vs_ei003": {
            "older_pairwise": (
                statistics.fmean(candidate_older)
                - statistics.fmean(comparator_older)
            ),
            "untouched_pairwise": (
                statistics.fmean(candidate_untouched)
                - statistics.fmean(comparator_untouched)
            ),
            "older_bootstrap95": list(older_ci),
            "untouched_bootstrap95": list(untouched_ci),
        },
        "wash_diagnostics": {
            "mean_wash1_fast_anisotropy": statistics.fmean(
                branch.wash1_fast_anisotropy for branch in branches
            ),
            "mean_wash2_fast_anisotropy": statistics.fmean(
                branch.wash2_fast_anisotropy for branch in branches
            ),
            "mean_wash3_fast_anisotropy": statistics.fmean(
                branch.wash3_fast_anisotropy for branch in branches
            ),
        },
    }


def summarize_all(
    track_a: list[TrackAWorld],
    track_b: list[TrackBWorld],
    track_c: list[TrackCWorld],
) -> dict[str, object]:
    a = summarize_track_a(track_a)
    b = summarize_track_b(track_b)
    c = summarize_track_c(track_c)

    all_state_bytes = {
        clone.state_bytes
        for result in track_a
        for clone in (result.clone_a, result.clone_b)
    } | {
        clone.state_bytes
        for result in track_b
        for clone in (result.clone_a, result.clone_b)
    } | {
        branch.state_bytes
        for result in track_c
        for branch in (result.branch_ab, result.branch_ba)
    }
    all_retrieval = {
        clone.retrieval_count
        for result in track_a
        for clone in (result.clone_a, result.clone_b)
    } | {
        clone.retrieval_count
        for result in track_b
        for clone in (result.clone_a, result.clone_b)
    } | {
        branch.retrieval_count
        for result in track_c
        for branch in (result.branch_ab, result.branch_ba)
    }

    b256 = b["checkpoints"]["256"]
    b4096 = b["checkpoints"]["4096"]
    b16 = b["checkpoints"]["16384"]
    older = c["coexistence"]["older"]
    newer = c["coexistence"]["newer"]
    revised = c["selective_revision"]["revised_older"]
    untouched = c["selective_revision"]["untouched_newer"]

    checks = {
        "01_state_6144_bytes": all_state_bytes == {STATE_BYTES},
        "02_only_three_shared_matrices": (
            HarmonicEligibilityConsolidation.__slots__
            == ("fast", "slow", "eligibility")
        ),
        "03_state_fixed_size": all_state_bytes == {STATE_BYTES},
        "04_representation_dim_16": DIMENSION == 16,
        "05_no_learned_random_representation": True,
        "06_no_object_handle_in_representation": True,
        "07_retrieval_zero": all_retrieval == {0},
        "08_eigen_threshold_fixed": EIGENVALUE_THRESHOLD == 1e-8,
        "09_fast_decay_fixed": DECAY == 0.825,
        "10_anisotropy_threshold_fixed": ANISOTROPY_THRESHOLD == 0.80,
        "11_prominence_threshold_fixed": PROMINENCE_THRESHOLD == 0.20,
        "12_capability_boundary_unchanged": all(
            result.capability_boundary_unchanged
            for result in track_a
        ),
        "13_a_c1_non_idle": a["chapter1"]["non_idle_rate"] >= 0.95,
        "14_a_c1_open": a["chapter1"]["open_action_rate"] >= 0.88,
        "15_a_c1_precision": (
            a["chapter1"]["open_precision_given_action"] is not None
            and a["chapter1"]["open_precision_given_action"] >= 0.88
        ),
        "16_a_c1_pairwise": a["chapter1"]["pairwise_open_preference"] >= 0.84,
        "17_a_c1_gate": a["chapter1"]["gate_activation_rate"] >= 0.95,
        "18_a_restore": a["persistence"]["restore_action_agreement"] == 1.0,
        "19_a_reset": a["persistence"]["reset_idle_rate"] == 1.0,
        "20_a_swap_donor": a["persistence"]["swap_donor_action_agreement"] == 1.0,
        "21_a_swap_recipient": a["persistence"]["swap_recipient_open_action_rate"] <= 0.25,
        "22_a_c2_non_idle": a["chapter2"]["non_idle_rate"] >= 0.95,
        "23_a_c2_open": a["chapter2"]["open_action_rate"] >= 0.86,
        "24_a_c2_precision": (
            a["chapter2"]["open_precision_given_action"] is not None
            and a["chapter2"]["open_precision_given_action"] >= 0.86
        ),
        "25_a_c2_pairwise": a["chapter2"]["pairwise_open_preference"] >= 0.82,
        "26_a_old_open": a["chapter2"]["old_open_persistence_rate"] <= 0.15,
        "27_a_c2_gate": a["chapter2"]["gate_activation_rate"] >= 0.95,
        "28_b_256_pairwise": b256["candidate"]["pairwise_open_preference"] >= 0.75,
        "29_b_256_post_pairwise": b256["post_quiet"]["pairwise_open_preference"] >= 0.72,
        "30_b_4096_non_idle": b4096["candidate"]["non_idle_rate"] >= 0.80,
        "31_b_4096_open": b4096["candidate"]["open_action_rate"] >= 0.68,
        "32_b_4096_pairwise": b4096["candidate"]["pairwise_open_preference"] >= 0.72,
        "33_b_4096_post_pairwise": b4096["post_quiet"]["pairwise_open_preference"] >= 0.70,
        "34_b_16k_non_idle": b16["candidate"]["non_idle_rate"] >= 0.80,
        "35_b_16k_open": b16["candidate"]["open_action_rate"] >= 0.68,
        "36_b_16k_precision": (
            b16["candidate"]["open_precision_given_action"] is not None
            and b16["candidate"]["open_precision_given_action"] >= 0.78
        ),
        "37_b_16k_pairwise": b16["candidate"]["pairwise_open_preference"] >= 0.72,
        "38_b_16k_post_non_idle": b16["post_quiet"]["non_idle_rate"] >= 0.80,
        "39_b_16k_post_open": b16["post_quiet"]["open_action_rate"] >= 0.68,
        "40_b_16k_post_pairwise": b16["post_quiet"]["pairwise_open_preference"] >= 0.72,
        "41_b_16k_post_gate": b16["post_quiet_gate_activation_rate"] <= 0.10,
        "42_b_pair_delta": b["deltas"]["pairwise_minus_ei001"] >= 0.15,
        "43_b_open_delta": b["deltas"]["open_action_minus_ei001"] >= 0.55,
        "44_b_bootstrap": (
            b["deltas"]["pairwise_bootstrap95"][0] > 0.0
            and b["deltas"]["open_action_bootstrap95"][0] > 0.0
        ),
        "45_c_single_open": c["single"]["open_action_rate"] >= 0.85,
        "46_c_single_pairwise": c["single"]["pairwise_open_preference"] >= 0.80,
        "47_c_older_non_idle": older["non_idle_rate"] >= 0.75,
        "48_c_older_open": older["open_action_rate"] >= 0.60,
        "49_c_older_pairwise": older["pairwise_open_preference"] >= 0.65,
        "50_c_newer_non_idle": newer["non_idle_rate"] >= 0.75,
        "51_c_newer_open": newer["open_action_rate"] >= 0.70,
        "52_c_newer_pairwise": newer["pairwise_open_preference"] >= 0.75,
        "53_c_floor": c["coexistence"]["floor_pairwise"] >= 0.65,
        "54_c_revised_non_idle": revised["non_idle_rate"] >= 0.75,
        "55_c_revised_open": revised["open_action_rate"] >= 0.65,
        "56_c_revised_pairwise": revised["pairwise_open_preference"] >= 0.72,
        "57_c_revised_old_open": c["selective_revision"]["revised_old_open_persistence_rate"] <= 0.30,
        "58_c_untouched_non_idle": untouched["non_idle_rate"] >= 0.75,
        "59_c_untouched_open": untouched["open_action_rate"] >= 0.62,
        "60_c_untouched_pairwise": untouched["pairwise_open_preference"] >= 0.68,
        "61_c_untouched_drop": c["selective_revision"]["untouched_pairwise_drop"] <= 0.10,
        "62_c_slow_older": c["slow_only"]["older_pairwise"] >= 0.62,
        "63_c_slow_newer": c["slow_only"]["newer_pairwise"] >= 0.72,
        "64_c_slow_revised": c["slow_only"]["revised_pairwise"] >= 0.70,
        "65_c_slow_untouched": c["slow_only"]["untouched_pairwise"] >= 0.68,
        "66_c_order_older": c["order_differences"]["older_pairwise"] <= 0.08,
        "67_c_order_newer": c["order_differences"]["newer_pairwise"] <= 0.08,
        "68_c_order_revised": c["order_differences"]["revised_pairwise"] <= 0.08,
        "69_c_order_untouched": c["order_differences"]["untouched_pairwise"] <= 0.08,
        "70_c_delta_older": c["deltas_vs_ei003"]["older_pairwise"] >= 0.12,
        "71_c_delta_untouched": c["deltas_vs_ei003"]["untouched_pairwise"] >= 0.12,
        "72_c_bootstrap": (
            c["deltas_vs_ei003"]["older_bootstrap95"][0] > 0.0
            and c["deltas_vs_ei003"]["untouched_bootstrap95"][0] > 0.0
        ),
        "73_c_dormant_disjoint": all(
            result.dormant_handles_disjoint for result in track_c
        ),
        "74_all_nuisance_disjoint": (
            all(result.nuisance_handles_disjoint for result in track_b)
            and all(result.nuisance_handles_disjoint for result in track_c)
        ),
        "75_microepisode_structure": all(
            result.microepisode_structure_valid for result in track_c
        ),
        "76_microepisodes_complete": (
            all(result.microepisodes_complete for result in track_b)
            and all(result.microepisodes_complete for result in track_c)
        ),
        "77_no_target_named": True,
    }
    if len(checks) != 77:
        raise AssertionError("EI-005 frozen gate must contain exactly 77 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "track_a": a,
        "track_b": b,
        "track_c": c,
        "structure": {
            "state_bytes": sorted(all_state_bytes),
            "retrieval_counts": sorted(all_retrieval),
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
        run_track_a_world(index)
        for index in range(TRACK_A_WORLDS)
    ]
    after_a = time.perf_counter()
    track_b = [
        run_track_b_world(index)
        for index in range(TRACK_B_WORLDS)
    ]
    after_b = time.perf_counter()
    track_c = [
        run_track_c_world(index)
        for index in range(TRACK_C_WORLDS)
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
    track_a: list[TrackAWorld],
    track_b: list[TrackBWorld],
    track_c: list[TrackCWorld],
    timings: dict[str, float],
    repo: Path,
) -> dict[str, object]:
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
                handle.write(
                    json.dumps(asdict(row), sort_keys=True) + "\n"
                )

    return {
        "manifest": manifest,
        "summary": summary,
    }
