#!/usr/bin/env python3
"""Spent EI-BASIN-015 natural observational scope/sufficiency diagnostic.

No slow intervention is applied.

For every natural dormant state in the frozen Stage-1 population:
- compute q50 under the original shared midpoint;
- compute natural owner-boundary safety B_nat over the frozen 16-context
  EI-BASIN-015 calibration bank;
- run the original untreated dormant pair through the frozen, seed-disjoint
  EI-BASIN-015 16x4 outcome bank;
- compare baseline, +q50, +B_nat, and +q50+B_nat probability models with
  leave-one-block-out cross-validation.

This is spent diagnostic work only.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.stats import spearmanr

import ei_basin015_boundary_coordinate_confirm as e15
import ei_basin014_boundary_calibration_dev as bdev
import ei_basin009_incremental_validity as e9

ELIGIBILITY_ROWS=Path(
    "runs/ei-basin015-boundary-coordinate-heldout-v1/eligibility_rows.jsonl"
)
OUT=Path(
    "runs/ei-basin015-boundary-coordinate-heldout-v1/"
    "natural_observational_scope_v1.json"
)
N_ENV=16
EPS=1e-12


def _natural_outcome(root,state):
    if e9.FUTURE_ENVIRONMENTS!=N_ENV or e9.FUTURE_HORIZON!=e15.FUTURE_HORIZON:
        raise AssertionError("future shape mismatch")
    old=e9.FUTURE_NAMESPACE
    e9.FUTURE_NAMESPACE=e15.FUTURE_NAMESPACE
    try:
        return e9._future_outcome(root,state)
    finally:
        e9.FUTURE_NAMESPACE=old


def _state_row(row):
    root=row["root"]
    state,failure=e15._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    selected=state["selected"]
    life=state["life"]
    fast0=selected["fast_mid"].copy()
    owner_pair=e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owner_pair[0]!=owner_pair[1]:
        raise AssertionError("natural candidate not dormant")
    owner0=owner_pair[0]

    fasts=e15._calibration_fasts(state,root)
    bvals=np.asarray([
        bdev._pair_boundary_distance(
            fast,state["old"].s,state["new"].s,life,owner0
        )
        for fast in fasts
    ],dtype=float)

    obs=e9._observability(root,state)
    q50=float(obs["primary_X_q50"])
    q50_ok=bool(
        obs["primary_eligible"]
        and math.isfinite(q50)
        and q50>EPS
    )

    future=_natural_outcome(root,state)

    return {
        "root":root,
        "block":row["block"],
        "seed_index":row["seed_index"],
        "discovery_step":int(selected["step"]),
        "owner_divergent_steps_before_selection":int(
            selected["owner_divergent_steps"]
        ),
        "slow_separation":float(selected["slow_separation"]),
        "shared_owner":owner0,
        "q50":q50 if q50_ok else None,
        "q50_eligible":q50_ok,
        "boundary_mean":float(np.mean(bvals)),
        "boundary_median":float(np.median(bvals)),
        "boundary_min":float(np.min(bvals)),
        "boundary_positive_fraction":float(np.mean(bvals>0.0)),
        "future_reexpression_count":int(future["reexpression_count"]),
        "future_reexpression_rate":float(future["reexpression_rate"]),
    }


def _feature_matrix(rows,model):
    out=[]
    for r in rows:
        base=[
            math.log(max(r["slow_separation"],EPS)),
            float(r["discovery_step"]),
            float(r["owner_divergent_steps_before_selection"]),
        ]
        if model=="baseline":
            vals=base
        elif model=="q50":
            vals=base+[math.log(r["q50"])]
        elif model=="boundary":
            vals=base+[r["boundary_mean"]]
        elif model=="combo":
            vals=base+[math.log(r["q50"]),r["boundary_mean"]]
        else:
            raise ValueError(model)
        out.append(vals)
    return np.asarray(out,dtype=float)


def _fit_binomial(train,model):
    X=_feature_matrix(train,model)
    counts=np.asarray(
        [r["future_reexpression_count"] for r in train],dtype=float
    )
    means=np.mean(X,axis=0)
    scales=np.std(X,axis=0)
    scales=np.where(scales>1e-12,scales,1.0)
    Z=(X-means)/scales

    def nll(beta):
        logits=beta[0]+Z@beta[1:]
        # stable softplus binomial likelihood
        return float(np.sum(
            N_ENV*np.logaddexp(0.0,logits)-counts*logits
        ))

    x0=np.zeros(Z.shape[1]+1,dtype=float)
    fit=minimize(nll,x0,method="BFGS")
    if not fit.success:
        fit=minimize(nll,x0,method="L-BFGS-B")
    if not fit.success:
        raise AssertionError((model,fit.message))

    return {
        "means":means,
        "scales":scales,
        "beta":np.asarray(fit.x,dtype=float),
    }


def _predict(rows,model,fit):
    X=_feature_matrix(rows,model)
    Z=(X-fit["means"])/fit["scales"]
    logits=fit["beta"][0]+Z@fit["beta"][1:]
    p=np.empty(len(logits),dtype=float)
    pos=logits>=0
    p[pos]=1.0/(1.0+np.exp(-logits[pos]))
    ex=np.exp(logits[~pos])
    p[~pos]=ex/(1.0+ex)
    return np.clip(p,1e-12,1.0-1e-12)


def _state_log_loss(k,p):
    return -(
        k*math.log(p)+(N_ENV-k)*math.log1p(-p)
    )/N_ENV


def _state_brier(k,p):
    y=k/N_ENV
    return y*(1.0-p)**2+(1.0-y)*p**2


def _blocked_cv(rows,model):
    preds={}
    fold_fits={}
    for block in range(4):
        train=[r for r in rows if r["block"]!=block]
        test=[r for r in rows if r["block"]==block]
        fit=_fit_binomial(train,model)
        p=_predict(test,model,fit)
        fold_fits[str(block)]={
            "train_n":len(train),
            "test_n":len(test),
        }
        for r,prob in zip(test,p):
            preds[r["root"]]=float(prob)

    losses=[]
    briers=[]
    for r in rows:
        p=preds[r["root"]]
        k=r["future_reexpression_count"]
        losses.append(_state_log_loss(k,p))
        briers.append(_state_brier(k,p))

    return {
        "mean_log_loss":float(np.mean(losses)),
        "mean_brier":float(np.mean(briers)),
        "predictions":preds,
        "state_log_loss":losses,
        "state_brier":briers,
        "folds":fold_fits,
    }


def _paired_bootstrap(rows,results,a,b,seed=15015015,reps=20000):
    da=np.asarray(results[a]["state_log_loss"])
    db=np.asarray(results[b]["state_log_loss"])
    ba=np.asarray(results[a]["state_brier"])
    bb=np.asarray(results[b]["state_brier"])
    # positive improvement means model b is better than model a
    dlog=da-db
    dbrier=ba-bb
    rng=np.random.default_rng(seed)
    ilog=[]
    ibrier=[]
    n=len(rows)
    for _ in range(reps):
        idx=rng.integers(0,n,size=n)
        ilog.append(float(np.mean(dlog[idx])))
        ibrier.append(float(np.mean(dbrier[idx])))
    ilog=np.asarray(ilog)
    ibrier=np.asarray(ibrier)
    return {
        "comparison":f"{b}_over_{a}",
        "mean_log_loss_improvement":float(np.mean(dlog)),
        "log_loss_improvement_ci95":[
            float(np.quantile(ilog,.025)),
            float(np.quantile(ilog,.975)),
        ],
        "mean_brier_improvement":float(np.mean(dbrier)),
        "brier_improvement_ci95":[
            float(np.quantile(ibrier,.025)),
            float(np.quantile(ibrier,.975)),
        ],
    }


def _rho(rows,key):
    x=np.asarray([r[key] for r in rows],dtype=float)
    y=np.asarray([r["future_reexpression_rate"] for r in rows],dtype=float)
    result=spearmanr(x,y)
    return {
        "rho":float(result.statistic),
        "p_two_sided_descriptive":float(result.pvalue),
    }


def main():
    raw=[
        json.loads(line)
        for line in ELIGIBILITY_ROWS.read_text().splitlines()
        if line.strip()
    ]
    natural=[row for row in raw if row["natural_state_found"]]
    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_state_row,natural)

    qrows=[r for r in rows if r["q50_eligible"]]

    associations={
        "boundary_mean_vs_reexpression":_rho(rows,"boundary_mean"),
        "boundary_min_vs_reexpression":_rho(rows,"boundary_min"),
    }
    if qrows:
        associations["q50_vs_reexpression"]=_rho(qrows,"q50")
        associations[
            "boundary_mean_vs_reexpression_common_q50_subset"
        ]=_rho(qrows,"boundary_mean")

    models=("baseline","q50","boundary","combo")
    results={
        model:_blocked_cv(qrows,model)
        for model in models
    }

    comparisons=[
        _paired_bootstrap(qrows,results,"baseline","q50",seed=15015015),
        _paired_bootstrap(qrows,results,"baseline","boundary",seed=15015016),
        _paired_bootstrap(qrows,results,"q50","combo",seed=15015017),
        _paired_bootstrap(qrows,results,"boundary","combo",seed=15015018),
    ]

    # Boundary-only coverage on all natural states, independent of q50 eligibility.
    boundary_all=_blocked_cv(rows,"boundary")
    baseline_all=_blocked_cv(rows,"baseline")
    coverage_compare=_paired_bootstrap(
        rows,
        {"baseline":baseline_all,"boundary":boundary_all},
        "baseline","boundary",seed=15015019,
    )

    output={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "formal_ei_basin015_verdict":"SUPPORT_UNCHANGED",
        "population":{
            "stage1_worlds":len(raw),
            "natural_dormant_states":len(rows),
            "q50_common_subset":len(qrows),
            "by_block":{
                str(block):sum(r["block"]==block for r in rows)
                for block in range(4)
            },
            "q50_subset_by_block":{
                str(block):sum(r["block"]==block for r in qrows)
                for block in range(4)
            },
        },
        "feature_definition":{
            "boundary_mean":(
                "mean across the frozen 16 EI-BASIN-015 calibration contexts "
                "of the untreated dormant pair's weaker-branch signed distance "
                "to the strongest different-owner decision boundary"
            ),
            "q50":"unchanged canonical shared-context q50",
            "baseline_controls":[
                "log(slow_separation)",
                "discovery_step",
                "owner_divergent_steps_before_selection",
            ],
        },
        "associations":associations,
        "leave_one_block_out_cv_common_subset":{
            model:{
                k:v for k,v in results[model].items()
                if k not in ("predictions","state_log_loss","state_brier")
            }
            for model in models
        },
        "paired_cv_comparisons":comparisons,
        "boundary_all_natural_states":{
            "baseline_mean_log_loss":baseline_all["mean_log_loss"],
            "boundary_mean_log_loss":boundary_all["mean_log_loss"],
            "baseline_mean_brier":baseline_all["mean_brier"],
            "boundary_mean_brier":boundary_all["mean_brier"],
            "comparison":coverage_compare,
        },
        "rows":rows,
    }

    print(json.dumps({
        k:v for k,v in output.items() if k!="rows"
    },indent=2,sort_keys=True))
    OUT.write_text(
        json.dumps(output,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
