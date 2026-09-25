#!/usr/bin/env python3
"""EI-BASIN-007 exogenous paired-chapter memory-generation transfer runner."""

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
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import (
    _build_cached_lifetime,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)

PREREGISTRATION="EI-BASIN-007-exogenous-memory-transfer-v1"
OWNER_LABEL="EI-BASIN-007-exogenous-memory-transfer-v1:owner-pair"

BLOCK_BASES=(600_818_098,610_681_012,620_582_967,630_897_552)
WORLDS_PER_BLOCK=32

CONDITIONING_NAMESPACE=2_443_683_523
CONDITIONING_CONTEXTS=16

PULSE_NAMESPACE=2_518_328_270
PULSES_PER_STATE=64
PULSE_NORM=1.0

PRIMARY_MIN_STATES=64
PRIMARY_MIN_PER_BLOCK=12
PRIMARY_PERMUTATIONS=100_000
PRIMARY_PERMUTATION_SEED=2_402_814_496
FINITE_RAY_FRACTION_MIN=0.5
SLOW_COLLAPSE_TOL=1e-12


def _hash64(text:str)->int:
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],"big")


def _owner_pair(root:int,owner_count:int)->tuple[int,int]:
    if owner_count<2:
        raise AssertionError("need at least two owners")
    owners=list(range(owner_count))
    first_index=_hash64(f"{OWNER_LABEL}:{root}:a")%owner_count
    owner_a=owners[first_index]
    remaining=[owner for owner in owners if owner!=owner_a]
    second_index=_hash64(f"{OWNER_LABEL}:{root}:b")%len(remaining)
    owner_b=remaining[second_index]
    if owner_a==owner_b:
        raise AssertionError("owner pair must differ")
    return owner_a,owner_b


def _conditioning_seed(root:int,index:int)->int:
    return root+CONDITIONING_NAMESPACE+index


def _pulse_seed(root:int,index:int)->int:
    return root+PULSE_NAMESPACE+index


def _carrier(payload:bytes,fast:np.ndarray):
    state=IntrinsicOperatorConsolidation.restore(payload)
    state.f=np.asarray(fast,dtype=float).copy()
    return state


def _generate_memory(root:int):
    life=_build_cached_lifetime(root)
    payload=life["state"].serialize()

    old=IntrinsicOperatorConsolidation.restore(payload)
    new=IntrinsicOperatorConsolidation.restore(payload)

    if old.serialize()!=new.serialize():
        raise AssertionError("branch payloads differ before memory write")
    pre_slow_separation=float(np.linalg.norm(new.s-old.s))
    if pre_slow_separation>1e-15:
        raise AssertionError("pre-write slow separation is not zero")

    owner_a,owner_b=_owner_pair(root,len(life["worlds"]))

    _cached_chapter(
        old,
        life["worlds"][owner_a],
        life["coords"][owner_a],
        quiet=True,
    )
    _cached_chapter(
        new,
        life["worlds"][owner_b],
        life["coords"][owner_b],
        quiet=True,
    )

    post_slow_separation=float(np.linalg.norm(new.s-old.s))
    if post_slow_separation<=SLOW_COLLAPSE_TOL:
        return None,{
            "reason":"slow_difference_collapsed",
            "owner_pair":[owner_a,owner_b],
            "pre_slow_separation":pre_slow_separation,
            "post_slow_separation":post_slow_separation,
        }

    if len(old.serialize())!=20_000 or len(new.serialize())!=20_000:
        raise AssertionError("post-write serialization guard failed")
    if old.retrieval_count!=0 or new.retrieval_count!=0:
        raise AssertionError("post-write retrieval guard failed")

    return {
        "life":life,
        "payload":payload,
        "old":old,
        "new":new,
        "owner_a":owner_a,
        "owner_b":owner_b,
        "pre_slow_separation":pre_slow_separation,
        "post_slow_separation":post_slow_separation,
    },None


def _select_dormant(root:int,memory):
    life=memory["life"]
    old=memory["old"]; new=memory["new"]
    fbar=.5*(old.f+new.f)

    owners=e6.observability._decision_pair(fbar,old.s,new.s,life)
    if owners[0]==owners[1]:
        return {
            "fast":fbar.copy(),
            "source":"post_chapter_midpoint",
            "conditioning_index":-1,
            "dormant_owner":owners[0],
        },None

    for index in range(CONDITIONING_CONTEXTS):
        carrier=_carrier(memory["payload"],fbar)
        slow_before=carrier.s.copy()
        seed=_conditioning_seed(root,index)
        _cached_wash(carrier,_cached_wash_vectors(seed),seed)
        if not np.array_equal(carrier.s,slow_before):
            raise AssertionError("conditioning wash changed slow state")
        owners=e6.observability._decision_pair(
            carrier.f,old.s,new.s,life
        )
        if owners[0]==owners[1]:
            return {
                "fast":carrier.f.copy(),
                "source":"conditioning_wash",
                "conditioning_index":index,
                "conditioning_seed":seed,
                "dormant_owner":owners[0],
            },None

    return None,{"reason":"no_dormant_context"}


def _observability(root:int,memory,dormant):
    pseudo_pair={
        "life":memory["life"],
        "post_payload":memory["payload"],
        "base":{"root":root},
    }
    written={"old":memory["old"],"new":memory["new"]}
    return e6._transfer_observability_profile(
        pseudo_pair,written,dormant
    )


def _isotropic_pulses(root:int,memory,dormant):
    life=memory["life"]
    basis,_,_=e6.observability._canonical_basis(life)

    rows=[]
    count=0
    owner_pairs=set()

    for index in range(PULSES_PER_STATE):
        rng=np.random.default_rng(_pulse_seed(root,index))
        coeff=rng.normal(size=len(basis))
        coeff_norm=float(np.linalg.norm(coeff))
        if coeff_norm<=1e-18:
            raise AssertionError("zero Gaussian pulse coefficient vector")

        direction=(coeff/coeff_norm)@basis
        direction_norm=float(np.linalg.norm(direction))
        if abs(direction_norm-1.0)>1e-10:
            raise AssertionError("isotropic direction norm drift")

        pulse=PULSE_NORM*direction
        pulse_norm=float(np.linalg.norm(pulse))
        if abs(pulse_norm-PULSE_NORM)>1e-10:
            raise AssertionError("pulse norm drift")

        owners=e6.observability._decision_pair(
            dormant["fast"]+pulse,
            memory["old"].s,
            memory["new"].s,
            life,
        )
        exposed=owners[0]!=owners[1]
        count+=int(exposed)
        owner_pairs.add(owners)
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
        "distinct_ordered_owner_pairs":len(owner_pairs),
        "pulse_rows":rows,
    }


def _run_world(job):
    block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    memory,failure=_generate_memory(root)
    if memory is None:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"generation_failure",
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
            "generation_failure":failure,
        }

    dormant,failure=_select_dormant(root,memory)
    if dormant is None:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"memory_generated",
            "primary_state":None,
            "primary_exclusion_reason":failure["reason"],
            "generation":{
                "owner_pair":[memory["owner_a"],memory["owner_b"]],
                "pre_slow_separation":memory["pre_slow_separation"],
                "post_slow_separation":memory["post_slow_separation"],
            },
        }

    obs=_observability(root,memory,dormant)
    profile=obs["profile"]

    state={
        "owner_pair":[memory["owner_a"],memory["owner_b"]],
        "pre_slow_separation":memory["pre_slow_separation"],
        "post_slow_separation":memory["post_slow_separation"],
        "dormant_context_source":dormant["source"],
        "conditioning_index":dormant["conditioning_index"],
        "dormant_owner":dormant["dormant_owner"],
        "R_ctx":obs["R_ctx"],
        "R_ctx_raw":obs["R_ctx_raw"],
        "R_ctx_valid":obs["R_ctx_valid"],
        "observability":profile,
        "primary_X_q50":obs["primary_X_q50"],
        "primary_eligible":obs["primary_eligible"],
    }

    if not obs["primary_eligible"]:
        return {
            "root":root,"block":block,"seed_index":seed_index,
            "reason":"memory_generated",
            "primary_state":state,
            "primary_exclusion_reason":"insufficient_finite_probe_rays",
        }

    pulse=_isotropic_pulses(root,memory,dormant)
    state["primary_Y_reexpression_rate"]=pulse["reexpression_rate"]
    state["pulse_exposure_count"]=pulse["exposure_count"]
    state["distinct_pulse_owner_pairs"]=pulse["distinct_ordered_owner_pairs"]
    state["pulse_rows"]=pulse["pulse_rows"]

    return {
        "root":root,"block":block,"seed_index":seed_index,
        "reason":"memory_generated",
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
        "post_slow_separation":lambda s:s["post_slow_separation"],
        "R_ctx":lambda s:s["R_ctx"],
        "R_axis":lambda s:s["observability"]["R_axis"],
        "R_axis_over_R_ctx":lambda s:s["observability"]["R_axis_over_R_ctx"],
        "rho_q10":lambda s:s["observability"]["rho_quantiles"]["0.1"],
        "rho_q25":lambda s:s["observability"]["rho_quantiles"]["0.25"],
        "rho_q75":lambda s:s["observability"]["rho_quantiles"]["0.75"],
        "rho_q90":lambda s:s["observability"]["rho_quantiles"]["0.9"],
        "finite_ray_fraction":lambda s:s["observability"]["finite_ray_fraction"],
        "pulse_pair_diversity":lambda s:s["distinct_pulse_owner_pairs"],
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
                _spearman([x for x,_ in pairs],[y for _,y in pairs])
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
                _spearman([x for x,_ in pairs],[y for _,y in pairs])
                if len(pairs)>=2 else math.nan
            ),
        }
    return out


def _prior_roots():
    roots=e6._prior_roots()
    for base in e6.BLOCK_BASES:
        for index in range(e6.WORLDS_PER_BLOCK):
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

    conditioning={
        _conditioning_seed(root,index)
        for root in fresh
        for index in range(CONDITIONING_CONTEXTS)
    }
    pulses={
        _pulse_seed(root,index)
        for root in fresh
        for index in range(PULSES_PER_STATE)
    }
    if conditioning&pulses:
        raise AssertionError("conditioning and pulse spaces overlap")

    prior006_roots={
        base+1000*index
        for base in e6.BLOCK_BASES
        for index in range(e6.WORLDS_PER_BLOCK)
    }
    prior006_conditioning={
        e6._conditioning_seed(root,index)
        for root in prior006_roots
        for index in range(e6.CONDITIONING_CONTEXTS)
    }
    prior006_pulses={
        e6._pulse_seed(root,index)
        for root in prior006_roots
        for index in range(e6.PULSES_PER_STATE)
    }

    e5=e6.e5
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
        prior006_conditioning|prior006_pulses|
        prior005_conditioning|prior005_probes|
        prior004_natural|prior004_probes
    )

    if conditioning&prior or pulses&prior:
        raise AssertionError("EI-BASIN-007 seeds overlap prior spent namespaces")

    return {
        "fresh_root_count":len(fresh),
        "fresh_roots_disjoint_prior":True,
        "conditioning_seed_count":len(conditioning),
        "pulse_seed_count":len(pulses),
        "conditioning_pulse_disjoint":True,
        "fresh_seeds_disjoint_ei_basin006":True,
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
    sources={}
    owner_pairs={}
    for row in rows:
        exclusion=row.get("primary_exclusion_reason")
        if exclusion is not None:
            exclusions[exclusion]=exclusions.get(exclusion,0)+1

        state=row.get("primary_state")
        if state is not None:
            source=state["dormant_context_source"]
            sources[source]=sources.get(source,0)+1
            pair=tuple(state["owner_pair"])
            owner_pairs[str(pair)]=owner_pairs.get(str(pair),0)+1

        generation=row.get("generation")
        if generation is not None and "owner_pair" in generation:
            pair=tuple(generation["owner_pair"])
            owner_pairs[str(pair)]=owner_pairs.get(str(pair),0)+1

        failure=row.get("generation_failure")
        if failure is not None and "owner_pair" in failure:
            pair=tuple(failure["owner_pair"])
            owner_pairs[str(pair)]=owner_pairs.get(str(pair),0)+1

    x=[row["primary_state"]["primary_X_q50"] for row in primary]
    y=[
        row["primary_state"]["primary_Y_reexpression_rate"]
        for row in primary
    ]
    diversity=[
        row["primary_state"]["distinct_pulse_owner_pairs"]
        for row in primary
    ]
    slow=[
        row["primary_state"]["post_slow_separation"]
        for row in primary
    ]

    return {
        "status":status,
        "preregistration":PREREGISTRATION,
        "interpretation_guard":(
            "Memory-generation transfer result only; prior basin statuses "
            "remain unchanged."
        ),
        "contract_hashes":hashes,
        "elapsed_seconds":elapsed,
        "population":{
            "fresh_worlds":len(rows),
            "primary_states":len(primary),
            "primary_by_block":block_counts,
            "population_gate_pass":gate,
            "primary_exclusion_counts":exclusions,
            "dormant_context_source_counts":sources,
            "unique_owner_pairs_observed":len(owner_pairs),
        },
        "primary_predictor":"finite canonical first-exposure radius q50",
        "primary_outcome":"64-pulse fixed-norm isotropic shared-fast reexpression rate",
        "primary":result,
        "primary_X_values":x,
        "primary_Y_values":y,
        "outcome_rate_summary":({
            "min":min(y),
            "median":statistics.median(y),
            "mean":statistics.fmean(y),
            "max":max(y),
        } if y else None),
        "post_slow_separation_summary":({
            "min":min(slow),
            "median":statistics.median(slow),
            "mean":statistics.fmean(slow),
            "max":max(slow),
        } if slow else None),
        "pulse_pair_diversity_summary":({
            "min":min(diversity),
            "median":statistics.median(diversity),
            "mean":statistics.fmean(diversity),
            "max":max(diversity),
        } if diversity else None),
        "secondary_associations":secondary,
        "seed_integrity":_seed_integrity(),
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "owner_label":OWNER_LABEL,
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
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--smoke-root",type=int)
    args=parser.parse_args()

    if args.smoke_root is not None:
        memory,failure=_generate_memory(args.smoke_root)
        if memory is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        dormant,failure=_select_dormant(args.smoke_root,memory)
        if dormant is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        obs=_observability(args.smoke_root,memory,dormant)
        pulse=_isotropic_pulses(args.smoke_root,memory,dormant)
        print(json.dumps({
            "root":args.smoke_root,
            "owner_pair":[memory["owner_a"],memory["owner_b"]],
            "pre_slow_separation":memory["pre_slow_separation"],
            "post_slow_separation":memory["post_slow_separation"],
            "dormant_context_source":dormant["source"],
            "conditioning_index":dormant["conditioning_index"],
            "finite_ray_fraction":obs["profile"]["finite_ray_fraction"],
            "q50":obs["primary_X_q50"],
            "primary_eligible":obs["primary_eligible"],
            "pulse_rate":pulse["reexpression_rate"],
            "pulse_pair_diversity":pulse["distinct_ordered_owner_pairs"],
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
            "docs/experiments/EI-BASIN-007-exogenous-memory-transfer-preregister-v1.md"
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
