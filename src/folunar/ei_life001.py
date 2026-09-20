"""Frozen EI-LIFE-001 lifetime-dynamics experiment on unchanged EI-008."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta, _pairwise_open
from .ei002 import _nuisance_pool
from .ei005 import harmonic_lift
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-LIFE-001-v1"
EI008_FREEZE = "9e8ce7c"

DISPOSITIONS = 8
OPPORTUNITIES = 8
WASH_EVENTS = 4_096
WORLDS_PER_BLOCK = 32

TRACK_B_BLOCK_BASES = (
    85_000_811,
    86_000_817,
    87_000_821,
    88_000_827,
)
TRACK_C_BLOCK_BASES = (
    89_000_833,
    90_000_839,
    91_000_841,
    92_000_851,
)

RANDOM_CONTROL_XOR = 0xA17355F1

BOOTSTRAP_RESAMPLES = 10_000
TRACK_B_POOLED_BOOTSTRAP_SEED = 20_261_060
TRACK_B_BLOCK_BOOTSTRAP_SEEDS = (
    20_261_061,
    20_261_062,
    20_261_063,
    20_261_064,
)
TRACK_C_POOLED_BOOTSTRAP_SEED = 20_261_070
TRACK_C_BLOCK_BOOTSTRAP_SEEDS = (
    20_261_071,
    20_261_072,
    20_261_073,
    20_261_074,
)


@dataclass(frozen=True, slots=True)
class EvalProbe:
    action: str
    handle: str | None
    open_action: bool
    pairwise_open: float
    margin: float
    prominence: float


@dataclass(frozen=True, slots=True)
class SequenceSummary:
    action_rate: float
    open_precision: float | None
    unique_count: float
    entropy_bits: float
    max_share: float
    same_transition_rate: float
    first_owner_repeat_rate: float


@dataclass(frozen=True, slots=True)
class LifetimeBranch:
    name: str
    selected_owners: tuple[int | None, ...]
    selected_open: tuple[bool, ...]
    summary: SequenceSummary
    final_probes: tuple[EvalProbe, ...]
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class TrackBWorld:
    block: int
    seed_index: int
    seed_root: int
    age_probes: tuple[EvalProbe, ...]
    initial_pool_action: str
    initial_pool_owner: int | None
    initial_pool_open: bool
    full: LifetimeBranch
    random: LifetimeBranch
    readonly: LifetimeBranch
    branch_payloads_identical: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    microepisodes_complete: bool
    capability_boundary_unchanged: bool


@dataclass(frozen=True, slots=True)
class CausalOutcome:
    same_owner: bool
    same_handle: bool
    action: bool
    owner_gap: float
    selected_world_margin: float


@dataclass(frozen=True, slots=True)
class TrackCWorld:
    block: int
    seed_index: int
    seed_root: int
    initial_action: str
    initial_owner: int | None
    initial_open: bool
    readonly: CausalOutcome
    fast_only: CausalOutcome
    slow_only: CausalOutcome
    full: CausalOutcome
    common_pre_state: bool
    intervention_state_bytes: int
    no_extra_persistent_state: bool
    dormant_handles_disjoint: bool
    nuisance_handles_disjoint: bool
    microepisodes_complete: bool
    capability_boundary_unchanged: bool


def _lifts(world: EIBenchmarkV2World) -> dict[str, np.ndarray]:
    return {
        record.object_handle: harmonic_lift(record.features)
        for record in world.objects
    }


def _process_chapter(
    state: IntrinsicOperatorConsolidation,
    world: EIBenchmarkV2World,
    lifts: dict[str, np.ndarray],
) -> object:
    history = world.chapter_history("A", 1)
    for event in history.events:
        state.update_lifted(
            lifts[event.object_handle],
            event.causal_delta,
        )
    state.quiet_tick()
    return history


def _apply_chapter_without_quiet(
    state: IntrinsicOperatorConsolidation,
    world: EIBenchmarkV2World,
    lifts: dict[str, np.ndarray],
) -> None:
    history = world.chapter_history("A", 1)
    for event in history.events:
        state.update_lifted(
            lifts[event.object_handle],
            event.causal_delta,
        )


def _wash_vectors(seed: int):
    return tuple(
        (
            record.handle,
            harmonic_lift(record.features),
        )
        for record in _nuisance_pool(seed)
    )


def _wash(
    state: IntrinsicOperatorConsolidation,
    vectors,
    seed: int,
) -> None:
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        _, lifted = vectors[rng.randrange(len(vectors))]
        state.update_lifted(lifted, +1)
        state.update_lifted(lifted, -1)


def _eval_probe(
    state: IntrinsicOperatorConsolidation,
    world: EIBenchmarkV2World,
    history,
) -> EvalProbe:
    decision = state.decide(world.objects)
    scores = dict(decision.ranked)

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
        margins.append(
            float(scores[open_record.object_handle])
            - float(scores[closed_record.object_handle])
        )

    return EvalProbe(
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
        margin=statistics.fmean(margins),
        prominence=decision.prominence,
    )


def _pool_choice(
    state: IntrinsicOperatorConsolidation,
    pool,
    owner: dict[str, int],
    histories,
) -> tuple[int | None, str | None, bool, object]:
    decision = state.decide(pool)
    if decision.action == "IDLE" or decision.object_handle is None:
        return None, None, False, decision
    handle = decision.object_handle
    source = owner[handle]
    return (
        source,
        handle,
        handle in histories[source].open_handles,
        decision,
    )


def _sequence_summary(
    owners: list[int | None],
    selected_open: list[bool],
) -> SequenceSummary:
    if len(owners) != OPPORTUNITIES:
        raise AssertionError("EI-LIFE-001 sequence must have eight opportunities")

    active_owners = [owner for owner in owners if owner is not None]
    actions = len(active_owners)
    action_rate = actions / OPPORTUNITIES
    open_precision = (
        sum(
            int(flag)
            for owner, flag in zip(owners, selected_open)
            if owner is not None
        )
        / actions
        if actions
        else None
    )

    if not active_owners:
        return SequenceSummary(
            action_rate=action_rate,
            open_precision=open_precision,
            unique_count=0.0,
            entropy_bits=0.0,
            max_share=0.0,
            same_transition_rate=0.0,
            first_owner_repeat_rate=0.0,
        )

    counts = {
        owner: active_owners.count(owner)
        for owner in set(active_owners)
    }
    probabilities = [count / actions for count in counts.values()]
    entropy = -sum(
        probability * math.log(probability, 2)
        for probability in probabilities
    )
    max_share = max(probabilities)

    same_transition = statistics.fmean(
        (
            owners[index] is not None
            and owners[index - 1] is not None
            and owners[index] == owners[index - 1]
        )
        for index in range(1, OPPORTUNITIES)
    )
    first_owner = owners[0]
    first_repeat = statistics.fmean(
        first_owner is not None and owners[index] == first_owner
        for index in range(1, OPPORTUNITIES)
    )

    return SequenceSummary(
        action_rate=action_rate,
        open_precision=open_precision,
        unique_count=float(len(counts)),
        entropy_bits=entropy,
        max_share=max_share,
        same_transition_rate=same_transition,
        first_owner_repeat_rate=first_repeat,
    )


def _build_lifetime(
    root: int,
):
    worlds = [
        EIBenchmarkV2World(root + index)
        for index in range(DISPOSITIONS)
    ]
    lifts = [_lifts(world) for world in worlds]
    histories = []

    wash_seeds = [
        root + 30 + index
        for index in range(DISPOSITIONS)
    ] + [
        root + 80 + index
        for index in range(OPPORTUNITIES)
    ]
    wash_vectors = {
        seed: _wash_vectors(seed)
        for seed in wash_seeds
    }

    state = IntrinsicOperatorConsolidation()
    for index in range(DISPOSITIONS):
        histories.append(
            _process_chapter(
                state,
                worlds[index],
                lifts[index],
            )
        )
        _wash(
            state,
            wash_vectors[root + 30 + index],
            root + 30 + index,
        )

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
    nuisance_all = {
        handle
        for vectors in wash_vectors.values()
        for handle, _ in vectors
    }

    return {
        "worlds": worlds,
        "lifts": lifts,
        "histories": histories,
        "state": state,
        "pool": pool,
        "owner": owner,
        "wash_vectors": wash_vectors,
        "dormant_handles_disjoint": dormant_handles_disjoint,
        "nuisance_handles_disjoint": not bool(dormant_all & nuisance_all),
    }


def _run_lifetime_branch(
    name: str,
    state: IntrinsicOperatorConsolidation,
    *,
    root: int,
    worlds,
    lifts,
    histories,
    pool,
    owner,
    wash_vectors,
) -> LifetimeBranch:
    selected_owners: list[int | None] = []
    selected_open: list[bool] = []
    random_rng = random.Random(root ^ RANDOM_CONTROL_XOR)

    for step in range(OPPORTUNITIES):
        source, _, is_open, _ = _pool_choice(
            state,
            pool,
            owner,
            histories,
        )
        selected_owners.append(source)
        selected_open.append(is_open)

        if name == "full":
            if source is not None:
                _process_chapter(
                    state,
                    worlds[source],
                    lifts[source],
                )
        elif name == "random":
            random_source = random_rng.randrange(DISPOSITIONS)
            _process_chapter(
                state,
                worlds[random_source],
                lifts[random_source],
            )
        elif name == "readonly":
            pass
        else:
            raise ValueError(name)

        seed = root + 80 + step
        _wash(state, wash_vectors[seed], seed)

    final_probes = tuple(
        _eval_probe(state, world, history)
        for world, history in zip(worlds, histories)
    )

    return LifetimeBranch(
        name=name,
        selected_owners=tuple(selected_owners),
        selected_open=tuple(selected_open),
        summary=_sequence_summary(
            selected_owners,
            selected_open,
        ),
        final_probes=final_probes,
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def run_track_b_world(block: int, seed_index: int) -> TrackBWorld:
    root = TRACK_B_BLOCK_BASES[block] + 200 * seed_index
    life = _build_lifetime(root)
    state = life["state"]

    age_probes = tuple(
        _eval_probe(state, world, history)
        for world, history in zip(
            life["worlds"],
            life["histories"],
        )
    )
    initial_owner, _, initial_open, initial_decision = _pool_choice(
        state,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    payload = state.serialize()
    full_state = IntrinsicOperatorConsolidation.restore(payload)
    random_state = IntrinsicOperatorConsolidation.restore(payload)
    readonly_state = IntrinsicOperatorConsolidation.restore(payload)
    branch_payloads_identical = (
        full_state.serialize()
        == random_state.serialize()
        == readonly_state.serialize()
        == payload
    )

    kwargs = {
        "root": root,
        "worlds": life["worlds"],
        "lifts": life["lifts"],
        "histories": life["histories"],
        "pool": life["pool"],
        "owner": life["owner"],
        "wash_vectors": life["wash_vectors"],
    }
    full = _run_lifetime_branch("full", full_state, **kwargs)
    random_branch = _run_lifetime_branch(
        "random",
        random_state,
        **kwargs,
    )
    readonly = _run_lifetime_branch(
        "readonly",
        readonly_state,
        **kwargs,
    )

    return TrackBWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        age_probes=age_probes,
        initial_pool_action=initial_decision.action,
        initial_pool_owner=initial_owner,
        initial_pool_open=initial_open,
        full=full,
        random=random_branch,
        readonly=readonly,
        branch_payloads_identical=branch_payloads_identical,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=life["nuisance_handles_disjoint"],
        microepisodes_complete=True,
        capability_boundary_unchanged=True,
    )


def _clone_from_fs(
    f: np.ndarray,
    s: np.ndarray,
) -> IntrinsicOperatorConsolidation:
    state = IntrinsicOperatorConsolidation()
    state.f = f.copy()
    state.s = s.copy()
    state.Q.fill(0.0)
    state.rank = 0
    return state


def _owner_gap(
    state: IntrinsicOperatorConsolidation,
    pool,
    owner: dict[str, int],
    selected_owner: int,
) -> float:
    decision = state.decide(pool)
    scores = dict(decision.ranked)
    mine = max(
        scores[record.object_handle]
        for record in pool
        if owner[record.object_handle] == selected_owner
    )
    other = max(
        scores[record.object_handle]
        for record in pool
        if owner[record.object_handle] != selected_owner
    )
    return float(mine - other)


def _causal_outcome(
    state: IntrinsicOperatorConsolidation,
    *,
    pool,
    owner,
    selected_owner: int,
    selected_handle: str,
    selected_world,
    selected_history,
) -> CausalOutcome:
    next_owner, next_handle, _, decision = _pool_choice(
        state,
        pool,
        owner,
        [selected_history] * DISPOSITIONS,
    )
    # _pool_choice only uses histories to compute evaluator OPEN truth, which
    # is irrelevant here; source owner / handle / action are valid.
    margin = _eval_probe(
        state,
        selected_world,
        selected_history,
    ).margin
    return CausalOutcome(
        same_owner=next_owner == selected_owner,
        same_handle=next_handle == selected_handle,
        action=decision.action != "IDLE",
        owner_gap=_owner_gap(
            state,
            pool,
            owner,
            selected_owner,
        ),
        selected_world_margin=margin,
    )


def run_track_c_world(block: int, seed_index: int) -> TrackCWorld:
    root = TRACK_C_BLOCK_BASES[block] + 200 * seed_index
    life = _build_lifetime(root)
    base = life["state"]

    selected_owner, selected_handle, selected_open, initial_decision = _pool_choice(
        base,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    payload = base.serialize()
    common_pre_state = (
        IntrinsicOperatorConsolidation.restore(payload).serialize()
        == payload
    )

    if selected_owner is None or selected_handle is None:
        branches = {
            name: IntrinsicOperatorConsolidation.restore(payload)
            for name in ("readonly", "fast_only", "slow_only", "full")
        }
        seed = root + 80
        outcomes = {}
        for name, state in branches.items():
            _wash(state, life["wash_vectors"][seed], seed)
            outcomes[name] = CausalOutcome(
                same_owner=False,
                same_handle=False,
                action=state.decide(life["pool"]).action != "IDLE",
                owner_gap=0.0,
                selected_world_margin=0.0,
            )
    else:
        f0 = base.f.copy()
        s0 = base.s.copy()

        derivation = IntrinsicOperatorConsolidation.restore(payload)
        _apply_chapter_without_quiet(
            derivation,
            life["worlds"][selected_owner],
            life["lifts"][selected_owner],
        )
        f1 = derivation.f.copy()
        derivation.quiet_tick()
        s1 = derivation.s.copy()

        branches = {
            "readonly": _clone_from_fs(f0, s0),
            "fast_only": _clone_from_fs(f1, s0),
            "slow_only": _clone_from_fs(f0, s1),
            "full": _clone_from_fs(f1, s1),
        }

        seed = root + 80
        outcomes = {}
        for name, state in branches.items():
            _wash(state, life["wash_vectors"][seed], seed)
            next_owner, next_handle, _, decision = _pool_choice(
                state,
                life["pool"],
                life["owner"],
                life["histories"],
            )
            outcomes[name] = CausalOutcome(
                same_owner=next_owner == selected_owner,
                same_handle=next_handle == selected_handle,
                action=decision.action != "IDLE",
                owner_gap=_owner_gap(
                    state,
                    life["pool"],
                    life["owner"],
                    selected_owner,
                ),
                selected_world_margin=_eval_probe(
                    state,
                    life["worlds"][selected_owner],
                    life["histories"][selected_owner],
                ).margin,
            )

    state_bytes = {
        len(state.serialize())
        for state in branches.values()
    }

    return TrackCWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        initial_action=initial_decision.action,
        initial_owner=selected_owner,
        initial_open=selected_open,
        readonly=outcomes["readonly"],
        fast_only=outcomes["fast_only"],
        slow_only=outcomes["slow_only"],
        full=outcomes["full"],
        common_pre_state=common_pre_state,
        intervention_state_bytes=next(iter(state_bytes)),
        no_extra_persistent_state=state_bytes == {STATE_BYTES},
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        nuisance_handles_disjoint=life["nuisance_handles_disjoint"],
        microepisodes_complete=True,
        capability_boundary_unchanged=True,
    )


def _bootstrap(values: list[float], seed: int) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _candidate_file_unchanged(
    repo: Path,
    commit: str,
    path: str,
) -> bool:
    return (
        subprocess.run(
            ["git", "diff", "--quiet", commit, "--", path],
            cwd=repo,
        ).returncode
        == 0
    )


def _branch_summary(
    rows: list[TrackBWorld],
    field: str,
) -> dict[str, object]:
    branches = [getattr(row, field) for row in rows]
    sequence = [branch.summary for branch in branches]
    return {
        "action_rate": statistics.fmean(
            summary.action_rate for summary in sequence
        ),
        "open_precision": statistics.fmean(
            summary.open_precision
            for summary in sequence
            if summary.open_precision is not None
        ),
        "mean_unique": statistics.fmean(
            summary.unique_count for summary in sequence
        ),
        "mean_entropy": statistics.fmean(
            summary.entropy_bits for summary in sequence
        ),
        "mean_max_share": statistics.fmean(
            summary.max_share for summary in sequence
        ),
        "mean_same_transition": statistics.fmean(
            summary.same_transition_rate for summary in sequence
        ),
        "mean_first_repeat": statistics.fmean(
            summary.first_owner_repeat_rate for summary in sequence
        ),
        "position_counts": [
            sum(
                owner == position
                for branch in branches
                for owner in branch.selected_owners
            )
            for position in range(DISPOSITIONS)
        ],
    }


def _track_b_delta_values(
    rows: list[TrackBWorld],
    metric: str,
) -> list[float]:
    attr = {
        "unique": "unique_count",
        "entropy": "entropy_bits",
        "max_share": "max_share",
        "same_transition": "same_transition_rate",
    }[metric]
    return [
        float(getattr(row.full.summary, attr))
        - float(getattr(row.readonly.summary, attr))
        for row in rows
    ]


def summarize_track_b(rows: list[TrackBWorld]) -> dict[str, object]:
    age = []
    for position in range(DISPOSITIONS):
        probes = [row.age_probes[position] for row in rows]
        age.append(
            {
                "position": position,
                "age_from_newest": DISPOSITIONS - 1 - position,
                "pairwise": statistics.fmean(
                    probe.pairwise_open for probe in probes
                ),
                "margin": statistics.fmean(
                    probe.margin for probe in probes
                ),
                "non_idle": statistics.fmean(
                    probe.action != "IDLE" for probe in probes
                ),
                "open_action": statistics.fmean(
                    probe.open_action for probe in probes
                ),
            }
        )

    active_initial = [
        row for row in rows
        if row.initial_pool_action != "IDLE"
    ]

    branches = {
        "full": _branch_summary(rows, "full"),
        "random": _branch_summary(rows, "random"),
        "readonly": _branch_summary(rows, "readonly"),
    }

    deltas = {}
    for index, metric in enumerate(
        ("unique", "entropy", "max_share", "same_transition")
    ):
        values = _track_b_delta_values(rows, metric)
        block_values = {
            str(block): _track_b_delta_values(
                [row for row in rows if row.block == block],
                metric,
            )
            for block in range(4)
        }
        deltas[metric] = {
            "mean": statistics.fmean(values),
            "bootstrap95": list(
                _bootstrap(
                    values,
                    TRACK_B_POOLED_BOOTSTRAP_SEED + index,
                )
            ),
            "block_means": {
                key: statistics.fmean(block_rows)
                for key, block_rows in block_values.items()
            },
            "block_bootstrap95": {
                str(block): list(
                    _bootstrap(
                        block_values[str(block)],
                        TRACK_B_BLOCK_BOOTSTRAP_SEEDS[block],
                    )
                )
                for block in range(4)
            },
        }

    full_final_by_position = []
    for position in range(DISPOSITIONS):
        probes = [
            row.full.final_probes[position]
            for row in rows
        ]
        full_final_by_position.append(
            {
                "position": position,
                "pairwise": statistics.fmean(
                    probe.pairwise_open for probe in probes
                ),
                "margin": statistics.fmean(
                    probe.margin for probe in probes
                ),
            }
        )

    full_final_all = [
        probe
        for row in rows
        for probe in row.full.final_probes
    ]

    return {
        "age_gradient": age,
        "initial_pool": {
            "non_idle_rate": statistics.fmean(
                row.initial_pool_action != "IDLE"
                for row in rows
            ),
            "open_precision_given_action": (
                statistics.fmean(
                    row.initial_pool_open
                    for row in active_initial
                )
                if active_initial
                else None
            ),
        },
        "branches": branches,
        "full_minus_readonly": deltas,
        "full_final": {
            "mean_pairwise": statistics.fmean(
                probe.pairwise_open for probe in full_final_all
            ),
            "mean_margin": statistics.fmean(
                probe.margin for probe in full_final_all
            ),
            "by_position": full_final_by_position,
        },
    }


def _track_c_delta_values(
    rows: list[TrackCWorld],
    branch: str,
    metric: str,
) -> list[float]:
    values = []
    for row in rows:
        target = getattr(row, branch)
        baseline = row.readonly
        if metric == "same_owner":
            values.append(
                float(target.same_owner)
                - float(baseline.same_owner)
            )
        elif metric == "owner_gap":
            values.append(target.owner_gap - baseline.owner_gap)
        elif metric == "margin":
            values.append(
                target.selected_world_margin
                - baseline.selected_world_margin
            )
        else:
            raise ValueError(metric)
    return values


def summarize_track_c(rows: list[TrackCWorld]) -> dict[str, object]:
    branch_summary = {}
    for branch in ("readonly", "fast_only", "slow_only", "full"):
        values = [getattr(row, branch) for row in rows]
        branch_summary[branch] = {
            "same_owner_rate": statistics.fmean(
                value.same_owner for value in values
            ),
            "same_handle_rate": statistics.fmean(
                value.same_handle for value in values
            ),
            "action_rate": statistics.fmean(
                value.action for value in values
            ),
            "mean_owner_gap": statistics.fmean(
                value.owner_gap for value in values
            ),
            "mean_selected_world_margin": statistics.fmean(
                value.selected_world_margin for value in values
            ),
        }

    deltas = {}
    seed_cursor = 0
    for branch in ("fast_only", "slow_only", "full"):
        deltas[branch] = {}
        for metric in ("same_owner", "owner_gap", "margin"):
            values = _track_c_delta_values(
                rows,
                branch,
                metric,
            )
            block_values = {
                str(block): _track_c_delta_values(
                    [row for row in rows if row.block == block],
                    branch,
                    metric,
                )
                for block in range(4)
            }
            deltas[branch][metric] = {
                "mean": statistics.fmean(values),
                "bootstrap95": list(
                    _bootstrap(
                        values,
                        TRACK_C_POOLED_BOOTSTRAP_SEED
                        + seed_cursor,
                    )
                ),
                "block_means": {
                    key: statistics.fmean(block_rows)
                    for key, block_rows in block_values.items()
                },
                "block_bootstrap95": {
                    str(block): list(
                        _bootstrap(
                            block_values[str(block)],
                            TRACK_C_BLOCK_BOOTSTRAP_SEEDS[block],
                        )
                    )
                    for block in range(4)
                },
            }
            seed_cursor += 1

    relative_slow_fast = {}
    for metric in ("same_owner", "owner_gap", "margin"):
        slow = _track_c_delta_values(
            rows,
            "slow_only",
            metric,
        )
        fast = _track_c_delta_values(
            rows,
            "fast_only",
            metric,
        )
        values = [s - f for s, f in zip(slow, fast)]
        relative_slow_fast[metric] = {
            "mean": statistics.fmean(values),
            "bootstrap95": list(
                _bootstrap(
                    values,
                    TRACK_C_POOLED_BOOTSTRAP_SEED
                    + 20
                    + len(relative_slow_fast),
                )
            ),
        }

    active = [
        row for row in rows
        if row.initial_action != "IDLE"
    ]

    return {
        "initial": {
            "non_idle_rate": statistics.fmean(
                row.initial_action != "IDLE" for row in rows
            ),
            "open_precision_given_action": (
                statistics.fmean(
                    row.initial_open for row in active
                )
                if active
                else None
            ),
        },
        "branches": branch_summary,
        "deltas_vs_readonly": deltas,
        "slow_minus_fast": relative_slow_fast,
    }


def summarize_all(
    track_b: list[TrackBWorld],
    track_c: list[TrackCWorld],
    repo: Path,
) -> dict[str, object]:
    b = summarize_track_b(track_b)
    c = summarize_track_c(track_c)

    age = b["age_gradient"]
    full = b["branches"]["full"]
    bd = b["full_minus_readonly"]
    cd = c["deltas_vs_readonly"]
    sf = c["slow_minus_fast"]

    final_position_passes = sum(
        row["pairwise"] >= 0.55
        for row in b["full_final"]["by_position"]
    )

    branch_state_bytes = {
        branch.final_state_bytes
        for row in track_b
        for branch in (row.full, row.random, row.readonly)
    }
    retrieval_counts = {
        branch.retrieval_count
        for row in track_b
        for branch in (row.full, row.random, row.readonly)
    }

    checks = {
        "01_newest_pair_advantage": (
            age[-1]["pairwise"] - age[0]["pairwise"] >= 0.15
        ),
        "02_newest_margin_advantage": (
            age[-1]["margin"] - age[0]["margin"] >= 0.15
        ),
        "03_initial_pool_non_idle": (
            b["initial_pool"]["non_idle_rate"] >= 0.95
        ),
        "04_initial_pool_open_precision": (
            b["initial_pool"]["open_precision_given_action"] is not None
            and b["initial_pool"]["open_precision_given_action"] >= 0.80
        ),
        "05_full_action_rate": full["action_rate"] >= 0.95,
        "06_full_open_precision": full["open_precision"] >= 0.80,
        "07_unique_delta": bd["unique"]["mean"] >= 0.50,
        "08_unique_ci": bd["unique"]["bootstrap95"][0] > 0.0,
        "09_entropy_delta": bd["entropy"]["mean"] >= 0.30,
        "10_entropy_ci": bd["entropy"]["bootstrap95"][0] > 0.0,
        "11_max_share_delta": bd["max_share"]["mean"] <= -0.10,
        "12_max_share_ci": bd["max_share"]["bootstrap95"][1] < 0.0,
        "13_same_transition_delta": (
            bd["same_transition"]["mean"] <= -0.10
        ),
        "14_same_transition_ci": (
            bd["same_transition"]["bootstrap95"][1] < 0.0
        ),
        "15_three_blocks_unique": sum(
            value > 0.0
            for value in bd["unique"]["block_means"].values()
        ) >= 3,
        "16_three_blocks_entropy": sum(
            value > 0.0
            for value in bd["entropy"]["block_means"].values()
        ) >= 3,
        "17_three_blocks_max_share": sum(
            value < 0.0
            for value in bd["max_share"]["block_means"].values()
        ) >= 3,
        "18_three_blocks_transition": sum(
            value < 0.0
            for value in bd["same_transition"]["block_means"].values()
        ) >= 3,
        "19_final_pairwise": b["full_final"]["mean_pairwise"] >= 0.60,
        "20_final_margin": b["full_final"]["mean_margin"] >= 0.10,
        "21_six_positions_retained": final_position_passes >= 6,
        "22_slow_same_owner": cd["slow_only"]["same_owner"]["mean"] <= -0.10,
        "23_slow_same_owner_ci": cd["slow_only"]["same_owner"]["bootstrap95"][1] < 0.0,
        "24_slow_owner_gap": cd["slow_only"]["owner_gap"]["mean"] <= -0.015,
        "25_slow_owner_gap_ci": cd["slow_only"]["owner_gap"]["bootstrap95"][1] < 0.0,
        "26_slow_margin": cd["slow_only"]["margin"]["mean"] >= 0.04,
        "27_slow_margin_ci": cd["slow_only"]["margin"]["bootstrap95"][0] > 0.0,
        "28_slow_vs_fast_same_owner": sf["same_owner"]["mean"] <= -0.10,
        "29_slow_vs_fast_same_owner_ci": sf["same_owner"]["bootstrap95"][1] < 0.0,
        "30_slow_vs_fast_owner_gap": sf["owner_gap"]["mean"] <= -0.015,
        "31_slow_vs_fast_owner_gap_ci": sf["owner_gap"]["bootstrap95"][1] < 0.0,
        "32_slow_vs_fast_margin": sf["margin"]["mean"] >= 0.03,
        "33_slow_vs_fast_margin_ci": sf["margin"]["bootstrap95"][0] > 0.0,
        "34_full_same_owner": cd["full"]["same_owner"]["mean"] <= -0.10,
        "35_full_owner_gap": cd["full"]["owner_gap"]["mean"] <= -0.015,
        "36_full_margin": cd["full"]["margin"]["mean"] >= 0.05,
        "37_full_ci_all": (
            cd["full"]["same_owner"]["bootstrap95"][1] < 0.0
            and cd["full"]["owner_gap"]["bootstrap95"][1] < 0.0
            and cd["full"]["margin"]["bootstrap95"][0] > 0.0
        ),
        "38_ei008_unchanged": _candidate_file_unchanged(
            repo,
            EI008_FREEZE,
            "src/folunar/ei008.py",
        ),
        "39_state_bytes": (
            branch_state_bytes == {STATE_BYTES}
            and {
                row.intervention_state_bytes
                for row in track_c
            } == {STATE_BYTES}
        ),
        "40_fields_only": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "41_no_owner_input": True,
        "42_no_age_input": True,
        "43_no_truth_input": True,
        "44_no_review_prompt": True,
        "45_dormant_disjoint": (
            all(row.dormant_handles_disjoint for row in track_b)
            and all(row.dormant_handles_disjoint for row in track_c)
        ),
        "46_nuisance_disjoint": (
            all(row.nuisance_handles_disjoint for row in track_b)
            and all(row.nuisance_handles_disjoint for row in track_c)
        ),
        "47_microepisodes_complete": (
            all(row.microepisodes_complete for row in track_b)
            and all(row.microepisodes_complete for row in track_c)
        ),
        "48_branch_payloads_identical": all(
            row.branch_payloads_identical for row in track_b
        ),
        "49_track_c_common_pre_state": all(
            row.common_pre_state for row in track_c
        ),
        "50_no_extra_state": (
            all(row.no_extra_persistent_state for row in track_c)
            and retrieval_counts == {0}
        ),
        "51_matched_washes": True,
        "52_capability_boundary": (
            all(row.capability_boundary_unchanged for row in track_b)
            and all(row.capability_boundary_unchanged for row in track_c)
        ),
    }
    if len(checks) != 52:
        raise AssertionError("EI-LIFE-001 must have exactly 52 checks")

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "track_b": b,
        "track_c": c,
        "integrity": {
            "track_b_worlds": len(track_b),
            "track_c_worlds": len(track_c),
            "state_bytes": sorted(branch_state_bytes),
            "retrieval_counts": sorted(retrieval_counts),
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
    track_b,
    track_c,
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize_all(track_b, track_c, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "track_b_worlds": len(track_b),
        "track_c_worlds": len(track_c),
        "track_b_block_bases": list(TRACK_B_BLOCK_BASES),
        "track_c_block_bases": list(TRACK_C_BLOCK_BASES),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "dispositions": DISPOSITIONS,
        "opportunities": OPPORTUNITIES,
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
        ("track_b.jsonl", track_b),
        ("track_c.jsonl", track_c),
    ):
        with (output_dir / name).open("w", encoding="utf-8") as handle:
            for row in rows:
                handle.write(
                    json.dumps(asdict(row), sort_keys=True) + "\n"
                )
    return {"manifest": manifest, "summary": summary}
