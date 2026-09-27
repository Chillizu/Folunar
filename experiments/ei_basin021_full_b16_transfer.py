#!/usr/bin/env python3
"""EI-BASIN-021 fresh full-B16 pool-size transfer validator.

The experiment tests the frozen full 16-context boundary model against the
frozen q50 model under fresh N6 and N10 pool-size regimes. No compressed B8
coordinate enters the formal analysis.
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

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9

MODEL_PATH=Path("docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json")
MODEL_SHA256="eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"
PREREG_PATH=Path("docs/experiments/EI-BASIN-021-full-b16-transfer-preregister-v1.md")

WORLDS_PER_BLOCK=64
PRIMARY_MIN_STATES=128
PRIMARY_MIN_PER_BLOCK=24
FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
BOOTSTRAP_REPS=100_000
EPS=1e-12

REGIMES={
    "n6":{
        "owner_count":6,
        "block_bases":(2_100_295_354,2_110_450_140,2_120_133_810,2_130_551_253),
        "discovery_namespace":5_710_998_093,
        "calibration_namespace":5_817_951_663,
        "future_namespace":5_928_849_798,
        "bootstrap_seed":782_793_188,
    },
    "n10":{
        "owner_count":10,
        "block_bases":(2_200_886_274,2_210_172_386,2_220_498_089,2_230_854_893),
        "discovery_namespace":5_701_524_326,
        "calibration_namespace":5_810_792_913,
        "future_namespace":5_917_589_851,
        "bootstrap_seed":1_688_640_528,
    },
}


def _cfg(regime):
    return REGIMES[regime]


def _model_hash_guard():
    digest=hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    if digest!=MODEL_SHA256:
        raise AssertionError(f"frozen model artifact hash changed: {digest}")
    return digest


def _selected_candidate(root,cfg):
    return e19._selected_candidate(root,cfg)


def _boundary_values(root,state,cfg):
    return e19._boundary_values(root,state,cfg)


def _eligibility_world(job):
    regime,block,seed_index=job
    cfg=_cfg(regime)
    root=cfg["block_bases"][block]+1000*seed_index

    state,failure=_selected_candidate(root,cfg)
    if state is None:
        return {
            "regime":regime,
            "owner_count":cfg["owner_count"],
            "handle_count":cfg["owner_count"]*8,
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
    q50_ok=bool(obs["primary_eligible"] and math.isfinite(q50) and q50>EPS)

    values=_boundary_values(root,state,cfg)
    boundary_ok=values is not None

    row={
        "regime":regime,
        "owner_count":cfg["owner_count"],
        "handle_count":cfg["owner_count"]*8,
        "root":root,
        "block":block,
        "seed_index":seed_index,
        "natural_state_found":True,
        "primary_eligible":bool(q50_ok and boundary_ok),
        "exclusion_reason":None,
        "pair_index":selected["pair_index"],
        "discovery_step":int(selected["step"]),
        "owner_divergent_steps_before_selection":int(selected["owner_divergent_steps"]),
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

    b16=float(np.mean(values))
    row["b16"]=b16
    row["predictions"]={
        "q50":e16._predict(row,"q50"),
        "b16":e18._predict_boundary(row,b16),
    }
    return row


def _population_gate(rows,regime):
    primary=[r for r in rows if r["regime"]==regime and r["primary_eligible"]]
    blocks={b:sum(r["block"]==b for r in primary) for b in range(4)}
    return {
        "primary_total":len(primary),
        "primary_by_block":blocks,
        "passed":(
            len(primary)>=PRIMARY_MIN_STATES
            and all(blocks[b]>=PRIMARY_MIN_PER_BLOCK for b in range(4))
        ),
    }


def _natural_outcome(root,state,cfg):
    old_ns=e9.FUTURE_NAMESPACE
    old_n=e9.FUTURE_ENVIRONMENTS
    old_h=e9.FUTURE_HORIZON
    e9.FUTURE_NAMESPACE=cfg["future_namespace"]
    e9.FUTURE_ENVIRONMENTS=FUTURE_ENVIRONMENTS
    e9.FUTURE_HORIZON=FUTURE_HORIZON
    try:
        return e9._future_outcome(root,state)
    finally:
        e9.FUTURE_NAMESPACE=old_ns
        e9.FUTURE_ENVIRONMENTS=old_n
        e9.FUTURE_HORIZON=old_h


def _outcome_world(row):
    cfg=_cfg(row["regime"])
    root=row["root"]
    state,failure=_selected_candidate(root,cfg)
    if state is None:
        raise AssertionError((root,failure))

    check=_eligibility_world((row["regime"],row["block"],row["seed_index"]))
    for key in ("q50","b16","predictions","primary_eligible"):
        if check.get(key)!=row.get(key):
            raise AssertionError(f"eligibility reconstruction mismatch: {key}")

    outcome=_natural_outcome(root,state,cfg)
    return {
        **row,
        "reexpression_count":int(outcome["reexpression_count"]),
        "reexpression_rate":float(outcome["reexpression_rate"]),
        "mean_first_divergence_step":outcome["mean_first_divergence_step"],
        "rollouts":outcome["rollouts"],
    }


def _log_loss(k,p):
    return -(k*math.log(p)+(FUTURE_ENVIRONMENTS-k)*math.log1p(-p))/FUTURE_ENVIRONMENTS


def _brier(k,p):
    y=k/FUTURE_ENVIRONMENTS
    return y*(1-p)**2+(1-y)*p**2


def _bootstrap(values,blocks,seed):
    values=np.asarray(values,dtype=float)
    blocks=np.asarray(blocks,dtype=int)
    rng=np.random.default_rng(seed)
    by_block={b:np.where(blocks==b)[0] for b in range(4)}
    means=np.empty(BOOTSTRAP_REPS,dtype=float)
    done=0
    while done<BOOTSTRAP_REPS:
        nrep=min(5000,BOOTSTRAP_REPS-done)
        sums=np.zeros(nrep,dtype=float)
        total=0
        for b in range(4):
            idx=by_block[b]
            draws=rng.integers(0,len(idx),size=(nrep,len(idx)))
            sums+=np.sum(values[idx[draws]],axis=1)
            total+=len(idx)
        means[done:done+nrep]=sums/total
        done+=nrep
    return {
        "reps":BOOTSTRAP_REPS,
        "seed":seed,
        "mean":float(np.mean(values)),
        "lower95_one_sided":float(np.quantile(means,.05)),
        "upper95_one_sided":float(np.quantile(means,.95)),
        "two_sided_ci95":[float(np.quantile(means,.025)),float(np.quantile(means,.975))],
    }


def _score_summary(rows,regime):
    rr=[r for r in rows if r["regime"]==regime and r["primary_eligible"]]
    losses={name:[] for name in ("q50","b16")}
    briers={name:[] for name in ("q50","b16")}
    for row in rr:
        k=row["reexpression_count"]
        for name,p in row["predictions"].items():
            losses[name].append(_log_loss(k,p))
            briers[name].append(_brier(k,p))
    losses={k:np.asarray(v,float) for k,v in losses.items()}
    briers={k:np.asarray(v,float) for k,v in briers.items()}
    blocks=np.asarray([r["block"] for r in rr],int)

    d=losses["q50"]-losses["b16"]
    primary=_bootstrap(d,blocks,_cfg(regime)["bootstrap_seed"])
    support=primary["mean"]>0 and primary["lower95_one_sided"]>0

    db=briers["q50"]-briers["b16"]
    secondary_brier=_bootstrap(db,blocks,(_cfg(regime)["bootstrap_seed"]+1)%(2**32))

    rho=spearmanr([r["b16"] for r in rr],[r["reexpression_rate"] for r in rr])

    by_block={}
    for b in range(4):
        br=[r for r in rr if r["block"]==b]
        by_block[str(b)]={
            "n":len(br),
            "mean_log_loss":{
                name:float(np.mean([_log_loss(r["reexpression_count"],r["predictions"][name]) for r in br]))
                for name in ("q50","b16")
            },
        }

    return {
        "mean_scores":{
            name:{
                "log_loss":float(np.mean(losses[name])),
                "brier":float(np.mean(briers[name])),
                "mean_predicted_probability":float(np.mean([r["predictions"][name] for r in rr])),
            }
            for name in ("q50","b16")
        },
        "primary_b16_over_q50":{
            "contrast_definition":"logloss_q50_minus_logloss_b16",
            "bootstrap":primary,
            "support":support,
        },
        "secondary_brier_b16_over_q50":secondary_brier,
        "b16_outcome_spearman":{
            "rho":float(rho.statistic),
            "p_two_sided_descriptive":float(rho.pvalue),
        },
        "mean_observed_reexpression_rate":float(np.mean([r["reexpression_rate"] for r in rr])),
        "by_block":by_block,
    }


def _seed_integrity(regime):
    cfg=_cfg(regime)
    roots={b+1000*i for b in cfg["block_bases"] for i in range(WORLDS_PER_BLOCK)}
    disc={r+cfg["discovery_namespace"]+p*100+br*40+t for r in roots for p in range(4) for br in range(2) for t in range(16)}
    cal={r+cfg["calibration_namespace"]+i*20 for r in roots for i in range(16)}
    fut={r+cfg["future_namespace"]+e*20+t for r in roots for e in range(16) for t in range(4)}
    if disc&cal or disc&fut or cal&fut:
        raise AssertionError(f"{regime} fresh seed spaces overlap")
    return {
        "roots":len(roots),
        "discovery":len(disc),
        "calibration":len(cal),
        "outcome":len(fut),
        "mutually_disjoint":True,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--workers",type=int,default=8)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()

    model_hash=_model_hash_guard()
    prereg_hash=hashlib.sha256(PREREG_PATH.read_bytes()).hexdigest()
    seed_integrity={reg:_seed_integrity(reg) for reg in ("n6","n10")}

    jobs=[(reg,b,i) for reg in ("n6","n10") for b in range(4) for i in range(WORLDS_PER_BLOCK)]

    t0=time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        eligibility=pool.map(_eligibility_world,jobs)
    elapsed_elig=time.perf_counter()-t0

    gates={reg:_population_gate(eligibility,reg) for reg in ("n6","n10")}

    args.output.mkdir(parents=True,exist_ok=False)
    with (args.output/"eligibility_rows.jsonl").open("w",encoding="utf-8") as h:
        for row in eligibility:
            h.write(json.dumps(row,sort_keys=True)+"\n")

    (args.output/"eligibility_phase.json").write_text(
        json.dumps({"gates":gates,"elapsed_seconds":elapsed_elig},indent=2,sort_keys=True)+"\n"
    )

    outcomes=[]
    scores=None
    elapsed_outcome=0.0

    if all(gates[r]["passed"] for r in ("n6","n10")):
        primary=[r for r in eligibility if r["primary_eligible"]]
        t1=time.perf_counter()
        with get_context("fork").Pool(args.workers) as pool:
            outcomes=pool.map(_outcome_world,primary)
        elapsed_outcome=time.perf_counter()-t1

        scores={reg:_score_summary(outcomes,reg) for reg in ("n6","n10")}
        statuses={
            reg:(
                "FULL-TRANSFER-SUPPORT"
                if scores[reg]["primary_b16_over_q50"]["support"]
                else "FULL-TRANSFER-NO-SUPPORT"
            )
            for reg in ("n6","n10")
        }
        status=(
            "SUPPORT"
            if all(statuses[r]=="FULL-TRANSFER-SUPPORT" for r in statuses)
            else "NO-SUPPORT"
        )
    else:
        statuses={reg:"INCONCLUSIVE" if not gates[reg]["passed"] else "GATE-PASS-NOT-OPENED" for reg in ("n6","n10")}
        status="INCONCLUSIVE"

    with (args.output/"outcome_rows.jsonl").open("w",encoding="utf-8") as h:
        for row in outcomes:
            h.write(json.dumps(row,sort_keys=True)+"\n")

    populations={}
    for reg in ("n6","n10"):
        er=[r for r in eligibility if r["regime"]==reg]
        exclusions={}
        for row in er:
            if not row["primary_eligible"]:
                reason=row.get("exclusion_reason") or "not_primary_eligible"
                exclusions[reason]=exclusions.get(reason,0)+1
        populations[reg]={
            "worlds":len(er),
            "natural_dormant_states":sum(r["natural_state_found"] for r in er),
            "primary_total":gates[reg]["primary_total"],
            "primary_by_block":gates[reg]["primary_by_block"],
            "population_gate_pass":gates[reg]["passed"],
            "exclusion_counts":exclusions,
        }

    summary={
        "status":status,
        "regime_statuses":statuses,
        "population":populations,
        "scores":scores,
        "elapsed_eligibility_seconds":elapsed_elig,
        "elapsed_outcome_seconds":elapsed_outcome,
        "model_artifact_sha256":model_hash,
        "preregistration_sha256":prereg_hash,
        "seed_integrity":seed_integrity,
        "frozen_parameters":{
            "worlds_per_block":WORLDS_PER_BLOCK,
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "future_environments":FUTURE_ENVIRONMENTS,
            "future_horizon":FUTURE_HORIZON,
            "bootstrap_reps":BOOTSTRAP_REPS,
            "regimes":REGIMES,
        },
    }
    (args.output/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(json.dumps(summary,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
