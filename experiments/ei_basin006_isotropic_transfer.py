#!/usr/bin/env python3
"""EI-BASIN-006 isotropic shared-fast transfer held-out runner."""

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
import ei_basin005_controlled_observability as e5
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-006-isotropic-transfer-v1"
BLOCK_BASES=(500_355_622,510_335_717,520_407_801,530_228_387)
WORLDS_PER_BLOCK=32

CONDITIONING_NAMESPACE=2_115_996_128
CONDITIONING_CONTEXTS=16

PULSE_NAMESPACE=2_236_095_949
PULSES_PER_STATE=64
PULSE_NORM=1.0

PRIMARY_MIN_STATES=48
PRIMARY_MIN_PER_BLOCK=8
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=662_245_329
FINITE_RAY_FRACTION_MIN=0.5


def _conditioning_seed(root,index):
    return root+CONDITIONING_NAMESPACE+index


def _pulse_seed(root,index):
    return root+PULSE_NAMESPACE+index


def _carrier(pair,fast):
    state=IntrinsicOperatorConsolidation.restore(pair["post_payload"])
    state.f=np.asarray(fast,dtype=float).copy()
    return state


def _select_dormant_context(pair,written):
    life=pair["life"]
    old=written["old"]; new=written["new"]
    fbar=.5*(old.f+new.f)
    owners=observability._decision_pair(fbar,old.s,new.s,life)
    if owners[0]==owners[1]:
        return {
            "fast":fbar.copy(),
            "source":"post_chapter_midpoint",
            "conditioning_index":-1,
            "dormant_owner":owners[0],
        },None

    for index in range(CONDITIONING_CONTEXTS):
        carrier=_carrier(pair,fbar)
        s0=carrier.s.copy()
        seed=_conditioning_seed(pair["base"]["root"],index)
        _cached_wash(carrier,_cached_wash_vectors(seed),seed)
        if not np.array_equal(carrier.s,s0):
            raise AssertionError("conditioning wash changed slow state")
        owners=observability._decision_pair(carrier.f,old.s,new.s,life)
        if owners[0]==owners[1]:
            return {
                "fast":carrier.f.copy(),
                "source":"conditioning_wash",
                "conditioning_index":index,
                "conditioning_seed":seed,
                "dormant_owner":owners[0],
            },None
    return None,{"reason":"no_dormant_context"}


def _transfer_observability_profile(pair,written,dormant):
    life=pair["life"]
    fast=dormant["fast"]
    s_old=written["old"].s
    s_new=written["new"].s

    rdata=ctxsens.radius(fast,s_old,s_new,life)
    raw_r_ctx=float(rdata["radius"])
    r_ctx=raw_r_ctx if math.isfinite(raw_r_ctx) and raw_r_ctx>0 else None

    basis,singular,all_singular=observability._canonical_basis(life)
    ray_rows=[]
    for axis,vector in enumerate(basis):
        for sign in (+1,-1):
            rho=observability._first_ray_exposure(
                fast,s_old,s_new,float(sign)*vector,life
            )
            ray_rows.append({"axis":axis,"sign":sign,"rho":rho})

    finite=[row["rho"] for row in ray_rows if math.isfinite(row["rho"])]
    r_axis=min(finite) if finite else math.inf
    quantiles=observability._quantiles(finite)

    shells=None
    if r_ctx is not None:
        shells={}
        for multiplier in observability.SHELL_MULTIPLIERS:
            radius=multiplier*r_ctx
            pairs=[]
            for row in ray_rows:
                direction=row["sign"]*basis[row["axis"]]
                pairs.append(observability._decision_pair(
                    fast+radius*direction,s_old,s_new,life
                ))
            exposed=[pair for pair in pairs if pair[0]!=pair[1]]
            shells[str(multiplier)]={
                "radius":radius,
                "exposure_fraction":len(exposed)/len(pairs),
                "exposed_ray_count":len(exposed),
                "distinct_ordered_owner_pairs":len(set(pairs)),
                "distinct_exposed_ordered_owner_pairs":len(set(exposed)),
            }

    finite_fraction=len(finite)/len(ray_rows)
    q50=quantiles.get("0.5")
    return {
        "R_ctx":r_ctx,
        "R_ctx_raw":raw_r_ctx,
        "R_ctx_valid":r_ctx is not None,
        "profile":{
            "decision_relevant_rank":int(len(basis)),
            "singular_values":[float(x) for x in singular],
            "null_singular_values":[float(x) for x in all_singular[len(basis):]],
            "ray_count":len(ray_rows),
            "finite_ray_count":len(finite),
            "finite_ray_fraction":finite_fraction,
            "R_axis":r_axis,
            "R_axis_over_R_ctx":(
                r_axis/r_ctx if r_ctx is not None and math.isfinite(r_axis) else None
            ),
            "rho_quantiles":quantiles,
            "shells":shells,
        },
        "primary_X_q50":float(q50) if q50 is not None else None,
        "primary_eligible":(
            finite_fraction>=FINITE_RAY_FRACTION_MIN
            and q50 is not None
            and math.isfinite(float(q50))
        ),
    }


def _isotropic_pulses(pair,written,dormant):
    life=pair["life"]
    root=pair["base"]["root"]
    basis,_,_=observability._canonical_basis(life)
    rows=[]
    count=0
    pairs=set()

    for index in range(PULSES_PER_STATE):
        rng=np.random.default_rng(_pulse_seed(root,index))
        coeff=rng.normal(size=len(basis))
        coeff_norm=float(np.linalg.norm(coeff))
        if coeff_norm<=1e-18:
            raise AssertionError("zero Gaussian pulse coefficient vector")
        direction=(coeff/coeff_norm)@basis
        direction_norm=float(np.linalg.norm(direction))
        if abs(direction_norm-1.0)>1e-10:
            raise AssertionError("isotropic pulse direction not unit norm")
        pulse=PULSE_NORM*direction
        pulse_norm=float(np.linalg.norm(pulse))
        if abs(pulse_norm-PULSE_NORM)>1e-10:
            raise AssertionError("pulse norm drift")

        owners=observability._decision_pair(
            dormant["fast"]+pulse,
            written["old"].s,
            written["new"].s,
            life,
        )
        exposed=owners[0]!=owners[1]
        count+=int(exposed)
        pairs.add(owners)
        rows.append({
            "pulse":index,
            "rng_seed":_pulse_seed(root,index),
            "owners":list(owners),
            "exposed":bool(exposed),
            "direction_norm":direction_norm,
            "pulse_norm":pulse_norm,
        })

    return {
        "exposure_count":count,
        "reexpression_rate":count/PULSES_PER_STATE,
        "distinct_ordered_owner_pairs":len(pairs),
        "pulse_rows":rows,
    }


def _run_world(job):
    block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    pair,failure=e5.e4._build_k45_pair(root,block,seed_index)
    if pair is None:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":failure["reason"],"geometry":failure,
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
        }

    written,failure=e5._induce_and_write(pair)
    if written is None:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"ok_geometry","geometry":pair["pair_metrics"],
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
            "generation_failure":failure,
        }

    dormant,failure=_select_dormant_context(pair,written)
    if dormant is None:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"ok_geometry","geometry":pair["pair_metrics"],
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
            "generation":{
                "induction_radius":written["induction_radius"],
                "induction_kind":written["induction_kind"],
                "induced_owners":[written["old_owner"],written["new_owner"]],
                "pre_slow_separation":written["pre_slow_separation"],
                "post_slow_separation":written["post_slow_separation"],
                "slow_gain":written["slow_gain"],
            },
        }

    obs=_transfer_observability_profile(pair,written,dormant)
    public_profile={k:v for k,v in obs["profile"].items() if k!="rays"}

    state={
        "induction_radius":written["induction_radius"],
        "induction_kind":written["induction_kind"],
        "induced_owners":[written["old_owner"],written["new_owner"]],
        "pre_slow_separation":written["pre_slow_separation"],
        "post_slow_separation":written["post_slow_separation"],
        "slow_gain":written["slow_gain"],
        "dormant_context_source":dormant["source"],
        "conditioning_index":dormant["conditioning_index"],
        "dormant_owner":dormant["dormant_owner"],
        "R_ctx":obs["R_ctx"],
        "R_ctx_raw":obs["R_ctx_raw"],
        "R_ctx_valid":obs["R_ctx_valid"],
        "observability":public_profile,
        "primary_X_q50":obs["primary_X_q50"],
        "primary_eligible":obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"ok_geometry","geometry":pair["pair_metrics"],
            "primary_state":state,
            "primary_exclusion_reason":"insufficient_finite_probe_rays",
        }

    pulse=_isotropic_pulses(pair,written,dormant)
    state["primary_Y_reexpression_rate"]=pulse["reexpression_rate"]
    state["pulse_exposure_count"]=pulse["exposure_count"]
    state["distinct_pulse_owner_pairs"]=pulse["distinct_ordered_owner_pairs"]
    state["pulse_rows"]=pulse["pulse_rows"]

    return {
        "root":root,"block":block,"seed_index":seed_index,
        "reason":"ok_geometry","geometry":pair["pair_metrics"],
        "primary_state":state,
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
        rank=.5*((i+1)+j)
        ranks[order[i:j]]=rank
        i=j
    return ranks


def _pearson(x,y):
    x=np.asarray(x,dtype=float); y=np.asarray(y,dtype=float)
    x=x-np.mean(x); y=y-np.mean(y)
    denom=float(np.linalg.norm(x)*np.linalg.norm(y))
    if denom<=1e-18:return math.nan
    return float((x@y)/denom)


def _spearman(x,y):
    return _pearson(_average_ranks(x),_average_ranks(y))


def _stratified_permutation(primary_rows):
    x=np.asarray([r["primary_state"]["primary_X_q50"] for r in primary_rows],float)
    y=np.asarray([r["primary_state"]["primary_Y_reexpression_rate"] for r in primary_rows],float)
    blocks=np.asarray([r["block"] for r in primary_rows],int)
    xr=_average_ranks(x); yr=_average_ranks(y)
    observed=_pearson(xr,yr)
    if not math.isfinite(observed):
        return {"rho":observed,"permutations":PRIMARY_PERMUTATIONS,
                "extreme_count":None,"p_one_sided":1.0,"degenerate":True}
    groups={b:np.flatnonzero(blocks==b) for b in sorted(set(blocks.tolist()))}
    rng=np.random.default_rng(PRIMARY_PERMUTATION_SEED)
    extreme=0
    for _ in range(PRIMARY_PERMUTATIONS):
        perm=yr.copy()
        for ids in groups.values():
            perm[ids]=rng.permutation(yr[ids])
        rho=_pearson(xr,perm)
        if math.isfinite(rho) and rho<=observed:extreme+=1
    return {
        "rho":observed,
        "permutations":PRIMARY_PERMUTATIONS,
        "extreme_count":extreme,
        "p_one_sided":(1+extreme)/(1+PRIMARY_PERMUTATIONS),
        "degenerate":False,
    }


def _secondary(primary_rows):
    metrics={
        "R_ctx":lambda s:s["R_ctx"],
        "R_axis":lambda s:s["observability"]["R_axis"],
        "R_axis_over_R_ctx":lambda s:s["observability"]["R_axis_over_R_ctx"],
        "rho_q10":lambda s:s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25":lambda s:s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75":lambda s:s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90":lambda s:s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction":lambda s:s["observability"]["finite_ray_fraction"],
        "induction_radius":lambda s:s["induction_radius"],
        "slow_gain":lambda s:s["slow_gain"],
        "pulse_pair_diversity":lambda s:s["distinct_pulse_owner_pairs"],
    }
    out={}
    for name,fn in metrics.items():
        pairs=[]
        for row in primary_rows:
            value=fn(row["primary_state"])
            if value is not None and math.isfinite(float(value)):
                pairs.append((float(value),row["primary_state"]["primary_Y_reexpression_rate"]))
        out[name]={
            "n":len(pairs),
            "spearman_rho":(_spearman([x for x,_ in pairs],[y for _,y in pairs]) if len(pairs)>=2 else math.nan),
        }
    for m in ("1.0","2.0","4.0","8.0","16.0"):
        pairs=[]
        for row in primary_rows:
            shells=row["primary_state"]["observability"]["shells"]
            if shells is not None:
                pairs.append((shells[m]["exposure_fraction"],row["primary_state"]["primary_Y_reexpression_rate"]))
        out[f"shell_exposure_{m}x"]={
            "n":len(pairs),
            "spearman_rho":(_spearman([x for x,_ in pairs],[y for _,y in pairs]) if len(pairs)>=2 else math.nan),
        }
    return out


def _prior_roots():
    roots=e5._prior_roots()
    for base in e5.BLOCK_BASES:
        for i in range(e5.WORLDS_PER_BLOCK):
            roots.add(base+1000*i)
    return roots


def _seed_integrity():
    fresh={base+1000*i for base in BLOCK_BASES for i in range(WORLDS_PER_BLOCK)}
    if fresh&_prior_roots():
        raise AssertionError("fresh roots overlap prior roots")

    conditioning={_conditioning_seed(root,j) for root in fresh for j in range(CONDITIONING_CONTEXTS)}
    pulses={_pulse_seed(root,j) for root in fresh for j in range(PULSES_PER_STATE)}
    if conditioning&pulses:
        raise AssertionError("conditioning and pulse seed spaces overlap")

    prior005_roots={base+1000*i for base in e5.BLOCK_BASES for i in range(e5.WORLDS_PER_BLOCK)}
    prior005_cond={e5._conditioning_seed(root,j) for root in prior005_roots for j in range(e5.CONDITIONING_CONTEXTS)}
    prior005_probe={e5._probe_seed(root,j) for root in prior005_roots for j in range(e5.PROBES_PER_STATE)}
    prior=prior005_cond|prior005_probe
    if conditioning&prior or pulses&prior:
        raise AssertionError("EI-BASIN-006 seeds overlap EI-BASIN-005")

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "conditioning_seed_count":len(conditioning),
        "pulse_seed_count":len(pulses),
        "conditioning_pulse_disjoint":True,
        "fresh_seeds_disjoint_ei_basin005":True,
    }


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def summarize(rows,elapsed,hashes):
    primary=[r for r in rows if r.get("primary_state") is not None
             and r.get("primary_exclusion_reason") is None
             and r["primary_state"].get("primary_eligible")]
    counts={b:sum(r["block"]==b for r in primary) for b in range(4)}
    gate=len(primary)>=PRIMARY_MIN_STATES and all(counts[b]>=PRIMARY_MIN_PER_BLOCK for b in range(4))

    if gate:
        result=_stratified_permutation(primary)
        status="SUPPORT" if (
            math.isfinite(result["rho"]) and result["rho"]<0 and result["p_one_sided"]<=.05
        ) else "NO-SUPPORT"
        secondary=_secondary(primary)
    else:
        result=None; status="INCONCLUSIVE"; secondary={}

    exclusions={}
    geometry={}
    sources={}
    for r in rows:
        gr=r.get("geometry",{}).get("reason",r.get("reason"))
        geometry[gr]=geometry.get(gr,0)+1
        ex=r.get("primary_exclusion_reason")
        if ex is not None: exclusions[ex]=exclusions.get(ex,0)+1
        s=r.get("primary_state")
        if s is not None:
            src=s["dormant_context_source"]
            sources[src]=sources.get(src,0)+1

    x=[r["primary_state"]["primary_X_q50"] for r in primary]
    y=[r["primary_state"]["primary_Y_reexpression_rate"] for r in primary]
    diversity=[r["primary_state"]["distinct_pulse_owner_pairs"] for r in primary]

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "interpretation_guard":"Transfer result only; prior basin results retain their original status.",
        "contract_hashes":hashes,
        "elapsed_seconds":elapsed,
        "population":{
            "fresh_worlds":len(rows),
            "primary_states":len(primary),
            "primary_by_block":counts,
            "population_gate_pass":gate,
            "primary_exclusion_counts":exclusions,
            "geometry_reason_counts":geometry,
            "dormant_context_source_counts":sources,
        },
        "primary_predictor":"finite canonical first-exposure radius q50",
        "primary_outcome":"64-pulse fixed-norm isotropic shared-fast reexpression rate",
        "primary":result,
        "primary_X_values":x,
        "primary_Y_values":y,
        "outcome_rate_summary":({
            "min":min(y),"median":statistics.median(y),"mean":statistics.fmean(y),"max":max(y)
        } if y else None),
        "pulse_pair_diversity_summary":({
            "min":min(diversity),"median":statistics.median(diversity),
            "mean":statistics.fmean(diversity),"max":max(diversity)
        } if diversity else None),
        "secondary_associations":secondary,
        "seed_integrity":_seed_integrity(),
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "conditioning_namespace":CONDITIONING_NAMESPACE,
            "conditioning_contexts":CONDITIONING_CONTEXTS,
            "pulse_namespace":PULSE_NAMESPACE,
            "pulses_per_state":PULSES_PER_STATE,
            "pulse_norm":PULSE_NORM,
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "primary_permutations":PRIMARY_PERMUTATIONS,
            "primary_permutation_seed":PRIMARY_PERMUTATION_SEED,
        },
    }


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--workers",type=int,default=4)
    p.add_argument("--output",type=Path)
    p.add_argument("--smoke-root",type=int)
    a=p.parse_args()

    if a.smoke_root is not None:
        pair,fail=e5.e4._build_k45_pair(a.smoke_root,-1,-1)
        if pair is None:
            print(json.dumps(fail,indent=2,sort_keys=True)); raise SystemExit(1)
        written,fail=e5._induce_and_write(pair)
        if written is None:
            print(json.dumps(fail,indent=2,sort_keys=True)); raise SystemExit(1)
        dormant,fail=_select_dormant_context(pair,written)
        if dormant is None:
            print(json.dumps(fail,indent=2,sort_keys=True)); raise SystemExit(1)
        obs=_transfer_observability_profile(pair,written,dormant)
        pulse=_isotropic_pulses(pair,written,dormant)
        print(json.dumps({
            "root":a.smoke_root,
            "q50":obs["primary_X_q50"],
            "finite_ray_fraction":obs["profile"]["finite_ray_fraction"],
            "pulse_rate":pulse["reexpression_rate"],
            "pulse_pair_diversity":pulse["distinct_ordered_owner_pairs"],
            "source":dormant["source"],
            "conditioning_index":dormant["conditioning_index"],
        },indent=2,sort_keys=True))
        return

    if a.output is None:p.error("--output required unless --smoke-root")

    integrity=_seed_integrity()
    hashes={
        "probe_contract_sha256":_sha256("docs/experiments/EI-BASIN-003-shared-context-probe-contract-v1.md"),
        "preregister_sha256":_sha256("docs/experiments/EI-BASIN-006-isotropic-transfer-preregister-v1.md"),
    }
    jobs=[(b,i) for b in range(4) for i in range(WORLDS_PER_BLOCK)]
    started=time.perf_counter()
    with get_context("fork").Pool(a.workers) as pool:
        rows=pool.map(_run_world,jobs)
    elapsed=time.perf_counter()-started
    summary=summarize(rows,elapsed,hashes)
    summary["seed_integrity"]=integrity

    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    with (a.output/"rows.jsonl").open("w") as f:
        for row in rows:f.write(json.dumps(row,sort_keys=True)+"\n")
    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
