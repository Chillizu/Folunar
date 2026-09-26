#!/usr/bin/env python3
"""EI-BASIN-018 fresh eight-context compression validator."""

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

import ei_basin016_observational_validation as e16
import ei_basin014_boundary_calibration_dev as bdev
import ei_basin009_incremental_validity as e9
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-018-eight-context-validation-v1"

MODEL_PATH=Path(
    "docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json"
)
MODEL_SHA256="eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"

BLOCK_BASES=(1_700_240_826,1_710_706_532,1_720_326_810,1_730_465_780)
WORLDS_PER_BLOCK=72

PAIR_COUNT=4
DISCOVERY_HORIZON=16
DISCOVERY_NAMESPACE=4_471_052_489

CALIBRATION_CONTEXTS=16
CALIBRATION_NAMESPACE=4_562_299_046
B8_INDICES=(15,10,2,0,13,1,4,12)

FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
FUTURE_NAMESPACE=4_656_302_960

PRIMARY_MIN_STATES=144
PRIMARY_MIN_PER_BLOCK=30

BOOTSTRAP_REPS=100_000
SUPERIORITY_BOOTSTRAP_SEED=1_724_675_623
NONINFERIORITY_BOOTSTRAP_SEED=1_724_675_624
NONINFERIORITY_MARGIN=0.01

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


def _model_hash_guard():
    digest=hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    if digest!=MODEL_SHA256:
        raise AssertionError(f"frozen model hash changed: {digest}")
    return digest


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


def _boundary_values(state,root):
    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    owner_pair=e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owner_pair[0]!=owner_pair[1]:
        raise AssertionError("natural state not dormant")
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
        return None
    return arr


def _predict_q50(row):
    return e16._predict(row,"q50")


def _predict_boundary(row,boundary_value):
    tmp=dict(row)
    tmp["boundary_mean"]=float(boundary_value)
    return e16._predict(tmp,"boundary")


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

    values=_boundary_values(state,root)
    boundary_ok=values is not None

    row={
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "natural_state_found":True,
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
    }

    if not boundary_ok:
        row["exclusion_reason"]="nonfinite_boundary_values"
        return row
    if not q50_ok:
        row["exclusion_reason"]="insufficient_finite_probe_rays"
        return row

    b8=float(np.mean(values[list(B8_INDICES)]))
    b16=float(np.mean(values))

    row["b8"]=b8
    row["b16"]=b16
    row["predictions"]={
        "q50":_predict_q50(row),
        "b8":_predict_boundary(row,b8),
        "b16":_predict_boundary(row,b16),
    }
    return row


def _population_gate(rows):
    primary=[r for r in rows if r["primary_eligible"]]
    blocks={
        b:sum(r["block"]==b for r in primary)
        for b in range(4)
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


def _outcome_world(row):
    if not row["primary_eligible"]:
        raise AssertionError("outcome requested for ineligible state")

    root=row["root"]
    state,failure=_with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    check=_eligibility_world((row["block"],row["seed_index"]))
    for key in ("q50","b8","b16","predictions","primary_eligible"):
        if check.get(key)!=row.get(key):
            raise AssertionError(f"eligibility reconstruction mismatch: {key}")

    outcome=_natural_outcome(root,state)
    return {
        **{k:v for k,v in row.items() if k!="exclusion_reason"},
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


def _block_bootstrap(values,blocks,seed):
    values=np.asarray(values,dtype=float)
    blocks=np.asarray(blocks,dtype=int)
    rng=np.random.default_rng(seed)

    by_block={
        b:np.where(blocks==b)[0]
        for b in range(4)
    }

    means=np.empty(BOOTSTRAP_REPS,dtype=float)
    done=0
    chunk=5000

    while done<BOOTSTRAP_REPS:
        nrep=min(chunk,BOOTSTRAP_REPS-done)
        sums=np.zeros(nrep,dtype=float)
        total=0
        for b in range(4):
            idx=by_block[b]
            draws=rng.integers(
                0,len(idx),size=(nrep,len(idx))
            )
            sums+=np.sum(values[idx[draws]],axis=1)
            total+=len(idx)
        means[done:done+nrep]=sums/total
        done+=nrep

    return {
        "mean":float(np.mean(values)),
        "lower95_one_sided":float(np.quantile(means,.05)),
        "upper95_one_sided":float(np.quantile(means,.95)),
        "two_sided_ci95":[
            float(np.quantile(means,.025)),
            float(np.quantile(means,.975)),
        ],
    }


def _score_summary(rows):
    blocks=np.asarray([r["block"] for r in rows],dtype=int)

    losses={"q50":[],"b8":[],"b16":[]}
    briers={"q50":[],"b8":[],"b16":[]}

    for row in rows:
        k=row["reexpression_count"]
        for name,p in row["predictions"].items():
            losses[name].append(_log_loss(k,p))
            briers[name].append(_brier(k,p))

    for d in (losses,briers):
        for key in d:
            d[key]=np.asarray(d[key],dtype=float)

    d4q=losses["q50"]-losses["b8"]
    d416=losses["b8"]-losses["b16"]

    sup=_block_bootstrap(
        d4q,blocks,SUPERIORITY_BOOTSTRAP_SEED
    )
    ni=_block_bootstrap(
        d416,blocks,NONINFERIORITY_BOOTSTRAP_SEED
    )

    superiority=(
        sup["mean"]>0.0 and sup["lower95_one_sided"]>0.0
    )
    noninferiority=(
        ni["upper95_one_sided"]<NONINFERIORITY_MARGIN
    )

    rho_b=spearmanr(
        [r["b8"] for r in rows],
        [r["b16"] for r in rows],
    )
    pred_mae=float(np.mean([
        abs(r["predictions"]["b8"]-r["predictions"]["b16"])
        for r in rows
    ]))

    outcome_rate=[r["reexpression_rate"] for r in rows]
    associations={}
    for key in ("q50","b8","b16"):
        rr=spearmanr([r[key] for r in rows],outcome_rate)
        associations[key]={
            "rho":float(rr.statistic),
            "p_two_sided_descriptive":float(rr.pvalue),
        }

    by_block={}
    for b in range(4):
        idx=np.where(blocks==b)[0]
        by_block[str(b)]={
            "n":len(idx),
            "mean_log_loss":{
                name:float(np.mean(losses[name][idx]))
                for name in losses
            },
        }

    brier_4q=_block_bootstrap(
        briers["q50"]-briers["b8"],
        blocks,
        (SUPERIORITY_BOOTSTRAP_SEED+2)%(2**32),
    )
    brier_416=_block_bootstrap(
        briers["b8"]-briers["b16"],
        blocks,
        (SUPERIORITY_BOOTSTRAP_SEED+3)%(2**32),
    )

    return {
        "mean_scores":{
            name:{
                "log_loss":float(np.mean(losses[name])),
                "brier":float(np.mean(briers[name])),
                "mean_predicted_probability":float(np.mean([
                    r["predictions"][name] for r in rows
                ])),
            }
            for name in ("q50","b8","b16")
        },
        "primary_b8_over_q50":{
            "contrast_definition":"logloss_q50_minus_logloss_b8",
            "bootstrap":sup,
            "passes":superiority,
        },
        "primary_b8_noninferior_to_b16":{
            "contrast_definition":"logloss_b8_minus_logloss_b16",
            "margin":NONINFERIORITY_MARGIN,
            "bootstrap":ni,
            "passes":noninferiority,
        },
        "coordinate_fidelity":{
            "spearman_b8_b16":float(rho_b.statistic),
            "p_two_sided_descriptive":float(rho_b.pvalue),
            "prediction_mae_b8_b16":pred_mae,
        },
        "secondary_brier":{
            "b8_over_q50":brier_4q,
            "b8_minus_b16":brier_416,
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

    model_hash=_model_hash_guard()

    if args.smoke_root is not None:
        root=args.smoke_root
        state,failure=_with_discovery_namespace(root)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)

        obs=e9._observability(root,state)
        q50=float(obs["primary_X_q50"])
        values=_boundary_values(state,root)
        if values is None:
            raise SystemExit("nonfinite boundary values")

        row={
            "root":root,
            "block":0,
            "seed_index":0,
            "natural_state_found":True,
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
            "b8":float(np.mean(values[list(B8_INDICES)])),
            "b16":float(np.mean(values)),
        }
        row["predictions"]={
            "q50":_predict_q50(row),
            "b8":_predict_boundary(row,row["b8"]),
            "b16":_predict_boundary(row,row["b16"]),
        }
        outcome=_natural_outcome(root,state)
        row["reexpression_count"]=int(outcome["reexpression_count"])
        row["reexpression_rate"]=float(outcome["reexpression_rate"])
        print(json.dumps(row,indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    prereg_hash=hashlib.sha256(Path(
        "docs/experiments/EI-BASIN-018-eight-context-preregister-v1.md"
    ).read_bytes()).hexdigest()

    integrity=_seed_integrity()

    jobs=[
        (b,i)
        for b in range(4)
        for i in range(WORLDS_PER_BLOCK)
    ]

    # Phase 1 only: discovery + q50 + B8/B16 observability.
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
    score_summary=None
    elapsed_outcomes=0.0

    if gate["passed"]:
        primary=[
            row for row in eligibility_rows if row["primary_eligible"]
        ]
        # Population is frozen here. Outcomes may now be opened.
        t1=time.perf_counter()
        with get_context("fork").Pool(args.workers) as pool:
            outcomes=pool.map(_outcome_world,primary)
        elapsed_outcomes=time.perf_counter()-t1

        score_summary=_score_summary(outcomes)
        status=(
            "SUPPORT"
            if score_summary["primary_b8_over_q50"]["passes"]
            and score_summary[
                "primary_b8_noninferior_to_b16"
            ]["passes"]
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
    natural_count=0
    for row in eligibility_rows:
        if row["natural_state_found"]:
            natural_count+=1
        if not row["primary_eligible"]:
            reason=row.get("exclusion_reason") or "not_primary_eligible"
            exclusions[reason]=exclusions.get(reason,0)+1

    summary={
        "status":status,
        "preregistration":PREREGISTRATION,
        "population":{
            "worlds":len(eligibility_rows),
            "natural_dormant_states":natural_count,
            "primary_total":gate["primary_total"],
            "primary_by_block":gate["primary_by_block"],
            "population_gate_pass":gate["passed"],
            "exclusion_counts":exclusions,
        },
        "score_summary":score_summary,
        "elapsed_eligibility_seconds":elapsed_eligibility,
        "elapsed_outcome_seconds":elapsed_outcomes,
        "model_artifact_sha256":model_hash,
        "preregistration_sha256":prereg_hash,
        "seed_integrity":integrity,
        "frozen_parameters":{
            "block_bases":list(BLOCK_BASES),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "discovery_namespace":DISCOVERY_NAMESPACE,
            "calibration_namespace":CALIBRATION_NAMESPACE,
            "b8_indices":list(B8_INDICES),
            "future_namespace":FUTURE_NAMESPACE,
            "future_environments":FUTURE_ENVIRONMENTS,
            "future_horizon":FUTURE_HORIZON,
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "bootstrap_reps":BOOTSTRAP_REPS,
            "superiority_bootstrap_seed":SUPERIORITY_BOOTSTRAP_SEED,
            "noninferiority_bootstrap_seed":NONINFERIORITY_BOOTSTRAP_SEED,
            "noninferiority_margin":NONINFERIORITY_MARGIN,
        },
    }

    (args.output/"summary.json").write_text(
        json.dumps(summary,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
