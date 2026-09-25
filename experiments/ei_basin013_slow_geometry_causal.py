#!/usr/bin/env python3
"""EI-BASIN-013 q50-targeted slow-geometry causal runner."""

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

import ei_basin012_postwash_causal as e12
import ei_basin011_causal_geometry as e11
import ei_basin010_probability_validation as e10
import ei_basin009_incremental_validity as e9
import ei_basin008_naturalistic_prospective as e8
import ei_basin007_exogenous_memory_transfer as e7
import ei_basin006_isotropic_transfer as e6
import ei_basin005_controlled_observability as e5
import ei_basin004_context_observability as e4
from folunar.ei_basin002 import _apply_s_only
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-013-slow-geometry-causal-v1"

BLOCK_BASES=(1_200_360_618,1_210_248_322,1_220_286_981,1_230_152_815)
WORLDS_PER_BLOCK=32

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=2_254_287_653

ANGLE_DEG=15.0
THETA=math.radians(ANGLE_DEG)
MIN_RELATIVE_Q50_GAP=0.10
INVARIANT_TOL=1e-9

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=2_371_582_875

PRIMARY_MIN_STATES=48
PRIMARY_MIN_PER_BLOCK=10
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=3_830_432_563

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


def _q50(fast,s_old,s_new,life):
    basis,_,_=e9.e6.observability._canonical_basis(life)
    finite=[]
    for vector in basis:
        for sign in (+1,-1):
            rho=e9.e6.observability._first_ray_exposure(
                fast,s_old,s_new,sign*vector,life
            )
            if math.isfinite(rho):
                finite.append(float(rho))
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite,dtype=float),.5))


def _axis_rotation_geometry(m,d,axis_vector):
    mnorm=float(np.linalg.norm(m))
    mhat=m/mnorm if mnorm>EVENT_TOL else None

    if mhat is None:
        d_parallel=np.zeros_like(d)
        d_perp=d.copy()
    else:
        d_parallel=float(d@mhat)*mhat
        d_perp=d-d_parallel

    pnorm=float(np.linalg.norm(d_perp))
    if pnorm<=EVENT_TOL:
        return None

    phat=d_perp/pnorm
    residual=np.asarray(axis_vector,dtype=float).copy()
    if mhat is not None:
        residual-=float(residual@mhat)*mhat
    residual-=float(residual@phat)*phat
    rnorm=float(np.linalg.norm(residual))
    if rnorm<=1e-10:
        return None

    return {
        "d_parallel":d_parallel,
        "d_perp":d_perp,
        "d_perp_norm":pnorm,
        "u":residual/rnorm,
        "transverse_residual_norm":rnorm,
    }


def _rotated_targets(s_old,s_new,geom,sign):
    m=.5*(s_old+s_new)
    rotated_perp=(
        math.cos(THETA)*geom["d_perp"]
        +sign*math.sin(THETA)*geom["d_perp_norm"]*geom["u"]
    )
    d_new=geom["d_parallel"]+rotated_perp
    return m-.5*d_new,m+.5*d_new


def _invariant_errors(s_old,s_new,t_old,t_new):
    m=.5*(s_old+s_new)
    d=s_new-s_old
    return {
        "midpoint":float(np.linalg.norm(.5*(t_old+t_new)-m)),
        "separation":abs(
            float(np.linalg.norm(t_new-t_old))
            -float(np.linalg.norm(d))
        ),
        "old_norm":abs(
            float(np.linalg.norm(t_old))
            -float(np.linalg.norm(s_old))
        ),
        "new_norm":abs(
            float(np.linalg.norm(t_new))
            -float(np.linalg.norm(s_new))
        ),
    }


def _apply_targets(state,t_old,t_new):
    base_old_payload=state["old"].serialize()
    base_new_payload=state["new"].serialize()
    s_old=state["old"].s.copy()
    s_new=state["new"].s.copy()

    old,old_only_s=_apply_s_only(
        base_old_payload,t_old-s_old
    )
    new,new_only_s=_apply_s_only(
        base_new_payload,t_new-s_new
    )
    if not old_only_s or not new_only_s:
        raise AssertionError("_apply_s_only semantic guard failed")
    if not np.allclose(old.s,t_old,atol=1e-12,rtol=0.0):
        raise AssertionError("old target slow mismatch")
    if not np.allclose(new.s,t_new,atol=1e-12,rtol=0.0):
        raise AssertionError("new target slow mismatch")
    return old,new


def _construct_intervention(root:int,state):
    life=state["life"]
    fast=state["selected"]["fast_mid"].copy()
    s_old=state["old"].s.copy()
    s_new=state["new"].s.copy()

    owner0=e9.e6.observability._decision_pair(
        fast,s_old,s_new,life
    )
    if owner0[0]!=owner0[1]:
        raise AssertionError("baseline natural state not dormant")

    obs=e9._observability(root,state)
    q0=float(obs["primary_X_q50"])
    if not (obs["primary_eligible"] and math.isfinite(q0) and q0>EVENT_TOL):
        return None,{"reason":"insufficient_finite_probe_rays"}

    m=.5*(s_old+s_new)
    d=s_new-s_old
    basis,_,_=e9.e6.observability._canonical_basis(life)

    candidates=[]
    max_invariant_error=0.0

    for axis,vector in enumerate(basis):
        geom=_axis_rotation_geometry(m,d,vector)
        if geom is None:
            continue

        plus_old,plus_new=_rotated_targets(
            s_old,s_new,geom,+1
        )
        minus_old,minus_new=_rotated_targets(
            s_old,s_new,geom,-1
        )

        plus_errors=_invariant_errors(
            s_old,s_new,plus_old,plus_new
        )
        minus_errors=_invariant_errors(
            s_old,s_new,minus_old,minus_new
        )
        local_max=max(
            *plus_errors.values(),
            *minus_errors.values(),
        )
        max_invariant_error=max(max_invariant_error,local_max)
        if local_max>INVARIANT_TOL:
            continue

        plus_old_state,plus_new_state=_apply_targets(
            state,plus_old,plus_new
        )
        minus_old_state,minus_new_state=_apply_targets(
            state,minus_old,minus_new
        )

        owner_plus=e9.e6.observability._decision_pair(
            fast,plus_old_state.s,plus_new_state.s,life
        )
        owner_minus=e9.e6.observability._decision_pair(
            fast,minus_old_state.s,minus_new_state.s,life
        )
        if owner_plus!=owner0 or owner_minus!=owner0:
            continue

        q_plus=_q50(
            fast,plus_old_state.s,plus_new_state.s,life
        )
        q_minus=_q50(
            fast,minus_old_state.s,minus_new_state.s,life
        )
        if not (math.isfinite(q_plus) and math.isfinite(q_minus)):
            continue

        q_low=min(q_plus,q_minus)
        q_high=max(q_plus,q_minus)
        if not (q_low<q0<q_high):
            continue

        relative_gap=(q_high-q_low)/q0
        candidates.append({
            "axis":axis,
            "relative_gap":relative_gap,
            "q_plus":q_plus,
            "q_minus":q_minus,
            "q_low":q_low,
            "q_high":q_high,
            "plus_old":plus_old,
            "plus_new":plus_new,
            "minus_old":minus_old,
            "minus_new":minus_new,
            "plus_errors":plus_errors,
            "minus_errors":minus_errors,
            "transverse_residual_norm":geom[
                "transverse_residual_norm"
            ],
        })

    if not candidates:
        return None,{
            "reason":"slow_geometry_no_bracketing_axis",
            "q0":q0,
            "max_invariant_error":max_invariant_error,
        }

    chosen=max(
        candidates,
        key=lambda row:(row["relative_gap"],-row["axis"]),
    )

    if chosen["relative_gap"]<MIN_RELATIVE_Q50_GAP:
        return None,{
            "reason":"slow_geometry_gap_too_small",
            "q0":q0,
            "best_relative_gap":chosen["relative_gap"],
            "candidate_axis_count":len(candidates),
            "max_invariant_error":max_invariant_error,
        }

    if chosen["q_plus"]<chosen["q_minus"]:
        low_label="plus"
        low_old,low_new=chosen["plus_old"],chosen["plus_new"]
        high_old,high_new=chosen["minus_old"],chosen["minus_new"]
        low_errors,high_errors=chosen["plus_errors"],chosen["minus_errors"]
    else:
        low_label="minus"
        low_old,low_new=chosen["minus_old"],chosen["minus_new"]
        high_old,high_new=chosen["plus_old"],chosen["plus_new"]
        low_errors,high_errors=chosen["minus_errors"],chosen["plus_errors"]

    low_old_state,low_new_state=_apply_targets(
        state,low_old,low_new
    )
    high_old_state,high_new_state=_apply_targets(
        state,high_old,high_new
    )

    # Final owner and non-s intervention guards.
    low_owner=e9.e6.observability._decision_pair(
        fast,low_old_state.s,low_new_state.s,life
    )
    high_owner=e9.e6.observability._decision_pair(
        fast,high_old_state.s,high_new_state.s,life
    )
    if low_owner!=owner0 or high_owner!=owner0:
        raise AssertionError("chosen slow intervention owner guard failed")

    return {
        "owner0":owner0[0],
        "q0":q0,
        "q_low":chosen["q_low"],
        "q_high":chosen["q_high"],
        "relative_gap":chosen["relative_gap"],
        "axis":chosen["axis"],
        "candidate_axis_count":len(candidates),
        "transverse_residual_norm":chosen[
            "transverse_residual_norm"
        ],
        "low_rotation":low_label,
        "high_rotation":"minus" if low_label=="plus" else "plus",
        "low_errors":low_errors,
        "high_errors":high_errors,
        "max_invariant_error":max(
            *low_errors.values(),*high_errors.values()
        ),
        "low_old_payload":low_old_state.serialize(),
        "low_new_payload":low_new_state.serialize(),
        "high_old_payload":high_old_state.serialize(),
        "high_new_payload":high_new_state.serialize(),
    },None


def _future_rollout(root:int,environment:int,state,intervention,arm:str):
    life=state["life"]
    if arm=="low":
        old=IntrinsicOperatorConsolidation.restore(
            intervention["low_old_payload"]
        )
        new=IntrinsicOperatorConsolidation.restore(
            intervention["low_new_payload"]
        )
    else:
        old=IntrinsicOperatorConsolidation.restore(
            intervention["high_old_payload"]
        )
        new=IntrinsicOperatorConsolidation.restore(
            intervention["high_new_payload"]
        )

    owner_old=e9._owner(old,life)
    owner_new=e9._owner(new,life)
    if owner_old!=intervention["owner0"] or owner_new!=intervention["owner0"]:
        raise AssertionError("treated future baseline owner mismatch")

    for step in range(FUTURE_HORIZON):
        seed=_future_seed(root,environment,step)
        vectors=_cached_wash_vectors(seed)
        for branch in (old,new):
            before=branch.s.copy()
            _cached_wash(branch,vectors,seed)
            if not np.array_equal(branch.s,before):
                raise AssertionError("future wash changed slow state")

        old_owner=e9._owner(old,life)
        new_owner=e9._owner(new,life)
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


def _paired_future(root:int,state,intervention):
    low_rows=[]
    high_rows=[]
    for environment in range(FUTURE_ENVIRONMENTS):
        low_rows.append(_future_rollout(
            root,environment,state,intervention,"low"
        ))
        high_rows.append(_future_rollout(
            root,environment,state,intervention,"high"
        ))

    low_count=sum(r["reexpressed"] for r in low_rows)
    high_count=sum(r["reexpressed"] for r in high_rows)

    low_only=sum(
        lo["reexpressed"] and not hi["reexpressed"]
        for lo,hi in zip(low_rows,high_rows)
    )
    high_only=sum(
        hi["reexpressed"] and not lo["reexpressed"]
        for lo,hi in zip(low_rows,high_rows)
    )

    return {
        "low_count":low_count,
        "high_count":high_count,
        "rate_low":low_count/FUTURE_ENVIRONMENTS,
        "rate_high":high_count/FUTURE_ENVIRONMENTS,
        "delta":(low_count-high_count)/FUTURE_ENVIRONMENTS,
        "low_only_environment_count":low_only,
        "high_only_environment_count":high_only,
        "low_rollouts":low_rows,
        "high_rollouts":high_rows,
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
    natural={
        "pair_index":state["selected"]["pair_index"],
        "discovery_step":state["selected"]["step"],
        "owner_divergent_steps_before_selection":state[
            "selected"
        ]["owner_divergent_steps"],
        "slow_separation":state["selected"]["slow_separation"],
        "shared_owner":state["selected"]["shared_owner"],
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

    intervention,failure=_construct_intervention(root,state)
    if intervention is None:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "natural_state_found":True,
            "natural_state":natural,
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
            "intervention_failure":failure,
        }

    # Arm labels and all slow geometry are frozen before future outcomes.
    future=_paired_future(root,state,intervention)

    public_intervention={
        key:value
        for key,value in intervention.items()
        if not key.endswith("_payload")
    }

    primary={
        **natural,
        "intervention":public_intervention,
        "rate_low":future["rate_low"],
        "rate_high":future["rate_high"],
        "primary_delta":future["delta"],
        "low_count":future["low_count"],
        "high_count":future["high_count"],
        "low_only_environment_count":future[
            "low_only_environment_count"
        ],
        "high_only_environment_count":future[
            "high_only_environment_count"
        ],
        "low_rollouts":future["low_rollouts"],
        "high_rollouts":future["high_rollouts"],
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
    roots=e12._prior_roots()
    for base in e12.BLOCK_BASES:
        for index in range(e12.WORLDS_PER_BLOCK):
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
    if len(discovery)!=len(fresh)*PAIR_COUNT*2*DISCOVERY_HORIZON:
        raise AssertionError("fresh discovery seed collision")
    if len(future)!=len(fresh)*FUTURE_ENVIRONMENTS*FUTURE_HORIZON:
        raise AssertionError("fresh future seed collision")
    if discovery&future:
        raise AssertionError("fresh discovery/future overlap")

    # Directly check prior EI-BASIN-012. Its own audit recursively covers
    # earlier spent namespaces, but we also retain the explicit root-chain guard.
    roots={
        b+1000*i
        for b in e12.BLOCK_BASES
        for i in range(e12.WORLDS_PER_BLOCK)
    }
    prior012_disc={
        e12._discovery_seed(r,p,br,t)
        for r in roots
        for p in range(e12.PAIR_COUNT)
        for br in range(2)
        for t in range(e12.DISCOVERY_HORIZON)
    }
    prior012_fut={
        e12._future_seed(r,env,t)
        for r in roots
        for env in range(e12.CANDIDATE_ENVIRONMENTS)
        for t in range(e12.FUTURE_HORIZON)
    }
    if discovery&(prior012_disc|prior012_fut) or future&(prior012_disc|prior012_fut):
        raise AssertionError("fresh seeds overlap EI-BASIN-012")

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "discovery_seed_count":len(discovery),
        "future_seed_count":len(future),
        "discovery_future_disjoint":True,
        "fresh_seeds_disjoint_ei_basin012":True,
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
        and all(block_counts[b]>=PRIMARY_MIN_PER_BLOCK for b in range(4))
    )

    if population_gate:
        deltas=[r["primary_state"]["primary_delta"] for r in primary]
        result=_sign_flip(deltas)
        status=(
            "SUPPORT"
            if result["mean_delta"]>0.0 and result["p_one_sided"]<=0.05
            else "NO-SUPPORT"
        )
    else:
        result=None
        status="INCONCLUSIVE"

    exclusions={}
    natural_count=0
    rates_low=[]
    rates_high=[]
    gaps=[]
    candidate_counts=[]
    delta_signs={"positive":0,"zero":0,"negative":0}
    low_only=0
    high_only=0
    plus_low=0
    minus_low=0
    invariant_errors=[]
    axes=[]

    for row in rows:
        if row.get("natural_state_found"):
            natural_count+=1
        reason=row.get("primary_exclusion_reason")
        if reason is not None:
            exclusions[reason]=exclusions.get(reason,0)+1

        state=row.get("primary_state")
        if state is None:
            continue

        rates_low.append(state["rate_low"])
        rates_high.append(state["rate_high"])
        delta=state["primary_delta"]
        if delta>0:
            delta_signs["positive"]+=1
        elif delta<0:
            delta_signs["negative"]+=1
        else:
            delta_signs["zero"]+=1

        inter=state["intervention"]
        gaps.append(inter["relative_gap"])
        candidate_counts.append(inter["candidate_axis_count"])
        invariant_errors.append(inter["max_invariant_error"])
        axes.append(inter["axis"])
        if inter["low_rotation"]=="plus":
            plus_low+=1
        else:
            minus_low+=1

        low_only+=state["low_only_environment_count"]
        high_only+=state["high_only_environment_count"]

    secondary={}
    if primary:
        secondary={
            "rate_low_mean":float(np.mean(rates_low)),
            "rate_high_mean":float(np.mean(rates_high)),
            "rate_low_median":float(np.median(rates_low)),
            "rate_high_median":float(np.median(rates_high)),
            "delta_sign_counts":delta_signs,
            "relative_q50_gap_summary":{
                "min":float(np.min(gaps)),
                "median":float(np.median(gaps)),
                "mean":float(np.mean(gaps)),
                "max":float(np.max(gaps)),
            },
            "candidate_axis_count_summary":{
                "min":min(candidate_counts),
                "median":float(np.median(candidate_counts)),
                "mean":float(np.mean(candidate_counts)),
                "max":max(candidate_counts),
            },
            "max_invariant_error":max(invariant_errors),
            "environment_discordance":{
                "low_only":low_only,
                "high_only":high_only,
            },
            "low_rotation_counts":{
                "plus":plus_low,
                "minus":minus_low,
            },
            "chosen_axis_counts":{
                str(axis):axes.count(axis)
                for axis in sorted(set(axes))
            },
        }

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "interpretation_guard":(
            "q50-targeted invariant-preserving slow-geometry intervention only; "
            "q50 is not assumed to be the unique mediator."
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
            "angle_deg":ANGLE_DEG,
            "min_relative_q50_gap":MIN_RELATIVE_Q50_GAP,
            "invariant_tol":INVARIANT_TOL,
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
        state,failure=_with_discovery_namespace(args.smoke_root)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        obs=e9._observability(args.smoke_root,state)
        if not obs["primary_eligible"]:
            print(json.dumps(
                {"reason":"insufficient_finite_probe_rays"},indent=2
            ))
            raise SystemExit(1)

        intervention,failure=_construct_intervention(
            args.smoke_root,state
        )
        if intervention is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)

        future=_paired_future(
            args.smoke_root,state,intervention
        )
        public={
            key:value
            for key,value in intervention.items()
            if not key.endswith("_payload")
        }
        print(json.dumps({
            "root":args.smoke_root,
            "intervention":public,
            "rate_low":future["rate_low"],
            "rate_high":future["rate_high"],
            "delta":future["delta"],
            "low_only":future["low_only_environment_count"],
            "high_only":future["high_only_environment_count"],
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
            "docs/experiments/EI-BASIN-013-slow-geometry-preregister-v1.md"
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
