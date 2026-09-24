#!/usr/bin/env python3
"""EI-BASIN-004 held-out context-observability validation.

Implements the frozen contract:
docs/experiments/EI-BASIN-004-context-observability-preregister-v1.md

Do not change roots, namespaces, state selection, probe count, primary
predictor, or support rule after fresh data are generated.
"""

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

import ei_basin003_chart_radius as chart
import ei_basin003_context_observability as observability
import ei_basin003_context_sensitivity as ctxsens
import ei_basin003_cross_chart_equalgap as prior
import ei_basin003_cross_chart_landscape as landscape
import ei_basin003_cross_chart_topscore as strong
import folunar.ei_basin003 as formal
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import (
    D_NORM_MIN,
    _apply_s_only,
    _owner_for_handle,
    _slow_owner_geometry,
)
from folunar.ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION = "EI-BASIN-004-context-observability-v1"
EI008_FREEZE = "9e8ce7c"
PROBE_CONTRACT_FREEZE = "0324fa4"

BLOCK_BASES = (300_890_904, 310_378_930, 320_366_552, 330_296_683)
WORLDS_PER_BLOCK = 32
NATURAL_ENVIRONMENTS = 16
HORIZON = 8
NATURAL_NAMESPACE = 1_661_754_591
PROBE_NAMESPACE = 1_641_504_695
PROBES_PER_STATE = 32

K = 45
LAMBDA_SLOW_RATIO = 0.01
PROJECTION_REL_TOL = 1e-10
SCORE_TOL = 1e-12
NORM_TOL = 1e-12
FINITE_RAY_FRACTION_MIN = 0.5

PRIMARY_PERMUTATIONS = 100_000
PRIMARY_PERMUTATION_SEED = 3_422_841_946
PRIMARY_MIN_STATES = 12
PRIMARY_MIN_BLOCKS = 3


def _coords_for_handle(life, handle: str) -> np.ndarray:
    return prior._coords_for_handle(life, handle)


def _boundary_context_root(root: int, block: int, seed_index: int):
    life = _build_cached_lifetime(root)
    real = life["state"]
    pre_payload = real.serialize()
    decision = real.decide(life["pool"])
    selected_owner = _owner_for_handle(life, decision.object_handle)
    base = {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "selected_owner": selected_owner,
    }
    if selected_owner is None:
        return None, {**base, "reason": "no_selected_owner"}

    replay = IntrinsicOperatorConsolidation.restore(pre_payload)
    _cached_chapter(
        replay,
        life["worlds"][selected_owner],
        life["coords"][selected_owner],
        quiet=True,
    )
    post_payload = replay.serialize()
    base_gap, owner_handle, other_handle, d, scores = _slow_owner_geometry(
        replay, life, selected_owner
    )
    d_norm = float(np.linalg.norm(d))
    slow_norm = float(np.linalg.norm(replay.s))
    base.update({
        "base_gap": float(base_gap),
        "d_norm": d_norm,
        "slow_norm": slow_norm,
    })
    if d_norm < D_NORM_MIN:
        return None, {**base, "reason": "d_norm_gate"}

    owner_handles = [
        r.object_handle
        for r in life["pool"]
        if life["owner"][r.object_handle] == selected_owner
    ]
    other_handles = [
        r.object_handle
        for r in life["pool"]
        if life["owner"][r.object_handle] != selected_owner
    ]

    names = ["along"]
    for index in formal.HELD_OUT_DIRECTION_INDICES:
        names += [f"orth{index}_plus", f"orth{index}_minus"]

    branches = []
    for name in names:
        p = prior._branch_direction(d, name)
        radius = chart._branch_radius(
            name=name,
            p=p,
            scores=scores,
            owner_handles=owner_handles,
            other_handles=other_handles,
            owner_handle=owner_handle,
            other_handle=other_handle,
            life=life,
        )
        branches.append((radius, p))

    limiting, p = min(branches, key=lambda item: item[0].radius)
    radius = float(limiting.radius)
    if not math.isfinite(radius) or radius <= 1e-12:
        return None, {**base, "reason": "no_positive_finite_boundary"}
    if limiting.incumbent is None or limiting.challenger is None:
        return None, {**base, "reason": "missing_crossing_identity"}

    old_identity = (owner_handle, other_handle)
    new_identity = prior._expected_new_identity(
        owner_handle, other_handle, limiting
    )
    boundary = radius * p
    q = (
        _coords_for_handle(life, limiting.challenger)
        - _coords_for_handle(life, limiting.incumbent)
    )

    z_old_owner = _coords_for_handle(life, old_identity[0])
    z_new_owner = _coords_for_handle(life, new_identity[0])
    z_old_other = _coords_for_handle(life, old_identity[1])
    z_new_other = _coords_for_handle(life, new_identity[1])

    sb = replay.s + boundary
    selected_top = max(
        float(sb @ _coords_for_handle(life, h)) for h in owner_handles
    )
    other_top = max(
        float(sb @ _coords_for_handle(life, h)) for h in other_handles
    )
    excluded = set(old_identity) | set(new_identity)
    extras = []
    for handle in owner_handles + other_handles:
        if handle in excluded:
            continue
        score = float(sb @ _coords_for_handle(life, handle))
        top = selected_top if handle in owner_handles else other_top
        extras.append((top - score, handle))
    extras.sort(key=lambda item: (item[0], item[1]))

    return {
        "life": life,
        "post_payload": post_payload,
        "selected_owner": selected_owner,
        "slow_norm": slow_norm,
        "boundary": boundary,
        "old_identity": old_identity,
        "new_identity": new_identity,
        "q": q,
        "base_constraints": (
            boundary,
            z_old_owner + z_new_owner,
            z_old_other + z_new_other,
        ),
        "extras": extras,
        "limiting": limiting,
        "base": base,
    }, None


def _build_k45_pair(root: int, block: int, seed_index: int):
    ctx, failure = _boundary_context_root(root, block, seed_index)
    if ctx is None:
        return None, failure

    life = ctx["life"]
    constraints = tuple(ctx["base_constraints"]) + tuple(
        _coords_for_handle(life, handle)
        for _, handle in ctx["extras"][:K]
    )
    projected, rank = prior._orthogonal_projection(ctx["q"], constraints)
    q_norm = float(np.linalg.norm(ctx["q"]))
    projected_norm = float(np.linalg.norm(projected))
    ratio = projected_norm / q_norm if q_norm > 0 else 0.0

    base = {
        **ctx["base"],
        "reason": "k45_check",
        "constraint_rank": rank,
        "projection_ratio": ratio,
        "limiting_group": ctx["limiting"].crossing_group,
        "limiting_branch": ctx["limiting"].name,
    }
    if q_norm <= 1e-15 or ratio <= PROJECTION_REL_TOL:
        return None, {**base, "reason": "projection_degenerate"}

    u = projected / projected_norm
    if float(ctx["q"] @ u) < 0.0:
        u = -u

    lam = LAMBDA_SLOW_RATIO * ctx["slow_norm"]
    old_delta = ctx["boundary"] - lam * u
    new_delta = ctx["boundary"] + lam * u

    old = strong._actual_top_scores(
        ctx["post_payload"], life, ctx["selected_owner"], old_delta
    )
    new = strong._actual_top_scores(
        ctx["post_payload"], life, ctx["selected_owner"], new_delta
    )
    old_pair = (str(old["owner_handle"]), str(old["other_handle"]))
    new_pair = (str(new["owner_handle"]), str(new["other_handle"]))

    extra_residuals = []
    for _, handle in ctx["extras"][:K]:
        z = _coords_for_handle(life, handle)
        extra_residuals.append(abs(float((old_delta - new_delta) @ z)))

    owner_resid = abs(float(old["owner_score"]) - float(new["owner_score"]))
    other_resid = abs(float(old["other_score"]) - float(new["other_score"]))
    gap_resid = abs(float(old["gap"]) - float(new["gap"]))
    norm_resid = abs(
        float(np.linalg.norm(old_delta)) - float(np.linalg.norm(new_delta))
    )
    max_extra = max(extra_residuals, default=0.0)

    valid = (
        old_pair == ctx["old_identity"]
        and new_pair == ctx["new_identity"]
        and owner_resid <= SCORE_TOL
        and other_resid <= SCORE_TOL
        and gap_resid <= SCORE_TOL
        and norm_resid <= NORM_TOL
        and max_extra <= SCORE_TOL
        and old["only_s"]
        and new["only_s"]
        and old["state_bytes"] == 20_000
        and new["state_bytes"] == 20_000
        and old["retrieval_count"] == 0
        and new["retrieval_count"] == 0
    )
    if not valid:
        return None, {
            **base,
            "reason": "identity_or_numeric_guard",
            "owner_score_residual": owner_resid,
            "other_score_residual": other_resid,
            "equal_g_residual": gap_resid,
            "norm_residual": norm_resid,
            "max_extra_score_residual": max_extra,
            "old_identity_actual": list(old_pair),
            "new_identity_actual": list(new_pair),
            "old_identity_expected": list(ctx["old_identity"]),
            "new_identity_expected": list(ctx["new_identity"]),
        }

    return {
        **ctx,
        "old_delta": old_delta,
        "new_delta": new_delta,
        "pair_metrics": {
            **base,
            "reason": "ok",
            "lambda_slow_ratio": LAMBDA_SLOW_RATIO,
            "owner_score_residual": owner_resid,
            "other_score_residual": other_resid,
            "equal_g_residual": gap_resid,
            "norm_residual": norm_resid,
            "max_extra_score_residual": max_extra,
            "pair_separation_slow_ratio": (
                float(np.linalg.norm(new_delta - old_delta)) / ctx["slow_norm"]
            ),
        },
    }, None


def _natural_seeds(root: int, environment: int):
    return tuple(
        root
        + NATURAL_NAMESPACE
        + environment * 100_000
        + step
        for step in range(HORIZON + 1)
    )


def _exact_owner_from_state(state, life):
    decision = state.decide(life["pool"])
    owner = _owner_for_handle(life, decision.object_handle)
    direct = observability._decision_owner(state.f + state.s, life)
    if owner != direct:
        raise AssertionError("exact decision recomputation mismatch")
    return owner


def _scan_natural_environment(pair, environment: int):
    life = pair["life"]
    old, old_only_s = _apply_s_only(
        pair["post_payload"], pair["old_delta"]
    )
    new, new_only_s = _apply_s_only(
        pair["post_payload"], pair["new_delta"]
    )
    if not (old_only_s and new_only_s):
        raise AssertionError("fresh pair is not slow-only")

    seeds = _natural_seeds(pair["base"]["root"], environment)
    vectors = {seed: _cached_wash_vectors(seed) for seed in seeds}
    _cached_wash(old, vectors[seeds[0]], seeds[0])
    _cached_wash(new, vectors[seeds[0]], seeds[0])

    first_divergence = None
    dormant_candidates = []
    masked_candidates = []
    owner_sequence_old = []
    owner_sequence_new = []

    for step in range(HORIZON):
        old_owner = _exact_owner_from_state(old, life)
        new_owner = _exact_owner_from_state(new, life)
        owner_sequence_old.append(old_owner)
        owner_sequence_new.append(new_owner)

        if first_divergence is None and old_owner != new_owner:
            first_divergence = step

        if (
            first_divergence is not None
            and step > first_divergence
            and step + 1 < HORIZON
            and old_owner == new_owner
        ):
            fast_mid = 0.5 * (old.f + new.f)
            shared_owners = observability._decision_pair(
                fast_mid, old.s, new.s, life
            )
            candidate = {
                "environment": environment,
                "step": step,
                "actual_owner": old_owner,
                "shared_midpoint_owners": list(shared_owners),
                "fast_mid": fast_mid.copy(),
                "s_old": old.s.copy(),
                "s_new": new.s.copy(),
                "state_bytes_old": len(old.serialize()),
                "state_bytes_new": len(new.serialize()),
                "retrieval_count_old": old.retrieval_count,
                "retrieval_count_new": new.retrieval_count,
                "slow_separation_norm": float(np.linalg.norm(new.s - old.s)),
                "fast_separation_norm": float(np.linalg.norm(new.f - old.f)),
            }
            if shared_owners[0] == shared_owners[1]:
                dormant_candidates.append(candidate)
            else:
                masked_candidates.append(candidate)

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

        if step + 1 < HORIZON:
            wash_seed = seeds[step + 1]
            _cached_wash(old, vectors[wash_seed], wash_seed)
            _cached_wash(new, vectors[wash_seed], wash_seed)

    return {
        "environment": environment,
        "first_owner_divergence": first_divergence,
        "owner_sequence_old": owner_sequence_old,
        "owner_sequence_new": owner_sequence_new,
        "dormant_candidates": dormant_candidates,
        "fast_masked_candidates": masked_candidates,
    }


def _probe_seed(root: int, environment: int, step: int, probe: int):
    return (
        root
        + PROBE_NAMESPACE
        + environment * 1_000_000
        + step * 10_000
        + probe
    )


def _probe_state(pair, selected, profile):
    life = pair["life"]
    root = pair["base"]["root"]
    environment = selected["environment"]
    step = selected["step"]
    fast_mid = selected["fast_mid"]
    s_old = selected["s_old"]
    s_new = selected["s_new"]

    exposures = []
    probe_rows = []
    for probe in range(PROBES_PER_STATE):
        seed = _probe_seed(root, environment, step, probe)
        carrier, _ = _apply_s_only(pair["post_payload"], np.zeros_like(s_old))
        carrier.f = fast_mid.copy()
        slow_before = carrier.s.copy()
        _cached_wash(carrier, _cached_wash_vectors(seed), seed)
        if not np.array_equal(carrier.s, slow_before):
            raise AssertionError("shared wash changed slow state")
        owners = observability._decision_pair(
            carrier.f, s_old, s_new, life
        )
        exposed = owners[0] != owners[1]
        exposures.append(int(exposed))
        probe_rows.append({
            "probe": probe,
            "seed": seed,
            "owners": list(owners),
            "exposed": bool(exposed),
            "fast_move_norm": float(np.linalg.norm(carrier.f - fast_mid)),
        })

    return {
        "reexpression_rate": statistics.fmean(exposures),
        "exposure_count": sum(exposures),
        "probe_rows": probe_rows,
        "profile": profile,
    }


def _run_world(job):
    block, seed_index = job
    root = BLOCK_BASES[block] + 1_000 * seed_index
    pair, failure = _build_k45_pair(root, block, seed_index)
    if pair is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": failure["reason"],
            "geometry": failure,
        }

    environments = [
        _scan_natural_environment(pair, environment)
        for environment in range(NATURAL_ENVIRONMENTS)
    ]

    dormant = sorted(
        (
            candidate
            for env in environments
            for candidate in env["dormant_candidates"]
        ),
        key=lambda x: (x["environment"], x["step"]),
    )
    masked = sorted(
        (
            candidate
            for env in environments
            for candidate in env["fast_masked_candidates"]
        ),
        key=lambda x: (x["environment"], x["step"]),
    )

    base = {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "reason": "ok",
        "geometry": pair["pair_metrics"],
        "natural_summary": {
            "environments": NATURAL_ENVIRONMENTS,
            "with_any_owner_divergence": sum(
                env["first_owner_divergence"] is not None
                for env in environments
            ),
            "dormant_candidate_count": len(dormant),
            "fast_masked_candidate_count": len(masked),
            "first_fast_masked": (
                {
                    k: v
                    for k, v in masked[0].items()
                    if k not in ("fast_mid", "s_old", "s_new")
                }
                if masked else None
            ),
        },
    }
    if not dormant:
        return {
            **base,
            "primary_state": None,
            "primary_exclusion_reason": "no_geometrically_dormant_state",
        }

    selected = dormant[0]
    if (
        selected["state_bytes_old"] != 20_000
        or selected["state_bytes_new"] != 20_000
        or selected["retrieval_count_old"] != 0
        or selected["retrieval_count_new"] != 0
    ):
        raise AssertionError("selected-state serialization/retrieval guard failed")

    r_ctx_data = ctxsens.radius(
        selected["fast_mid"],
        selected["s_old"],
        selected["s_new"],
        pair["life"],
    )
    r_ctx = float(r_ctx_data["radius"])
    if not (math.isfinite(r_ctx) and r_ctx > 0.0):
        raise AssertionError("selected dormant state has invalid R_ctx")

    profile = observability._profile_state(
        selected["fast_mid"],
        selected["s_old"],
        selected["s_new"],
        pair["life"],
        r_ctx,
    )
    finite_fraction = float(profile["finite_ray_fraction"])
    q50 = profile["rho_quantiles"].get("0.5")
    eligible_primary = (
        finite_fraction >= FINITE_RAY_FRACTION_MIN
        and q50 is not None
        and math.isfinite(float(q50))
    )

    public_selected = {
        k: v
        for k, v in selected.items()
        if k not in ("fast_mid", "s_old", "s_new")
    }
    public_profile = {
        k: v
        for k, v in profile.items()
        if k != "rays"
    }
    state_record = {
        **public_selected,
        "R_ctx": r_ctx,
        "observability": public_profile,
        "primary_X_q50": float(q50) if q50 is not None else None,
        "primary_eligible": eligible_primary,
    }

    if not eligible_primary:
        return {
            **base,
            "primary_state": state_record,
            "primary_exclusion_reason": "insufficient_finite_probe_rays",
        }

    probe = _probe_state(pair, selected, profile)
    state_record["primary_Y_reexpression_rate"] = probe["reexpression_rate"]
    state_record["probe_exposure_count"] = probe["exposure_count"]
    state_record["probe_rows"] = probe["probe_rows"]

    return {
        **base,
        "primary_state": state_record,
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


def _pearson(x, y):
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    x = x - np.mean(x)
    y = y - np.mean(y)
    denom = float(np.linalg.norm(x) * np.linalg.norm(y))
    if denom <= 1e-18:
        return math.nan
    return float((x @ y) / denom)


def _spearman(x, y):
    return _pearson(_average_ranks(x), _average_ranks(y))


def _primary_permutation(x, y):
    x_rank = _average_ranks(x)
    y_rank = _average_ranks(y)
    observed = _pearson(x_rank, y_rank)
    if not math.isfinite(observed):
        return {
            "rho": observed,
            "permutations": PRIMARY_PERMUTATIONS,
            "extreme_count": None,
            "p_one_sided": 1.0,
            "degenerate": True,
        }

    rng = np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme = 0
    for _ in range(PRIMARY_PERMUTATIONS):
        permuted = rng.permutation(y_rank)
        rho = _pearson(x_rank, permuted)
        if math.isfinite(rho) and rho <= observed:
            extreme += 1
    p = (1 + extreme) / (1 + PRIMARY_PERMUTATIONS)
    return {
        "rho": observed,
        "permutations": PRIMARY_PERMUTATIONS,
        "extreme_count": extreme,
        "p_one_sided": p,
        "degenerate": False,
    }


def _secondary_associations(primary_rows):
    metrics = {
        "R_ctx": lambda s: s["R_ctx"],
        "R_axis": lambda s: s["observability"]["R_axis"],
        "R_axis_over_R_ctx": lambda s: s["observability"]["R_axis_over_R_ctx"],
        "rho_q10": lambda s: s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25": lambda s: s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75": lambda s: s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90": lambda s: s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction": lambda s: s["observability"]["finite_ray_fraction"],
    }
    y = [row["primary_state"]["primary_Y_reexpression_rate"] for row in primary_rows]
    out = {}
    for name, fn in metrics.items():
        x = [fn(row["primary_state"]) for row in primary_rows]
        out[name] = {"spearman_rho": _spearman(x, y)}
    for multiplier in ("1.0", "2.0", "4.0", "8.0", "16.0"):
        x = [
            row["primary_state"]["observability"]["shells"][multiplier][
                "exposure_fraction"
            ]
            for row in primary_rows
        ]
        out[f"shell_exposure_{multiplier}x"] = {
            "spearman_rho": _spearman(x, y)
        }
        x = [
            row["primary_state"]["observability"]["shells"][multiplier][
                "distinct_exposed_ordered_owner_pairs"
            ]
            for row in primary_rows
        ]
        out[f"shell_owner_diversity_{multiplier}x"] = {
            "spearman_rho": _spearman(x, y)
        }
    return out


def _sha256(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed_integrity():
    fresh_roots = {
        BLOCK_BASES[block] + 1_000 * index
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    }
    spent_roots = {
        formal.BLOCK_BASES[block] + 1_000 * index
        for block in range(4)
        for index in range(formal.WORLDS_PER_BLOCK)
    }
    if fresh_roots & spent_roots:
        raise AssertionError("fresh roots overlap spent roots")

    natural_seeds = {
        seed
        for root in fresh_roots
        for environment in range(NATURAL_ENVIRONMENTS)
        for seed in _natural_seeds(root, environment)
    }
    probe_seed_envelope = {
        _probe_seed(root, environment, step, probe)
        for root in fresh_roots
        for environment in range(NATURAL_ENVIRONMENTS)
        for step in range(HORIZON - 1)
        for probe in range(PROBES_PER_STATE)
    }
    if natural_seeds & probe_seed_envelope:
        raise AssertionError("natural and probe fresh namespaces overlap")

    spent_formal_seeds = {
        root
        + formal.FUTURE_NAMESPACE
        + environment * formal.FUTURE_ENV_STRIDE
        + step
        for root in spent_roots
        for environment in range(formal.FUTURE_ENVIRONMENTS)
        for step in range(HORIZON + 1)
    }
    spent_equalgap_seeds = {
        root + offset + step
        for root in spent_roots
        for offset in (970_000, 980_000, 990_000, 1_000_000)
        for step in range(HORIZON + 1)
    }
    spent_future = spent_formal_seeds | spent_equalgap_seeds
    if natural_seeds & spent_future:
        raise AssertionError("fresh natural seeds overlap spent future seeds")
    if probe_seed_envelope & spent_future:
        raise AssertionError("fresh probe seeds overlap spent future seeds")

    return {
        "fresh_root_count": len(fresh_roots),
        "natural_seed_count": len(natural_seeds),
        "probe_seed_envelope_count": len(probe_seed_envelope),
        "fresh_roots_disjoint_spent": True,
        "fresh_natural_probe_disjoint": True,
        "fresh_seeds_disjoint_spent": True,
    }


def summarize(rows, elapsed_seconds, contract_hashes):
    primary_rows = [
        row
        for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]
    contributing_blocks = sorted({row["block"] for row in primary_rows})
    gate_pass = (
        len(primary_rows) >= PRIMARY_MIN_STATES
        and len(contributing_blocks) >= PRIMARY_MIN_BLOCKS
    )

    x = [row["primary_state"]["primary_X_q50"] for row in primary_rows]
    y = [
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary_rows
    ]

    if gate_pass:
        primary = _primary_permutation(x, y)
        support = (
            math.isfinite(primary["rho"])
            and primary["rho"] < 0.0
            and primary["p_one_sided"] <= 0.05
        )
        verdict = "SUPPORT" if support else "NO-SUPPORT"
    else:
        primary = None
        verdict = "INCONCLUSIVE"

    reason_counts = {}
    for row in rows:
        reason = row["reason"]
        reason_counts[reason] = reason_counts.get(reason, 0) + 1

    exclusion_counts = {}
    for row in rows:
        reason = row.get("primary_exclusion_reason")
        if reason is not None:
            exclusion_counts[reason] = exclusion_counts.get(reason, 0) + 1

    rates = y
    return {
        "status": verdict,
        "preregistration": PREREGISTRATION,
        "interpretation_guard": (
            "Held-out EI-BASIN-004 result only. EI-BASIN-003 remains 38/40 "
            "NO-GO and cannot be rescued by this result."
        ),
        "contract_hashes": contract_hashes,
        "elapsed_seconds": elapsed_seconds,
        "population": {
            "fresh_worlds": len(rows),
            "geometry_reason_counts": reason_counts,
            "primary_states": len(primary_rows),
            "contributing_blocks": contributing_blocks,
            "population_gate_pass": gate_pass,
            "primary_exclusion_counts": exclusion_counts,
            "fast_masked_candidate_worlds": sum(
                row.get("natural_summary", {}).get(
                    "fast_masked_candidate_count", 0
                ) > 0
                for row in rows
            ),
        },
        "primary": primary,
        "primary_predictor": "finite canonical first-exposure radius q50",
        "primary_outcome": "32-probe shared-wash reexpression rate",
        "primary_X_values": x,
        "primary_Y_values": y,
        "outcome_rate_summary": (
            {
                "min": min(rates),
                "median": statistics.median(rates),
                "max": max(rates),
                "mean": statistics.fmean(rates),
            }
            if rates else None
        ),
        "secondary_associations": (
            _secondary_associations(primary_rows) if gate_pass else {}
        ),
        "seed_integrity": _seed_integrity(),
        "frozen_parameters": {
            "block_bases": list(BLOCK_BASES),
            "worlds_per_block": WORLDS_PER_BLOCK,
            "natural_environments": NATURAL_ENVIRONMENTS,
            "natural_namespace": NATURAL_NAMESPACE,
            "probe_namespace": PROBE_NAMESPACE,
            "probes_per_state": PROBES_PER_STATE,
            "k": K,
            "lambda_slow_ratio": LAMBDA_SLOW_RATIO,
            "primary_permutations": PRIMARY_PERMUTATIONS,
            "primary_permutation_seed": PRIMARY_PERMUTATION_SEED,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_blocks": PRIMARY_MIN_BLOCKS,
        },
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=4)
    p.add_argument("--output", type=Path)
    p.add_argument("--geometry-smoke-root", type=int)
    a = p.parse_args()

    if a.geometry_smoke_root is not None:
        pair, failure = _build_k45_pair(
            a.geometry_smoke_root, -1, -1
        )
        if pair is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)
        print(json.dumps(pair["pair_metrics"], indent=2, sort_keys=True))
        return

    if a.output is None:
        p.error("--output is required unless --geometry-smoke-root is used")

    seed_integrity = _seed_integrity()
    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    contract_hashes = {
        "probe_contract_sha256": _sha256(
            Path("docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md")
        ),
        "preregister_sha256": _sha256(
            Path("docs/experiments/EI-BASIN-004-context-observability-preregister-v1.md")
        ),
    }

    started = time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows = pool.map(_run_world, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows, elapsed, contract_hashes)
    summary["seed_integrity"] = seed_integrity

    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (a.output / "rows.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
