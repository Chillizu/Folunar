#!/usr/bin/env python3
"""EI-BASIN-016 fresh fixed-model observational validator.

Discovery/observability population is frozen before any outcome future is
opened. Frozen models are loaded from the serialized EI-BASIN-016 artifact and
are never refit.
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
from scipy.stats import spearmanr

import ei_basin014_boundary_calibration_dev as bdev
import ei_basin009_incremental_validity as e9
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-016-natural-observational-validation-v1"
MODEL_PATH=Path(
    "docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json"
)
MODEL_SHA256="eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"

BLOCK_BASES=(1_500_581_750,1_510_502_719,1_520_173_334,1_530_435_686)
WORLDS_PER_BLOCK=64

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=3_651_437_933

CALIBRATION_CONTEXTS=16
CALIBRATION_NAMESPACE=3_757_045_563

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=3_865_065_939

PRIMARY_MIN_STATES=144
PRIMARY_MIN_PER_BLOCK=30

BOOTSTRAP_REPS=100_000
BOOTSTRAP_SEED=3_577_143_160
INCREMENTAL_BOOTSTRAP_SEED=(BOOTSTRAP_SEED+1)%(2**32)

EPS=1e-12
PRED_CLIP=1e-12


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


def _load_models():
    digest=hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    if digest!=MODEL_SHA256:
        raise AssertionError(
            f"frozen model artifact hash changed: {digest}"
        )
    artifact=json.loads(MODEL_PATH.read_text())
    return artifact


_MODELS=_load_models()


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


def _boundary_mean(root,state):
    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    owner_pair=e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owner_pair[0]!=owner_pair[1]:
        raise AssertionError("natural candidate not dormant")
    owner0=owner_pair[0]

    vals=[
        bdev._pair_boundary_distance(
            fast,
            state["old"].s,
            state["new"].s,
            life,
            owner0,
        )
        for fast in _calibration_fasts(state,root)
    ]
    arr=np.asarray(vals,dtype=float)
    if not np.all(np.isfinite(arr)):
        return math.nan
    return float(np.mean(arr))


def _feature_vector(row,model_name):
    base=[
        math.log(max(float(row["slow_separation"]),EPS)),
        float(row["discovery_step"]),
        float(row["owner_divergent_steps_before_selection"]),
    ]
    if model_name=="baseline":
        return np.asarray(base,dtype=float)
    if model_name=="q50":
        return np.asarray(base+[math.log(float(row["q50"]))],dtype=float)
    if model_name=="boundary":
        return np.asarray(base+[float(row["boundary_mean"])],dtype=float)
    if model_name=="combo":
        return np.asarray(
            base+[math.log(float(row["q50"])),float(row["boundary_mean"])],
            dtype=float,
        )
    raise ValueError(model_name)


def _predict(row,model_name):
    spec=_MODELS["models"][model_name]
    x=_feature_vector(row,model_name)
    means=np.asarray(spec["means"],dtype=float)
    scales=np.asarray(spec["scales"],dtype=float)
    beta=np.asarray(spec["coefficients"],dtype=float)
    if len(x)!=len(means) or len(x)!=len(scales) or len(beta)!=len(x)+1:
        raise AssertionError(f"frozen model shape mismatch: {model_name}")
    z=(x-means)/scales
    logit=float(beta[0]+z@beta[1:])
    if logit>=0:
        p=1.0/(1.0+math.exp(-logit))
    else:
        ex=math.exp(logit)
        p=ex/(1.0+ex)
    return float(np.clip(p,PRED_CLIP,1.0-PRED_CLIP))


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
            "boundary_observable":False,
            "primary_eligible":False,
            "exclusion_reason":failure["reason"],
        }

    selected=state["selected"]
    obs=e9._observability(root,state)
    q50=float(obs["primary_X_q50"])
    q50_ok=bool(
        obs["primary_eligible"]
        and math.isfinite(q50)
        and q50>EPS
    )

    bnat=_boundary_mean(root,state)
    boundary_ok=bool(math.isfinite(bnat))

    row={
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "natural_state_found":True,
        "boundary_observable":boundary_ok,
        "primary_eligible":bool(q50_ok and boundary_ok),
        "exclusion_reason":None,
        "pair_index":selected["pair_index"],
        "discovery_step":int(selected["step"]),
        "owner_divergent_steps_before_selection":int(
            selected["owner_divergent_steps"]
        ),
        "slow_separation":float(selected["slow_separation"]),
        "shared_owner":selected["shared_owner"],
        "q50":q50 if q50_ok else None,
        "q50_eligible":q50_ok,
        "boundary_mean":bnat if boundary_ok else None,
    }

    if not boundary_ok:
        row["exclusion_reason"]="nonfinite_boundary_mean"
        return row
    if not q50_ok:
        row["exclusion_reason"]="insufficient_finite_probe_rays"
        row["predictions"]={
            "baseline":_predict(row,"baseline"),
            "boundary":_predict(row,"boundary"),
        }
        return row

    row["predictions"]={
        name:_predict(row,name)
        for name in ("baseline","q50","boundary","combo")
    }
    return row


def _population_gate(rows):
    primary=[r for r in rows if r["primary_eligible"]]
    blocks={
        block:sum(r["block"]==block for r in primary)
        for block in range(4)
    }
    return {
        "primary_total":len(primary),
        "primary_by_block":blocks,
        "passed":(
            len(primary)>=PRIMARY_MIN_STATES
            and all(blocks[b]>=PRIMARY_MIN_PER_BLOCK for b in range(4))
        ),
    }


def _natural_outcome(root,state):
    old_ns=e9.FUTURE_NAMESPACE
    old_n=e9.FUTURE_ENVIRONMENTS
    old_h=e9.FUTURE_HORIZON
    e9.FUTURE_NAMESPACE=FUTURE_NAMESPACE
    e9.FUTURE_ENVIRONMENTS=FUTURE_ENVIRONMENTS
    e9.FUTURE_HORIZON=FUTURE_HORIZON
    try:
        return e9._future_outcome(root,state)
    finally:
        e9.FUTURE_NAMESPACE=old_ns
        e9.FUTURE_ENVIRONMENTS=old_n
        e9.FUTURE_HORIZON=old_h


def _outcome_world(eligibility_row):
    if not eligibility_row["natural_state_found"]:
        raise AssertionError("outcome requested without natural state")
    if not eligibility_row["boundary_observable"]:
        raise AssertionError("outcome requested without boundary observability")

    root=eligibility_row["root"]
    state,failure=_with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    # Reconstruct observables and frozen predictions exactly before outcome.
    check=_eligibility_world(
        (eligibility_row["block"],eligibility_row["seed_index"])
    )
    for key in (
        "primary_eligible",
        "q50_eligible",
        "boundary_observable",
        "q50",
        "boundary_mean",
        "predictions",
    ):
        if check.get(key)!=eligibility_row.get(key):
            raise AssertionError(f"eligibility reconstruction mismatch: {key}")

    outcome=_natural_outcome(root,state)
    return {
        **{
            key:value
            for key,value in eligibility_row.items()
            if key!="exclusion_reason"
        },
        "reexpression_count":int(outcome["reexpression_count"]),
        "reexpression_rate":float(outcome["reexpression_rate"]),
        "mean_first_divergence_step":outcome[
            "mean_first_divergence_step"
        ],
        "rollouts":outcome["rollouts"],
    }


def _log_loss(k,p):
    return -(
        k*math.log(p)+(FUTURE_ENVIRONMENTS-k)*math.log1p(-p)
    )/FUTURE_ENVIRONMENTS


def _brier(k,p):
    y=k/FUTURE_ENVIRONMENTS
    return y*(1.0-p)**2+(1.0-y)*p**2


def _scores(row):
    k=row["reexpression_count"]
    return {
        name:{
            "log_loss":_log_loss(k,p),
            "brier":_brier(k,p),
        }
        for name,p in row["predictions"].items()
    }


def _stratified_bootstrap(values,blocks,seed):
    values=np.asarray(values,dtype=float)
    blocks=np.asarray(blocks,dtype=int)
    rng=np.random.default_rng(seed)
    by_block={
        block:np.where(blocks==block)[0]
        for block in range(4)
    }
    means=np.empty(BOOTSTRAP_REPS,dtype=float)
    chunk=5000
    done=0
    while done<BOOTSTRAP_REPS:
        nrep=min(chunk,BOOTSTRAP_REPS-done)
        sums=np.zeros(nrep,dtype=float)
        total=0
        for block in range(4):
            idx=by_block[block]
            draws=rng.integers(
                0,len(idx),size=(nrep,len(idx))
            )
            sample=values[idx[draws]]
            sums+=np.sum(sample,axis=1)
            total+=len(idx)
        means[done:done+nrep]=sums/total
        done+=nrep
    return {
        "reps":BOOTSTRAP_REPS,
        "seed":seed,
        "mean":float(np.mean(values)),
        "lower95_one_sided":float(np.quantile(means,.05)),
        "two_sided_ci95":[
            float(np.quantile(means,.025)),
            float(np.quantile(means,.975)),
        ],
    }


def _model_summary(primary_rows):
    for row in primary_rows:
        row["scores"]=_scores(row)

    def contrast(a,b,metric):
        # positive means b beats a
        return np.asarray([
            r["scores"][a][metric]-r["scores"][b][metric]
            for r in primary_rows
        ],dtype=float)

    blocks=[r["block"] for r in primary_rows]

    log_bq=contrast("q50","boundary","log_loss")
    log_cb=contrast("boundary","combo","log_loss")
    brier_bq=contrast("q50","boundary","brier")
    brier_cb=contrast("boundary","combo","brier")

    primary_boot=_stratified_bootstrap(
        log_bq,blocks,BOOTSTRAP_SEED
    )
    incr_boot=_stratified_bootstrap(
        log_cb,blocks,INCREMENTAL_BOOTSTRAP_SEED
    )
    brier_primary=_stratified_bootstrap(
        brier_bq,blocks,(BOOTSTRAP_SEED+2)%(2**32)
    )
    brier_incremental=_stratified_bootstrap(
        brier_cb,blocks,(BOOTSTRAP_SEED+3)%(2**32)
    )

    mean_losses={}
    for name in ("baseline","q50","boundary","combo"):
        mean_losses[name]={
            "log_loss":float(np.mean([
                r["scores"][name]["log_loss"]
                for r in primary_rows
            ])),
            "brier":float(np.mean([
                r["scores"][name]["brier"]
                for r in primary_rows
            ])),
            "mean_predicted_probability":float(np.mean([
                r["predictions"][name]
                for r in primary_rows
            ])),
        }

    superiority=(
        primary_boot["mean"]>0.0
        and primary_boot["lower95_one_sided"]>0.0
    )
    incremental=(
        incr_boot["mean"]>0.0
        and incr_boot["lower95_one_sided"]>0.0
    )

    associations={}
    y=[r["reexpression_rate"] for r in primary_rows]
    for key in ("q50","boundary_mean"):
        rr=spearmanr([r[key] for r in primary_rows],y)
        associations[key]={
            "rho":float(rr.statistic),
            "p_two_sided_descriptive":float(rr.pvalue),
        }

    by_block={}
    for block in range(4):
        rows=[r for r in primary_rows if r["block"]==block]
        by_block[str(block)]={
            "n":len(rows),
            "mean_log_loss":{
                name:float(np.mean([
                    r["scores"][name]["log_loss"] for r in rows
                ]))
                for name in ("baseline","q50","boundary","combo")
            },
        }

    return {
        "mean_scores":mean_losses,
        "primary_boundary_over_q50":{
            "contrast_definition":"logloss_q50_minus_logloss_boundary",
            "bootstrap":primary_boot,
            "support":superiority,
        },
        "q50_increment_after_boundary":{
            "contrast_definition":"logloss_boundary_minus_logloss_combo",
            "bootstrap":incr_boot,
            "status":(
                "INCREMENTAL-SUPPORT"
                if incremental
                else "NO-DETECTED-INCREMENT"
            ),
        },
        "secondary_brier":{
            "boundary_over_q50":brier_primary,
            "combo_over_boundary":brier_incremental,
        },
        "associations":associations,
        "by_block":by_block,
    }


def _seed_integrity():
    roots={
        base+1000*i
        for base in BLOCK_BASES
        for i in range(WORLDS_PER_BLOCK)
    }
    disc={
        _discovery_seed(r,p,b,t)
        for r in roots
        for p in range(PAIR_COUNT)
        for b in range(2)
        for t in range(DISCOVERY_HORIZON)
    }
    cal={
        _calibration_seed(r,i)
        for r in roots
        for i in range(CALIBRATION_CONTEXTS)
    }
    fut={
        _future_seed(r,e,t)
        for r in roots
        for e in range(FUTURE_ENVIRONMENTS)
        for t in range(FUTURE_HORIZON)
    }
    if disc&cal or disc&fut or cal&fut:
        raise AssertionError("fresh seed spaces overlap")
    return {
        "root_count":len(roots),
        "discovery_seed_count":len(disc),
        "calibration_seed_count":len(cal),
        "future_seed_count":len(fut),
        "fresh_spaces_mutually_disjoint":True,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=4)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--smoke-root",type=int)
    args=parser.parse_args()

    if args.smoke_root is not None:
        root=args.smoke_root
        state,failure=_with_discovery_namespace(root)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        # The block/index fields are irrelevant for smoke prediction.
        obs=e9._observability(root,state)
        q50=float(obs["primary_X_q50"])
        row={
            "root":root,
            "block":0,
            "seed_index":0,
            "natural_state_found":True,
            "boundary_observable":True,
            "primary_eligible":True,
            "pair_index":state["selected"]["pair_index"],
            "discovery_step":int(state["selected"]["step"]),
            "owner_divergent_steps_before_selection":int(
                state["selected"]["owner_divergent_steps"]
            ),
            "slow_separation":float(state["selected"]["slow_separation"]),
            "shared_owner":state["selected"]["shared_owner"],
            "q50":q50,
            "q50_eligible":True,
            "boundary_mean":_boundary_mean(root,state),
        }
        row["predictions"]={
            name:_predict(row,name)
            for name in ("baseline","q50","boundary","combo")
        }
        outcome=_natural_outcome(root,state)
        row["reexpression_count"]=outcome["reexpression_count"]
        row["reexpression_rate"]=outcome["reexpression_rate"]
        row["scores"]=_scores(row)
        print(json.dumps(row,indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity=_seed_integrity()
    prereg_hash=hashlib.sha256(Path(
        "docs/experiments/EI-BASIN-016-observational-preregister-v1.md"
    ).read_bytes()).hexdigest()

    jobs=[
        (block,index)
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]

    # Phase 1: discovery + observability only. No future outcome call occurs.
    t0=time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        eligibility_rows=pool.map(_eligibility_world,jobs)
    elapsed_eligibility=time.perf_counter()-t0

    gate=_population_gate(eligibility_rows)

    args.output.mkdir(parents=True,exist_ok=False)
    with (args.output/"eligibility_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in eligibility_rows:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    outcomes=[]
    elapsed_outcomes=0.0
    model_summary=None

    if gate["passed"]:
        # Population is frozen here. Outcomes may now be opened.
        outcome_eligible=[
            row for row in eligibility_rows
            if row["natural_state_found"] and row["boundary_observable"]
        ]
        t1=time.perf_counter()
        with get_context("fork").Pool(args.workers) as pool:
            outcomes=pool.map(_outcome_world,outcome_eligible)
        elapsed_outcomes=time.perf_counter()-t1

        primary_rows=[r for r in outcomes if r["primary_eligible"]]
        model_summary=_model_summary(primary_rows)
        status=(
            "SUPPORT"
            if model_summary[
                "primary_boundary_over_q50"
            ]["support"]
            else "NO-SUPPORT"
        )
    else:
        status="INCONCLUSIVE"

    with (args.output/"outcome_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in outcomes:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    exclusions={}
    for row in eligibility_rows:
        if not row["primary_eligible"]:
            reason=row.get("exclusion_reason") or "not_primary_eligible"
            exclusions[reason]=exclusions.get(reason,0)+1

    summary={
        "status":status,
        "preregistration":PREREGISTRATION,
        "population":{
            "worlds":len(eligibility_rows),
            "natural_dormant_states":sum(
                r["natural_state_found"] for r in eligibility_rows
            ),
            "boundary_observable_states":sum(
                r["boundary_observable"] for r in eligibility_rows
            ),
            "primary_total":gate["primary_total"],
            "primary_by_block":gate["primary_by_block"],
            "population_gate_pass":gate["passed"],
            "exclusion_counts":exclusions,
        },
        "model_summary":model_summary,
        "elapsed_eligibility_seconds":elapsed_eligibility,
        "elapsed_outcome_seconds":elapsed_outcomes,
        "model_artifact_sha256":hashlib.sha256(
            MODEL_PATH.read_bytes()
        ).hexdigest(),
        "preregistration_sha256":prereg_hash,
        "seed_integrity":integrity,
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "discovery_namespace":DISCOVERY_NAMESPACE,
            "calibration_namespace":CALIBRATION_NAMESPACE,
            "calibration_contexts":CALIBRATION_CONTEXTS,
            "future_namespace":FUTURE_NAMESPACE,
            "future_environments":FUTURE_ENVIRONMENTS,
            "future_horizon":FUTURE_HORIZON,
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "bootstrap_reps":BOOTSTRAP_REPS,
            "bootstrap_seed":BOOTSTRAP_SEED,
        },
    }

    (args.output/"summary.json").write_text(
        json.dumps(summary,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
