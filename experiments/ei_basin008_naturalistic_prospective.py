#!/usr/bin/env python3
"""EI-BASIN-008 naturalistic prospective observability held-out runner."""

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
import ei_basin007_exogenous_memory_transfer as e7
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle
from folunar.ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION="EI-BASIN-008-naturalistic-prospective-v1"

BLOCK_BASES=(700_115_105,710_496_078,720_488_194,730_572_813)
WORLDS_PER_BLOCK=32

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=2_623_391_035

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=2_712_311_347

PRIMARY_MIN_STATES=80
PRIMARY_MIN_PER_BLOCK=18
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=1_318_291_173
FINITE_RAY_FRACTION_MIN=0.5
SLOW_TOL=1e-12


def _discovery_seed(root:int,pair:int,branch:int,step:int)->int:
    return root+DISCOVERY_NAMESPACE+pair*100+branch*40+step


def _future_seed(root:int,environment:int,step:int)->int:
    return root+FUTURE_NAMESPACE+environment*20+step


def _owner(state,life):
    decision=state.decide(life["pool"])
    owner=_owner_for_handle(life,decision.object_handle)
    direct=e6.observability._decision_owner(state.f+state.s,life)
    if owner!=direct:
        raise AssertionError("exact decision recomputation mismatch")
    return owner


def _pair_candidate(root:int,pair_index:int,life,payload):
    old=IntrinsicOperatorConsolidation.restore(payload)
    new=IntrinsicOperatorConsolidation.restore(payload)

    if old.serialize()!=new.serialize():
        raise AssertionError("discovery pair payloads are not identical")
    if float(np.linalg.norm(new.s-old.s))>1e-15:
        raise AssertionError("discovery pair slow states differ initially")

    seen_owner_divergence=False
    owner_divergent_steps=0
    owner_history=[]

    for step in range(DISCOVERY_HORIZON):
        for branch,state in enumerate((old,new)):
            seed=_discovery_seed(root,pair_index,branch,step)
            before=state.s.copy()
            _cached_wash(state,_cached_wash_vectors(seed),seed)
            if not np.array_equal(state.s,before):
                raise AssertionError("discovery wash changed slow state")

        old_owner=_owner(old,life)
        new_owner=_owner(new,life)
        owner_history.append((old_owner,new_owner))
        if old_owner!=new_owner:
            seen_owner_divergence=True
            owner_divergent_steps+=1

        if old_owner is not None:
            _cached_chapter(
                old,life["worlds"][old_owner],life["coords"][old_owner],quiet=True
            )
        if new_owner is not None:
            _cached_chapter(
                new,life["worlds"][new_owner],life["coords"][new_owner],quiet=True
            )

        slow_sep=float(np.linalg.norm(new.s-old.s))
        if not seen_owner_divergence or slow_sep<=SLOW_TOL:
            continue

        fast_mid=0.5*(old.f+new.f)
        shared=e6.observability._decision_pair(
            fast_mid,old.s,new.s,life
        )
        if shared[0]!=shared[1]:
            continue

        if len(old.serialize())!=20_000 or len(new.serialize())!=20_000:
            raise AssertionError("candidate serialization guard failed")
        if old.retrieval_count!=0 or new.retrieval_count!=0:
            raise AssertionError("candidate retrieval guard failed")

        return {
            "pair_index":pair_index,
            "step":step,
            "slow_separation":slow_sep,
            "shared_owner":shared[0],
            "fast_mid":fast_mid.copy(),
            "old_payload":old.serialize(),
            "new_payload":new.serialize(),
            "owner_history":[list(x) for x in owner_history],
            "owner_divergent_steps":owner_divergent_steps,
        }

    return None


def _selected_candidate(root:int):
    life=_build_cached_lifetime(root)
    payload=life["state"].serialize()

    candidates=[]
    for pair_index in range(PAIR_COUNT):
        candidate=_pair_candidate(root,pair_index,life,payload)
        if candidate is not None:
            candidates.append(candidate)

    if not candidates:
        return None,{
            "reason":"no_natural_dormant_state",
        }

    selected=min(
        candidates,
        key=lambda row:(row["step"],row["pair_index"]),
    )

    # Re-check preregistered candidate requirements.
    if not any(a!=b for a,b in selected["owner_history"]):
        raise AssertionError("candidate lacks natural owner divergence history")

    old=IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new=IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f=selected["fast_mid"].copy()
    new.f=selected["fast_mid"].copy()

    old_owner=_owner(old,life)
    new_owner=_owner(new,life)
    if old_owner!=new_owner:
        raise AssertionError("selected candidate baseline is not dormant")

    return {
        "life":life,
        "initial_payload":payload,
        "selected":selected,
        "old":old,
        "new":new,
    },None


def _observability(root:int,state):
    pseudo_pair={
        "life":state["life"],
        "post_payload":state["initial_payload"],
        "base":{"root":root},
    }
    written={"old":state["old"],"new":state["new"]}
    dormant={"fast":state["selected"]["fast_mid"]}
    return e6._transfer_observability_profile(
        pseudo_pair,written,dormant
    )


def _future_rollout(root:int,environment:int,state):
    life=state["life"]
    selected=state["selected"]

    old=IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new=IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f=selected["fast_mid"].copy()
    new.f=selected["fast_mid"].copy()

    if _owner(old,life)!=_owner(new,life):
        raise AssertionError("future baseline is not dormant")

    for step in range(FUTURE_HORIZON):
        seed=_future_seed(root,environment,step)
        vectors=_cached_wash_vectors(seed)
        for branch in (old,new):
            before=branch.s.copy()
            _cached_wash(branch,vectors,seed)
            if not np.array_equal(branch.s,before):
                raise AssertionError("future wash changed slow state")

        old_owner=_owner(old,life)
        new_owner=_owner(new,life)
        if old_owner!=new_owner:
            return {
                "reexpressed":True,
                "first_divergence_step":step,
                "owners":[old_owner,new_owner],
            }

        if old_owner is not None:
            _cached_chapter(
                old,life["worlds"][old_owner],life["coords"][old_owner],quiet=True
            )
            _cached_chapter(
                new,life["worlds"][new_owner],life["coords"][new_owner],quiet=True
            )

    return {
        "reexpressed":False,
        "first_divergence_step":None,
        "owners":None,
    }


def _future_outcome(root:int,state):
    rows=[
        _future_rollout(root,environment,state)
        for environment in range(FUTURE_ENVIRONMENTS)
    ]
    count=sum(row["reexpressed"] for row in rows)
    positive_steps=[
        row["first_divergence_step"]
        for row in rows
        if row["reexpressed"]
    ]
    return {
        "reexpression_count":count,
        "reexpression_rate":count/FUTURE_ENVIRONMENTS,
        "mean_first_divergence_step":(
            statistics.fmean(positive_steps)
            if positive_steps else None
        ),
        "rollouts":rows,
    }


def _run_world(job):
    block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    state,failure=_selected_candidate(root)
    if state is None:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
        }

    obs=_observability(root,state)
    selected=state["selected"]
    public_profile=obs["profile"]

    primary={
        "pair_index":selected["pair_index"],
        "discovery_step":selected["step"],
        "owner_divergent_steps_before_selection":selected["owner_divergent_steps"],
        "slow_separation":selected["slow_separation"],
        "shared_owner":selected["shared_owner"],
        "R_ctx":obs["R_ctx"],
        "R_ctx_raw":obs["R_ctx_raw"],
        "R_ctx_valid":obs["R_ctx_valid"],
        "observability":public_profile,
        "primary_X_q50":obs["primary_X_q50"],
        "primary_eligible":obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "primary_state":primary,
            "primary_exclusion_reason":"insufficient_finite_probe_rays",
        }

    future=_future_outcome(root,state)
    primary["primary_Y_reexpression_rate"]=future["reexpression_rate"]
    primary["future_reexpression_count"]=future["reexpression_count"]
    primary["future_mean_first_divergence_step"]=future["mean_first_divergence_step"]
    primary["future_rollouts"]=future["rollouts"]

    return {
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "primary_state":primary,
        "primary_exclusion_reason":None,
    }


def _average_ranks(values):
    values=np.asarray(values,dtype=float)
    order=np.argsort(values,kind="mergesort")
    ranks=np.empty(len(values),dtype=float)
    i=0
    while i<len(values):
        j=i+1
        while j<len(values) and values[order[j]]==values[order[i]]:
            j+=1
        rank=0.5*((i+1)+j)
        ranks[order[i:j]]=rank
        i=j
    return ranks


def _pearson(x,y):
    x=np.asarray(x,dtype=float)
    y=np.asarray(y,dtype=float)
    x=x-np.mean(x)
    y=y-np.mean(y)
    denom=float(np.linalg.norm(x)*np.linalg.norm(y))
    if denom<=1e-18:
        return math.nan
    return float((x@y)/denom)


def _spearman(x,y):
    return _pearson(_average_ranks(x),_average_ranks(y))


def _stratified_permutation(primary_rows):
    x=np.asarray([
        row["primary_state"]["primary_X_q50"]
        for row in primary_rows
    ],dtype=float)
    y=np.asarray([
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary_rows
    ],dtype=float)
    blocks=np.asarray([row["block"] for row in primary_rows],dtype=int)

    xr=_average_ranks(x)
    yr=_average_ranks(y)
    observed=_pearson(xr,yr)

    if not math.isfinite(observed):
        return {
            "rho":observed,
            "permutations":PRIMARY_PERMUTATIONS,
            "extreme_count":None,
            "p_one_sided":1.0,
            "degenerate":True,
        }

    groups={
        block:np.flatnonzero(blocks==block)
        for block in sorted(set(blocks.tolist()))
    }

    rng=np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme=0
    for _ in range(PRIMARY_PERMUTATIONS):
        perm=yr.copy()
        for ids in groups.values():
            perm[ids]=rng.permutation(yr[ids])
        rho=_pearson(xr,perm)
        if math.isfinite(rho) and rho<=observed:
            extreme+=1

    return {
        "rho":observed,
        "permutations":PRIMARY_PERMUTATIONS,
        "extreme_count":extreme,
        "p_one_sided":(1+extreme)/(1+PRIMARY_PERMUTATIONS),
        "degenerate":False,
    }


def _secondary(primary_rows):
    metrics={
        "discovery_step":lambda s:s["discovery_step"],
        "selected_pair_index":lambda s:s["pair_index"],
        "owner_divergent_steps_before_selection":lambda s:s["owner_divergent_steps_before_selection"],
        "slow_separation":lambda s:s["slow_separation"],
        "R_ctx":lambda s:s["R_ctx"],
        "R_axis":lambda s:s["observability"]["R_axis"],
        "R_axis_over_R_ctx":lambda s:s["observability"]["R_axis_over_R_ctx"],
        "rho_q10":lambda s:s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25":lambda s:s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75":lambda s:s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90":lambda s:s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction":lambda s:s["observability"]["finite_ray_fraction"],
        "future_mean_first_divergence_step":lambda s:s["future_mean_first_divergence_step"],
    }

    out={}
    for name,fn in metrics.items():
        pairs=[]
        for row in primary_rows:
            value=fn(row["primary_state"])
            if value is not None and math.isfinite(float(value)):
                pairs.append((
                    float(value),
                    row["primary_state"]["primary_Y_reexpression_rate"],
                ))
        out[name]={
            "n":len(pairs),
            "spearman_rho":(
                _spearman(
                    [x for x,_ in pairs],
                    [y for _,y in pairs],
                )
                if len(pairs)>=2 else math.nan
            ),
        }

    for multiplier in ("1.0","2.0","4.0","8.0","16.0"):
        pairs=[]
        for row in primary_rows:
            shells=row["primary_state"]["observability"]["shells"]
            if shells is not None:
                pairs.append((
                    shells[multiplier]["exposure_fraction"],
                    row["primary_state"]["primary_Y_reexpression_rate"],
                ))
        out[f"shell_exposure_{multiplier}x"]={
            "n":len(pairs),
            "spearman_rho":(
                _spearman(
                    [x for x,_ in pairs],
                    [y for _,y in pairs],
                )
                if len(pairs)>=2 else math.nan
            ),
        }

    return out


def _prior_roots():
    roots=e7._prior_roots()
    for base in e7.BLOCK_BASES:
        for index in range(e7.WORLDS_PER_BLOCK):
            roots.add(base+1000*index)
    return roots


def _seed_integrity():
    fresh={
        base+1000*index
        for base in BLOCK_BASES
        for index in range(WORLDS_PER_BLOCK)
    }
    if fresh&_prior_roots():
        raise AssertionError("fresh roots overlap prior roots")

    discovery={
        _discovery_seed(root,pair,branch,step)
        for root in fresh
        for pair in range(PAIR_COUNT)
        for branch in range(2)
        for step in range(DISCOVERY_HORIZON)
    }
    future={
        _future_seed(root,environment,step)
        for root in fresh
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(FUTURE_HORIZON)
    }

    expected_discovery=len(fresh)*PAIR_COUNT*2*DISCOVERY_HORIZON
    expected_future=len(fresh)*FUTURE_ENVIRONMENTS*FUTURE_HORIZON
    if len(discovery)!=expected_discovery:
        raise AssertionError("discovery seed collision within fresh plan")
    if len(future)!=expected_future:
        raise AssertionError("future seed collision within fresh plan")
    if discovery&future:
        raise AssertionError("discovery and future seed spaces overlap")

    # Check against spent EI-BASIN-007, 006, 005 and 004 namespaces.
    prior007_roots={
        base+1000*index
        for base in e7.BLOCK_BASES
        for index in range(e7.WORLDS_PER_BLOCK)
    }
    prior007_conditioning={
        e7._conditioning_seed(root,index)
        for root in prior007_roots
        for index in range(e7.CONDITIONING_CONTEXTS)
    }
    prior007_pulses={
        e7._pulse_seed(root,index)
        for root in prior007_roots
        for index in range(e7.PULSES_PER_STATE)
    }

    e6m=e7.e6
    prior006_roots={
        base+1000*index
        for base in e6m.BLOCK_BASES
        for index in range(e6m.WORLDS_PER_BLOCK)
    }
    prior006_conditioning={
        e6m._conditioning_seed(root,index)
        for root in prior006_roots
        for index in range(e6m.CONDITIONING_CONTEXTS)
    }
    prior006_pulses={
        e6m._pulse_seed(root,index)
        for root in prior006_roots
        for index in range(e6m.PULSES_PER_STATE)
    }

    e5=e6m.e5
    prior005_roots={
        base+1000*index
        for base in e5.BLOCK_BASES
        for index in range(e5.WORLDS_PER_BLOCK)
    }
    prior005_conditioning={
        e5._conditioning_seed(root,index)
        for root in prior005_roots
        for index in range(e5.CONDITIONING_CONTEXTS)
    }
    prior005_probes={
        e5._probe_seed(root,index)
        for root in prior005_roots
        for index in range(e5.PROBES_PER_STATE)
    }

    e4=e5.e4
    prior004_roots={
        base+1000*index
        for base in e4.BLOCK_BASES
        for index in range(e4.WORLDS_PER_BLOCK)
    }
    prior004_natural={
        seed
        for root in prior004_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for seed in e4._natural_seeds(root,environment)
    }
    prior004_probes={
        e4._probe_seed(root,environment,step,probe)
        for root in prior004_roots
        for environment in range(e4.NATURAL_ENVIRONMENTS)
        for step in range(e4.HORIZON-1)
        for probe in range(e4.PROBES_PER_STATE)
    }

    prior=(
        prior007_conditioning|prior007_pulses|
        prior006_conditioning|prior006_pulses|
        prior005_conditioning|prior005_probes|
        prior004_natural|prior004_probes
    )
    if discovery&prior or future&prior:
        raise AssertionError("EI-BASIN-008 seeds overlap prior spent namespaces")

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "discovery_seed_count":len(discovery),
        "future_seed_count":len(future),
        "discovery_future_disjoint":True,
        "fresh_seeds_disjoint_prior_spent":True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows,elapsed,hashes):
    primary=[
        row for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
        and row["primary_state"].get("primary_eligible")
    ]

    block_counts={
        block:sum(row["block"]==block for row in primary)
        for block in range(4)
    }
    gate=(
        len(primary)>=PRIMARY_MIN_STATES
        and all(
            block_counts[block]>=PRIMARY_MIN_PER_BLOCK
            for block in range(4)
        )
    )

    if gate:
        result=_stratified_permutation(primary)
        status=(
            "SUPPORT"
            if (
                math.isfinite(result["rho"])
                and result["rho"]<0
                and result["p_one_sided"]<=0.05
            )
            else "NO-SUPPORT"
        )
        secondary=_secondary(primary)
    else:
        result=None
        status="INCONCLUSIVE"
        secondary={}

    exclusions={}
    pair_counts={}
    discovery_steps=[]
    for row in rows:
        exclusion=row.get("primary_exclusion_reason")
        if exclusion is not None:
            exclusions[exclusion]=exclusions.get(exclusion,0)+1
        state=row.get("primary_state")
        if state is not None:
            pair=str(state["pair_index"])
            pair_counts[pair]=pair_counts.get(pair,0)+1
            discovery_steps.append(state["discovery_step"])

    x=[row["primary_state"]["primary_X_q50"] for row in primary]
    y=[row["primary_state"]["primary_Y_reexpression_rate"] for row in primary]
    slow=[row["primary_state"]["slow_separation"] for row in primary]

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "interpretation_guard":(
            "Prospective naturalistic validation only; all prior basin statuses "
            "remain unchanged."
        ),
        "contract_hashes":hashes,
        "elapsed_seconds":elapsed,
        "population":{
            "fresh_worlds":len(rows),
            "natural_dormant_states_found":sum(
                row.get("primary_state") is not None
                for row in rows
            ),
            "primary_states":len(primary),
            "primary_by_block":block_counts,
            "population_gate_pass":gate,
            "primary_exclusion_counts":exclusions,
            "selected_pair_index_counts":pair_counts,
            "operational_occurrence_rate":(
                sum(row.get("primary_state") is not None for row in rows)/len(rows)
            ),
        },
        "discovery_step_summary":({
            "min":min(discovery_steps),
            "median":statistics.median(discovery_steps),
            "mean":statistics.fmean(discovery_steps),
            "max":max(discovery_steps),
        } if discovery_steps else None),
        "primary_predictor":"finite canonical first-exposure radius q50",
        "primary_outcome":"fraction of 16 shared-natural futures reexpressing within 4 steps",
        "primary":result,
        "primary_X_values":x,
        "primary_Y_values":y,
        "outcome_rate_summary":({
            "min":min(y),
            "median":statistics.median(y),
            "mean":statistics.fmean(y),
            "max":max(y),
        } if y else None),
        "slow_separation_summary":({
            "min":min(slow),
            "median":statistics.median(slow),
            "mean":statistics.fmean(slow),
            "max":max(slow),
        } if slow else None),
        "secondary_associations":secondary,
        "seed_integrity":_seed_integrity(),
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "pair_count":PAIR_COUNT,
            "discovery_horizon":DISCOVERY_HORIZON,
            "discovery_namespace":DISCOVERY_NAMESPACE,
            "future_environments":FUTURE_ENVIRONMENTS,
            "future_horizon":FUTURE_HORIZON,
            "future_namespace":FUTURE_NAMESPACE,
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "primary_permutations":PRIMARY_PERMUTATIONS,
            "primary_permutation_seed":PRIMARY_PERMUTATION_SEED,
        },
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--smoke-root",type=int)
    args=parser.parse_args()

    if args.smoke_root is not None:
        state,failure=_selected_candidate(args.smoke_root)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        obs=_observability(args.smoke_root,state)
        future=_future_outcome(args.smoke_root,state)
        selected=state["selected"]
        print(json.dumps({
            "root":args.smoke_root,
            "pair_index":selected["pair_index"],
            "discovery_step":selected["step"],
            "owner_divergent_steps_before_selection":selected["owner_divergent_steps"],
            "slow_separation":selected["slow_separation"],
            "shared_owner":selected["shared_owner"],
            "finite_ray_fraction":obs["profile"]["finite_ray_fraction"],
            "q50":obs["primary_X_q50"],
            "primary_eligible":obs["primary_eligible"],
            "future_reexpression_rate":future["reexpression_rate"],
            "future_mean_first_divergence_step":future["mean_first_divergence_step"],
        },indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity=_seed_integrity()
    hashes={
        "probe_contract_sha256":_sha256(
            "docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md"
        ),
        "preregister_sha256":_sha256(
            "docs/experiments/EI-BASIN-008-naturalistic-preregister-v1.md"
        ),
    }

    jobs=[
        (block,index)
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]

    started=time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        rows=pool.map(_run_world,jobs)
    elapsed=time.perf_counter()-started

    summary=summarize(rows,elapsed,hashes)
    summary["seed_integrity"]=integrity

    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"summary.json").write_text(
        json.dumps(summary,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    with (args.output/"rows.jsonl").open("w",encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
