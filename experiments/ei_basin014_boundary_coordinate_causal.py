#!/usr/bin/env python3
"""EI-BASIN-014 boundary-coordinate causal runner."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import time

import numpy as np

import ei_basin014_boundary_calibration_dev as dev
import ei_basin013_slow_geometry_causal as e13
import ei_basin009_incremental_validity as e9
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-014-boundary-coordinate-causal-v1"

BLOCK_BASES=(1_300_632_838,1_310_355_700,1_320_650_661,1_330_432_690)
WORLDS_PER_BLOCK=32

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=2_871_818_795

CALIBRATION_CONTEXTS=16
CALIBRATION_NAMESPACE=2_968_047_538
ANGLE_DEG=15.0
THETA=math.radians(ANGLE_DEG)
MIN_CALIBRATION_CONTRAST=0.030
MIN_POSITIVE_CONTEXTS=14
INVARIANT_TOL=1e-9

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=3_075_652_147

PRIMARY_MIN_STATES=48
PRIMARY_MIN_PER_BLOCK=10
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=425_629_133


def _discovery_seed(root:int,pair:int,branch:int,step:int)->int:
    return root+DISCOVERY_NAMESPACE+pair*100+branch*40+step


def _calibration_seed(root:int,index:int)->int:
    return root+CALIBRATION_NAMESPACE+index*20


def _future_seed(root:int,environment:int,step:int)->int:
    return root+FUTURE_NAMESPACE+environment*20+step


def _with_discovery_namespace(root:int):
    old=e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE=DISCOVERY_NAMESPACE
    try:
        return e9._selected_candidate(root)
    finally:
        e9.DISCOVERY_NAMESPACE=old


def _postwash_calibration_fasts(state,root):
    fast0=state["selected"]["fast_mid"].copy()
    base=IntrinsicOperatorConsolidation.restore(state["old"].serialize())
    base.f=fast0.copy()
    out=[]
    for index in range(CALIBRATION_CONTEXTS):
        seed=_calibration_seed(root,index)
        branch=IntrinsicOperatorConsolidation.restore(base.serialize())
        before_s=branch.s.copy()
        _cached_wash(branch,_cached_wash_vectors(seed),seed)
        if not np.array_equal(branch.s,before_s):
            raise AssertionError("calibration wash changed slow state")
        out.append(branch.f.copy())
    return out


def _construct_intervention(root:int,state):
    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    s_old=state["old"].s.copy()
    s_new=state["new"].s.copy()

    owner_pair=e9.e6.observability._decision_pair(
        fast0,s_old,s_new,life
    )
    if owner_pair[0]!=owner_pair[1]:
        raise AssertionError("baseline natural state is not dormant")
    owner0=owner_pair[0]

    fasts=_postwash_calibration_fasts(state,root)
    m=.5*(s_old+s_new)
    d=s_new-s_old
    basis,_,_=e9.e6.observability._canonical_basis(life)

    candidates=[]
    max_invariant_error=0.0

    for axis,vector in enumerate(basis):
        geom=dev._rotation_geometry(m,d,vector)
        if geom is None:
            continue
        po,pn=dev._rotated_targets(s_old,s_new,geom,+1)
        mo,mn=dev._rotated_targets(s_old,s_new,geom,-1)

        local_error=max(
            dev._max_invariant_error(s_old,s_new,po,pn),
            dev._max_invariant_error(s_old,s_new,mo,mn),
        )
        max_invariant_error=max(max_invariant_error,local_error)
        if local_error>INVARIANT_TOL:
            continue

        op=e9.e6.observability._decision_pair(fast0,po,pn,life)
        om=e9.e6.observability._decision_pair(fast0,mo,mn,life)
        if op!=(owner0,owner0) or om!=(owner0,owner0):
            continue

        plus=[]
        minus=[]
        for fast in fasts:
            plus.append(
                dev._pair_boundary_distance(fast,po,pn,life,owner0)
            )
            minus.append(
                dev._pair_boundary_distance(fast,mo,mn,life,owner0)
            )
        plus=np.asarray(plus,dtype=float)
        minus=np.asarray(minus,dtype=float)

        if float(np.mean(plus))<=float(np.mean(minus)):
            risk_sign="plus"
            risk=plus
            safe=minus
            risk_old,risk_new=po,pn
            safe_old,safe_new=mo,mn
        else:
            risk_sign="minus"
            risk=minus
            safe=plus
            risk_old,risk_new=mo,mn
            safe_old,safe_new=po,pn

        contrast=safe-risk
        candidates.append({
            "axis":axis,
            "risk_sign":risk_sign,
            "mean_contrast":float(np.mean(contrast)),
            "median_contrast":float(np.median(contrast)),
            "positive_context_count":int(np.sum(contrast>0.0)),
            "positive_context_fraction":float(np.mean(contrast>0.0)),
            "risk_old":risk_old,
            "risk_new":risk_new,
            "safe_old":safe_old,
            "safe_new":safe_new,
        })

    if not candidates:
        return None,{
            "reason":"no_boundary_calibration_axis",
            "max_invariant_error":max_invariant_error,
        }

    chosen=max(
        candidates,
        key=lambda row:(row["mean_contrast"],-row["axis"]),
    )

    if chosen["mean_contrast"]<MIN_CALIBRATION_CONTRAST:
        return None,{
            "reason":"boundary_calibration_contrast_too_small",
            "best_mean_contrast":chosen["mean_contrast"],
            "positive_context_count":chosen["positive_context_count"],
            "candidate_axis_count":len(candidates),
            "max_invariant_error":max_invariant_error,
        }

    if chosen["positive_context_count"]<MIN_POSITIVE_CONTEXTS:
        return None,{
            "reason":"boundary_calibration_direction_unstable",
            "best_mean_contrast":chosen["mean_contrast"],
            "positive_context_count":chosen["positive_context_count"],
            "candidate_axis_count":len(candidates),
            "max_invariant_error":max_invariant_error,
        }

    risk_old_state,risk_new_state=e13._apply_targets(
        state,chosen["risk_old"],chosen["risk_new"]
    )
    safe_old_state,safe_new_state=e13._apply_targets(
        state,chosen["safe_old"],chosen["safe_new"]
    )

    for old,new in (
        (risk_old_state,risk_new_state),
        (safe_old_state,safe_new_state),
    ):
        owners=e9.e6.observability._decision_pair(
            fast0,old.s,new.s,life
        )
        if owners!=(owner0,owner0):
            raise AssertionError("chosen treatment owner guard failed")

    # q50 is intentionally computed only after axis selection and gating.
    q_risk=e13._q50(
        fast0,risk_old_state.s,risk_new_state.s,life
    )
    q_safe=e13._q50(
        fast0,safe_old_state.s,safe_new_state.s,life
    )

    return {
        "owner0":owner0,
        "axis":chosen["axis"],
        "risk_sign":chosen["risk_sign"],
        "safe_sign":"minus" if chosen["risk_sign"]=="plus" else "plus",
        "candidate_axis_count":len(candidates),
        "calibration_mean_contrast":chosen["mean_contrast"],
        "calibration_median_contrast":chosen["median_contrast"],
        "calibration_positive_context_count":chosen[
            "positive_context_count"
        ],
        "calibration_positive_context_fraction":chosen[
            "positive_context_fraction"
        ],
        "max_invariant_error":max_invariant_error,
        "q_risk_secondary":q_risk,
        "q_safe_secondary":q_safe,
        "risk_is_lower_q50_secondary":bool(q_risk<q_safe),
        "risk_old_payload":risk_old_state.serialize(),
        "risk_new_payload":risk_new_state.serialize(),
        "safe_old_payload":safe_old_state.serialize(),
        "safe_new_payload":safe_new_state.serialize(),
    },None


def _restore_arm(intervention,arm):
    if arm=="risk":
        return (
            IntrinsicOperatorConsolidation.restore(
                intervention["risk_old_payload"]
            ),
            IntrinsicOperatorConsolidation.restore(
                intervention["risk_new_payload"]
            ),
        )
    return (
        IntrinsicOperatorConsolidation.restore(
            intervention["safe_old_payload"]
        ),
        IntrinsicOperatorConsolidation.restore(
            intervention["safe_new_payload"]
        ),
    )


def _future_rollout(root:int,environment:int,state,intervention,arm:str):
    life=state["life"]
    old,new=_restore_arm(intervention,arm)

    owner_old=e9._owner(old,life)
    owner_new=e9._owner(new,life)
    if owner_old!=intervention["owner0"] or owner_new!=intervention["owner0"]:
        raise AssertionError("treated arm baseline owner mismatch")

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
    risk_rows=[]
    safe_rows=[]
    for environment in range(FUTURE_ENVIRONMENTS):
        risk_rows.append(
            _future_rollout(
                root,environment,state,intervention,"risk"
            )
        )
        safe_rows.append(
            _future_rollout(
                root,environment,state,intervention,"safe"
            )
        )

    risk_count=sum(r["reexpressed"] for r in risk_rows)
    safe_count=sum(r["reexpressed"] for r in safe_rows)
    risk_only=sum(
        r["reexpressed"] and not s["reexpressed"]
        for r,s in zip(risk_rows,safe_rows)
    )
    safe_only=sum(
        s["reexpressed"] and not r["reexpressed"]
        for r,s in zip(risk_rows,safe_rows)
    )

    return {
        "risk_count":risk_count,
        "safe_count":safe_count,
        "rate_risk":risk_count/FUTURE_ENVIRONMENTS,
        "rate_safe":safe_count/FUTURE_ENVIRONMENTS,
        "delta":(risk_count-safe_count)/FUTURE_ENVIRONMENTS,
        "risk_only_environment_count":risk_only,
        "safe_only_environment_count":safe_only,
        "risk_rollouts":risk_rows,
        "safe_rollouts":safe_rows,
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

    natural={
        "pair_index":state["selected"]["pair_index"],
        "discovery_step":state["selected"]["step"],
        "owner_divergent_steps_before_selection":state[
            "selected"
        ]["owner_divergent_steps"],
        "slow_separation":state["selected"]["slow_separation"],
        "shared_owner":state["selected"]["shared_owner"],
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

    future=_paired_future(root,state,intervention)
    public_intervention={
        key:value
        for key,value in intervention.items()
        if not key.endswith("_payload")
    }

    primary={
        **natural,
        "intervention":public_intervention,
        "rate_risk":future["rate_risk"],
        "rate_safe":future["rate_safe"],
        "primary_delta":future["delta"],
        "risk_count":future["risk_count"],
        "safe_count":future["safe_count"],
        "risk_only_environment_count":future[
            "risk_only_environment_count"
        ],
        "safe_only_environment_count":future[
            "safe_only_environment_count"
        ],
        "risk_rollouts":future["risk_rollouts"],
        "safe_rollouts":future["safe_rollouts"],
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
    roots=e13._prior_roots()
    for base in e13.BLOCK_BASES:
        for index in range(e13.WORLDS_PER_BLOCK):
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
    calibration={
        _calibration_seed(root,index)
        for root in fresh
        for index in range(CALIBRATION_CONTEXTS)
    }
    future={
        _future_seed(root,environment,step)
        for root in fresh
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(FUTURE_HORIZON)
    }

    expected_disc=len(fresh)*PAIR_COUNT*2*DISCOVERY_HORIZON
    expected_cal=len(fresh)*CALIBRATION_CONTEXTS
    expected_fut=len(fresh)*FUTURE_ENVIRONMENTS*FUTURE_HORIZON
    if len(discovery)!=expected_disc:
        raise AssertionError("fresh discovery seed collision")
    if len(calibration)!=expected_cal:
        raise AssertionError("fresh calibration seed collision")
    if len(future)!=expected_fut:
        raise AssertionError("fresh future seed collision")
    if discovery&calibration or discovery&future or calibration&future:
        raise AssertionError("fresh seed spaces overlap")

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "discovery_seed_count":len(discovery),
        "calibration_seed_count":len(calibration),
        "future_seed_count":len(future),
        "fresh_spaces_mutually_disjoint":True,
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
    rates_risk=[]
    rates_safe=[]
    contrasts=[]
    posfracs=[]
    candidates=[]
    errors=[]
    delta_signs={"positive":0,"zero":0,"negative":0}
    risk_only=0
    safe_only=0
    q50_alignment=0
    q50_diffs=[]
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

        rates_risk.append(state["rate_risk"])
        rates_safe.append(state["rate_safe"])
        delta=state["primary_delta"]
        if delta>0:
            delta_signs["positive"]+=1
        elif delta<0:
            delta_signs["negative"]+=1
        else:
            delta_signs["zero"]+=1

        inter=state["intervention"]
        contrasts.append(inter["calibration_mean_contrast"])
        posfracs.append(inter["calibration_positive_context_fraction"])
        candidates.append(inter["candidate_axis_count"])
        errors.append(inter["max_invariant_error"])
        axes.append(inter["axis"])

        if inter["risk_is_lower_q50_secondary"]:
            q50_alignment+=1
        q50_diffs.append(
            inter["q_safe_secondary"]-inter["q_risk_secondary"]
        )
        risk_only+=state["risk_only_environment_count"]
        safe_only+=state["safe_only_environment_count"]

    secondary={}
    if primary:
        secondary={
            "rate_risk_mean":float(np.mean(rates_risk)),
            "rate_safe_mean":float(np.mean(rates_safe)),
            "rate_risk_median":float(np.median(rates_risk)),
            "rate_safe_median":float(np.median(rates_safe)),
            "delta_sign_counts":delta_signs,
            "calibration_mean_contrast_summary":{
                "min":float(np.min(contrasts)),
                "median":float(np.median(contrasts)),
                "mean":float(np.mean(contrasts)),
                "max":float(np.max(contrasts)),
            },
            "calibration_positive_fraction_summary":{
                "min":float(np.min(posfracs)),
                "median":float(np.median(posfracs)),
                "mean":float(np.mean(posfracs)),
                "max":float(np.max(posfracs)),
            },
            "candidate_axis_count_summary":{
                "min":min(candidates),
                "median":float(np.median(candidates)),
                "mean":float(np.mean(candidates)),
                "max":max(candidates),
            },
            "max_invariant_error":max(errors),
            "environment_discordance":{
                "risk_only":risk_only,
                "safe_only":safe_only,
            },
            "q50_secondary":{
                "risk_lower_count":q50_alignment,
                "risk_lower_fraction":q50_alignment/len(primary),
                "q_safe_minus_q_risk_median":float(np.median(q50_diffs)),
                "q_safe_minus_q_risk_mean":float(np.mean(q50_diffs)),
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
            "Boundary-calibration slow-geometry intervention only; q50 is "
            "secondary descriptive and cannot affect selection or verdict."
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
            "discovery_namespace":DISCOVERY_NAMESPACE,
            "calibration_namespace":CALIBRATION_NAMESPACE,
            "calibration_contexts":CALIBRATION_CONTEXTS,
            "angle_deg":ANGLE_DEG,
            "min_calibration_contrast":MIN_CALIBRATION_CONTRAST,
            "min_positive_contexts":MIN_POSITIVE_CONTEXTS,
            "future_namespace":FUTURE_NAMESPACE,
            "future_environments":FUTURE_ENVIRONMENTS,
            "future_horizon":FUTURE_HORIZON,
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
            "rate_risk":future["rate_risk"],
            "rate_safe":future["rate_safe"],
            "delta":future["delta"],
            "risk_only":future["risk_only_environment_count"],
            "safe_only":future["safe_only_environment_count"],
        },indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity=_seed_integrity()
    hashes={
        "preregister_sha256":_sha256(
            "docs/experiments/EI-BASIN-014-boundary-coordinate-preregister-v1.md"
        ),
        "development_sha256":_sha256(
            "docs/experiments/EI-BASIN-014-boundary-calibration-development-v1.md"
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
