#!/usr/bin/env python3
"""EI-BASIN-005 controlled context-observability held-out runner.

Implements the frozen contract:
docs/experiments/EI-BASIN-005-controlled-observability-preregister-v1.md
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

import ei_basin003_context_observability as observability
import ei_basin003_context_sensitivity as ctxsens
import ei_basin004_context_observability as e4
import folunar.ei_basin001 as basin001
import folunar.ei_basin002 as basin002
import folunar.ei_basin003 as basin003
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION = "EI-BASIN-005-controlled-observability-v1"
EI008_FREEZE = "9e8ce7c"
PROBE_CONTRACT_FREEZE = "0324fa4"

BLOCK_BASES = (400_297_733, 410_124_045, 420_116_796, 430_720_382)
WORLDS_PER_BLOCK = 32

CONDITIONING_NAMESPACE = 1_915_253_483
CONDITIONING_CONTEXTS = 16
PROBE_NAMESPACE = 2_017_076_622
PROBES_PER_STATE = 32

PRIMARY_MIN_STATES = 48
PRIMARY_MIN_PER_BLOCK = 8
PRIMARY_PERMUTATIONS = 100_000
PRIMARY_PERMUTATION_SEED = 2_584_564_008
FINITE_RAY_FRACTION_MIN = 0.5

SLOW_COLLAPSE_TOL = 1e-12


def _owner_from_state(state, life):
    decision = state.decide(life["pool"])
    owner = _owner_for_handle(life, decision.object_handle)
    direct = observability._decision_owner(state.f + state.s, life)
    if owner != direct:
        raise AssertionError("exact decision recomputation mismatch")
    return owner


def _owner_pair(fast, s_old, s_new, life):
    return observability._decision_pair(fast, s_old, s_new, life)


def _carrier(pair, fast):
    state = IntrinsicOperatorConsolidation.restore(pair["post_payload"])
    state.f = np.asarray(fast, dtype=float).copy()
    return state


def _conditioning_seed(root: int, index: int) -> int:
    return root + CONDITIONING_NAMESPACE + index


def _probe_seed(root: int, index: int) -> int:
    return root + PROBE_NAMESPACE + index


def _induce_and_write(pair):
    life = pair["life"]
    old, old_only_s = _apply_s_only(
        pair["post_payload"], pair["old_delta"]
    )
    new, new_only_s = _apply_s_only(
        pair["post_payload"], pair["new_delta"]
    )
    if not (old_only_s and new_only_s):
        raise AssertionError("k45 pair is not slow-only")

    shared_fast = 0.5 * (old.f + new.f)
    baseline_owners = _owner_pair(shared_fast, old.s, new.s, life)

    induction_radius = 0.0
    induction_kind = "already_split"
    if (
        baseline_owners[0] == baseline_owners[1]
        or baseline_owners[0] is None
        or baseline_owners[1] is None
    ):
        radius_data = ctxsens.radius(shared_fast, old.s, new.s, life)
        induction_radius = float(radius_data["radius"])
        induction_kind = str(radius_data["kind"])
        if not math.isfinite(induction_radius) or induction_radius <= 0.0:
            return None, {
                "reason": "no_induction_boundary",
                "induction_radius": induction_radius,
                "induction_kind": induction_kind,
            }
        shift = np.asarray(radius_data["shift"], dtype=float)
        split_fast = shared_fast + shift
    else:
        split_fast = shared_fast.copy()

    old.f = split_fast.copy()
    new.f = split_fast.copy()
    old_owner = _owner_from_state(old, life)
    new_owner = _owner_from_state(new, life)

    if old_owner == new_owner:
        return None, {
            "reason": "induction_validation_failed",
            "induction_radius": induction_radius,
            "induction_kind": induction_kind,
            "induced_owners": [old_owner, new_owner],
        }
    if old_owner is None or new_owner is None:
        return None, {
            "reason": "induction_nonowner_split",
            "induction_radius": induction_radius,
            "induction_kind": induction_kind,
            "induced_owners": [old_owner, new_owner],
        }

    pre_slow_separation = float(np.linalg.norm(new.s - old.s))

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

    post_slow_separation = float(np.linalg.norm(new.s - old.s))
    if post_slow_separation <= SLOW_COLLAPSE_TOL:
        return None, {
            "reason": "slow_difference_collapsed",
            "induction_radius": induction_radius,
            "induction_kind": induction_kind,
            "induced_owners": [old_owner, new_owner],
            "pre_slow_separation": pre_slow_separation,
            "post_slow_separation": post_slow_separation,
        }

    if len(old.serialize()) != 20_000 or len(new.serialize()) != 20_000:
        raise AssertionError("post-write serialization guard failed")
    if old.retrieval_count != 0 or new.retrieval_count != 0:
        raise AssertionError("post-write retrieval guard failed")

    return {
        "old": old,
        "new": new,
        "old_owner": old_owner,
        "new_owner": new_owner,
        "induction_radius": induction_radius,
        "induction_kind": induction_kind,
        "pre_slow_separation": pre_slow_separation,
        "post_slow_separation": post_slow_separation,
        "slow_gain": (
            post_slow_separation / pre_slow_separation
            if pre_slow_separation > 0.0 else math.inf
        ),
    }, None


def _select_dormant_context(pair, written):
    life = pair["life"]
    old = written["old"]
    new = written["new"]
    f_post_bar = 0.5 * (old.f + new.f)
    owners = _owner_pair(f_post_bar, old.s, new.s, life)

    if owners[0] == owners[1]:
        return {
            "fast": f_post_bar.copy(),
            "source": "post_chapter_midpoint",
            "conditioning_index": -1,
            "dormant_owner": owners[0],
        }, None

    for index in range(CONDITIONING_CONTEXTS):
        carrier = _carrier(pair, f_post_bar)
        slow_before = carrier.s.copy()
        seed = _conditioning_seed(pair["base"]["root"], index)
        _cached_wash(carrier, _cached_wash_vectors(seed), seed)
        if not np.array_equal(carrier.s, slow_before):
            raise AssertionError("conditioning wash changed slow state")
        owners = _owner_pair(carrier.f, old.s, new.s, life)
        if owners[0] == owners[1]:
            return {
                "fast": carrier.f.copy(),
                "source": "conditioning_wash",
                "conditioning_index": index,
                "conditioning_seed": seed,
                "dormant_owner": owners[0],
            }, None

    return None, {"reason": "no_dormant_context"}


def _observability_profile(pair, written, dormant):
    life = pair["life"]
    fast = dormant["fast"]
    s_old = written["old"].s
    s_new = written["new"].s

    r_ctx_data = ctxsens.radius(fast, s_old, s_new, life)
    r_ctx = float(r_ctx_data["radius"])
    if not math.isfinite(r_ctx) or r_ctx <= 0.0:
        raise AssertionError("dormant state has invalid positive R_ctx")

    profile = observability._profile_state(
        fast, s_old, s_new, life, r_ctx
    )
    finite_fraction = float(profile["finite_ray_fraction"])
    q50 = profile["rho_quantiles"].get("0.5")
    eligible = (
        finite_fraction >= FINITE_RAY_FRACTION_MIN
        and q50 is not None
        and math.isfinite(float(q50))
    )
    return {
        "R_ctx": r_ctx,
        "profile": profile,
        "primary_eligible": eligible,
        "primary_X_q50": float(q50) if q50 is not None else None,
    }


def _outcome_probes(pair, written, dormant):
    life = pair["life"]
    root = pair["base"]["root"]
    s_old = written["old"].s
    s_new = written["new"].s
    base_fast = dormant["fast"]

    rows = []
    exposure_count = 0
    for index in range(PROBES_PER_STATE):
        carrier = _carrier(pair, base_fast)
        slow_before = carrier.s.copy()
        seed = _probe_seed(root, index)
        _cached_wash(carrier, _cached_wash_vectors(seed), seed)
        if not np.array_equal(carrier.s, slow_before):
            raise AssertionError("outcome probe wash changed slow state")
        owners = _owner_pair(carrier.f, s_old, s_new, life)
        exposed = owners[0] != owners[1]
        exposure_count += int(exposed)
        rows.append({
            "probe": index,
            "seed": seed,
            "owners": list(owners),
            "exposed": bool(exposed),
            "fast_move_norm": float(np.linalg.norm(carrier.f - base_fast)),
        })

    return {
        "exposure_count": exposure_count,
        "reexpression_rate": exposure_count / PROBES_PER_STATE,
        "probe_rows": rows,
    }


def _run_world(job):
    block, seed_index = job
    root = BLOCK_BASES[block] + 1_000 * seed_index

    pair, failure = e4._build_k45_pair(root, block, seed_index)
    if pair is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": failure["reason"],
            "geometry": failure,
            "primary_state": None,
            "primary_exclusion_reason": failure["reason"],
        }

    written, failure = _induce_and_write(pair)
    if written is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": "ok_geometry",
            "geometry": pair["pair_metrics"],
            "primary_state": None,
            "primary_exclusion_reason": failure["reason"],
            "generation_failure": failure,
        }

    dormant, failure = _select_dormant_context(pair, written)
    if dormant is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": "ok_geometry",
            "geometry": pair["pair_metrics"],
            "primary_state": None,
            "primary_exclusion_reason": failure["reason"],
            "generation": {
                "induction_radius": written["induction_radius"],
                "induction_kind": written["induction_kind"],
                "induced_owners": [written["old_owner"], written["new_owner"]],
                "pre_slow_separation": written["pre_slow_separation"],
                "post_slow_separation": written["post_slow_separation"],
                "slow_gain": written["slow_gain"],
            },
        }

    obs = _observability_profile(pair, written, dormant)
    public_profile = {
        key: value
        for key, value in obs["profile"].items()
        if key != "rays"
    }

    state = {
        "induction_radius": written["induction_radius"],
        "induction_kind": written["induction_kind"],
        "induced_owners": [written["old_owner"], written["new_owner"]],
        "pre_slow_separation": written["pre_slow_separation"],
        "post_slow_separation": written["post_slow_separation"],
        "slow_gain": written["slow_gain"],
        "dormant_context_source": dormant["source"],
        "conditioning_index": dormant["conditioning_index"],
        "dormant_owner": dormant["dormant_owner"],
        "R_ctx": obs["R_ctx"],
        "observability": public_profile,
        "primary_X_q50": obs["primary_X_q50"],
        "primary_eligible": obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": "ok_geometry",
            "geometry": pair["pair_metrics"],
            "primary_state": state,
            "primary_exclusion_reason": "insufficient_finite_probe_rays",
        }

    outcome = _outcome_probes(pair, written, dormant)
    state["primary_Y_reexpression_rate"] = outcome["reexpression_rate"]
    state["probe_exposure_count"] = outcome["exposure_count"]
    state["probe_rows"] = outcome["probe_rows"]

    return {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "reason": "ok_geometry",
        "geometry": pair["pair_metrics"],
        "primary_state": state,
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


def _stratified_permutation(primary_rows):
    x = np.asarray(
        [row["primary_state"]["primary_X_q50"] for row in primary_rows],
        dtype=float,
    )
    y = np.asarray(
        [row["primary_state"]["primary_Y_reexpression_rate"] for row in primary_rows],
        dtype=float,
    )
    blocks = np.asarray([row["block"] for row in primary_rows], dtype=int)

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

    indices_by_block = {
        block: np.flatnonzero(blocks == block)
        for block in sorted(set(blocks.tolist()))
    }
    rng = np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme = 0
    for _ in range(PRIMARY_PERMUTATIONS):
        perm = y_rank.copy()
        for indices in indices_by_block.values():
            perm[indices] = rng.permutation(y_rank[indices])
        rho = _pearson(x_rank, perm)
        if math.isfinite(rho) and rho <= observed:
            extreme += 1

    return {
        "rho": observed,
        "permutations": PRIMARY_PERMUTATIONS,
        "extreme_count": extreme,
        "p_one_sided": (1 + extreme) / (1 + PRIMARY_PERMUTATIONS),
        "degenerate": False,
    }


def _secondary(primary_rows):
    y = [
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary_rows
    ]
    metrics = {
        "R_ctx": lambda s: s["R_ctx"],
        "R_axis": lambda s: s["observability"]["R_axis"],
        "R_axis_over_R_ctx": lambda s: s["observability"]["R_axis_over_R_ctx"],
        "rho_q10": lambda s: s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25": lambda s: s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75": lambda s: s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90": lambda s: s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction": lambda s: s["observability"]["finite_ray_fraction"],
        "induction_radius": lambda s: s["induction_radius"],
        "slow_gain": lambda s: s["slow_gain"],
    }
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


def _prior_roots():
    roots = set()

    for base in basin001.CALIBRATION_BASES + basin001.HOLDOUT_BASES:
        for index in range(basin001.WORLDS_PER_BLOCK):
            roots.add(base + 1_000 * index)

    for base in basin002.BLOCK_BASES:
        for index in range(basin002.WORLDS_PER_BLOCK):
            roots.add(base + 1_000 * index)

    for base in basin003.BLOCK_BASES:
        for index in range(basin003.WORLDS_PER_BLOCK):
            roots.add(base + 1_000 * index)

    for base in e4.BLOCK_BASES:
        for index in range(e4.WORLDS_PER_BLOCK):
            roots.add(base + 1_000 * index)

    return roots


def _seed_integrity():
    fresh_roots = {
        base + 1_000 * index
        for base in BLOCK_BASES
        for index in range(WORLDS_PER_BLOCK)
    }
    prior_roots = _prior_roots()
    if fresh_roots & prior_roots:
        raise AssertionError("fresh roots overlap prior basin roots")

    conditioning = {
        _conditioning_seed(root, index)
        for root in fresh_roots
        for index in range(CONDITIONING_CONTEXTS)
    }
    probes = {
        _probe_seed(root, index)
        for root in fresh_roots
        for index in range(PROBES_PER_STATE)
    }
    if conditioning & probes:
        raise AssertionError("conditioning and probe seed spaces overlap")

    # Previous EI-BASIN-004 natural/probe spaces.
    previous_e4_roots = {
        base + 1_000 * index
        for base in e4.BLOCK_BASES
        for index in range(e4.WORLDS_PER_BLOCK)
    }
    e4_natural = {
        seed
        for root in previous_e4_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for seed in e4._natural_seeds(root, environment)
    }
    e4_probes = {
        e4._probe_seed(root, environment, step, probe)
        for root in previous_e4_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for step in range(e4.HORIZON - 1)
        for probe in range(e4.PROBES_PER_STATE)
    }
    prior_seed_space = e4_natural | e4_probes
    if conditioning & prior_seed_space:
        raise AssertionError("conditioning seeds overlap EI-BASIN-004")
    if probes & prior_seed_space:
        raise AssertionError("probe seeds overlap EI-BASIN-004")

    return {
        "fresh_root_count": len(fresh_roots),
        "fresh_roots_disjoint_prior": True,
        "conditioning_seed_count": len(conditioning),
        "probe_seed_count": len(probes),
        "conditioning_probe_disjoint": True,
        "fresh_seeds_disjoint_ei_basin004": True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows, elapsed, contract_hashes):
    primary_rows = [
        row
        for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]
    block_counts = {
        block: sum(row["block"] == block for row in primary_rows)
        for block in range(4)
    }
    gate_pass = (
        len(primary_rows) >= PRIMARY_MIN_STATES
        and all(block_counts[block] >= PRIMARY_MIN_PER_BLOCK for block in range(4))
    )

    if gate_pass:
        primary = _stratified_permutation(primary_rows)
        support = (
            math.isfinite(primary["rho"])
            and primary["rho"] < 0.0
            and primary["p_one_sided"] <= 0.05
        )
        status = "SUPPORT" if support else "NO-SUPPORT"
        secondary = _secondary(primary_rows)
    else:
        primary = None
        status = "INCONCLUSIVE"
        secondary = {}

    exclusion_counts = {}
    geometry_reason_counts = {}
    source_counts = {}
    conditioning_indices = {}

    for row in rows:
        reason = row.get("geometry", {}).get("reason", row.get("reason"))
        geometry_reason_counts[reason] = geometry_reason_counts.get(reason, 0) + 1

        exclusion = row.get("primary_exclusion_reason")
        if exclusion is not None:
            exclusion_counts[exclusion] = exclusion_counts.get(exclusion, 0) + 1

        state = row.get("primary_state")
        if state is not None:
            source = state["dormant_context_source"]
            source_counts[source] = source_counts.get(source, 0) + 1
            index = str(state["conditioning_index"])
            conditioning_indices[index] = conditioning_indices.get(index, 0) + 1

    x = [row["primary_state"]["primary_X_q50"] for row in primary_rows]
    y = [row["primary_state"]["primary_Y_reexpression_rate"] for row in primary_rows]

    return {
        "status": status,
        "preregistration": PREREGISTRATION,
        "interpretation_guard": (
            "Controlled held-out observability result only. EI-BASIN-003 remains "
            "38/40 NO-GO and EI-BASIN-004 remains INCONCLUSIVE."
        ),
        "contract_hashes": contract_hashes,
        "elapsed_seconds": elapsed,
        "population": {
            "fresh_worlds": len(rows),
            "primary_states": len(primary_rows),
            "primary_by_block": block_counts,
            "population_gate_pass": gate_pass,
            "primary_exclusion_counts": exclusion_counts,
            "geometry_reason_counts": geometry_reason_counts,
            "dormant_context_source_counts": source_counts,
            "conditioning_index_counts": conditioning_indices,
        },
        "primary_predictor": "finite canonical first-exposure radius q50",
        "primary_outcome": "32-probe independent shared-wash reexpression rate",
        "primary": primary,
        "primary_X_values": x,
        "primary_Y_values": y,
        "outcome_rate_summary": (
            {
                "min": min(y),
                "median": statistics.median(y),
                "mean": statistics.fmean(y),
                "max": max(y),
            }
            if y else None
        ),
        "secondary_associations": secondary,
        "seed_integrity": _seed_integrity(),
        "frozen_parameters": {
            "block_bases": list(BLOCK_BASES),
            "worlds_per_block": WORLDS_PER_BLOCK,
            "conditioning_namespace": CONDITIONING_NAMESPACE,
            "conditioning_contexts": CONDITIONING_CONTEXTS,
            "probe_namespace": PROBE_NAMESPACE,
            "probes_per_state": PROBES_PER_STATE,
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
        pair, failure = e4._build_k45_pair(args.smoke_root, -1, -1)
        if pair is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)
        written, failure = _induce_and_write(pair)
        if written is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)
        dormant, failure = _select_dormant_context(pair, written)
        if dormant is None:
            print(json.dumps(failure, indent=2, sort_keys=True))
            raise SystemExit(1)
        obs = _observability_profile(pair, written, dormant)
        print(json.dumps({
            "root": args.smoke_root,
            "geometry": pair["pair_metrics"],
            "induction_radius": written["induction_radius"],
            "induced_owners": [written["old_owner"], written["new_owner"]],
            "slow_gain": written["slow_gain"],
            "dormant_context_source": dormant["source"],
            "conditioning_index": dormant["conditioning_index"],
            "R_ctx": obs["R_ctx"],
            "finite_ray_fraction": obs["profile"]["finite_ray_fraction"],
            "q50": obs["primary_X_q50"],
            "primary_eligible": obs["primary_eligible"],
        }, indent=2, sort_keys=True))
        return

    if args.output is None:
        parser.error("--output is required unless --smoke-root is used")

    seed_integrity = _seed_integrity()
    contract_hashes = {
        "probe_contract_sha256": _sha256(
            "docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md"
        ),
        "preregister_sha256": _sha256(
            "docs/experiments/EI-BASIN-005-controlled-observability-preregister-v1.md"
        ),
    }

    jobs = [
        (block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]

    started = time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows = pool.map(_run_world, jobs)
    elapsed = time.perf_counter() - started

    summary = summarize(rows, elapsed, contract_hashes)
    summary["seed_integrity"] = seed_integrity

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
