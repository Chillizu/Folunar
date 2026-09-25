#!/usr/bin/env python3
"""EI-BASIN-009 prospective incremental q50 validity held-out runner."""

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

import ei_basin006_isotropic_transfer as e6
import ei_basin008_naturalistic_prospective as e8
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle
from folunar.ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION = "EI-BASIN-009-incremental-validity-v1"

BLOCK_BASES = (800_250_851, 810_805_894, 820_731_622, 830_836_757)
WORLDS_PER_BLOCK = 32

PAIR_COUNT = 4
DISCOVERY_HORIZON = 16
DISCOVERY_NAMESPACE = 2_825_788_589

FUTURE_ENVIRONMENTS = 16
FUTURE_HORIZON = 4
FUTURE_NAMESPACE = 2_913_635_368

PRIMARY_MIN_STATES = 80
PRIMARY_MIN_PER_BLOCK = 18
PRIMARY_PERMUTATIONS = 100_000
PRIMARY_PERMUTATION_SEED = 3_205_542_601

FINITE_RAY_FRACTION_MIN = 0.5
SLOW_TOL = 1e-12
RESIDUAL_NORM_TOL = 1e-10
EXPECTED_DESIGN_RANK = 7


def _discovery_seed(root: int, pair: int, branch: int, step: int) -> int:
    return root + DISCOVERY_NAMESPACE + pair * 100 + branch * 40 + step


def _future_seed(root: int, environment: int, step: int) -> int:
    return root + FUTURE_NAMESPACE + environment * 20 + step


def _owner(state, life):
    decision = state.decide(life["pool"])
    owner = _owner_for_handle(life, decision.object_handle)
    direct = e6.observability._decision_owner(state.f + state.s, life)
    if owner != direct:
        raise AssertionError("exact decision recomputation mismatch")
    return owner


def _pair_candidate(root: int, pair_index: int, life, payload: bytes):
    old = IntrinsicOperatorConsolidation.restore(payload)
    new = IntrinsicOperatorConsolidation.restore(payload)

    if old.serialize() != new.serialize():
        raise AssertionError("discovery pair payloads are not identical")
    if float(np.linalg.norm(new.s - old.s)) > 1e-15:
        raise AssertionError("discovery pair slow states differ initially")

    seen_owner_divergence = False
    owner_divergent_steps = 0
    owner_history = []

    for step in range(DISCOVERY_HORIZON):
        for branch, state in enumerate((old, new)):
            seed = _discovery_seed(root, pair_index, branch, step)
            before = state.s.copy()
            _cached_wash(state, _cached_wash_vectors(seed), seed)
            if not np.array_equal(state.s, before):
                raise AssertionError("discovery wash changed slow state")

        old_owner = _owner(old, life)
        new_owner = _owner(new, life)
        owner_history.append((old_owner, new_owner))

        if old_owner != new_owner:
            seen_owner_divergence = True
            owner_divergent_steps += 1

        if old_owner is not None:
            _cached_chapter(
                old,
                life["worlds"][old_owner],
                life["coords"][old_owner],
                quiet=True,
            )
        if new_owner is not None:
            _cached_chapter(
                new,
                life["worlds"][new_owner],
                life["coords"][new_owner],
                quiet=True,
            )

        slow_sep = float(np.linalg.norm(new.s - old.s))
        if not seen_owner_divergence or slow_sep <= SLOW_TOL:
            continue

        fast_mid = 0.5 * (old.f + new.f)
        shared = e6.observability._decision_pair(
            fast_mid, old.s, new.s, life
        )
        if shared[0] != shared[1]:
            continue

        if len(old.serialize()) != 20_000 or len(new.serialize()) != 20_000:
            raise AssertionError("candidate serialization guard failed")
        if old.retrieval_count != 0 or new.retrieval_count != 0:
            raise AssertionError("candidate retrieval guard failed")

        return {
            "pair_index": pair_index,
            "step": step,
            "slow_separation": slow_sep,
            "shared_owner": shared[0],
            "fast_mid": fast_mid.copy(),
            "old_payload": old.serialize(),
            "new_payload": new.serialize(),
            "owner_history": [list(x) for x in owner_history],
            "owner_divergent_steps": owner_divergent_steps,
        }

    return None


def _selected_candidate(root: int):
    life = _build_cached_lifetime(root)
    payload = life["state"].serialize()

    candidates = []
    for pair_index in range(PAIR_COUNT):
        candidate = _pair_candidate(root, pair_index, life, payload)
        if candidate is not None:
            candidates.append(candidate)

    if not candidates:
        return None, {"reason": "no_natural_dormant_state"}

    selected = min(
        candidates,
        key=lambda row: (row["step"], row["pair_index"]),
    )

    if not any(a != b for a, b in selected["owner_history"]):
        raise AssertionError("candidate lacks owner-divergent history")

    old = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f = selected["fast_mid"].copy()
    new.f = selected["fast_mid"].copy()

    if _owner(old, life) != _owner(new, life):
        raise AssertionError("selected candidate baseline is not dormant")

    return {
        "life": life,
        "initial_payload": payload,
        "selected": selected,
        "old": old,
        "new": new,
    }, None


def _observability(root: int, state):
    pseudo_pair = {
        "life": state["life"],
        "post_payload": state["initial_payload"],
        "base": {"root": root},
    }
    written = {"old": state["old"], "new": state["new"]}
    dormant = {"fast": state["selected"]["fast_mid"]}
    return e6._transfer_observability_profile(
        pseudo_pair, written, dormant
    )


def _future_rollout(root: int, environment: int, state):
    life = state["life"]
    selected = state["selected"]

    old = IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new = IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f = selected["fast_mid"].copy()
    new.f = selected["fast_mid"].copy()

    if _owner(old, life) != _owner(new, life):
        raise AssertionError("future baseline is not dormant")

    for step in range(FUTURE_HORIZON):
        seed = _future_seed(root, environment, step)
        vectors = _cached_wash_vectors(seed)

        for branch in (old, new):
            before = branch.s.copy()
            _cached_wash(branch, vectors, seed)
            if not np.array_equal(branch.s, before):
                raise AssertionError("future wash changed slow state")

        old_owner = _owner(old, life)
        new_owner = _owner(new, life)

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


def _future_outcome(root: int, state):
    rows = [
        _future_rollout(root, environment, state)
        for environment in range(FUTURE_ENVIRONMENTS)
    ]
    count = sum(row["reexpressed"] for row in rows)
    positive_steps = [
        row["first_divergence_step"]
        for row in rows
        if row["reexpressed"]
    ]
    return {
        "reexpression_count": count,
        "reexpression_rate": count / FUTURE_ENVIRONMENTS,
        "mean_first_divergence_step": (
            statistics.fmean(positive_steps)
            if positive_steps else None
        ),
        "rollouts": rows,
    }


def _run_world(job):
    block, seed_index = job
    root = BLOCK_BASES[block] + 1000 * seed_index

    state, failure = _selected_candidate(root)
    if state is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "primary_state": None,
            "primary_exclusion_reason": failure["reason"],
        }

    obs = _observability(root, state)
    selected = state["selected"]

    primary = {
        "pair_index": selected["pair_index"],
        "discovery_step": selected["step"],
        "owner_divergent_steps_before_selection": selected["owner_divergent_steps"],
        "slow_separation": selected["slow_separation"],
        "shared_owner": selected["shared_owner"],
        "R_ctx": obs["R_ctx"],
        "R_ctx_raw": obs["R_ctx_raw"],
        "R_ctx_valid": obs["R_ctx_valid"],
        "observability": obs["profile"],
        "primary_X_q50": obs["primary_X_q50"],
        "primary_eligible": obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "primary_state": primary,
            "primary_exclusion_reason": "insufficient_finite_probe_rays",
        }

    future = _future_outcome(root, state)
    primary["primary_Y_reexpression_rate"] = future["reexpression_rate"]
    primary["future_reexpression_count"] = future["reexpression_count"]
    primary["future_mean_first_divergence_step"] = future["mean_first_divergence_step"]
    primary["future_rollouts"] = future["rollouts"]

    return {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "primary_state": primary,
        "primary_exclusion_reason": None,
    }


def _average_ranks(values):
    values = np.asarray(values, dtype=float)
    order = np.argsort(values, kind="mergesort")
    ranks = np.empty(len(values), dtype=float)
    i = 0
    while i < len(values):
        j = i + 1
        while j < len(values) and values[order[j]] == values[order[i]]:
            j += 1
        rank = 0.5 * ((i + 1) + j)
        ranks[order[i:j]] = rank
        i = j
    return ranks


def _standardize(values):
    values = np.asarray(values, dtype=float)
    centered = values - np.mean(values)
    scale = float(np.std(centered, ddof=0))
    if scale <= 1e-18:
        return centered
    return centered / scale


def _corr(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    denom = float(np.linalg.norm(x) * np.linalg.norm(y))
    if denom <= 1e-18:
        return math.nan
    return float((x @ y) / denom)


def _raw_spearman(x, y):
    return _corr(
        _standardize(_average_ranks(x)),
        _standardize(_average_ranks(y)),
    )


def _design(primary_rows):
    slow = _standardize(_average_ranks([
        row["primary_state"]["slow_separation"]
        for row in primary_rows
    ]))
    step = _standardize(_average_ranks([
        row["primary_state"]["discovery_step"]
        for row in primary_rows
    ]))
    history = _standardize(_average_ranks([
        row["primary_state"]["owner_divergent_steps_before_selection"]
        for row in primary_rows
    ]))
    blocks = np.asarray([row["block"] for row in primary_rows], dtype=int)

    cols = [
        np.ones(len(primary_rows), dtype=float),
        slow,
        step,
        history,
    ]
    for block in (1, 2, 3):
        cols.append((blocks == block).astype(float))

    return np.column_stack(cols), blocks


def _qr_projection(design):
    q, r = np.linalg.qr(design, mode="reduced")
    rank = int(np.linalg.matrix_rank(r))
    return q, rank


def _residual_from_q(values, q):
    values = np.asarray(values, dtype=float)
    return values - q @ (q.T @ values)


def _r_squared(values, residual):
    values = np.asarray(values, dtype=float)
    centered = values - np.mean(values)
    denom = float(centered @ centered)
    if denom <= 1e-18:
        return math.nan
    return float(1.0 - (residual @ residual) / denom)


def _incremental_test(primary_rows):
    design, blocks = _design(primary_rows)
    qmat, design_rank = _qr_projection(design)

    y_rank = _standardize(_average_ranks([
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary_rows
    ]))
    q_rank = _standardize(_average_ranks([
        row["primary_state"]["primary_X_q50"]
        for row in primary_rows
    ]))

    y_fit = qmat @ (qmat.T @ y_rank)
    y_resid = y_rank - y_fit
    q_resid = _residual_from_q(q_rank, qmat)

    y_resid_norm = float(np.linalg.norm(y_resid))
    q_resid_norm = float(np.linalg.norm(q_resid))
    observed = _corr(q_resid, y_resid)

    q_total_norm = float(np.linalg.norm(q_rank))
    q_resid_fraction = (
        q_resid_norm / q_total_norm
        if q_total_norm > 1e-18 else 0.0
    )

    viability = (
        design_rank == EXPECTED_DESIGN_RANK
        and q_resid_norm > RESIDUAL_NORM_TOL
        and y_resid_norm > RESIDUAL_NORM_TOL
        and math.isfinite(observed)
    )

    result = {
        "design_rank": design_rank,
        "expected_design_rank": EXPECTED_DESIGN_RANK,
        "q_residual_norm": q_resid_norm,
        "y_residual_norm": y_resid_norm,
        "q50_residual_variation_fraction": q_resid_fraction,
        "r_incremental": observed,
        "viability_pass": viability,
    }

    # Reduced / full descriptive R^2 on standardized ranked Y.
    reduced_r2 = _r_squared(y_rank, y_resid)
    q_unit = q_resid / q_resid_norm if q_resid_norm > 1e-18 else q_resid
    full_y_resid = y_resid - q_unit * float(q_unit @ y_resid)
    full_r2 = _r_squared(y_rank, full_y_resid)
    result["reduced_rank_r2"] = reduced_r2
    result["full_rank_r2"] = full_r2
    result["incremental_rank_r2"] = (
        full_r2 - reduced_r2
        if math.isfinite(reduced_r2) and math.isfinite(full_r2)
        else math.nan
    )

    if not viability:
        result.update({
            "permutations": None,
            "extreme_count": None,
            "p_one_sided": None,
        })
        return result

    groups = {
        block: np.flatnonzero(blocks == block)
        for block in sorted(set(blocks.tolist()))
    }
    rng = np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme = 0

    for _ in range(PRIMARY_PERMUTATIONS):
        permuted = y_resid.copy()
        for indices in groups.values():
            permuted[indices] = rng.permutation(y_resid[indices])

        # Freedman-Lane: y* = reduced fitted + permuted reduced residual.
        # Residualizing y* on the same design is equivalent to projecting the
        # permuted residual back through the reduced-model residual maker.
        y_star_resid = _residual_from_q(permuted, qmat)
        stat = _corr(q_resid, y_star_resid)
        if math.isfinite(stat) and stat <= observed:
            extreme += 1

    result.update({
        "permutations": PRIMARY_PERMUTATIONS,
        "extreme_count": extreme,
        "p_one_sided": (1 + extreme) / (1 + PRIMARY_PERMUTATIONS),
    })
    return result


def _secondary(primary_rows, incremental):
    y = [
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary_rows
    ]

    out = {
        "raw_q50_spearman": _raw_spearman([
            row["primary_state"]["primary_X_q50"]
            for row in primary_rows
        ], y),
        "raw_slow_separation_spearman": _raw_spearman([
            row["primary_state"]["slow_separation"]
            for row in primary_rows
        ], y),
        "reduced_rank_r2": incremental["reduced_rank_r2"],
        "full_rank_r2": incremental["full_rank_r2"],
        "incremental_rank_r2": incremental["incremental_rank_r2"],
        "q50_residual_variation_fraction": incremental[
            "q50_residual_variation_fraction"
        ],
    }

    metrics = {
        "discovery_step": lambda s: s["discovery_step"],
        "owner_divergent_steps_before_selection": (
            lambda s: s["owner_divergent_steps_before_selection"]
        ),
        "R_ctx": lambda s: s["R_ctx"],
        "R_axis": lambda s: s["observability"]["R_axis"],
        "rho_q10": lambda s: s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25": lambda s: s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75": lambda s: s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90": lambda s: s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction": lambda s: s["observability"]["finite_ray_fraction"],
    }

    for name, fn in metrics.items():
        pairs = []
        for row in primary_rows:
            value = fn(row["primary_state"])
            if value is not None and math.isfinite(float(value)):
                pairs.append((
                    float(value),
                    row["primary_state"]["primary_Y_reexpression_rate"],
                ))
        out[name] = {
            "n": len(pairs),
            "spearman_rho": (
                _raw_spearman(
                    [x for x, _ in pairs],
                    [yy for _, yy in pairs],
                )
                if len(pairs) >= 2 else math.nan
            ),
        }

    return out


def _prior_roots():
    roots = e8._prior_roots()
    for base in e8.BLOCK_BASES:
        for index in range(e8.WORLDS_PER_BLOCK):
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

    expected_discovery = len(fresh) * PAIR_COUNT * 2 * DISCOVERY_HORIZON
    expected_future = len(fresh) * FUTURE_ENVIRONMENTS * FUTURE_HORIZON

    if len(discovery) != expected_discovery:
        raise AssertionError("discovery seed collision within fresh plan")
    if len(future) != expected_future:
        raise AssertionError("future seed collision within fresh plan")
    if discovery & future:
        raise AssertionError("discovery and future spaces overlap")

    prior008_roots = {
        base + 1000 * index
        for base in e8.BLOCK_BASES
        for index in range(e8.WORLDS_PER_BLOCK)
    }
    prior008_discovery = {
        e8._discovery_seed(root, pair, branch, step)
        for root in prior008_roots
        for pair in range(e8.PAIR_COUNT)
        for branch in range(2)
        for step in range(e8.DISCOVERY_HORIZON)
    }
    prior008_future = {
        e8._future_seed(root, environment, step)
        for root in prior008_roots
        for environment in range(e8.FUTURE_ENVIRONMENTS)
        for step in range(e8.FUTURE_HORIZON)
    }

    e7 = e8.e7
    prior007_roots = {
        base + 1000 * index
        for base in e7.BLOCK_BASES
        for index in range(e7.WORLDS_PER_BLOCK)
    }
    prior007_conditioning = {
        e7._conditioning_seed(root, index)
        for root in prior007_roots
        for index in range(e7.CONDITIONING_CONTEXTS)
    }
    prior007_pulses = {
        e7._pulse_seed(root, index)
        for root in prior007_roots
        for index in range(e7.PULSES_PER_STATE)
    }

    e6m = e7.e6
    prior006_roots = {
        base + 1000 * index
        for base in e6m.BLOCK_BASES
        for index in range(e6m.WORLDS_PER_BLOCK)
    }
    prior006_conditioning = {
        e6m._conditioning_seed(root, index)
        for root in prior006_roots
        for index in range(e6m.CONDITIONING_CONTEXTS)
    }
    prior006_pulses = {
        e6m._pulse_seed(root, index)
        for root in prior006_roots
        for index in range(e6m.PULSES_PER_STATE)
    }

    e5 = e6m.e5
    prior005_roots = {
        base + 1000 * index
        for base in e5.BLOCK_BASES
        for index in range(e5.WORLDS_PER_BLOCK)
    }
    prior005_conditioning = {
        e5._conditioning_seed(root, index)
        for root in prior005_roots
        for index in range(e5.CONDITIONING_CONTEXTS)
    }
    prior005_probes = {
        e5._probe_seed(root, index)
        for root in prior005_roots
        for index in range(e5.PROBES_PER_STATE)
    }

    e4 = e5.e4
    prior004_roots = {
        base + 1000 * index
        for base in e4.BLOCK_BASES
        for index in range(e4.WORLDS_PER_BLOCK)
    }
    prior004_natural = {
        seed
        for root in prior004_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for seed in e4._natural_seeds(root, environment)
    }
    prior004_probes = {
        e4._probe_seed(root, environment, step, probe)
        for root in prior004_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for step in range(e4.HORIZON - 1)
        for probe in range(e4.PROBES_PER_STATE)
    }

    prior = (
        prior008_discovery | prior008_future |
        prior007_conditioning | prior007_pulses |
        prior006_conditioning | prior006_pulses |
        prior005_conditioning | prior005_probes |
        prior004_natural | prior004_probes
    )
    if discovery & prior or future & prior:
        raise AssertionError(
            "EI-BASIN-009 seeds overlap prior checked spent namespaces"
        )

    return {
        "fresh_root_count": len(fresh),
        "fresh_roots_disjoint_prior": True,
        "discovery_seed_count": len(discovery),
        "future_seed_count": len(future),
        "discovery_future_disjoint": True,
        "fresh_seeds_disjoint_prior_checked": True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows, elapsed, hashes):
    primary = [
        row for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]

    block_counts = {
        block: sum(row["block"] == block for row in primary)
        for block in range(4)
    }

    population_gate = (
        len(primary) >= PRIMARY_MIN_STATES
        and all(
            block_counts[block] >= PRIMARY_MIN_PER_BLOCK
            for block in range(4)
        )
    )

    incremental = None
    viability_gate = False

    if population_gate:
        incremental = _incremental_test(primary)
        viability_gate = bool(incremental["viability_pass"])

    if not population_gate or not viability_gate:
        status = "INCONCLUSIVE"
    else:
        status = (
            "SUPPORT"
            if (
                incremental["r_incremental"] < 0.0
                and incremental["p_one_sided"] <= 0.05
            )
            else "NO-SUPPORT"
        )

    secondary = (
        _secondary(primary, incremental)
        if population_gate and incremental is not None
        else {}
    )

    exclusions = {}
    discovery_steps = []
    y = []
    slow = []
    for row in rows:
        exclusion = row.get("primary_exclusion_reason")
        if exclusion is not None:
            exclusions[exclusion] = exclusions.get(exclusion, 0) + 1
        state = row.get("primary_state")
        if state is not None:
            discovery_steps.append(state["discovery_step"])
        if (
            state is not None
            and row.get("primary_exclusion_reason") is None
            and state.get("primary_eligible")
        ):
            y.append(state["primary_Y_reexpression_rate"])
            slow.append(state["slow_separation"])

    return {
        "status": status,
        "preregistration": PREREGISTRATION,
        "interpretation_guard": (
            "Incremental prospective validation only; prior basin statuses "
            "remain unchanged."
        ),
        "contract_hashes": hashes,
        "elapsed_seconds": elapsed,
        "population": {
            "fresh_worlds": len(rows),
            "natural_dormant_states_found": sum(
                row.get("primary_state") is not None
                for row in rows
            ),
            "primary_states": len(primary),
            "primary_by_block": block_counts,
            "population_gate_pass": population_gate,
            "viability_gate_pass": viability_gate,
            "primary_exclusion_counts": exclusions,
            "operational_occurrence_rate": (
                sum(row.get("primary_state") is not None for row in rows)
                / len(rows)
            ),
        },
        "primary_predictor": (
            "q50 rank residual after slow-separation/discovery-history/block baseline"
        ),
        "primary_outcome": (
            "ranked fraction of 16 shared-natural futures reexpressing within 4 steps"
        ),
        "primary_incremental": incremental,
        "secondary_descriptive": secondary,
        "outcome_rate_summary": (
            {
                "min": min(y),
                "median": statistics.median(y),
                "mean": statistics.fmean(y),
                "max": max(y),
            }
            if y else None
        ),
        "slow_separation_summary": (
            {
                "min": min(slow),
                "median": statistics.median(slow),
                "mean": statistics.fmean(slow),
                "max": max(slow),
            }
            if slow else None
        ),
        "discovery_step_summary": (
            {
                "min": min(discovery_steps),
                "median": statistics.median(discovery_steps),
                "mean": statistics.fmean(discovery_steps),
                "max": max(discovery_steps),
            }
            if discovery_steps else None
        ),
        "seed_integrity": _seed_integrity(),
        "frozen_parameters": {
            "block_bases": list(BLOCK_BASES),
            "worlds_per_block": WORLDS_PER_BLOCK,
            "pair_count": PAIR_COUNT,
            "discovery_horizon": DISCOVERY_HORIZON,
            "discovery_namespace": DISCOVERY_NAMESPACE,
            "future_environments": FUTURE_ENVIRONMENTS,
            "future_horizon": FUTURE_HORIZON,
            "future_namespace": FUTURE_NAMESPACE,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_per_block": PRIMARY_MIN_PER_BLOCK,
            "primary_permutations": PRIMARY_PERMUTATIONS,
            "primary_permutation_seed": PRIMARY_PERMUTATION_SEED,
            "expected_design_rank": EXPECTED_DESIGN_RANK,
            "residual_norm_tol": RESIDUAL_NORM_TOL,
        },
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--smoke-root", type=int)
    args = parser.parse_args()

    if args.smoke_root is not None:
        state, failure = _selected_candidate(args.smoke_root)
        if state is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)

        obs = _observability(args.smoke_root, state)
        future = _future_outcome(args.smoke_root, state)
        selected = state["selected"]

        print(json.dumps({
            "root": args.smoke_root,
            "pair_index": selected["pair_index"],
            "discovery_step": selected["step"],
            "owner_divergent_steps_before_selection": selected[
                "owner_divergent_steps"
            ],
            "slow_separation": selected["slow_separation"],
            "finite_ray_fraction": obs["profile"]["finite_ray_fraction"],
            "q50": obs["primary_X_q50"],
            "primary_eligible": obs["primary_eligible"],
            "future_reexpression_rate": future["reexpression_rate"],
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
            "docs/experiments/EI-BASIN-009-incremental-preregister-v1.md"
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
    with (args.output / "rows.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
