#!/usr/bin/env python3
"""EI-BASIN-012 post-wash decision-time causal runner."""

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

import ei_basin011_causal_geometry as e11
import ei_basin010_probability_validation as e10
import ei_basin009_incremental_validity as e9
import ei_basin008_naturalistic_prospective as e8
import ei_basin007_exogenous_memory_transfer as e7
import ei_basin006_isotropic_transfer as e6
import ei_basin005_controlled_observability as e5
import ei_basin004_context_observability as e4
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-012-postwash-causal-v1"

BLOCK_BASES=(1_100_726_735,1_110_247_077,1_120_860_509,1_130_745_466)
WORLDS_PER_BLOCK=32

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=1_851_799_912

ALPHA=0.25
MIN_RELATIVE_Q50_GAP=0.05
CANDIDATE_ENVIRONMENTS=16
SELECTED_ENVIRONMENTS=4

FUTURE_HORIZON=4
FUTURE_NAMESPACE=1_978_039_022

PRIMARY_MIN_STATES=48
PRIMARY_MIN_PER_BLOCK=10
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=608_250_207

EVENT_TOL=1e-12


def _discovery_seed(root:int,pair:int,branch:int,step:int)->int:
    return root+DISCOVERY_NAMESPACE+pair*100+branch*40+step


def _future_seed(root:int,environment:int,step:int)->int:
    return root+FUTURE_NAMESPACE+environment*20+step


def _with_discovery_namespace(root:int):
    old=e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE=DISCOVERY_NAMESPACE
    try:
        return e9._selected_candidate(root)
    finally:
        e9.DISCOVERY_NAMESPACE=old


def _canonical_ray_rows(fast,s_old,s_new,life):
    basis,_,_=e9.e6.observability._canonical_basis(life)
    rows=[]
    for axis,vector in enumerate(basis):
        for sign in (+1,-1):
            direction=sign*vector
            rho=e9.e6.observability._first_ray_exposure(
                fast,s_old,s_new,direction,life
            )
            rows.append({
                "axis":axis,
                "sign":sign,
                "direction":direction,
                "rho":float(rho),
            })
    return rows


def _q50_from_rows(rows):
    finite=[row["rho"] for row in rows if math.isfinite(row["rho"])]
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite,dtype=float),0.5))


def _q50_at(fast,s_old,s_new,life):
    return _q50_from_rows(
        _canonical_ray_rows(fast,s_old,s_new,life)
    )


def _postwash_intervention(root:int,environment:int,state):
    life=state["life"]
    selected=state["selected"]

    old=IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new=IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f=selected["fast_mid"].copy()
    new.f=selected["fast_mid"].copy()

    seed=_future_seed(root,environment,0)
    vectors=_cached_wash_vectors(seed)
    for branch in (old,new):
        slow_before=branch.s.copy()
        _cached_wash(branch,vectors,seed)
        if not np.array_equal(branch.s,slow_before):
            raise AssertionError("step-0 wash changed slow state")

    if not np.array_equal(old.f,new.f):
        raise AssertionError("shared step-0 wash diverged fast context")

    post_old_payload=old.serialize()
    post_new_payload=new.serialize()
    fast0=old.f.copy()

    owner0=e9.e6.observability._decision_pair(
        fast0,old.s,new.s,life
    )
    if owner0[0]!=owner0[1]:
        return None,{"reason":"postwash_baseline_reexpressed"}

    rows=_canonical_ray_rows(fast0,old.s,new.s,life)
    q0=_q50_from_rows(rows)
    if not (math.isfinite(q0) and q0>EVENT_TOL):
        return None,{"reason":"postwash_q50_invalid"}

    finite=[row for row in rows if math.isfinite(row["rho"])]
    chosen=min(
        finite,
        key=lambda row:(
            abs(row["rho"]-q0),
            row["axis"],
            0 if row["sign"]==+1 else 1,
        ),
    )

    direction=np.asarray(chosen["direction"],dtype=float)
    direction_norm=float(np.linalg.norm(direction))
    if abs(direction_norm-1.0)>1e-10:
        raise AssertionError("postwash treatment direction not unit norm")

    delta=ALPHA*q0
    plus=fast0+delta*direction
    minus=fast0-delta*direction

    plus_disp=float(np.linalg.norm(plus-fast0))
    minus_disp=float(np.linalg.norm(minus-fast0))
    if abs(plus_disp-minus_disp)>1e-10:
        raise AssertionError("postwash treatment not symmetric")

    owner_plus=e9.e6.observability._decision_pair(
        plus,old.s,new.s,life
    )
    owner_minus=e9.e6.observability._decision_pair(
        minus,old.s,new.s,life
    )
    if owner_plus!=owner0 or owner_minus!=owner0:
        return None,{
            "reason":"postwash_intervention_owner_changed",
            "owner0":list(owner0),
            "owner_plus":list(owner_plus),
            "owner_minus":list(owner_minus),
        }

    q_plus=_q50_at(plus,old.s,new.s,life)
    q_minus=_q50_at(minus,old.s,new.s,life)
    if not (math.isfinite(q_plus) and math.isfinite(q_minus)):
        return None,{"reason":"postwash_intervention_q50_nonfinite"}

    if q_plus<q_minus:
        low_fast,high_fast=plus,minus
        q_low,q_high=q_plus,q_minus
        low_endpoint,high_endpoint="plus","minus"
    else:
        low_fast,high_fast=minus,plus
        q_low,q_high=q_minus,q_plus
        low_endpoint,high_endpoint="minus","plus"

    if not (q_low<q0<q_high):
        return None,{
            "reason":"postwash_intervention_not_bracketing",
            "q0":q0,
            "q_low":q_low,
            "q_high":q_high,
        }

    relative_gap=(q_high-q_low)/q0
    if relative_gap<MIN_RELATIVE_Q50_GAP:
        return None,{
            "reason":"postwash_intervention_gap_too_small",
            "q0":q0,
            "q_low":q_low,
            "q_high":q_high,
            "relative_gap":relative_gap,
        }

    return {
        "environment":environment,
        "post_old_payload":post_old_payload,
        "post_new_payload":post_new_payload,
        "owner0":owner0[0],
        "q0":q0,
        "q_plus":q_plus,
        "q_minus":q_minus,
        "q_low":q_low,
        "q_high":q_high,
        "relative_gap":relative_gap,
        "ray_axis":chosen["axis"],
        "ray_sign":chosen["sign"],
        "ray_rho":chosen["rho"],
        "direction_norm":direction_norm,
        "delta":delta,
        "plus_displacement":plus_disp,
        "minus_displacement":minus_disp,
        "low_endpoint":low_endpoint,
        "high_endpoint":high_endpoint,
        "low_fast":low_fast,
        "high_fast":high_fast,
    },None


def _instantiate_treated_arm(intervention,arm:str):
    old=IntrinsicOperatorConsolidation.restore(
        intervention["post_old_payload"]
    )
    new=IntrinsicOperatorConsolidation.restore(
        intervention["post_new_payload"]
    )
    fast=(
        intervention["low_fast"]
        if arm=="low"
        else intervention["high_fast"]
    )
    old.f=np.asarray(fast,dtype=float).copy()
    new.f=np.asarray(fast,dtype=float).copy()
    return old,new


def _apply_step0_common_chapter(state,intervention,arm:str):
    life=state["life"]
    old,new=_instantiate_treated_arm(intervention,arm)

    old_owner=e9._owner(old,life)
    new_owner=e9._owner(new,life)
    owner0=intervention["owner0"]
    if old_owner!=owner0 or new_owner!=owner0:
        raise AssertionError("treated arm owner changed before step-0 chapter")

    pre_sep=float(np.linalg.norm(new.s-old.s))
    if owner0 is not None:
        _cached_chapter(
            old,life["worlds"][owner0],life["coords"][owner0],quiet=True
        )
        _cached_chapter(
            new,life["worlds"][owner0],life["coords"][owner0],quiet=True
        )
    post_sep=float(np.linalg.norm(new.s-old.s))

    return old,new,{
        "owner0":owner0,
        "pre_chapter_slow_separation":pre_sep,
        "post_chapter_slow_separation":post_sep,
        "slow_separation_change":post_sep-pre_sep,
    }


def _downstream_outcome(root:int,environment:int,state,intervention,arm:str):
    life=state["life"]
    old,new,chapter_info=_apply_step0_common_chapter(
        state,intervention,arm
    )

    for step in (1,2,3):
        seed=_future_seed(root,environment,step)
        vectors=_cached_wash_vectors(seed)
        for branch in (old,new):
            slow_before=branch.s.copy()
            _cached_wash(branch,vectors,seed)
            if not np.array_equal(branch.s,slow_before):
                raise AssertionError("downstream wash changed slow state")

        old_owner=e9._owner(old,life)
        new_owner=e9._owner(new,life)
        if old_owner!=new_owner:
            return {
                "reexpressed":True,
                "first_divergence_step":step,
                "owners":[old_owner,new_owner],
                **chapter_info,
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
        **chapter_info,
    }


def _run_world(job):
    block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    state,failure=_with_discovery_namespace(root)
    if state is None:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "natural_state_found":False,
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
        }

    obs=e9._observability(root,state)
    selected=state["selected"]
    natural={
        "pair_index":selected["pair_index"],
        "discovery_step":selected["step"],
        "owner_divergent_steps_before_selection":selected[
            "owner_divergent_steps"
        ],
        "slow_separation":selected["slow_separation"],
        "shared_owner":selected["shared_owner"],
        "baseline_q50":obs["primary_X_q50"],
        "primary_eligible":obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "natural_state_found":True,
            "natural_state":natural,
            "primary_state":None,
            "primary_exclusion_reason":"insufficient_finite_probe_rays",
        }

    eligible=[]
    failures=[]
    for environment in range(CANDIDATE_ENVIRONMENTS):
        intervention,failure=_postwash_intervention(
            root,environment,state
        )
        if intervention is None:
            failures.append({
                "environment":environment,
                **failure,
            })
        else:
            eligible.append(intervention)

    if len(eligible)<SELECTED_ENVIRONMENTS:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "natural_state_found":True,
            "natural_state":natural,
            "primary_state":None,
            "eligible_environment_count":len(eligible),
            "environment_failures":failures,
            "primary_exclusion_reason":"insufficient_postwash_intervention_environments",
        }

    selected_envs=eligible[:SELECTED_ENVIRONMENTS]
    env_results=[]
    low_count=0
    high_count=0

    for intervention in selected_envs:
        environment=intervention["environment"]

        # Arm labels are fixed entirely from pre-outcome post-wash geometry.
        low=_downstream_outcome(
            root,environment,state,intervention,"low"
        )
        high=_downstream_outcome(
            root,environment,state,intervention,"high"
        )

        low_count+=int(low["reexpressed"])
        high_count+=int(high["reexpressed"])

        public_intervention={
            key:value
            for key,value in intervention.items()
            if key not in (
                "post_old_payload",
                "post_new_payload",
                "low_fast",
                "high_fast",
            )
        }
        env_results.append({
            "environment":environment,
            "intervention":public_intervention,
            "low":low,
            "high":high,
        })

    rate_low=low_count/SELECTED_ENVIRONMENTS
    rate_high=high_count/SELECTED_ENVIRONMENTS

    primary={
        **natural,
        "eligible_environment_count":len(eligible),
        "selected_environment_indices":[
            row["environment"] for row in selected_envs
        ],
        "rate_low":rate_low,
        "rate_high":rate_high,
        "primary_delta":rate_low-rate_high,
        "low_count":low_count,
        "high_count":high_count,
        "environment_results":env_results,
        "environment_failures":failures,
    }

    return {
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "natural_state_found":True,
        "natural_state":natural,
        "primary_state":primary,
        "primary_exclusion_reason":None,
    }


def _sign_flip(deltas):
    deltas=np.asarray(deltas,dtype=float)
    observed=float(np.mean(deltas))
    rng=np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme=0

    remaining=PRIMARY_PERMUTATIONS
    chunk=10_000
    while remaining:
        n=min(chunk,remaining)
        signs=rng.integers(
            0,2,size=(n,len(deltas)),dtype=np.int8
        )
        signs=2.0*signs-1.0
        means=np.mean(signs*deltas,axis=1)
        extreme+=int(np.sum(means>=observed))
        remaining-=n

    return {
        "mean_delta":observed,
        "permutations":PRIMARY_PERMUTATIONS,
        "extreme_count":extreme,
        "p_one_sided":(1+extreme)/(1+PRIMARY_PERMUTATIONS),
    }


def _prior_roots():
    roots=e11._prior_roots()
    for base in e11.BLOCK_BASES:
        for index in range(e11.WORLDS_PER_BLOCK):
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
        for environment in range(CANDIDATE_ENVIRONMENTS)
        for step in range(FUTURE_HORIZON)
    }

    if len(discovery)!=len(fresh)*PAIR_COUNT*2*DISCOVERY_HORIZON:
        raise AssertionError("fresh discovery seed collision")
    if len(future)!=len(fresh)*CANDIDATE_ENVIRONMENTS*FUTURE_HORIZON:
        raise AssertionError("fresh future seed collision")
    if discovery&future:
        raise AssertionError("fresh discovery/future overlap")

    prior_spaces=[]

    # EI-BASIN-011
    roots={b+1000*i for b in e11.BLOCK_BASES for i in range(e11.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        e11._discovery_seed(r,p,br,t)
        for r in roots
        for p in range(e11.PAIR_COUNT)
        for br in range(2)
        for t in range(e11.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        e11._future_seed(r,env,t)
        for r in roots
        for env in range(e11.FUTURE_ENVIRONMENTS)
        for t in range(e11.FUTURE_HORIZON)
    })

    # EI-BASIN-010
    roots={b+1000*i for b in e10.BLOCK_BASES for i in range(e10.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        r+e10.DISCOVERY_NAMESPACE+p*100+br*40+t
        for r in roots
        for p in range(e10.PAIR_COUNT)
        for br in range(2)
        for t in range(e10.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        r+e10.FUTURE_NAMESPACE+env*20+t
        for r in roots
        for env in range(e10.FUTURE_ENVIRONMENTS)
        for t in range(e10.FUTURE_HORIZON)
    })

    # EI-BASIN-009
    roots={b+1000*i for b in e9.BLOCK_BASES for i in range(e9.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        r+e9.DISCOVERY_NAMESPACE+p*100+br*40+t
        for r in roots
        for p in range(e9.PAIR_COUNT)
        for br in range(2)
        for t in range(e9.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        r+e9.FUTURE_NAMESPACE+env*20+t
        for r in roots
        for env in range(e9.FUTURE_ENVIRONMENTS)
        for t in range(e9.FUTURE_HORIZON)
    })

    # EI-BASIN-008
    roots={b+1000*i for b in e8.BLOCK_BASES for i in range(e8.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        r+e8.DISCOVERY_NAMESPACE+p*100+br*40+t
        for r in roots
        for p in range(e8.PAIR_COUNT)
        for br in range(2)
        for t in range(e8.DISCOVERY_HORIZON)
    })
    prior_spaces.append({
        r+e8.FUTURE_NAMESPACE+env*20+t
        for r in roots
        for env in range(e8.FUTURE_ENVIRONMENTS)
        for t in range(e8.FUTURE_HORIZON)
    })

    # EI-BASIN-007
    roots={b+1000*i for b in e7.BLOCK_BASES for i in range(e7.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        e7._conditioning_seed(r,j)
        for r in roots for j in range(e7.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e7._pulse_seed(r,j)
        for r in roots for j in range(e7.PULSES_PER_STATE)
    })

    # EI-BASIN-006
    roots={b+1000*i for b in e6.BLOCK_BASES for i in range(e6.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        e6._conditioning_seed(r,j)
        for r in roots for j in range(e6.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e6._pulse_seed(r,j)
        for r in roots for j in range(e6.PULSES_PER_STATE)
    })

    # EI-BASIN-005
    roots={b+1000*i for b in e5.BLOCK_BASES for i in range(e5.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        e5._conditioning_seed(r,j)
        for r in roots for j in range(e5.CONDITIONING_CONTEXTS)
    })
    prior_spaces.append({
        e5._probe_seed(r,j)
        for r in roots for j in range(e5.PROBES_PER_STATE)
    })

    # EI-BASIN-004
    roots={b+1000*i for b in e4.BLOCK_BASES for i in range(e4.WORLDS_PER_BLOCK)}
    prior_spaces.append({
        seed
        for r in roots
        for env in range(e4.NATURAL_ENVIRONMENTS)
        for seed in e4._natural_seeds(r,env)
    })
    prior_spaces.append({
        e4._probe_seed(r,env,step,probe)
        for r in roots
        for env in range(e4.NATURAL_ENVIRONMENTS)
        for step in range(e4.HORIZON-1)
        for probe in range(e4.PROBES_PER_STATE)
    })

    for prior in prior_spaces:
        if discovery&prior or future&prior:
            raise AssertionError(
                "EI-BASIN-012 seed overlap with prior spent namespace"
            )

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "discovery_seed_count":len(discovery),
        "future_seed_count":len(future),
        "discovery_future_disjoint":True,
        "fresh_seeds_disjoint_checked_prior":True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows,elapsed,hashes):
    primary=[
        row for row in rows
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    block_counts={
        block:sum(row["block"]==block for row in primary)
        for block in range(4)
    }
    population_gate=(
        len(primary)>=PRIMARY_MIN_STATES
        and all(
            block_counts[block]>=PRIMARY_MIN_PER_BLOCK
            for block in range(4)
        )
    )

    if population_gate:
        deltas=[row["primary_state"]["primary_delta"] for row in primary]
        result=_sign_flip(deltas)
        status=(
            "SUPPORT"
            if (
                result["mean_delta"]>0.0
                and result["p_one_sided"]<=0.05
            )
            else "NO-SUPPORT"
        )
    else:
        result=None
        status="INCONCLUSIVE"

    exclusions={}
    natural_count=0
    eligible_counts=[]
    rates_low=[]
    rates_high=[]
    gaps=[]
    delta_signs={"positive":0,"zero":0,"negative":0}
    low_only=0
    high_only=0
    plus_low=0
    minus_low=0
    step0_slow_change_low=[]
    step0_slow_change_high=[]

    for row in rows:
        if row.get("natural_state_found"):
            natural_count+=1
        reason=row.get("primary_exclusion_reason")
        if reason is not None:
            exclusions[reason]=exclusions.get(reason,0)+1

        state=row.get("primary_state")
        if state is None:
            continue

        eligible_counts.append(state["eligible_environment_count"])
        rates_low.append(state["rate_low"])
        rates_high.append(state["rate_high"])
        delta=state["primary_delta"]
        if delta>0:
            delta_signs["positive"]+=1
        elif delta<0:
            delta_signs["negative"]+=1
        else:
            delta_signs["zero"]+=1

        for env in state["environment_results"]:
            inter=env["intervention"]
            gaps.append(inter["relative_gap"])
            if inter["low_endpoint"]=="plus":
                plus_low+=1
            else:
                minus_low+=1

            lo=env["low"]["reexpressed"]
            hi=env["high"]["reexpressed"]
            if lo and not hi:
                low_only+=1
            if hi and not lo:
                high_only+=1

            step0_slow_change_low.append(
                env["low"]["slow_separation_change"]
            )
            step0_slow_change_high.append(
                env["high"]["slow_separation_change"]
            )

    secondary={}
    if primary:
        secondary={
            "rate_low_mean":float(np.mean(rates_low)),
            "rate_high_mean":float(np.mean(rates_high)),
            "rate_low_median":float(np.median(rates_low)),
            "rate_high_median":float(np.median(rates_high)),
            "delta_sign_counts":delta_signs,
            "eligible_environment_count_summary":{
                "min":min(eligible_counts),
                "median":float(np.median(eligible_counts)),
                "mean":float(np.mean(eligible_counts)),
                "max":max(eligible_counts),
            },
            "selected_environment_relative_gap_summary":{
                "min":float(np.min(gaps)),
                "median":float(np.median(gaps)),
                "mean":float(np.mean(gaps)),
                "max":float(np.max(gaps)),
            },
            "environment_discordance":{
                "low_only":low_only,
                "high_only":high_only,
            },
            "low_endpoint_counts":{
                "plus":plus_low,
                "minus":minus_low,
            },
            "step0_chapter_slow_separation_change":{
                "low_mean":float(np.mean(step0_slow_change_low)),
                "high_mean":float(np.mean(step0_slow_change_high)),
                "low_median":float(np.median(step0_slow_change_low)),
                "high_median":float(np.median(step0_slow_change_high)),
            },
        }

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "interpretation_guard":(
            "Post-wash decision-time causal intervention only; "
            "EI-BASIN-011 remains NO-SUPPORT and prior statuses are unchanged."
        ),
        "contract_hashes":hashes,
        "elapsed_seconds":elapsed,
        "population":{
            "fresh_worlds":len(rows),
            "natural_dormant_states_found":natural_count,
            "primary_causal_states":len(primary),
            "primary_by_block":block_counts,
            "population_gate_pass":population_gate,
            "primary_exclusion_counts":exclusions,
            "natural_occurrence_rate":natural_count/len(rows),
            "primary_causal_yield_rate":len(primary)/len(rows),
        },
        "primary":result,
        "secondary":secondary,
        "seed_integrity":_seed_integrity(),
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "pair_count":PAIR_COUNT,
            "discovery_horizon":DISCOVERY_HORIZON,
            "discovery_namespace":DISCOVERY_NAMESPACE,
            "alpha":ALPHA,
            "min_relative_q50_gap":MIN_RELATIVE_Q50_GAP,
            "candidate_environments":CANDIDATE_ENVIRONMENTS,
            "selected_environments":SELECTED_ENVIRONMENTS,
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
        state,failure=_with_discovery_namespace(args.smoke_root)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)

        obs=e9._observability(args.smoke_root,state)
        if not obs["primary_eligible"]:
            print(json.dumps(
                {"reason":"insufficient_finite_probe_rays"},
                indent=2,
            ))
            raise SystemExit(1)

        eligible=[]
        failures=[]
        for env in range(CANDIDATE_ENVIRONMENTS):
            inter,fail=_postwash_intervention(
                args.smoke_root,env,state
            )
            if inter is None:
                failures.append({"environment":env,**fail})
            else:
                eligible.append(inter)

        if len(eligible)<SELECTED_ENVIRONMENTS:
            print(json.dumps({
                "reason":"insufficient_postwash_intervention_environments",
                "eligible_count":len(eligible),
                "failures":failures,
            },indent=2,sort_keys=True))
            raise SystemExit(1)

        selected_envs=eligible[:SELECTED_ENVIRONMENTS]
        rows=[]
        for inter in selected_envs:
            env=inter["environment"]
            low=_downstream_outcome(
                args.smoke_root,env,state,inter,"low"
            )
            high=_downstream_outcome(
                args.smoke_root,env,state,inter,"high"
            )
            rows.append({
                "environment":env,
                "q0":inter["q0"],
                "q_low":inter["q_low"],
                "q_high":inter["q_high"],
                "relative_gap":inter["relative_gap"],
                "low_reexpressed":low["reexpressed"],
                "high_reexpressed":high["reexpressed"],
                "low_step0_slow_change":low[
                    "slow_separation_change"
                ],
                "high_step0_slow_change":high[
                    "slow_separation_change"
                ],
            })

        print(json.dumps({
            "root":args.smoke_root,
            "eligible_count":len(eligible),
            "selected_environment_indices":[
                row["environment"] for row in rows
            ],
            "rows":rows,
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
            "docs/experiments/EI-BASIN-012-postwash-causal-preregister-v1.md"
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
