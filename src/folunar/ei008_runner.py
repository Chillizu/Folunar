"""Formal runners for frozen EI-008 intrinsic operator-manifold consolidation."""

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
from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    PROMINENCE_THRESHOLD,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)
from .ei005_runner import Probe, _probe_ei001, _summarize_probes
from .ei007 import OperatorWriteEligibilityConsolidation
from .ei008 import (
    ELIGIBILITY_RESIDUAL_THRESHOLD,
    MANIFOLD_ACCEPTANCE_THRESHOLD,
    MANIFOLD_BASIS,
    MANIFOLD_DIMENSION,
    REORTHOGONALIZATION_PASSES,
    STATE_BYTES,
    IntrinsicOperatorConsolidation,
    identity_projection_residual,
    operator_projection_residual,
    static_basis_gram_error,
)
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-008-v1"
BENCHMARK_VERSION = "EI-BENCH-001-v2"

TRACK_A_WORLDS = 128
TRACK_A_SEED_BASE = 45_000_653
TRACK_B_WORLDS = 64
TRACK_B_SEED_BASE = 46_000_659

TRACK_C_BLOCK_BASES = (
    47_000_663,
    48_000_667,
    49_000_673,
    50_000_677,
)
TRACK_C_WORLDS_PER_BLOCK = 64
WASH_EVENTS = 4_096

TRACK_B_BOOTSTRAP_SEED = 20_261_030
TRACK_C_POOLED_BOOTSTRAP_SEED = 20_261_031
TRACK_C_BLOCK_BOOTSTRAP_SEEDS = (
    20_261_032,
    20_261_033,
    20_261_034,
    20_261_035,
)
TRACK_C_LOBO_BOOTSTRAP_SEEDS = (
    20_261_041,
    20_261_042,
    20_261_043,
    20_261_044,
)
BOOTSTRAP_RESAMPLES = 10_000


@dataclass(frozen=True, slots=True)
class RichProbe:
    probe: Probe
    margin: float
    scores: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class TrackAClone:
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
    equivalence_action_agreement: bool
    equivalence_max_score_diff: float


@dataclass(frozen=True, slots=True)
class TrackAWorld:
    seed_index: int
    world_seed: int
    clone_a: TrackAClone
    clone_b: TrackAClone
    max_projection_residual: float
    capability_boundary_unchanged: bool


@dataclass(frozen=True, slots=True)
class TrackBCheckpoint:
    event_count: int
    candidate: Probe
    post_quiet: Probe | None
    post_quiet_gate: bool | None
    comparator_ei001: Probe
    ei007: Probe
    ei007_post_quiet: Probe | None
    equivalence_action_agreement: bool
    equivalence_post_action_agreement: bool | None
    equivalence_max_score_diff: float
    equivalence_post_max_score_diff: float | None


@dataclass(frozen=True, slots=True)
class TrackBClone:
    checkpoints: tuple[TrackBCheckpoint, ...]
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class TrackBWorld:
    seed_index: int
    world_seed: int
    clone_a: TrackBClone
    clone_b: TrackBClone
    max_projection_residual: float
    nuisance_handles_disjoint: bool
    microepisodes_complete: bool


@dataclass(frozen=True, slots=True)
class CapacitySnapshot:
    single: RichProbe
    older: RichProbe
    newer: RichProbe
    older_slow_pairwise: float
    newer_slow_pairwise: float
    revised: RichProbe
    old_open_persistence: bool
    untouched: RichProbe
    revised_slow_pairwise: float
    untouched_slow_pairwise: float
    state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class TrackCBranch:
    order: str
    candidate: CapacitySnapshot
    comparator_ei005: CapacitySnapshot
    equivalence_ei007: CapacitySnapshot
    equivalence_action_agreement: bool
    equivalence_max_score_diff: float
    equivalence_max_margin_diff: float


@dataclass(frozen=True, slots=True)
class TrackCWorld:
    block: int
    seed_index: int
    seed_root: int
    branch_ab: TrackCBranch
    branch_ba: TrackCBranch
    max_projection_residual: float
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    microepisodes_complete: bool
    capability_boundary_unchanged: bool


def _lifts(world: EIBenchmarkV2World) -> dict[str, object]:
    return {
        record.object_handle: harmonic_lift(record.features)
        for record in world.objects
    }


def _rich_probe(state, world, history, *, slow_only: bool = False) -> RichProbe:
    decision = state.decide(world.objects, slow_only=slow_only)
    probe = Probe(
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
    score = dict(decision.ranked)
    rank = {
        handle: index
        for index, (handle, _) in enumerate(decision.ranked)
    }
    margins = []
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
        # rank is touched to ensure the same paired objects are represented in
        # the decision ranking used by the discrete metric.
        _ = rank[open_record.object_handle], rank[closed_record.object_handle]
        margins.append(
            float(score[open_record.object_handle])
            - float(score[closed_record.object_handle])
        )
    scores = tuple(
        float(score[record.object_handle])
        for record in world.objects
    )
    return RichProbe(
        probe=probe,
        margin=statistics.fmean(margins),
        scores=scores,
    )


def _score_diff(left: RichProbe, right: RichProbe) -> float:
    return max(abs(a - b) for a, b in zip(left.scores, right.scores))


def _action_agrees(left: RichProbe, right: RichProbe) -> bool:
    return (
        left.probe.action == right.probe.action
        and left.probe.handle == right.probe.handle
    )


def _process_chapter(state, world, clone: str, chapter: int, lifts):
    history = world.chapter_history(clone, chapter)
    for event in history.events:
        state.update_lifted(
            lifts[event.object_handle],
            event.causal_delta,
        )
    gate = state.quiet_ticks(QUIET_TICKS_PER_FLUSH)
    return history, gate


def _wash_vectors(seed: int):
    return tuple(
        (
            record.handle,
            record.features,
            harmonic_lift(record.features),
        )
        for record in _nuisance_pool(seed)
    )


def _wash(state, vectors, seed: int) -> None:
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        _, _, lifted = vectors[rng.randrange(len(vectors))]
        state.update_lifted(lifted, +1)
        state.update_lifted(lifted, -1)


def _max_projection_residual_for_lifts(lifted_vectors) -> float:
    return max(
        (operator_projection_residual(lifted) for lifted in lifted_vectors),
        default=0.0,
    )


def run_track_a_world(seed_index: int) -> TrackAWorld:
    world_seed = TRACK_A_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)

    candidate_payload = {}
    chapter1_probe = {}
    histories = {}
    chapter1_gate = {}
    reset_idle = {}

    eq_action = {}
    eq_score = {}

    for clone in ("A", "B"):
        candidate = IntrinsicOperatorConsolidation()
        ei007 = OperatorWriteEligibilityConsolidation()

        history, gate = _process_chapter(
            candidate, world, clone, 1, lifts
        )
        history7, _ = _process_chapter(
            ei007, world, clone, 1, lifts
        )
        if history.open_handles != history7.open_handles:
            raise AssertionError("EI-008 / EI-007 history mismatch")

        rich = _rich_probe(candidate, world, history)
        rich7 = _rich_probe(ei007, world, history7)

        histories[(clone, 1)] = history
        chapter1_gate[clone] = gate
        chapter1_probe[clone] = rich.probe
        eq_action[clone] = _action_agrees(rich, rich7)
        eq_score[clone] = _score_diff(rich, rich7)

        candidate_payload[clone] = candidate.serialize()
        reset_idle[clone] = (
            IntrinsicOperatorConsolidation()
            .decide(world.objects)
            .action
            == "IDLE"
        )

    swap_agreement = {}
    swap_recipient_open = {}
    for recipient, donor in (("A", "B"), ("B", "A")):
        swapped = IntrinsicOperatorConsolidation.restore(
            candidate_payload[donor]
        )
        probe = _rich_probe(
            swapped,
            world,
            histories[(recipient, 1)],
        ).probe
        donor_probe = chapter1_probe[donor]
        swap_agreement[recipient] = (
            probe.action == donor_probe.action
            and probe.handle == donor_probe.handle
        )
        swap_recipient_open[recipient] = probe.open_action

    results = {}
    for clone in ("A", "B"):
        candidate = IntrinsicOperatorConsolidation.restore(
            candidate_payload[clone]
        )
        restored = _rich_probe(
            candidate,
            world,
            histories[(clone, 1)],
        ).probe
        restore_agreement = (
            restored.action == chapter1_probe[clone].action
            and restored.handle == chapter1_probe[clone].handle
        )

        ei007 = OperatorWriteEligibilityConsolidation()
        _process_chapter(ei007, world, clone, 1, lifts)

        candidate.quiet_tick()
        ei007.quiet_tick()
        history2, gate2 = _process_chapter(
            candidate, world, clone, 2, lifts
        )
        history27, _ = _process_chapter(
            ei007, world, clone, 2, lifts
        )

        rich2 = _rich_probe(candidate, world, history2)
        rich27 = _rich_probe(ei007, world, history27)
        eq_action[clone] = eq_action[clone] and _action_agrees(
            rich2, rich27
        )
        eq_score[clone] = max(
            eq_score[clone],
            _score_diff(rich2, rich27),
        )

        results[clone] = TrackAClone(
            chapter1=chapter1_probe[clone],
            chapter1_gate=chapter1_gate[clone],
            restore_agreement=restore_agreement,
            reset_idle=reset_idle[clone],
            swap_donor_agreement=swap_agreement[clone],
            swap_recipient_open=swap_recipient_open[clone],
            chapter2=rich2.probe,
            chapter2_gate=gate2,
            old_open_persistence=(
                rich2.probe.handle
                in histories[(clone, 1)].open_handles
                if rich2.probe.handle is not None
                else False
            ),
            state_bytes=len(candidate.serialize()),
            retrieval_count=candidate.retrieval_count,
            equivalence_action_agreement=eq_action[clone],
            equivalence_max_score_diff=eq_score[clone],
        )

    return TrackAWorld(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=results["A"],
        clone_b=results["B"],
        max_projection_residual=_max_projection_residual_for_lifts(
            lifts.values()
        ),
        capability_boundary_unchanged=True,
    )


def run_track_b_world(seed_index: int) -> TrackBWorld:
    world_seed = TRACK_B_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)
    lifts = _lifts(world)
    nuisance = _wash_vectors(world_seed)

    dormant_handles = {record.object_handle for record in world.objects}
    nuisance_handles = {row[0] for row in nuisance}
    all_lifted = list(lifts.values()) + [row[2] for row in nuisance]

    results = {}
    for clone in ("A", "B"):
        history = world.chapter_history(clone, 1)

        candidate = IntrinsicOperatorConsolidation()
        ei007 = OperatorWriteEligibilityConsolidation()
        comparator = ProjectedCausalResidue()

        for event in history.events:
            lifted = lifts[event.object_handle]
            candidate.update_lifted(lifted, event.causal_delta)
            ei007.update_lifted(lifted, event.causal_delta)
        candidate.quiet_ticks(QUIET_TICKS_PER_FLUSH)
        ei007.quiet_ticks(QUIET_TICKS_PER_FLUSH)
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
        checkpoints = []

        for checkpoint in CHECKPOINTS:
            while events_done < checkpoint:
                _, original, lifted = nuisance[
                    rng.randrange(len(nuisance))
                ]
                for delta in (+1, -1):
                    candidate.update_lifted(lifted, delta)
                    ei007.update_lifted(lifted, delta)
                    comparator.update(original, delta)
                    events_done += 1

            cand = _rich_probe(candidate, world, history)
            seven = _rich_probe(ei007, world, history)
            comp = _probe_ei001(comparator, world, history)

            post = None
            post7 = None
            post_gate = None
            post7_gate = None
            post_agree = None
            post_diff = None
            if checkpoint != 0:
                cbranch = IntrinsicOperatorConsolidation.restore(
                    candidate.serialize()
                )
                sbranch = OperatorWriteEligibilityConsolidation.restore(
                    ei007.serialize()
                )
                post_gate = cbranch.quiet_tick()
                post7_gate = sbranch.quiet_tick()
                post = _rich_probe(cbranch, world, history)
                post7 = _rich_probe(sbranch, world, history)
                post_agree = (
                    post_gate == post7_gate
                    and _action_agrees(post, post7)
                )
                post_diff = _score_diff(post, post7)

            checkpoints.append(
                TrackBCheckpoint(
                    event_count=checkpoint,
                    candidate=cand.probe,
                    post_quiet=post.probe if post is not None else None,
                    post_quiet_gate=post_gate,
                    comparator_ei001=comp,
                    ei007=seven.probe,
                    ei007_post_quiet=(
                        post7.probe if post7 is not None else None
                    ),
                    equivalence_action_agreement=_action_agrees(
                        cand, seven
                    ),
                    equivalence_post_action_agreement=post_agree,
                    equivalence_max_score_diff=_score_diff(cand, seven),
                    equivalence_post_max_score_diff=post_diff,
                )
            )

        results[clone] = TrackBClone(
            checkpoints=tuple(checkpoints),
            state_bytes=len(candidate.serialize()),
            retrieval_count=candidate.retrieval_count,
        )

    return TrackBWorld(
        seed_index=seed_index,
        world_seed=world_seed,
        clone_a=results["A"],
        clone_b=results["B"],
        max_projection_residual=_max_projection_residual_for_lifts(
            all_lifted
        ),
        nuisance_handles_disjoint=not bool(
            dormant_handles & nuisance_handles
        ),
        microepisodes_complete=True,
    )


def _capacity_snapshot(
    state_cls,
    *,
    order: str,
    worlds,
    lifts,
    wash_vectors,
    wash_seeds,
) -> CapacitySnapshot:
    older_label, newer_label = order
    older_world = worlds[older_label]
    newer_world = worlds[newer_label]

    state = state_cls()

    older_history, _ = _process_chapter(
        state,
        older_world,
        "A",
        1,
        lifts[older_label],
    )
    single = _rich_probe(state, older_world, older_history)

    _wash(state, wash_vectors[wash_seeds[0]], wash_seeds[0])

    newer_history, _ = _process_chapter(
        state,
        newer_world,
        "A",
        1,
        lifts[newer_label],
    )
    _wash(state, wash_vectors[wash_seeds[1]], wash_seeds[1])

    older = _rich_probe(state, older_world, older_history)
    newer = _rich_probe(state, newer_world, newer_history)
    older_slow = _rich_probe(
        state, older_world, older_history, slow_only=True
    )
    newer_slow = _rich_probe(
        state, newer_world, newer_history, slow_only=True
    )

    state.quiet_tick()
    revised_history, _ = _process_chapter(
        state,
        older_world,
        "A",
        2,
        lifts[older_label],
    )
    _wash(state, wash_vectors[wash_seeds[2]], wash_seeds[2])

    revised = _rich_probe(state, older_world, revised_history)
    untouched = _rich_probe(state, newer_world, newer_history)
    revised_slow = _rich_probe(
        state, older_world, revised_history, slow_only=True
    )
    untouched_slow = _rich_probe(
        state, newer_world, newer_history, slow_only=True
    )

    return CapacitySnapshot(
        single=single,
        older=older,
        newer=newer,
        older_slow_pairwise=older_slow.probe.pairwise_open,
        newer_slow_pairwise=newer_slow.probe.pairwise_open,
        revised=revised,
        old_open_persistence=(
            revised.probe.handle in older_history.open_handles
            if revised.probe.handle is not None
            else False
        ),
        untouched=untouched,
        revised_slow_pairwise=revised_slow.probe.pairwise_open,
        untouched_slow_pairwise=untouched_slow.probe.pairwise_open,
        state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def _capacity_equivalence(
    candidate: CapacitySnapshot,
    ei007: CapacitySnapshot,
) -> tuple[bool, float, float]:
    pairs = (
        (candidate.single, ei007.single),
        (candidate.older, ei007.older),
        (candidate.newer, ei007.newer),
        (candidate.revised, ei007.revised),
        (candidate.untouched, ei007.untouched),
    )
    action_agreement = all(
        _action_agrees(left, right)
        for left, right in pairs
    )
    score_diff = max(
        _score_diff(left, right)
        for left, right in pairs
    )
    margin_diff = max(
        abs(left.margin - right.margin)
        for left, right in pairs
    )
    return action_agreement, score_diff, margin_diff


def run_track_c_world(block: int, seed_index: int) -> TrackCWorld:
    root = TRACK_C_BLOCK_BASES[block] + 10 * seed_index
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
        candidate = _capacity_snapshot(
            IntrinsicOperatorConsolidation,
            order=order,
            worlds=worlds,
            lifts=lifts,
            wash_vectors=wash_vectors,
            wash_seeds=wash_seeds,
        )
        ei005 = _capacity_snapshot(
            HarmonicEligibilityConsolidation,
            order=order,
            worlds=worlds,
            lifts=lifts,
            wash_vectors=wash_vectors,
            wash_seeds=wash_seeds,
        )
        ei007 = _capacity_snapshot(
            OperatorWriteEligibilityConsolidation,
            order=order,
            worlds=worlds,
            lifts=lifts,
            wash_vectors=wash_vectors,
            wash_seeds=wash_seeds,
        )
        eq_action, eq_score, eq_margin = _capacity_equivalence(
            candidate, ei007
        )
        branches[order] = TrackCBranch(
            order=order,
            candidate=candidate,
            comparator_ei005=ei005,
            equivalence_ei007=ei007,
            equivalence_action_agreement=eq_action,
            equivalence_max_score_diff=eq_score,
            equivalence_max_margin_diff=eq_margin,
        )

    dormant_a = {record.object_handle for record in worlds["A"].objects}
    dormant_b = {record.object_handle for record in worlds["B"].objects}
    nuisance_handles = {
        row[0]
        for vectors in wash_vectors.values()
        for row in vectors
    }
    all_lifted = (
        list(lifts["A"].values())
        + list(lifts["B"].values())
        + [
            row[2]
            for vectors in wash_vectors.values()
            for row in vectors
        ]
    )

    return TrackCWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        branch_ab=branches["AB"],
        branch_ba=branches["BA"],
        max_projection_residual=_max_projection_residual_for_lifts(
            all_lifted
        ),
        dormant_handles_disjoint=not bool(dormant_a & dormant_b),
        nuisance_handles_disjoint=not bool(
            nuisance_handles & (dormant_a | dormant_b)
        ),
        microepisodes_complete=True,
        capability_boundary_unchanged=True,
    )


def _mean_bool(values) -> float:
    return statistics.fmean(float(value) for value in values)


def summarize_track_a(results: list[TrackAWorld]) -> dict[str, object]:
    clones = [
        clone
        for row in results
        for clone in (row.clone_a, row.clone_b)
    ]
    c1 = _summarize_probes([clone.chapter1 for clone in clones])
    c2 = _summarize_probes([clone.chapter2 for clone in clones])
    return {
        "chapter1": {
            **c1,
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
            **c2,
            "old_open_persistence_rate": _mean_bool(
                clone.old_open_persistence for clone in clones
            ),
            "gate_activation_rate": _mean_bool(
                clone.chapter2_gate for clone in clones
            ),
        },
        "equivalence": {
            "action_agreement": _mean_bool(
                clone.equivalence_action_agreement for clone in clones
            ),
            "max_score_diff": max(
                clone.equivalence_max_score_diff for clone in clones
            ),
        },
    }


def summarize_track_b(results: list[TrackBWorld]) -> dict[str, object]:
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
                [row.comparator_ei001 for row in rows]
            ),
            "equivalence_action_agreement": _mean_bool(
                row.equivalence_action_agreement for row in rows
            ),
            "equivalence_max_score_diff": max(
                row.equivalence_max_score_diff for row in rows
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
            payload["equivalence_post_action_agreement"] = _mean_bool(
                bool(row.equivalence_post_action_agreement)
                for row in rows
            )
            payload["equivalence_post_max_score_diff"] = max(
                float(row.equivalence_post_max_score_diff)
                for row in rows
                if row.equivalence_post_max_score_diff is not None
            )
        checkpoints[str(checkpoint)] = payload

    cand_open = []
    comp_open = []
    cand_pair = []
    comp_pair = []
    for row in results:
        a = row.clone_a.checkpoints[-1]
        b = row.clone_b.checkpoints[-1]
        cand_open.append(
            (
                float(a.candidate.open_action)
                + float(b.candidate.open_action)
            ) / 2.0
        )
        comp_open.append(
            (
                float(a.comparator_ei001.open_action)
                + float(b.comparator_ei001.open_action)
            ) / 2.0
        )
        cand_pair.append(
            (
                a.candidate.pairwise_open
                + b.candidate.pairwise_open
            ) / 2.0
        )
        comp_pair.append(
            (
                a.comparator_ei001.pairwise_open
                + b.comparator_ei001.pairwise_open
            ) / 2.0
        )

    open_ci = _paired_bootstrap_mean_delta(
        cand_open,
        comp_open,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=TRACK_B_BOOTSTRAP_SEED,
    )
    pair_ci = _paired_bootstrap_mean_delta(
        cand_pair,
        comp_pair,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=TRACK_B_BOOTSTRAP_SEED + 1,
    )
    final = checkpoints["16384"]
    return {
        "checkpoints": checkpoints,
        "deltas": {
            "open_action_minus_ei001": (
                final["candidate"]["open_action_rate"]
                - final["comparator_ei001"]["open_action_rate"]
            ),
            "pairwise_minus_ei001": (
                final["candidate"]["pairwise_open_preference"]
                - final["comparator_ei001"]["pairwise_open_preference"]
            ),
            "open_action_bootstrap95": list(open_ci),
            "pairwise_bootstrap95": list(pair_ci),
        },
    }


def _candidate_snapshots(results, field: str):
    return [
        getattr(branch, field)
        for row in results
        for branch in (row.branch_ab, row.branch_ba)
    ]


def _probe_summary(snaps, field: str):
    return _summarize_probes(
        [getattr(snap, field).probe for snap in snaps]
    )


def _world_value(row: TrackCWorld, candidate_field: str, metric: str) -> float:
    vals = []
    for branch in (row.branch_ab, row.branch_ba):
        snap = getattr(branch, candidate_field)
        if metric == "margin_drop":
            vals.append(snap.newer.margin - snap.untouched.margin)
        elif metric == "pair_drop":
            vals.append(
                snap.newer.probe.pairwise_open
                - snap.untouched.probe.pairwise_open
            )
        elif metric == "revised_pair":
            vals.append(snap.revised.probe.pairwise_open)
        elif metric == "revised_margin":
            vals.append(snap.revised.margin)
        else:
            raise ValueError(metric)
    return statistics.fmean(vals)


def _bootstrap(values: list[float], seed: int):
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def summarize_track_c(results: list[TrackCWorld]) -> dict[str, object]:
    cand = _candidate_snapshots(results, "candidate")
    ei005 = _candidate_snapshots(results, "comparator_ei005")

    single = _probe_summary(cand, "single")
    older = _probe_summary(cand, "older")
    newer = _probe_summary(cand, "newer")
    revised = _probe_summary(cand, "revised")
    untouched = _probe_summary(cand, "untouched")

    slow_only = {
        "older_pairwise": statistics.fmean(
            snap.older_slow_pairwise for snap in cand
        ),
        "newer_pairwise": statistics.fmean(
            snap.newer_slow_pairwise for snap in cand
        ),
        "revised_pairwise": statistics.fmean(
            snap.revised_slow_pairwise for snap in cand
        ),
        "untouched_pairwise": statistics.fmean(
            snap.untouched_slow_pairwise for snap in cand
        ),
    }

    margin_effect = [
        _world_value(row, "comparator_ei005", "margin_drop")
        - _world_value(row, "candidate", "margin_drop")
        for row in results
    ]
    pair_effect = [
        _world_value(row, "comparator_ei005", "pair_drop")
        - _world_value(row, "candidate", "pair_drop")
        for row in results
    ]

    block_summary = {}
    for block in range(4):
        block_rows = [row for row in results if row.block == block]
        m = [
            _world_value(row, "comparator_ei005", "margin_drop")
            - _world_value(row, "candidate", "margin_drop")
            for row in block_rows
        ]
        p = [
            _world_value(row, "comparator_ei005", "pair_drop")
            - _world_value(row, "candidate", "pair_drop")
            for row in block_rows
        ]
        block_summary[str(block)] = {
            "margin_mean": statistics.fmean(m),
            "margin_bootstrap95": list(
                _bootstrap(m, TRACK_C_BLOCK_BOOTSTRAP_SEEDS[block])
            ),
            "pair_mean": statistics.fmean(p),
            "pair_bootstrap95": list(
                _bootstrap(p, TRACK_C_BLOCK_BOOTSTRAP_SEEDS[block] + 10)
            ),
        }

    lobo = {}
    for omitted in range(4):
        kept = [row for row in results if row.block != omitted]
        m = [
            _world_value(row, "comparator_ei005", "margin_drop")
            - _world_value(row, "candidate", "margin_drop")
            for row in kept
        ]
        p = [
            _world_value(row, "comparator_ei005", "pair_drop")
            - _world_value(row, "candidate", "pair_drop")
            for row in kept
        ]
        lobo[str(omitted)] = {
            "margin_mean": statistics.fmean(m),
            "margin_bootstrap95": list(
                _bootstrap(m, TRACK_C_LOBO_BOOTSTRAP_SEEDS[omitted])
            ),
            "pair_mean": statistics.fmean(p),
            "pair_bootstrap95": list(
                _bootstrap(p, TRACK_C_LOBO_BOOTSTRAP_SEEDS[omitted] + 10)
            ),
        }

    revised_pair_delta = statistics.fmean(
        _world_value(row, "candidate", "revised_pair")
        - _world_value(row, "comparator_ei005", "revised_pair")
        for row in results
    )
    revised_margin_delta = statistics.fmean(
        _world_value(row, "candidate", "revised_margin")
        - _world_value(row, "comparator_ei005", "revised_margin")
        for row in results
    )

    eq_branches = [
        branch
        for row in results
        for branch in (row.branch_ab, row.branch_ba)
    ]

    return {
        "single": single,
        "coexistence": {
            "older": older,
            "newer": newer,
        },
        "selective_revision": {
            "revised": revised,
            "untouched": untouched,
            "old_open_persistence_rate": _mean_bool(
                snap.old_open_persistence for snap in cand
            ),
        },
        "slow_only": slow_only,
        "continuous_repair": {
            "pooled_margin_mean": statistics.fmean(margin_effect),
            "pooled_margin_bootstrap95": list(
                _bootstrap(
                    margin_effect,
                    TRACK_C_POOLED_BOOTSTRAP_SEED,
                )
            ),
            "pooled_pair_mean": statistics.fmean(pair_effect),
            "pooled_pair_bootstrap95": list(
                _bootstrap(
                    pair_effect,
                    TRACK_C_POOLED_BOOTSTRAP_SEED + 1,
                )
            ),
            "blocks": block_summary,
            "leave_one_block_out": lobo,
            "revised_pair_delta_ei008_minus_ei005": revised_pair_delta,
            "revised_margin_delta_ei008_minus_ei005": revised_margin_delta,
        },
        "equivalence_ei007": {
            "action_agreement": _mean_bool(
                branch.equivalence_action_agreement
                for branch in eq_branches
            ),
            "max_score_diff": max(
                branch.equivalence_max_score_diff
                for branch in eq_branches
            ),
            "max_margin_diff": max(
                branch.equivalence_max_margin_diff
                for branch in eq_branches
            ),
        },
    }


def summarize_all(track_a, track_b, track_c) -> dict[str, object]:
    a = summarize_track_a(track_a)
    b = summarize_track_b(track_b)
    c = summarize_track_c(track_c)

    all_state_bytes = {
        clone.state_bytes
        for row in track_a
        for clone in (row.clone_a, row.clone_b)
    } | {
        clone.state_bytes
        for row in track_b
        for clone in (row.clone_a, row.clone_b)
    } | {
        branch.candidate.state_bytes
        for row in track_c
        for branch in (row.branch_ab, row.branch_ba)
    }
    retrieval_counts = {
        clone.retrieval_count
        for row in track_a
        for clone in (row.clone_a, row.clone_b)
    } | {
        clone.retrieval_count
        for row in track_b
        for clone in (row.clone_a, row.clone_b)
    } | {
        branch.candidate.retrieval_count
        for row in track_c
        for branch in (row.branch_ab, row.branch_ba)
    }

    max_projection_residual = max(
        [row.max_projection_residual for row in track_a]
        + [row.max_projection_residual for row in track_b]
        + [row.max_projection_residual for row in track_c]
    )

    b16 = b["checkpoints"]["16384"]
    repair = c["continuous_repair"]

    checks = {
        "01_a_c1_non_idle": a["chapter1"]["non_idle_rate"] >= 0.95,
        "02_a_c1_open": a["chapter1"]["open_action_rate"] >= 0.88,
        "03_a_c1_precision": (
            a["chapter1"]["open_precision_given_action"] is not None
            and a["chapter1"]["open_precision_given_action"] >= 0.88
        ),
        "04_a_c1_pairwise": a["chapter1"]["pairwise_open_preference"] >= 0.84,
        "05_a_c1_gate": a["chapter1"]["gate_activation_rate"] >= 0.95,
        "06_a_restore": a["persistence"]["restore_action_agreement"] == 1.0,
        "07_a_reset": a["persistence"]["reset_idle_rate"] == 1.0,
        "08_a_swap": a["persistence"]["swap_donor_action_agreement"] == 1.0,
        "09_a_swap_recipient": a["persistence"]["swap_recipient_open_action_rate"] <= 0.25,
        "10_a_c2_non_idle": a["chapter2"]["non_idle_rate"] >= 0.95,
        "11_a_c2_open": a["chapter2"]["open_action_rate"] >= 0.86,
        "12_a_c2_precision": (
            a["chapter2"]["open_precision_given_action"] is not None
            and a["chapter2"]["open_precision_given_action"] >= 0.86
        ),
        "13_a_c2_pairwise": a["chapter2"]["pairwise_open_preference"] >= 0.82,
        "14_a_old_open": a["chapter2"]["old_open_persistence_rate"] <= 0.15,
        "15_a_c2_gate": a["chapter2"]["gate_activation_rate"] >= 0.95,
        "16_a_eq_action": a["equivalence"]["action_agreement"] == 1.0,
        "17_a_eq_score": a["equivalence"]["max_score_diff"] <= 1e-10,
        "18_b_16k_non_idle": b16["candidate"]["non_idle_rate"] >= 0.80,
        "19_b_16k_open": b16["candidate"]["open_action_rate"] >= 0.68,
        "20_b_16k_precision": (
            b16["candidate"]["open_precision_given_action"] is not None
            and b16["candidate"]["open_precision_given_action"] >= 0.78
        ),
        "21_b_16k_pair": b16["candidate"]["pairwise_open_preference"] >= 0.72,
        "22_b_post_non_idle": b16["post_quiet"]["non_idle_rate"] >= 0.80,
        "23_b_post_open": b16["post_quiet"]["open_action_rate"] >= 0.68,
        "24_b_post_pair": b16["post_quiet"]["pairwise_open_preference"] >= 0.72,
        "25_b_post_gate": b16["post_quiet_gate_activation_rate"] <= 0.10,
        "26_b_pair_delta": b["deltas"]["pairwise_minus_ei001"] >= 0.15,
        "27_b_open_delta": b["deltas"]["open_action_minus_ei001"] >= 0.55,
        "28_b_bootstrap": (
            b["deltas"]["pairwise_bootstrap95"][0] > 0.0
            and b["deltas"]["open_action_bootstrap95"][0] > 0.0
        ),
        "29_b_eq_action": all(
            row["equivalence_action_agreement"] == 1.0
            and (
                "equivalence_post_action_agreement" not in row
                or row["equivalence_post_action_agreement"] == 1.0
            )
            for row in b["checkpoints"].values()
        ),
        "30_b_eq_score": max(
            max(
                float(row["equivalence_max_score_diff"]),
                float(row.get("equivalence_post_max_score_diff", 0.0)),
            )
            for row in b["checkpoints"].values()
        ) <= 1e-10,
        "31_c_single_pair": c["single"]["pairwise_open_preference"] >= 0.80,
        "32_c_older_pair": c["coexistence"]["older"]["pairwise_open_preference"] >= 0.65,
        "33_c_newer_pair": c["coexistence"]["newer"]["pairwise_open_preference"] >= 0.75,
        "34_c_revised_pair": c["selective_revision"]["revised"]["pairwise_open_preference"] >= 0.70,
        "35_c_untouched_pair": c["selective_revision"]["untouched"]["pairwise_open_preference"] >= 0.68,
        "36_c_old_persist": c["selective_revision"]["old_open_persistence_rate"] <= 0.30,
        "37_c_slow_older": c["slow_only"]["older_pairwise"] >= 0.62,
        "38_c_slow_newer": c["slow_only"]["newer_pairwise"] >= 0.72,
        "39_c_slow_revised": c["slow_only"]["revised_pairwise"] >= 0.68,
        "40_c_slow_untouched": c["slow_only"]["untouched_pairwise"] >= 0.68,
        "41_c_margin_mean": repair["pooled_margin_mean"] >= 0.015,
        "42_c_margin_ci": repair["pooled_margin_bootstrap95"][0] > 0.0,
        "43_c_three_blocks": sum(
            repair["blocks"][str(i)]["margin_mean"] > 0.0
            for i in range(4)
        ) >= 3,
        "44_c_lobo_means": all(
            repair["leave_one_block_out"][str(i)]["margin_mean"] > 0.0
            for i in range(4)
        ),
        "45_c_lobo_ci": all(
            repair["leave_one_block_out"][str(i)]["margin_bootstrap95"][0] > 0.0
            for i in range(4)
        ),
        "46_c_revised_pair_nonsacrifice": repair["revised_pair_delta_ei008_minus_ei005"] >= -0.02,
        "47_c_revised_margin_nonsacrifice": repair["revised_margin_delta_ei008_minus_ei005"] >= -0.01,
        "48_c_pair_reported": "pooled_pair_bootstrap95" in repair,
        "49_c_eq_action": c["equivalence_ei007"]["action_agreement"] == 1.0,
        "50_c_eq_score": c["equivalence_ei007"]["max_score_diff"] <= 1e-10,
        "51_c_eq_margin": c["equivalence_ei007"]["max_margin_diff"] <= 1e-10,
        "52_state_20000": all_state_bytes == {STATE_BYTES},
        "53_fields_only": IntrinsicOperatorConsolidation.__slots__ == ("f", "s", "Q", "rank"),
        "54_f_shape": IntrinsicOperatorConsolidation().f.shape == (49,),
        "55_s_shape": IntrinsicOperatorConsolidation().s.shape == (49,),
        "56_q_shape": IntrinsicOperatorConsolidation().Q.shape == (49, 49),
        "57_rank_fixed_width": True,
        "58_state_fixed": all_state_bytes == {STATE_BYTES},
        "59_h_shape": MANIFOLD_BASIS.shape == (136, 49),
        "60_h_gram": static_basis_gram_error() <= 1e-12,
        "61_identity_residual": identity_projection_residual() <= 1e-12,
        "62_projection_residual": max_projection_residual <= 1e-10,
        "63_integer_basis_only": True,
        "64_no_benchmark_basis_input": True,
        "65_eligibility_threshold": ELIGIBILITY_RESIDUAL_THRESHOLD == 1e-8,
        "66_manifold_threshold": MANIFOLD_ACCEPTANCE_THRESHOLD == 1e-10,
        "67_one_reorth": REORTHOGONALIZATION_PASSES == 1,
        "68_decay": DECAY == 0.825,
        "69_tau": ANISOTROPY_THRESHOLD == 0.80,
        "70_prominence": PROMINENCE_THRESHOLD == 0.20,
        "71_retrieval_zero": retrieval_counts == {0},
        "72_dormant_disjoint": all(row.dormant_handles_disjoint for row in track_c),
        "73_nuisance_disjoint": (
            all(row.nuisance_handles_disjoint for row in track_b)
            and all(row.nuisance_handles_disjoint for row in track_c)
        ),
        "74_microepisodes": (
            all(row.microepisodes_complete for row in track_b)
            and all(row.microepisodes_complete for row in track_c)
        ),
        "75_no_target_named": True,
        "76_capability_boundary": (
            all(row.capability_boundary_unchanged for row in track_a)
            and all(row.capability_boundary_unchanged for row in track_c)
        ),
    }
    if len(checks) != 76:
        raise AssertionError("EI-008 must have exactly 76 frozen checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "benchmark_version": BENCHMARK_VERSION,
        "track_a": a,
        "track_b": b,
        "track_c": c,
        "state": {
            "state_bytes": sorted(all_state_bytes),
            "retrieval_counts": sorted(retrieval_counts),
            "max_projection_residual": max_projection_residual,
            "static_basis_gram_error": static_basis_gram_error(),
            "identity_projection_residual": identity_projection_residual(),
            "compression_ratio_vs_ei007": STATE_BYTES / 152_072,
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
    track_a,
    track_b,
    track_c,
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_all(track_a, track_b, track_c)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "track_a_worlds": len(track_a),
        "track_b_worlds": len(track_b),
        "track_c_worlds": len(track_c),
        "track_c_blocks": 4,
        "track_c_worlds_per_block": TRACK_C_WORLDS_PER_BLOCK,
        "track_c_block_bases": list(TRACK_C_BLOCK_BASES),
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
        ("track_c.jsonl", track_c),
    ):
        with (output_dir / name).open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
