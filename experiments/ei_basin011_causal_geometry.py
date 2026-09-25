#!/usr/bin/env python3
"""EI-BASIN-011 paired causal q50-geometry intervention runner."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics
import time

import numpy as np

import ei_basin010_probability_validation as e10
import ei_basin009_incremental_validity as e9
import ei_basin008_naturalistic_prospective as e8
import ei_basin007_exogenous_memory_transfer as e7
import ei_basin006_isotropic_transfer as e6
import ei_basin005_controlled_observability as e5
import ei_basin004_context_observability as e4
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION = "EI-BASIN-011-causal-geometry-v1"

BLOCK_BASES = (1_000_355_163, 1_010_735_035, 1_020_230_311, 1_030_134_796)
WORLDS_PER_BLOCK = 32

PAIR_COUNT = 4
DISCOVERY_HORIZON = 16
DISCOVERY_NAMESPACE = 1_671_201_681

ALPHA = 0.25
MIN_RELATIVE_Q50_GAP = 0.05

FUTURE_ENVIRONMENTS = 16
FUTURE_HORIZON = 4
FUTURE_NAMESPACE = 1_775_829_398

PRIMARY_MIN_STATES = 48
PRIMARY_MIN_PER_BLOCK = 10
PRIMARY_PERMUTATIONS = 100_000
PRIMARY_PERMUTATION_SEED = 3_682_077_540

EVENT_TOL = 1e-12


def _discovery_seed(root: int, pair: int, branch: int, step: int) -> int:
    return root + DISCOVERY_NAMESPACE + pair * 100 + branch * 40 + step


def _future_seed(root: int, environment: int, step: int) -> int:
    return root + FUTURE_NAMESPACE + environment * 20 + step


def _with_discovery_namespace(root: int):
    old = e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE = DISCOVERY_NAMESPACE
    try:
        return e9._selected_candidate(root)
    finally:
        e9.DISCOVERY_NAMESPACE = old


def _canonical_ray_rows(fast, s_old, s_new, life):
    basis, _, _ = e9.e6.observability._canonical_basis(life)
    rows = []
    for axis, vector in enumerate(basis):
        for sign in (+1, -1):
            direction = sign * vector
            rho = e9.e6.observability._first_ray_exposure(
                fast, s_old, s_new, direction, life
            )
            rows.append({
                "axis": axis,
                "sign": sign,
                "direction": direction,
                "rho": float(rho),
            })
    return rows


def _q50_from_rows(rows):
    finite = [row["rho"] for row in rows if math.isfinite(row["rho"])]
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite, dtype=float), 0.5))


def _q50_at(fast, s_old, s_new, life):
    return _q50_from_rows(
        _canonical_ray_rows(fast, s_old, s_new, life)
    )


def _construct_intervention(root: int, state):
    life = state["life"]
    selected = state["selected"]
    old = state["old"]
    new = state["new"]
    fast0 = selected["fast_mid"].copy()

    owner0 = e9.e6.observability._decision_pair(
        fast0, old.s, new.s, life
    )
    if owner0[0] != owner0[1]:
        raise AssertionError("baseline candidate is not dormant")

    rows = _canonical_ray_rows(fast0, old.s, new.s, life)
    q0 = _q50_from_rows(rows)
    if not (math.isfinite(q0) and q0 > EVENT_TOL):
        raise AssertionError("baseline q50 is not positive finite")

    obs = e9._observability(root, state)
    q0_frozen = float(obs["primary_X_q50"])
    if abs(q0 - q0_frozen) > 1e-10 * max(1.0, abs(q0)):
        raise AssertionError("baseline q50 recomputation mismatch")

    finite_rows = [row for row in rows if math.isfinite(row["rho"])]
    chosen = min(
        finite_rows,
        key=lambda row: (
            abs(row["rho"] - q0),
            row["axis"],
            0 if row["sign"] == +1 else 1,
        ),
    )
    direction = np.asarray(chosen["direction"], dtype=float)
    direction_norm = float(np.linalg.norm(direction))
    if abs(direction_norm - 1.0) > 1e-10:
        raise AssertionError("chosen intervention ray is not unit norm")

    delta = ALPHA * q0
    fast_plus = fast0 + delta * direction
    fast_minus = fast0 - delta * direction

    displacement_plus = float(np.linalg.norm(fast_plus - fast0))
    displacement_minus = float(np.linalg.norm(fast_minus - fast0))
    if abs(displacement_plus - displacement_minus) > 1e-10:
        raise AssertionError("symmetric intervention norm mismatch")
    if abs(displacement_plus - delta) > 1e-10 * max(1.0, delta):
        raise AssertionError("intervention dose mismatch")

    owner_plus = e9.e6.observability._decision_pair(
        fast_plus, old.s, new.s, life
    )
    owner_minus = e9.e6.observability._decision_pair(
        fast_minus, old.s, new.s, life
    )

    if owner_plus != owner0 or owner_minus != owner0:
        return None, {
            "reason": "intervention_owner_changed",
            "owner0": list(owner0),
            "owner_plus": list(owner_plus),
            "owner_minus": list(owner_minus),
            "q0": q0,
            "delta": delta,
        }

    q_plus = _q50_at(fast_plus, old.s, new.s, life)
    q_minus = _q50_at(fast_minus, old.s, new.s, life)

    if not (math.isfinite(q_plus) and math.isfinite(q_minus)):
        return None, {
            "reason": "intervention_q50_nonfinite",
            "q0": q0,
            "q_plus": q_plus,
            "q_minus": q_minus,
            "delta": delta,
        }

    if q_plus < q_minus:
        low_fast, high_fast = fast_plus, fast_minus
        q_low, q_high = q_plus, q_minus
        low_endpoint, high_endpoint = "plus", "minus"
    else:
        low_fast, high_fast = fast_minus, fast_plus
        q_low, q_high = q_minus, q_plus
        low_endpoint, high_endpoint = "minus", "plus"

    if not (q_low < q0 < q_high):
        return None, {
            "reason": "intervention_not_bracketing",
            "q0": q0,
            "q_plus": q_plus,
            "q_minus": q_minus,
            "q_low": q_low,
            "q_high": q_high,
            "delta": delta,
        }

    relative_gap = (q_high - q_low) / q0
    if relative_gap < MIN_RELATIVE_Q50_GAP:
        return None, {
            "reason": "intervention_gap_too_small",
            "q0": q0,
            "q_low": q_low,
            "q_high": q_high,
            "relative_gap": relative_gap,
            "delta": delta,
        }

    # Slow states must be untouched by intervention construction.
    old_check = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new_check = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    if not np.array_equal(old.s, old_check.s):
        raise AssertionError("old slow state changed during intervention")
    if not np.array_equal(new.s, new_check.s):
        raise AssertionError("new slow state changed during intervention")

    return {
        "fast0": fast0,
        "owner0": owner0,
        "q0": q0,
        "ray_axis": chosen["axis"],
        "ray_sign": chosen["sign"],
        "ray_rho": chosen["rho"],
        "delta": delta,
        "direction_norm": direction_norm,
        "displacement_plus": displacement_plus,
        "displacement_minus": displacement_minus,
        "q_plus": q_plus,
        "q_minus": q_minus,
        "q_low": q_low,
        "q_high": q_high,
        "relative_gap": relative_gap,
        "low_endpoint": low_endpoint,
        "high_endpoint": high_endpoint,
        "low_fast": low_fast,
        "high_fast": high_fast,
    }, None


def _future_rollout(root: int, environment: int, state, fast_start):
    life = state["life"]
    selected = state["selected"]

    old = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f = np.asarray(fast_start, dtype=float).copy()
    new.f = np.asarray(fast_start, dtype=float).copy()

    baseline_old = e9._owner(old, life)
    baseline_new = e9._owner(new, life)
    if baseline_old != baseline_new:
        raise AssertionError("intervention arm baseline is not dormant")

    for step in range(FUTURE_HORIZON):
        seed = _future_seed(root, environment, step)
        vectors = _cached_wash_vectors(seed)

        for branch in (old, new):
            slow_before = branch.s.copy()
            _cached_wash(branch, vectors, seed)
            if not np.array_equal(branch.s, slow_before):
                raise AssertionError("future wash changed slow state")

        old_owner = e9._owner(old, life)
        new_owner = e9._owner(new, life)
        if old_owner != new_owner:
            return {
                "reexpressed": True,
                "first_divergence_step": step,
                "owners": [old_owner, new_owner],
            }

        if old_owner is not None:
            _cached_chapter(
                old,
                life["worlds"][old_owner],
                life["coords"][old_owner],
                quiet=True,
            )
            _cached_chapter(
                new,
                life["worlds"][new_owner],
                life["coords"][new_owner],
                quiet=True,
            )

    return {
        "reexpressed": False,
        "first_divergence_step": None,
        "owners": None,
    }


def _paired_future_outcome(root: int, state, intervention):
    low_rows = []
    high_rows = []

    for environment in range(FUTURE_ENVIRONMENTS):
        low = _future_rollout(
            root,
            environment,
            state,
            intervention["low_fast"],
        )
        high = _future_rollout(
            root,
            environment,
            state,
            intervention["high_fast"],
        )
        low_rows.append(low)
        high_rows.append(high)

    low_count = sum(row["reexpressed"] for row in low_rows)
    high_count = sum(row["reexpressed"] for row in high_rows)

    low_steps = [
        row["first_divergence_step"]
        for row in low_rows
        if row["reexpressed"]
    ]
    high_steps = [
        row["first_divergence_step"]
        for row in high_rows
        if row["reexpressed"]
    ]

    low_only = sum(
        low["reexpressed"] and not high["reexpressed"]
        for low, high in zip(low_rows, high_rows)
    )
    high_only = sum(
        high["reexpressed"] and not low["reexpressed"]
        for low, high in zip(low_rows, high_rows)
    )

    return {
        "low_count": low_count,
        "high_count": high_count,
        "rate_low": low_count / FUTURE_ENVIRONMENTS,
        "rate_high": high_count / FUTURE_ENVIRONMENTS,
        "delta": (low_count - high_count) / FUTURE_ENVIRONMENTS,
        "low_only_environment_count": low_only,
        "high_only_environment_count": high_only,
        "low_mean_first_divergence_step": (
            statistics.fmean(low_steps) if low_steps else None
        ),
        "high_mean_first_divergence_step": (
            statistics.fmean(high_steps) if high_steps else None
        ),
        "low_rollouts": low_rows,
        "high_rollouts": high_rows,
    }


def _run_world(job):
    block, seed_index = job
    root = BLOCK_BASES[block] + 1000 * seed_index

    state, failure = _with_discovery_namespace(root)
    if state is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "natural_state_found": False,
            "causal_state": None,
            "primary_exclusion_reason": failure["reason"],
        }

    obs = e9._observability(root, state)
    selected = state["selected"]

    natural = {
        "pair_index": selected["pair_index"],
        "discovery_step": selected["step"],
        "owner_divergent_steps_before_selection": selected[
            "owner_divergent_steps"
        ],
        "slow_separation": selected["slow_separation"],
        "shared_owner": selected["shared_owner"],
        "primary_X_q50": obs["primary_X_q50"],
        "primary_eligible": obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "natural_state_found": True,
            "natural_state": natural,
            "causal_state": None,
            "primary_exclusion_reason": "insufficient_finite_probe_rays",
        }

    intervention, failure = _construct_intervention(root, state)
    if intervention is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "natural_state_found": True,
            "natural_state": natural,
            "causal_state": None,
            "primary_exclusion_reason": failure["reason"],
            "intervention_failure": failure,
        }

    # Arm labels are now fixed entirely from pre-outcome geometry.
    intervention_public = {
        key: value
        for key, value in intervention.items()
        if key not in ("fast0", "low_fast", "high_fast")
    }

    future = _paired_future_outcome(root, state, intervention)

    causal = {
        **natural,
        "intervention": intervention_public,
        "rate_low": future["rate_low"],
        "rate_high": future["rate_high"],
        "primary_delta": future["delta"],
        "low_count": future["low_count"],
        "high_count": future["high_count"],
        "low_only_environment_count": future[
            "low_only_environment_count"
        ],
        "high_only_environment_count": future[
            "high_only_environment_count"
        ],
        "low_mean_first_divergence_step": future[
            "low_mean_first_divergence_step"
        ],
        "high_mean_first_divergence_step": future[
            "high_mean_first_divergence_step"
        ],
        "low_rollouts": future["low_rollouts"],
        "high_rollouts": future["high_rollouts"],
    }

    return {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "natural_state_found": True,
        "natural_state": natural,
        "causal_state": causal,
        "primary_exclusion_reason": None,
    }


def _sign_flip(deltas):
    deltas = np.asarray(deltas, dtype=float)
    observed = float(np.mean(deltas))
    rng = np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme = 0

    remaining = PRIMARY_PERMUTATIONS
    chunk = 10_000
    while remaining:
        n = min(chunk, remaining)
        signs = rng.integers(
            0, 2, size=(n, len(deltas)), dtype=np.int8
        )
        signs = 2.0 * signs - 1.0
        means = np.mean(signs * deltas, axis=1)
        extreme += int(np.sum(means >= observed))
        remaining -= n

    return {
        "mean_delta": observed,
        "permutations": PRIMARY_PERMUTATIONS,
        "extreme_count": extreme,
        "p_one_sided": (1 + extreme) / (1 + PRIMARY_PERMUTATIONS),
    }


def _prior_roots():
    # e9._prior_roots() already covers the chain through EI-BASIN-008.
    roots = e9._prior_roots()
    for base in e9.BLOCK_BASES:
        for index in range(e9.WORLDS_PER_BLOCK):
            roots.add(base + 1000 * index)
    for base in e10.BLOCK_BASES:
        for index in range(e10.WORLDS_PER_BLOCK):
            roots.add(base + 1000 * index)
    return roots


def _seed_integrity():
    fresh = {
        base + 1000 * index
        for base in BLOCK_BASES
        for index in range(WORLDS_PER_BLOCK)
    }
    if fresh & _prior_roots():
        raise AssertionError("fresh roots overlap prior roots")

    discovery = {
        _discovery_seed(root, pair, branch, step)
        for root in fresh
        for pair in range(PAIR_COUNT)
        for branch in range(2)
        for step in range(DISCOVERY_HORIZON)
    }
    future = {
        _future_seed(root, environment, step)
        for root in fresh
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(FUTURE_HORIZON)
    }

    if len(discovery) != len(fresh) * PAIR_COUNT * 2 * DISCOVERY_HORIZON:
        raise AssertionError("fresh discovery seed collision")
    if len(future) != len(fresh) * FUTURE_ENVIRONMENTS * FUTURE_HORIZON:
        raise AssertionError("fresh future seed collision")
    if discovery & future:
        raise AssertionError("fresh discovery/future overlap")

    prior_spaces = []

    # EI-BASIN-010
    roots = {
        base + 1000 * i
        for base in e10.BLOCK_BASES
        for i in range(e10.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        root + e10.DISCOVERY_NAMESPACE + p * 100 + b * 40 + t
        for root in roots
        for p in range(e10.PAIR_COUNT)
        for b in range(2)
        for t in range(e10.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        root + e10.FUTURE_NAMESPACE + env * 20 + t
        for root in roots
        for env in range(e10.FUTURE_ENVIRONMENTS)
        for t in range(e10.FUTURE_HORIZON)
    })

    # EI-BASIN-009
    roots = {
        base + 1000 * i
        for base in e9.BLOCK_BASES
        for i in range(e9.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        root + e9.DISCOVERY_NAMESPACE + p * 100 + b * 40 + t
        for root in roots
        for p in range(e9.PAIR_COUNT)
        for b in range(2)
        for t in range(e9.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        root + e9.FUTURE_NAMESPACE + env * 20 + t
        for root in roots
        for env in range(e9.FUTURE_ENVIRONMENTS)
        for t in range(e9.FUTURE_HORIZON)
    })

    # EI-BASIN-008
    roots = {
        base + 1000 * i
        for base in e8.BLOCK_BASES
        for i in range(e8.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        root + e8.DISCOVERY_NAMESPACE + p * 100 + b * 40 + t
        for root in roots
        for p in range(e8.PAIR_COUNT)
        for b in range(2)
        for t in range(e8.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        root + e8.FUTURE_NAMESPACE + env * 20 + t
        for root in roots
        for env in range(e8.FUTURE_ENVIRONMENTS)
        for t in range(e8.FUTURE_HORIZON)
    })

    # EI-BASIN-007
    roots = {
        base + 1000 * i
        for base in e7.BLOCK_BASES
        for i in range(e7.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        e7._conditioning_seed(root, j)
        for root in roots
        for j in range(e7.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e7._pulse_seed(root, j)
        for root in roots
        for j in range(e7.PULSES_PER_STATE)
    })

    # EI-BASIN-006
    roots = {
        base + 1000 * i
        for base in e6.BLOCK_BASES
        for i in range(e6.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        e6._conditioning_seed(root, j)
        for root in roots
        for j in range(e6.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e6._pulse_seed(root, j)
        for root in roots
        for j in range(e6.PULSES_PER_STATE)
    })

    # EI-BASIN-005
    roots = {
        base + 1000 * i
        for base in e5.BLOCK_BASES
        for i in range(e5.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        e5._conditioning_seed(root, j)
        for root in roots
        for j in range(e5.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e5._probe_seed(root, j)
        for root in roots
        for j in range(e5.PROBES_PER_STATE)
    })

    # EI-BASIN-004
    roots = {
        base + 1000 * i
        for base in e4.BLOCK_BASES
        for i in range(e4.WORLDS_PER_BLOCK)
    }
    prior_spaces.append({
        seed
        for root in roots
        for env in range(e4.NATURAL_ENVIRONMENTS)
        for seed in e4._natural_seeds(root, env)
    })
    prior_spaces.append({
        e4._probe_seed(root, env, step, probe)
        for root in roots
        for env in range(e4.NATURAL_ENVIRONMENTS)
        for step in range(e4.HORIZON - 1)
        for probe in range(e4.PROBES_PER_STATE)
    })

    for prior in prior_spaces:
        if discovery & prior or future & prior:
            raise AssertionError(
                "EI-BASIN-011 seed overlap with prior spent namespace"
            )

    return {
        "fresh_root_count": len(fresh),
        "fresh_roots_disjoint_prior": True,
        "discovery_seed_count": len(discovery),
        "future_seed_count": len(future),
        "discovery_future_disjoint": True,
        "fresh_seeds_disjoint_checked_prior": True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows, elapsed, hashes):
    causal = [
        row for row in rows
        if row.get("causal_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    block_counts = {
        block: sum(row["block"] == block for row in causal)
        for block in range(4)
    }
    population_gate = (
        len(causal) >= PRIMARY_MIN_STATES
        and all(
            block_counts[block] >= PRIMARY_MIN_PER_BLOCK
            for block in range(4)
        )
    )

    if population_gate:
        deltas = [
            row["causal_state"]["primary_delta"]
            for row in causal
        ]
        primary = _sign_flip(deltas)
        status = (
            "SUPPORT"
            if (
                primary["mean_delta"] > 0.0
                and primary["p_one_sided"] <= 0.05
            )
            else "NO-SUPPORT"
        )
    else:
        primary = None
        status = "INCONCLUSIVE"

    exclusions = {}
    natural_count = 0
    rates_low = []
    rates_high = []
    gaps = []
    q_low = []
    q0 = []
    q_high = []
    delta_signs = {"positive": 0, "zero": 0, "negative": 0}
    low_only_total = 0
    high_only_total = 0
    plus_low = 0
    minus_low = 0

    for row in rows:
        if row.get("natural_state_found"):
            natural_count += 1

        reason = row.get("primary_exclusion_reason")
        if reason is not None:
            exclusions[reason] = exclusions.get(reason, 0) + 1

        state = row.get("causal_state")
        if state is None:
            continue

        rates_low.append(state["rate_low"])
        rates_high.append(state["rate_high"])
        delta = state["primary_delta"]
        if delta > 0:
            delta_signs["positive"] += 1
        elif delta < 0:
            delta_signs["negative"] += 1
        else:
            delta_signs["zero"] += 1

        intervention = state["intervention"]
        gaps.append(intervention["relative_gap"])
        q_low.append(intervention["q_low"])
        q0.append(intervention["q0"])
        q_high.append(intervention["q_high"])
        low_only_total += state["low_only_environment_count"]
        high_only_total += state["high_only_environment_count"]
        if intervention["low_endpoint"] == "plus":
            plus_low += 1
        else:
            minus_low += 1

    secondary = {}
    if causal:
        secondary = {
            "rate_low_mean": float(np.mean(rates_low)),
            "rate_high_mean": float(np.mean(rates_high)),
            "rate_low_median": float(np.median(rates_low)),
            "rate_high_median": float(np.median(rates_high)),
            "delta_sign_counts": delta_signs,
            "relative_q50_gap_summary": {
                "min": float(np.min(gaps)),
                "median": float(np.median(gaps)),
                "mean": float(np.mean(gaps)),
                "max": float(np.max(gaps)),
            },
            "q50_summary": {
                "low_mean": float(np.mean(q_low)),
                "baseline_mean": float(np.mean(q0)),
                "high_mean": float(np.mean(q_high)),
                "low_median": float(np.median(q_low)),
                "baseline_median": float(np.median(q0)),
                "high_median": float(np.median(q_high)),
            },
            "environment_discordance": {
                "low_only_total": low_only_total,
                "high_only_total": high_only_total,
            },
            "low_endpoint_counts": {
                "plus": plus_low,
                "minus": minus_low,
            },
        }

    return {
        "status": status,
        "preregistration": PREREGISTRATION,
        "interpretation_guard": (
            "Paired causal shared-fast-context geometry intervention only; "
            "prior basin statuses remain unchanged."
        ),
        "contract_hashes": hashes,
        "elapsed_seconds": elapsed,
        "population": {
            "fresh_worlds": len(rows),
            "natural_dormant_states_found": natural_count,
            "causal_states": len(causal),
            "causal_by_block": block_counts,
            "population_gate_pass": population_gate,
            "primary_exclusion_counts": exclusions,
            "natural_occurrence_rate": natural_count / len(rows),
            "causal_yield_rate": len(causal) / len(rows),
        },
        "primary": primary,
        "secondary": secondary,
        "seed_integrity": _seed_integrity(),
        "frozen_parameters": {
            "block_bases": list(BLOCK_BASES),
            "worlds_per_block": WORLDS_PER_BLOCK,
            "pair_count": PAIR_COUNT,
            "discovery_horizon": DISCOVERY_HORIZON,
            "discovery_namespace": DISCOVERY_NAMESPACE,
            "alpha": ALPHA,
            "min_relative_q50_gap": MIN_RELATIVE_Q50_GAP,
            "future_environments": FUTURE_ENVIRONMENTS,
            "future_horizon": FUTURE_HORIZON,
            "future_namespace": FUTURE_NAMESPACE,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_per_block": PRIMARY_MIN_PER_BLOCK,
            "primary_permutations": PRIMARY_PERMUTATIONS,
            "primary_permutation_seed": PRIMARY_PERMUTATION_SEED,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--smoke-root", type=int)
    args = parser.parse_args()

    if args.smoke_root is not None:
        state, failure = _with_discovery_namespace(args.smoke_root)
        if state is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)

        obs = e9._observability(args.smoke_root, state)
        if not obs["primary_eligible"]:
            print(json.dumps(
                {"reason": "insufficient_finite_probe_rays"},
                indent=2,
            ))
            raise SystemExit(1)

        intervention, failure = _construct_intervention(
            args.smoke_root, state
        )
        if intervention is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)

        future = _paired_future_outcome(
            args.smoke_root, state, intervention
        )

        public = {
            key: value
            for key, value in intervention.items()
            if key not in ("fast0", "low_fast", "high_fast")
        }
        print(json.dumps({
            "root": args.smoke_root,
            "discovery_step": state["selected"]["step"],
            "slow_separation": state["selected"]["slow_separation"],
            "intervention": public,
            "rate_low": future["rate_low"],
            "rate_high": future["rate_high"],
            "delta": future["delta"],
            "low_only_environment_count": future[
                "low_only_environment_count"
            ],
            "high_only_environment_count": future[
                "high_only_environment_count"
            ],
        }, indent=2, sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity = _seed_integrity()
    hashes = {
        "probe_contract_sha256": _sha256(
            "docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md"
        ),
        "preregister_sha256": _sha256(
            "docs/experiments/EI-BASIN-011-causal-geometry-preregister-v1.md"
        ),
    }

    jobs = [
        (block, index)
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(_run_world, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows, elapsed, hashes)
    summary["seed_integrity"] = integrity

    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (args.output / "rows.jsonl").open(
        "w", encoding="utf-8"
    ) as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
