"""Exploratory first-return mediation probe after EI-BASIN-002.

Spent roots only. This is deliberately not a confirmatory experiment.
It reuses the frozen EI-BASIN-002 intervention geometry, then holds the
first future replay owner fixed across UP/DOWN before returning control to
ordinary FULL dynamics.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import math
from pathlib import Path
import statistics

import numpy as np

from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_basin002 import (
    DELTA,
    D_NORM_MIN,
    HORIZON,
    _apply_s_only,
    _owner_for_handle,
    _slow_owner_geometry,
)
from .ei_choice002 import BLOCK_BASES as SPENT_BLOCK_BASES
from .ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

WORLDS_PER_BLOCK = 32
FUTURE_ENVIRONMENTS = 4
SPENT_FUTURE_NAMESPACES = (970_000, 980_000, 990_000, 1_000_000)


@dataclass(frozen=True, slots=True)
class Rollout:
    owners: tuple[int | None, ...]
    first_owner: int | None
    selected_occupancy: int
    tail_selected_occupancy: int
    capture_from_t0: int
    tail_capture_from_t1: int
    step1_same: bool
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class MediationEnvironment:
    environment: int
    base_first_owner: int | None
    competitor_owner: int
    uncontrolled_up: Rollout
    uncontrolled_down: Rollout
    base_owner_up: Rollout
    base_owner_down: Rollout
    selected_owner_up: Rollout
    selected_owner_down: Rollout
    competitor_owner_up: Rollout
    competitor_owner_down: Rollout


@dataclass(frozen=True, slots=True)
class MediationWorld:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    eligible: bool
    d_norm: float
    base_gap: float | None
    up_gap: float | None
    down_gap: float | None
    environments: tuple[MediationEnvironment, ...]
    candidate_state_bytes: int
    retrieval_count: int
    only_s: bool
    post_replay_q_clear: bool
    post_replay_rank_clear: bool


def _future_seeds(root: int, environment: int) -> tuple[int, ...]:
    namespace = SPENT_FUTURE_NAMESPACES[environment]
    return tuple(
        root + namespace + step
        for step in range(HORIZON + 1)
    )


def _capture(owners: list[int | None], selected_owner: int, start: int) -> int:
    value = 0
    for owner in owners[start:]:
        if owner == selected_owner:
            value += 1
        else:
            break
    return value


def _rollout(
    payload: bytes,
    life,
    selected_owner: int,
    delta_s: np.ndarray,
    seeds: tuple[int, ...],
    vectors: dict[int, tuple[np.ndarray, ...]],
    *,
    forced_first_owner: int | None = None,
) -> Rollout:
    state, _ = _apply_s_only(payload, delta_s)
    _cached_wash(state, vectors[seeds[0]], seeds[0])

    owners: list[int | None] = []
    for step in range(HORIZON):
        if step == 0 and forced_first_owner is not None:
            owner = forced_first_owner
        else:
            decision = state.decide(life["pool"])
            owner = _owner_for_handle(life, decision.object_handle)
        owners.append(owner)

        if owner is not None:
            _cached_chapter(
                state,
                life["worlds"][owner],
                life["coords"][owner],
                quiet=True,
            )

        wash_seed = seeds[step + 1]
        _cached_wash(state, vectors[wash_seed], wash_seed)

    return Rollout(
        owners=tuple(owners),
        first_owner=owners[0],
        selected_occupancy=sum(owner == selected_owner for owner in owners),
        tail_selected_occupancy=sum(owner == selected_owner for owner in owners[1:]),
        capture_from_t0=_capture(owners, selected_owner, 0),
        tail_capture_from_t1=_capture(owners, selected_owner, 1),
        step1_same=(owners[1] == selected_owner),
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def run_world(block: int, seed_index: int) -> MediationWorld:
    root = SPENT_BLOCK_BASES[block] + 1_000 * seed_index
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_choice_payload = real.serialize()

    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    if selected_owner is None:
        return MediationWorld(
            block, seed_index, root, None, False, 0.0,
            None, None, None, (), len(real.serialize()), real.retrieval_count,
            True, True, True,
        )

    replay = IntrinsicOperatorConsolidation.restore(pre_choice_payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_replay_payload = replay.serialize()
    base_gap, _, other_handle, d, _ = _slow_owner_geometry(
        replay, life, selected_owner
    )
    d_norm = float(np.linalg.norm(d))
    if d_norm < D_NORM_MIN:
        return MediationWorld(
            block, seed_index, root, selected_owner, False, d_norm,
            base_gap, None, None, (), len(replay.serialize()), replay.retrieval_count,
            True, not np.any(replay.Q), replay.rank == 0,
        )

    intervention = DELTA * d / float(d @ d)
    zero = np.zeros_like(intervention)
    up_state, up_only_s = _apply_s_only(post_replay_payload, intervention)
    down_state, down_only_s = _apply_s_only(post_replay_payload, -intervention)
    up_gap = _slow_owner_geometry(up_state, life, selected_owner)[0]
    down_gap = _slow_owner_geometry(down_state, life, selected_owner)[0]
    competitor_owner = life["owner"][other_handle]

    environments = []
    for environment in range(FUTURE_ENVIRONMENTS):
        seeds = _future_seeds(root, environment)
        vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}

        base = _rollout(
            post_replay_payload, life, selected_owner, zero, seeds, vectors
        )
        uncontrolled_up = _rollout(
            post_replay_payload, life, selected_owner, intervention, seeds, vectors
        )
        uncontrolled_down = _rollout(
            post_replay_payload, life, selected_owner, -intervention, seeds, vectors
        )
        if base.first_owner is None:
            # Rare IDLE first decisions cannot define an owner-matched replay.
            continue

        def controlled(delta_s: np.ndarray, owner: int) -> Rollout:
            return _rollout(
                post_replay_payload,
                life,
                selected_owner,
                delta_s,
                seeds,
                vectors,
                forced_first_owner=owner,
            )

        environments.append(
            MediationEnvironment(
                environment=environment,
                base_first_owner=base.first_owner,
                competitor_owner=competitor_owner,
                uncontrolled_up=uncontrolled_up,
                uncontrolled_down=uncontrolled_down,
                base_owner_up=controlled(intervention, base.first_owner),
                base_owner_down=controlled(-intervention, base.first_owner),
                selected_owner_up=controlled(intervention, selected_owner),
                selected_owner_down=controlled(-intervention, selected_owner),
                competitor_owner_up=controlled(intervention, competitor_owner),
                competitor_owner_down=controlled(-intervention, competitor_owner),
            )
        )

    return MediationWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        eligible=True,
        d_norm=d_norm,
        base_gap=base_gap,
        up_gap=up_gap,
        down_gap=down_gap,
        environments=tuple(environments),
        candidate_state_bytes=len(replay.serialize()),
        retrieval_count=replay.retrieval_count,
        only_s=up_only_s and down_only_s,
        post_replay_q_clear=not np.any(replay.Q),
        post_replay_rank_clear=replay.rank == 0,
    )


def _mean(values) -> float:
    xs = list(values)
    return statistics.fmean(xs) if xs else 0.0


def _contrast(env: MediationEnvironment, prefix: str, metric: str) -> float:
    up = getattr(env, f"{prefix}_up")
    down = getattr(env, f"{prefix}_down")
    return float(getattr(up, metric) - getattr(down, metric))


def summarize(rows: list[MediationWorld]) -> dict[str, object]:
    eligible = [r for r in rows if r.eligible and r.environments]

    metrics = (
        "capture_from_t0",
        "selected_occupancy",
        "tail_capture_from_t1",
        "tail_selected_occupancy",
    )
    prefixes = ("uncontrolled", "base_owner", "selected_owner", "competitor_owner")
    effects = {
        prefix: {
            metric: _mean(
                _contrast(env, prefix, metric)
                for row in eligible
                for env in row.environments
            )
            for metric in metrics
        }
        for prefix in prefixes
    }

    uncontrolled_tail = effects["uncontrolled"]["tail_selected_occupancy"]
    base_tail = effects["base_owner"]["tail_selected_occupancy"]
    mediation_fraction = (
        1.0 - base_tail / uncontrolled_tail
        if abs(uncontrolled_tail) > 1e-15
        else math.nan
    )

    by_block = {}
    for block in range(4):
        local = [r for r in eligible if r.block == block]
        by_block[str(block)] = {
            "eligible_worlds": len(local),
            "uncontrolled_occupancy_effect": _mean(
                _contrast(env, "uncontrolled", "selected_occupancy")
                for row in local for env in row.environments
            ),
            "base_owner_tail_occupancy_effect": _mean(
                _contrast(env, "base_owner", "tail_selected_occupancy")
                for row in local for env in row.environments
            ),
        }

    by_environment = {}
    for e in range(FUTURE_ENVIRONMENTS):
        envs = [
            env
            for row in eligible
            for env in row.environments
            if env.environment == e
        ]
        by_environment[str(e)] = {
            "n": len(envs),
            "uncontrolled_occupancy_effect": _mean(
                _contrast(env, "uncontrolled", "selected_occupancy") for env in envs
            ),
            "base_owner_tail_occupancy_effect": _mean(
                _contrast(env, "base_owner", "tail_selected_occupancy") for env in envs
            ),
        }

    integrity = {
        "all_state_bytes_20000": all(
            rollout.final_state_bytes == STATE_BYTES
            for row in eligible for env in row.environments
            for rollout in (
                env.uncontrolled_up, env.uncontrolled_down,
                env.base_owner_up, env.base_owner_down,
                env.selected_owner_up, env.selected_owner_down,
                env.competitor_owner_up, env.competitor_owner_down,
            )
        ),
        "all_retrieval_zero": all(
            rollout.retrieval_count == 0
            for row in eligible for env in row.environments
            for rollout in (
                env.uncontrolled_up, env.uncontrolled_down,
                env.base_owner_up, env.base_owner_down,
                env.selected_owner_up, env.selected_owner_down,
                env.competitor_owner_up, env.competitor_owner_down,
            )
        ),
        "all_only_s": all(row.only_s for row in eligible),
        "all_post_replay_q_clear": all(row.post_replay_q_clear for row in eligible),
        "all_post_replay_rank_clear": all(row.post_replay_rank_clear for row in eligible),
        "forced_base_first_exact": all(
            env.base_owner_up.first_owner == env.base_first_owner
            and env.base_owner_down.first_owner == env.base_first_owner
            for row in eligible for env in row.environments
        ),
        "forced_selected_first_exact": all(
            env.selected_owner_up.first_owner == row.selected_owner
            and env.selected_owner_down.first_owner == row.selected_owner
            for row in eligible for env in row.environments
        ),
        "forced_competitor_first_exact": all(
            env.competitor_owner_up.first_owner == env.competitor_owner
            and env.competitor_owner_down.first_owner == env.competitor_owner
            for row in eligible for env in row.environments
        ),
    }

    return {
        "status": "EXPLORATORY_SPENT_ROOTS_ONLY",
        "population": {
            "worlds": len(rows),
            "eligible_worlds": len(eligible),
            "environment_branches": sum(len(r.environments) for r in eligible),
        },
        "geometry": {
            "mean_gap_separation": _mean(
                float(r.up_gap) - float(r.down_gap) for r in eligible
            ),
            "mean_d_norm": _mean(r.d_norm for r in eligible),
        },
        "effects": effects,
        "first_return_mediation": {
            "metric": "tail_selected_occupancy",
            "uncontrolled_tail_effect": uncontrolled_tail,
            "base_first_owner_matched_tail_effect": base_tail,
            "fraction_removed": mediation_fraction,
        },
        "by_block": by_block,
        "by_environment": by_environment,
        "integrity": integrity,
    }


def write(output: Path, rows: list[MediationWorld]) -> dict[str, object]:
    output.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows)
    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output / "rows.jsonl").open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return summary
