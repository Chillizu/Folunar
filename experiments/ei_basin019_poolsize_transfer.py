#!/usr/bin/env python3
"""EI-BASIN-019 dual pool-size transfer fresh validator.

Run one preregistered regime at a time (n6 or n10). Each regime freezes its
observability population before any outcome future is opened.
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

import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9
from folunar.ei005 import harmonic_lift
from folunar.ei008 import IntrinsicOperatorConsolidation, operator_coordinates
from folunar.ei_bench001_v2 import EIBenchmarkV2World
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

PREREGISTRATION="EI-BASIN-019-dual-poolsize-transfer-v1"
MODEL_PATH=Path(
    "docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json"
)
MODEL_SHA256="eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"

WORLDS_PER_BLOCK=64
PAIR_COUNT=4
DISCOVERY_HORIZON=16
CALIBRATION_CONTEXTS=16
FUTURE_ENVIRONMENTS=16
FUTURE_HORIZON=4
B8_INDICES=e18.B8_INDICES

PRIMARY_MIN_STATES=80
PRIMARY_MIN_PER_BLOCK=16

BOOTSTRAP_REPS=100_000
NONINFERIORITY_MARGIN=0.01

EPS=1e-12

REGIMES={
    "n6":{
        "owner_count":6,
        "block_bases":(1_800_889_064,1_810_535_569,1_820_652_190,1_830_567_184),
        "discovery_namespace":4_766_880_802,
        "calibration_namespace":4_853_800_644,
        "future_namespace":4_966_793_009,
        "superiority_seed":3_886_025_745,
        "noninferiority_seed":2_331_440_623,
    },
    "n10":{
        "owner_count":10,
        "block_bases":(1_900_673_310,1_910_610_567,1_920_117_580,1_930_541_976),
        "discovery_namespace":5_079_424_546,
        "calibration_namespace":5_155_973_276,
        "future_namespace":5_279_925_508,
        "superiority_seed":3_141_071_474,
        "noninferiority_seed":1_121_045_498,
    },
}


def _cfg(regime:str):
    return REGIMES[regime]


def _discovery_seed(root:int,pair:int,branch:int,step:int,cfg)->int:
    return root+cfg["discovery_namespace"]+pair*100+branch*40+step


def _calibration_seed(root:int,index:int,cfg)->int:
    return root+cfg["calibration_namespace"]+index*20


def _future_seed(root:int,environment:int,step:int,cfg)->int:
    return root+cfg["future_namespace"]+environment*20+step


def _model_hash_guard():
    digest=hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
    if digest!=MODEL_SHA256:
        raise AssertionError(f"frozen model artifact hash changed: {digest}")
    return digest


def _build_cached_lifetime_n(root:int,owner_count:int):
    worlds=[
        EIBenchmarkV2World(root+index)
        for index in range(owner_count)
    ]
    lifts=[
        {
            record.object_handle:harmonic_lift(record.features)
            for record in world.objects
        }
        for world in worlds
    ]
    coords=[
        {
            handle:operator_coordinates(lifted)
            for handle,lifted in local.items()
        }
        for local in lifts
    ]

    histories=[]
    state=IntrinsicOperatorConsolidation()
    nuisance_handles=set()

    for index in range(owner_count):
        histories.append(
            _cached_chapter(
                state,
                worlds[index],
                coords[index],
                quiet=True,
            )
        )
        seed=root+30+index
        vectors=_cached_wash_vectors(seed)
        nuisance_handles.update(handle for handle,_ in vectors)
        _cached_wash(state,vectors,seed)

    pool=tuple(
        record
        for world in worlds
        for record in world.objects
    )
    owner={
        record.object_handle:index
        for index,world in enumerate(worlds)
        for record in world.objects
    }

    dormant_sets=[
        {record.object_handle for record in world.objects}
        for world in worlds
    ]
    dormant_handles_disjoint=(
        len(set().union(*dormant_sets))
        ==sum(len(handles) for handles in dormant_sets)
    )

    return {
        "worlds":worlds,
        "lifts":lifts,
        "coords":coords,
        "histories":histories,
        "state":state,
        "pool":pool,
        "owner":owner,
        "dormant_handles_disjoint":dormant_handles_disjoint,
        "nuisance_handles":nuisance_handles,
        "dormant_all":set().union(*dormant_sets),
    }


def _selected_candidate(root:int,cfg):
    life=_build_cached_lifetime_n(root,cfg["owner_count"])
    payload=life["state"].serialize()

    old_ns=e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE=cfg["discovery_namespace"]
    try:
        candidates=[]
        for pair_index in range(PAIR_COUNT):
            cand=e9._pair_candidate(
                root,pair_index,life,payload
            )
            if cand is not None:
                candidates.append(cand)
    finally:
        e9.DISCOVERY_NAMESPACE=old_ns

    if not candidates:
        return None,{"reason":"no_natural_dormant_state"}

    selected=min(
        candidates,
        key=lambda row:(row["step"],row["pair_index"]),
    )
    if not any(a!=b for a,b in selected["owner_history"]):
        raise AssertionError("candidate lacks owner-divergent history")

    old=IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new=IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f=selected["fast_mid"].copy()
    new.f=selected["fast_mid"].copy()

    if e9._owner(old,life)!=e9._owner(new,life):
        raise AssertionError("selected candidate baseline not dormant")

    return {
        "life":life,
        "initial_payload":payload,
        "selected":selected,
        "old":old,
        "new":new,
    },None


def _calibration_fasts(root,state,cfg):
    fast0=state["selected"]["fast_mid"].copy()
    base=IntrinsicOperatorConsolidation.restore(state["old"].serialize())
    base.f=fast0.copy()

    out=[]
    for index in range(CALIBRATION_CONTEXTS):
        seed=_calibration_seed(root,index,cfg)
        branch=IntrinsicOperatorConsolidation.restore(base.serialize())
        before_s=branch.s.copy()
        _cached_wash(branch,_cached_wash_vectors(seed),seed)
        if not np.array_equal(branch.s,before_s):
            raise AssertionError("calibration wash changed slow state")
        out.append(branch.f.copy())
    return out


def _boundary_values(root,state,cfg):
    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    owners=e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owners[0]!=owners[1]:
        raise AssertionError("natural state not dormant")
    owner0=owners[0]

    values=[
        e18.bdev._pair_boundary_distance(
            fast,
            state["old"].s,
            state["new"].s,
            life,
            owner0,
        )
        for fast in _calibration_fasts(root,state,cfg)
    ]
    arr=np.asarray(values,dtype=float)
    if not np.all(np.isfinite(arr)):
        return None
    return arr


def _eligibility_world(job):
    regime,block,seed_index=job
    cfg=_cfg(regime)
    root=cfg["block_bases"][block]+1000*seed_index

    state,failure=_selected_candidate(root,cfg)
    if state is None:
        return {
            "regime":regime,
            "owner_count":cfg["owner_count"],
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
        "q50":e16._predict(row,"q50"),
        "b8":e18._predict_boundary(row,b8),
        "b16":e18._predict_boundary(row,b16),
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
    regime=row["regime"]
    cfg=_cfg(regime)
    root=row["root"]

    state,failure=_selected_candidate(root,cfg)
    if state is None:
        raise AssertionError((root,failure))

    check=_eligibility_world(
        (regime,row["block"],row["seed_index"])
    )
    for key in ("q50","b8","b16","predictions","primary_eligible"):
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
    return -(
        k*math.log(p)+(FUTURE_ENVIRONMENTS-k)*math.log1p(-p)
    )/FUTURE_ENVIRONMENTS


def _brier(k,p):
    y=k/FUTURE_ENVIRONMENTS
    return y*(1.0-p)**2+(1.0-y)*p**2


def _bootstrap(values,blocks,seed):
    values=np.asarray(values,dtype=float)
    blocks=np.asarray(blocks,dtype=int)
    rng=np.random.default_rng(seed)
    by_block={
        b:np.where(blocks==b)[0]
        for b in range(4)
    }
    means=np.empty(BOOTSTRAP_REPS,dtype=float)
    chunk=5000
    done=0
    while done<BOOTSTRAP_REPS:
        nrep=min(chunk,BOOTSTRAP_REPS-done)
        sums=np.zeros(nrep,dtype=float)
        total=0
        for b in range(4):
            idx=by_block[b]
            draws=rng.integers(0,len(idx),size=(nrep,len(idx)))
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
        "upper95_one_sided":float(np.quantile(means,.95)),
        "two_sided_ci95":[
            float(np.quantile(means,.025)),
            float(np.quantile(means,.975)),
        ],
    }


def _score_summary(rows,cfg):
    primary=[r for r in rows if r["primary_eligible"]]
    if not primary:
        return None

    losses={name:[] for name in ("q50","b8","b16")}
    briers={name:[] for name in ("q50","b8","b16")}
    for row in primary:
        k=row["reexpression_count"]
        for name,p in row["predictions"].items():
            losses[name].append(_log_loss(k,p))
            briers[name].append(_brier(k,p))

    losses={k:np.asarray(v,dtype=float) for k,v in losses.items()}
    briers={k:np.asarray(v,dtype=float) for k,v in briers.items()}
    blocks=np.asarray([r["block"] for r in primary],dtype=int)

    d8q=losses["q50"]-losses["b8"]
    d816=losses["b8"]-losses["b16"]

    sup=_bootstrap(
        d8q,blocks,cfg["superiority_seed"]
    )
    ni=_bootstrap(
        d816,blocks,cfg["noninferiority_seed"]
    )

    sup_pass=(
        sup["mean"]>0
        and sup["lower95_one_sided"]>0
    )
    ni_pass=(
        ni["upper95_one_sided"]<NONINFERIORITY_MARGIN
    )

    summary={
        "mean_scores":{
            name:{
                "log_loss":float(np.mean(losses[name])),
                "brier":float(np.mean(briers[name])),
                "mean_predicted_probability":float(np.mean([
                    r["predictions"][name] for r in primary
                ])),
            }
            for name in ("q50","b8","b16")
        },
        "primary_b8_over_q50":{
            "contrast_definition":"logloss_q50_minus_logloss_b8",
            "bootstrap":sup,
            "passes":sup_pass,
        },
        "primary_b8_noninferior_to_b16":{
            "contrast_definition":"logloss_b8_minus_logloss_b16",
            "margin":NONINFERIORITY_MARGIN,
            "bootstrap":ni,
            "passes":ni_pass,
        },
        "coordinate_fidelity":{},
        "associations":{},
        "by_block":{},
    }

    rr=spearmanr(
        [r["b8"] for r in primary],
        [r["b16"] for r in primary],
    )
    summary["coordinate_fidelity"]={
        "spearman_b8_b16":float(rr.statistic),
        "prediction_mae_b8_b16":float(np.mean([
            abs(r["predictions"]["b8"]-r["predictions"]["b16"])
            for r in primary
        ])),
    }

    y=[r["reexpression_rate"] for r in primary]
    for key in ("q50","b8","b16"):
        rr=spearmanr([r[key] for r in primary],y)
        summary["associations"][key]={
            "rho":float(rr.statistic),
            "p_two_sided_descriptive":float(rr.pvalue),
        }

    for b in range(4):
        br=[r for r in primary if r["block"]==b]
        idx=np.where(blocks==b)[0]
        summary["by_block"][str(b)]={
            "n":len(br),
            "mean_log_loss":{
                name:float(np.mean(losses[name][idx]))
                for name in ("q50","b8","b16")
            },
        }

    summary["regime_passes"]=bool(sup_pass and ni_pass)
    return summary


def _seed_integrity(regime):
    cfg=_cfg(regime)
    roots={
        b+1000*i
        for b in cfg["block_bases"]
        for i in range(WORLDS_PER_BLOCK)
    }
    disc={
        _discovery_seed(r,p,br,t,cfg)
        for r in roots
        for p in range(PAIR_COUNT)
        for br in range(2)
        for t in range(DISCOVERY_HORIZON)
    }
    cal={
        _calibration_seed(r,i,cfg)
        for r in roots
        for i in range(CALIBRATION_CONTEXTS)
    }
    fut={
        _future_seed(r,e,t,cfg)
        for r in roots
        for e in range(FUTURE_ENVIRONMENTS)
        for t in range(FUTURE_HORIZON)
    }
    if disc&cal or disc&fut or cal&fut:
        raise AssertionError("fresh regime seed spaces overlap")
    return {
        "root_count":len(roots),
        "discovery_seed_count":len(disc),
        "calibration_seed_count":len(cal),
        "future_seed_count":len(fut),
        "fresh_spaces_mutually_disjoint":True,
    }


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--regime",choices=("n6","n10"),required=True)
    parser.add_argument("--workers",type=int,default=8)
    parser.add_argument("--output",type=Path)
    parser.add_argument("--smoke-root",type=int)
    args=parser.parse_args()

    regime=args.regime
    cfg=_cfg(regime)
    _model_hash_guard()

    if args.smoke_root is not None:
        state,failure=_selected_candidate(args.smoke_root,cfg)
        if state is None:
            print(json.dumps(failure,indent=2,sort_keys=True))
            raise SystemExit(1)
        selected=state["selected"]
        obs=e9._observability(args.smoke_root,state)
        q50=float(obs["primary_X_q50"])
        values=_boundary_values(args.smoke_root,state,cfg)
        if values is None:
            raise SystemExit("nonfinite boundary values")
        row={
            "regime":regime,
            "owner_count":cfg["owner_count"],
            "block":0,
            "seed_index":0,
            "root":args.smoke_root,
            "natural_state_found":True,
            "primary_eligible":True,
            "pair_index":selected["pair_index"],
            "discovery_step":int(selected["step"]),
            "owner_divergent_steps_before_selection":int(
                selected["owner_divergent_steps"]
            ),
            "slow_separation":float(selected["slow_separation"]),
            "shared_owner":selected["shared_owner"],
            "q50":q50,
            "q50_eligible":True,
            "b8":float(np.mean(values[list(B8_INDICES)])),
            "b16":float(np.mean(values)),
        }
        row["predictions"]={
            "q50":e16._predict(row,"q50"),
            "b8":e18._predict_boundary(row,row["b8"]),
            "b16":e18._predict_boundary(row,row["b16"]),
        }
        outcome=_natural_outcome(args.smoke_root,state,cfg)
        row["reexpression_count"]=outcome["reexpression_count"]
        row["reexpression_rate"]=outcome["reexpression_rate"]
        print(json.dumps(row,indent=2,sort_keys=True))
        return

    if args.output is None:
        parser.error("--output required unless --smoke-root")

    integrity=_seed_integrity(regime)
    contract_hash=hashlib.sha256(Path(
        "docs/experiments/EI-BASIN-019-poolsize-transfer-preregister-v1.md"
    ).read_bytes()).hexdigest()

    jobs=[
        (regime,b,i)
        for b in range(4)
        for i in range(WORLDS_PER_BLOCK)
    ]

    # Phase 1: discovery + q50/B8/B16 only.
    t0=time.perf_counter()
    with get_context("fork").Pool(args.workers) as pool:
        eligibility=pool.map(_eligibility_world,jobs)
    elapsed_elig=time.perf_counter()-t0

    gate=_population_gate(eligibility)

    args.output.mkdir(parents=True,exist_ok=False)
    with (args.output/"eligibility_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in eligibility:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    outcomes=[]
    score_summary=None
    elapsed_out=0.0

    if gate["passed"]:
        primary=[r for r in eligibility if r["primary_eligible"]]
        t1=time.perf_counter()
        with get_context("fork").Pool(args.workers) as pool:
            outcomes=pool.map(_outcome_world,primary)
        elapsed_out=time.perf_counter()-t1
        score_summary=_score_summary(outcomes,cfg)
        status=(
            "TRANSFER-SUPPORT"
            if score_summary["regime_passes"]
            else "TRANSFER-NO-SUPPORT"
        )
    else:
        status="TRANSFER-INCONCLUSIVE"

    with (args.output/"outcome_rows.jsonl").open(
        "w",encoding="utf-8"
    ) as handle:
        for row in outcomes:
            handle.write(json.dumps(row,sort_keys=True)+"\n")

    exclusions={}
    for row in eligibility:
        if not row["primary_eligible"]:
            reason=row.get("exclusion_reason") or "not_primary_eligible"
            exclusions[reason]=exclusions.get(reason,0)+1

    summary={
        "status":status,
        "regime":regime,
        "owner_count":cfg["owner_count"],
        "handle_count":cfg["owner_count"]*8,
        "preregistration":PREREGISTRATION,
        "population":{
            "worlds":len(eligibility),
            "natural_dormant_states":sum(
                r["natural_state_found"] for r in eligibility
            ),
            "primary_total":gate["primary_total"],
            "primary_by_block":gate["primary_by_block"],
            "population_gate_pass":gate["passed"],
            "exclusion_counts":exclusions,
        },
        "score_summary":score_summary,
        "elapsed_eligibility_seconds":elapsed_elig,
        "elapsed_outcome_seconds":elapsed_out,
        "model_artifact_sha256":hashlib.sha256(
            MODEL_PATH.read_bytes()
        ).hexdigest(),
        "preregistration_sha256":contract_hash,
        "seed_integrity":integrity,
        "frozen_parameters":{
            "block_bases":list(cfg["block_bases"]),
            "worlds_per_block":WORLDS_PER_BLOCK,
            "discovery_namespace":cfg["discovery_namespace"],
            "calibration_namespace":cfg["calibration_namespace"],
            "future_namespace":cfg["future_namespace"],
            "b8_indices":list(B8_INDICES),
            "primary_min_states":PRIMARY_MIN_STATES,
            "primary_min_per_block":PRIMARY_MIN_PER_BLOCK,
            "bootstrap_reps":BOOTSTRAP_REPS,
            "superiority_seed":cfg["superiority_seed"],
            "noninferiority_seed":cfg["noninferiority_seed"],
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
