#!/usr/bin/env python3
"""EI-BASIN-015 staged boundary-coordinate confirmatory causal runner.

Eligibility accrual is completed and frozen before any outcome future is
generated.
"""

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

PREREGISTRATION="EI-BASIN-015-boundary-coordinate-confirm-v1"

BLOCK_BASES=(1_400_255_425,1_410_441_632,1_420_524_976,1_430_204_394)

STAGE1_WORLDS_PER_BLOCK=64
MAX_WORLDS_PER_BLOCK=112

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=3_261_127_567

CALIBRATION_CONTEXTS=16
CALIBRATION_NAMESPACE=3_354_359_790

ANGLE_DEG=15.0
THETA=math.radians(ANGLE_DEG)
MIN_CALIBRATION_CONTRAST=0.030
MIN_POSITIVE_CONTEXTS=14
INVARIANT_TOL=1e-9

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=3_455_846_618

PRIMARY_MIN_STATES=48
PRIMARY_MIN_PER_BLOCK=10
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=3_468_942_719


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


def _calibration_fasts(state,root):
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

    fasts=_calibration_fasts(state,root)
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

    # q50 is strictly secondary and computed only after selection + eligibility.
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


def _eligibility_world(job):
    block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    state,failure=_with_discovery_namespace(root)
    if state is None:
        return {
            "root":root,
            "block":block,
            "seed_index":seed_index,
            "natural_state_found":False,
            "eligible":False,
            "exclusion_reason":failure["reason"],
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
            "eligible":False,
            "exclusion_reason":failure["reason"],
            "intervention_failure":failure,
        }

    return {
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "natural_state_found":True,
        "natural_state":natural,
        "eligible":True,
        "exclusion_reason":None,
        "intervention":intervention,
    }


def _population_gate(rows):
    eligible=[row for row in rows if row["eligible"]]
    blocks={
        block:sum(row["block"]==block for row in eligible)
        for block in range(4)
    }
    passed=(
        len(eligible)>=PRIMARY_MIN_STATES
        and all(blocks[b]>=PRIMARY_MIN_PER_BLOCK for b in range(4))
    )
    return {
        "eligible_total":len(eligible),
        "eligible_by_block":blocks,
        "passed":passed,
    }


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

    if e9._owner(old,life)!=intervention["owner0"]:
        raise AssertionError("treated old baseline owner mismatch")
    if e9._owner(new,life)!=intervention["owner0"]:
        raise AssertionError("treated new baseline owner mismatch")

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


def _outcome_world(eligibility_row):
    if not eligibility_row["eligible"]:
        raise AssertionError("outcome requested for ineligible row")

    root=eligibility_row["root"]
    state,failure=_with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    # Reconstruct and verify the frozen calibration selection exactly.
    intervention,failure=_construct_intervention(root,state)
    if intervention is None:
        raise AssertionError((root,failure))

    frozen=eligibility_row["intervention"]
    for key in (
        "owner0",
        "axis",
        "risk_sign",
        "safe_sign",
        "candidate_axis_count",
        "calibration_mean_contrast",
        "calibration_positive_context_count",
    ):
        if intervention[key]!=frozen[key]:
            raise AssertionError(
                f"eligibility reconstruction mismatch for {key}"
            )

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

    public_intervention={
        key:value
        for key,value in intervention.items()
        if not key.endswith("_payload")
    }

    return {
        "root":root,
        "block":eligibility_row["block"],
        "seed_index":eligibility_row["seed_index"],
        "natural_state":eligibility_row["natural_state"],
        "intervention":public_intervention,
        "rate_risk":risk_count/FUTURE_ENVIRONMENTS,
        "rate_safe":safe_count/FUTURE_ENVIRONMENTS,
        "primary_delta":(risk_count-safe_count)/FUTURE_ENVIRONMENTS,
        "risk_count":risk_count,
        "safe_count":safe_count,
        "risk_only_environment_count":risk_only,
        "safe_only_environment_count":safe_only,
        "risk_rollouts":risk_rows,
        "safe_rollouts":safe_rows,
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


def _seed_integrity():
    fresh={
        base+1000*index
        for base in BLOCK_BASES
        for index in range(MAX_WORLDS_PER_BLOCK)
    }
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
    if len(discovery)!=len(fresh)*PAIR_COUNT*2*DISCOVERY_HORIZON:
        raise AssertionError("discovery seed collision")
    if len(calibration)!=len(fresh)*CALIBRATION_CONTEXTS:
        raise AssertionError("calibration seed collision")
    if len(future)!=len(fresh)*FUTURE_ENVIRONMENTS*FUTURE_HORIZON:
        raise AssertionError("future seed collision")
    if discovery&calibration or discovery&future or calibration&future:
        raise AssertionError("fresh seed spaces overlap")
    return {
        "max_fresh_root_count":len(fresh),
        "discovery_seed_count":len(discovery),
        "calibration_seed_count":len(calibration),
        "future_seed_count":len(future),
        "fresh_spaces_mutually_disjoint":True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _summary(
    eligibility_rows,
    outcomes,
    stage_used,
    elapsed_eligibility,
    elapsed_outcomes,
    hashes,
):
    gate=_population_gate(eligibility_rows)
    if not gate["passed"]:
        status="INCONCLUSIVE"
        primary=None
    else:
        deltas=[row["primary_delta"] for row in outcomes]
        primary=_sign_flip(deltas)
        status=(
            "SUPPORT"
            if primary["mean_delta"]>0.0
            and primary["p_one_sided"]<=0.05
            else "NO-SUPPORT"
        )

    exclusions={}
    natural_count=0
    for row in eligibility_rows:
        if row["natural_state_found"]:
            natural_count+=1
        if not row["eligible"]:
            reason=row["exclusion_reason"]
            exclusions[reason]=exclusions.get(reason,0)+1

    secondary={}
    if outcomes:
        rates_risk=[r["rate_risk"] for r in outcomes]
        rates_safe=[r["rate_safe"] for r in outcomes]
        deltas=[r["primary_delta"] for r in outcomes]
        contrasts=[
            r["intervention"]["calibration_mean_contrast"]
            for r in outcomes
        ]
        posfracs=[
            r["intervention"]["calibration_positive_context_fraction"]
            for r in outcomes
        ]
        errors=[
            r["intervention"]["max_invariant_error"]
            for r in outcomes
        ]
        qdiff=[
            r["intervention"]["q_safe_secondary"]
            -r["intervention"]["q_risk_secondary"]
            for r in outcomes
        ]
        secondary={
            "rate_risk_mean":float(np.mean(rates_risk)),
            "rate_safe_mean":float(np.mean(rates_safe)),
            "rate_risk_median":float(np.median(rates_risk)),
            "rate_safe_median":float(np.median(rates_safe)),
            "delta_sign_counts":{
                "positive":sum(d>0 for d in deltas),
                "zero":sum(d==0 for d in deltas),
                "negative":sum(d<0 for d in deltas),
            },
            "environment_discordance":{
                "risk_only":sum(
                    r["risk_only_environment_count"] for r in outcomes
                ),
                "safe_only":sum(
                    r["safe_only_environment_count"] for r in outcomes
                ),
            },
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
            "max_invariant_error":max(errors),
            "q50_secondary":{
                "risk_lower_count":sum(
                    r["intervention"]["risk_is_lower_q50_secondary"]
                    for r in outcomes
                ),
                "risk_lower_fraction":float(np.mean([
                    r["intervention"]["risk_is_lower_q50_secondary"]
                    for r in outcomes
                ])),
                "q_safe_minus_q_risk_median":float(np.median(qdiff)),
                "q_safe_minus_q_risk_mean":float(np.mean(qdiff)),
            },
        }

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "stage_used":stage_used,
        "elapsed_eligibility_seconds":elapsed_eligibility,
        "elapsed_outcome_seconds":elapsed_outcomes,
        "contract_hashes":hashes,
        "population":{
            "worlds_accrued":len(eligibility_rows),
            "worlds_per_block":(
                STAGE1_WORLDS_PER_BLOCK
                if stage_used==1
                else MAX_WORLDS_PER_BLOCK
            ),
            "natural_dormant_states_found":natural_count,
            "eligible_total":gate["eligible_total"],
            "eligible_by_block":gate["eligible_by_block"],
            "population_gate_pass":gate["passed"],
            "exclusion_counts":exclusions,
        },
        "primary":primary,
        "secondary":secondary,
        "seed_integrity":_seed_integrity(),
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "stage1_worlds_per_block":STAGE1_WORLDS_PER_BLOCK,
            "max_worlds_per_block":MAX_WORLDS_PER_BLOCK,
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

        eligibility={
            "root":args.smoke_root,
            "block":0,
            "seed_index":0,
            "natural_state_found":True,
            "natural_state":{
                "pair_index":state["selected"]["pair_index"],
                "discovery_step":state["selected"]["step"],
                "owner_divergent_steps_before_selection":state[
                    "selected"
                ]["owner_divergent_steps"],
                "slow_separation":state["selected"]["slow_separation"],
                "shared_owner":state["selected"]["shared_owner"],
            },
            "eligible":True,
            "exclusion_reason":None,
            "intervention":intervention,
        }
        outcome=_outcome_world(eligibility)
        print(json.dumps({
            "root":args.smoke_root,
            "intervention":{
                k:v for k,v in intervention.items()
                if not k.endswith("_payload")
            },
            "rate_risk":outcome["rate_risk"],
            "rate_safe":outcome["rate_safe"],
            "delta":outcome["primary_delta"],
            "risk_only":outcome["risk_only_environment_count"],
            "safe_only":outcome["safe_only_environment_count"],
        },indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity=_seed_integrity()
    hashes={
        "preregister_sha256":_sha256(
            "docs/experiments/EI-BASIN-015-boundary-coordinate-preregister-v1.md"
        ),
        "population_design_sha256":_sha256(
            "docs/experiments/EI-BASIN-015-population-design-v1.md"
        ),
    }

    # ELIGIBILITY PHASE ONLY. No outcome function is called before accrual freeze.
    t0=time.perf_counter()
    stage1_jobs=[
        (block,index)
        for block in range(4)
        for index in range(STAGE1_WORLDS_PER_BLOCK)
    ]
    with get_context("fork").Pool(args.workers) as pool:
        eligibility_rows=pool.map(_eligibility_world,stage1_jobs)

    stage1_gate=_population_gate(eligibility_rows)
    if stage1_gate["passed"]:
        stage_used=1
    else:
        stage_used=2
        stage2_jobs=[
            (block,index)
            for block in range(4)
            for index in range(
                STAGE1_WORLDS_PER_BLOCK,
                MAX_WORLDS_PER_BLOCK,
            )
        ]
        with get_context("fork").Pool(args.workers) as pool:
            stage2_rows=pool.map(_eligibility_world,stage2_jobs)
        eligibility_rows.extend(stage2_rows)

    final_gate=_population_gate(eligibility_rows)
    elapsed_eligibility=time.perf_counter()-t0

    # Population is now frozen. Only now may outcomes be generated.
    outcomes=[]
    t1=time.perf_counter()
    if final_gate["passed"]:
        eligible_rows=[
            row for row in eligibility_rows if row["eligible"]
        ]
        with get_context("fork").Pool(args.workers) as pool:
            outcomes=pool.map(_outcome_world,eligible_rows)
    elapsed_outcomes=time.perf_counter()-t1

    summary=_summary(
        eligibility_rows,
        outcomes,
        stage_used,
        elapsed_eligibility,
        elapsed_outcomes,
        hashes,
    )
    summary["seed_integrity"]=integrity
    summary["stage1_gate"]=stage1_gate
    summary["final_gate"]=final_gate

    args.output.mkdir(parents=True,exist_ok=False)
    (args.output/"summary.json").write_text(
        json.dumps(summary,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    with (args.output/"eligibility_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in eligibility_rows:
            public=dict(row)
            if public.get("intervention") is not None:
                public["intervention"]={
                    k:v for k,v in public["intervention"].items()
                    if not k.endswith("_payload")
                }
            handle.write(json.dumps(public,sort_keys=True)+"\n")

    with (args.output/"outcome_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in outcomes:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
