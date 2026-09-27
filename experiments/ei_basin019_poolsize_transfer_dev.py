#!/usr/bin/env python3
"""Spent pool-size transfer development for the frozen B8 observational model.

This is development-only. It reuses spent EI-BASIN-016 roots/namespaces and
changes only the number of owner worlds in the lifetime pool.

Frozen candidate, B8 subset, q50 definition, calibration contexts, frozen
prediction coefficients, and outcome semantics are unchanged.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9
from folunar.ei005 import harmonic_lift
from folunar.ei008 import IntrinsicOperatorConsolidation, operator_coordinates
from folunar.ei_bench001_v2 import EIBenchmarkV2World
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

OWNER_COUNTS=(6,10)
WORLDS_PER_BLOCK=16
BLOCK_BASES=e16.BLOCK_BASES
EPS=1e-12

OUT=Path(
    "runs/ei-basin016-observational-heldout-v1/"
    "ei_basin019_poolsize_transfer_dev_v1.json"
)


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


def _selected_candidate_n(root:int,owner_count:int):
    life=_build_cached_lifetime_n(root,owner_count)
    payload=life["state"].serialize()

    old_ns=e9.DISCOVERY_NAMESPACE
    e9.DISCOVERY_NAMESPACE=e16.DISCOVERY_NAMESPACE
    try:
        candidates=[]
        for pair_index in range(e9.PAIR_COUNT):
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

    old=IntrinsicOperatorConsolidation.restore(
        selected["old_payload"]
    )
    new=IntrinsicOperatorConsolidation.restore(
        selected["new_payload"]
    )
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


def _boundary_values(root,state):
    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    owners=e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owners[0]!=owners[1]:
        raise AssertionError("natural state not dormant")
    owner0=owners[0]

    fasts=e16._calibration_fasts(state,root)
    values=[
        e18.bdev._pair_boundary_distance(
            fast,
            state["old"].s,
            state["new"].s,
            life,
            owner0,
        )
        for fast in fasts
    ]
    arr=np.asarray(values,dtype=float)
    if not np.all(np.isfinite(arr)):
        return None
    return arr


def _natural_outcome(root,state):
    old_ns=e9.FUTURE_NAMESPACE
    old_n=e9.FUTURE_ENVIRONMENTS
    old_h=e9.FUTURE_HORIZON
    e9.FUTURE_NAMESPACE=e16.FUTURE_NAMESPACE
    e9.FUTURE_ENVIRONMENTS=e16.FUTURE_ENVIRONMENTS
    e9.FUTURE_HORIZON=e16.FUTURE_HORIZON
    try:
        return e9._future_outcome(root,state)
    finally:
        e9.FUTURE_NAMESPACE=old_ns
        e9.FUTURE_ENVIRONMENTS=old_n
        e9.FUTURE_HORIZON=old_h


def _log_loss(k,p):
    n=e16.FUTURE_ENVIRONMENTS
    return -(
        k*math.log(p)+(n-k)*math.log1p(-p)
    )/n


def _run(job):
    owner_count,block,seed_index=job
    root=BLOCK_BASES[block]+1000*seed_index

    state,failure=_selected_candidate_n(root,owner_count)
    if state is None:
        return {
            "owner_count":owner_count,
            "block":block,
            "seed_index":seed_index,
            "root":root,
            "natural_state_found":False,
            "primary_eligible":False,
            "reason":failure["reason"],
        }

    selected=state["selected"]
    obs=e9._observability(root,state)
    q50=float(obs["primary_X_q50"])
    q50_ok=bool(
        obs["primary_eligible"]
        and math.isfinite(q50)
        and q50>EPS
    )

    values=_boundary_values(root,state)
    boundary_ok=values is not None

    row={
        "owner_count":owner_count,
        "handle_count":owner_count*8,
        "block":block,
        "seed_index":seed_index,
        "root":root,
        "natural_state_found":True,
        "primary_eligible":bool(q50_ok and boundary_ok),
        "discovery_step":int(selected["step"]),
        "owner_divergent_steps_before_selection":int(
            selected["owner_divergent_steps"]
        ),
        "slow_separation":float(selected["slow_separation"]),
        "q50":q50 if q50_ok else None,
    }
    if not row["primary_eligible"]:
        row["reason"]=(
            "nonfinite_boundary"
            if not boundary_ok
            else "q50_ineligible"
        )
        return row

    b8=float(np.mean(values[list(e18.B8_INDICES)]))
    b16=float(np.mean(values))
    row["b8"]=b8
    row["b16"]=b16
    row["b8_b16_abs_diff"]=abs(b8-b16)

    predrow=dict(row)
    row["predictions"]={
        "q50":e16._predict(predrow,"q50"),
        "b8":e18._predict_boundary(predrow,b8),
        "b16":e18._predict_boundary(predrow,b16),
    }

    outcome=_natural_outcome(root,state)
    row["reexpression_count"]=int(outcome["reexpression_count"])
    row["reexpression_rate"]=float(outcome["reexpression_rate"])
    row["losses"]={
        name:_log_loss(
            row["reexpression_count"],prob
        )
        for name,prob in row["predictions"].items()
    }
    return row


def _summarize(rows,owner_count):
    local=[r for r in rows if r["owner_count"]==owner_count]
    primary=[r for r in local if r["primary_eligible"]]
    natural=[r for r in local if r["natural_state_found"]]

    out={
        "owner_count":owner_count,
        "handle_count":owner_count*8,
        "worlds":len(local),
        "natural_states":len(natural),
        "primary_states":len(primary),
        "primary_by_block":{
            str(b):sum(r["block"]==b for r in primary)
            for b in range(4)
        },
        "natural_rate":len(natural)/len(local),
        "primary_rate":len(primary)/len(local),
    }
    if not primary:
        return out

    for name in ("q50","b8","b16"):
        out[f"{name}_mean_log_loss"]=float(np.mean([
            r["losses"][name] for r in primary
        ]))

    d8q=np.asarray([
        r["losses"]["q50"]-r["losses"]["b8"]
        for r in primary
    ])
    d816=np.asarray([
        r["losses"]["b8"]-r["losses"]["b16"]
        for r in primary
    ])
    out["b8_over_q50_mean"]=float(np.mean(d8q))
    out["b8_minus_b16_mean"]=float(np.mean(d816))
    out["b8_b16_prediction_mae"]=float(np.mean([
        abs(r["predictions"]["b8"]-r["predictions"]["b16"])
        for r in primary
    ]))

    rb=spearmanr(
        [r["b8"] for r in primary],
        [r["b16"] for r in primary],
    )
    out["b8_b16_spearman"]=float(rb.statistic)

    for key in ("q50","b8","b16"):
        rr=spearmanr(
            [r[key] for r in primary],
            [r["reexpression_rate"] for r in primary],
        )
        out[f"{key}_outcome_rho"]=float(rr.statistic)

    out["mean_reexpression_rate"]=float(np.mean([
        r["reexpression_rate"] for r in primary
    ]))
    return out


def main():
    jobs=[
        (owner_count,block,index)
        for owner_count in OWNER_COUNTS
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]
    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_run,jobs)

    summaries=[
        _summarize(rows,n)
        for n in OWNER_COUNTS
    ]

    output={
        "status":"SPENT_DEVELOPMENT_ONLY",
        "source_population":"EI-BASIN-016 roots indices 0..15 per block",
        "frozen_candidate_unchanged":True,
        "frozen_model_refit":False,
        "owner_counts":list(OWNER_COUNTS),
        "b8_indices":list(e18.B8_INDICES),
        "summaries":summaries,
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
