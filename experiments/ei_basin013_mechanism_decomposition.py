#!/usr/bin/env python3
"""Spent-state mechanism decomposition for EI-BASIN-013.

Descriptive only. Uses the 74 already-spent causal states and does not alter the
formal EI-BASIN-013 SUPPORT verdict.

Predeclared treatment-time descriptors:
1) relative q50 gap;
2) cross-owner decision-boundary distance contrast;
3) prominence-threshold slack contrast;
4) projection of the slow treatment onto the baseline nearest cross-owner
   boundary normal.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin013_slow_geometry_causal as e13
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei005 import PROMINENCE_THRESHOLD
from folunar.ei_bench001_v2 import _stable_hash_int

ROWS=Path("runs/ei-basin013-slow-geometry-heldout-v1/rows.jsonl")


def _coords(life,handle):
    return np.asarray(
        life["coords"][life["owner"][handle]][handle],
        dtype=float,
    )


def _full_scores(fast,slow,life):
    return {
        record.object_handle:float((fast+slow)@_coords(life,record.object_handle))
        for record in life["pool"]
    }


def _branch_geometry(fast,slow,life,owner0):
    scores=_full_scores(fast,slow,life)
    owner_handles=[
        h for h in scores if life["owner"][h]==owner0
    ]
    other_handles=[
        h for h in scores if life["owner"][h]!=owner0
    ]

    owner_handle=max(
        owner_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )
    other_handle=max(
        other_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )

    owner_gap=scores[owner_handle]-scores[other_handle]
    normal=_coords(life,owner_handle)-_coords(life,other_handle)
    normal_norm=float(np.linalg.norm(normal))
    boundary_distance=(
        owner_gap/normal_norm if normal_norm>1e-18 else math.inf
    )

    ranked=sorted(
        scores.items(),
        key=lambda kv:(-kv[1],_stable_hash_int(kv[0])),
    )
    top_handle,top_score=ranked[0]
    mean_score=float(np.mean(list(scores.values())))
    prominence_slack=top_score-mean_score-PROMINENCE_THRESHOLD

    if life["owner"][top_handle]!=owner0:
        raise AssertionError("owner0 does not match top-handle owner")
    if prominence_slack<=0.0:
        raise AssertionError("owner0 arm is below prominence threshold")

    unit_normal=(
        normal/normal_norm if normal_norm>1e-18 else np.zeros_like(normal)
    )
    return {
        "owner_gap":owner_gap,
        "boundary_distance":boundary_distance,
        "prominence_slack":prominence_slack,
        "owner_handle":owner_handle,
        "other_handle":other_handle,
        "unit_normal":unit_normal,
    }


def _restore_pair(intervention,label):
    if label=="low":
        old=IntrinsicOperatorConsolidation.restore(
            intervention["low_old_payload"]
        )
        new=IntrinsicOperatorConsolidation.restore(
            intervention["low_new_payload"]
        )
    else:
        old=IntrinsicOperatorConsolidation.restore(
            intervention["high_old_payload"]
        )
        new=IntrinsicOperatorConsolidation.restore(
            intervention["high_new_payload"]
        )
    return old,new


def _run(row):
    root=row["root"]
    state,failure=e13._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))
    intervention,failure=e13._construct_intervention(root,state)
    if intervention is None:
        raise AssertionError((root,failure))

    life=state["life"]
    fast=state["selected"]["fast_mid"].copy()
    owner0=intervention["owner0"]

    base_old=state["old"]
    base_new=state["new"]
    low_old,low_new=_restore_pair(intervention,"low")
    high_old,high_new=_restore_pair(intervention,"high")

    base_geoms=[
        _branch_geometry(fast,base_old.s,life,owner0),
        _branch_geometry(fast,base_new.s,life,owner0),
    ]
    low_geoms=[
        _branch_geometry(fast,low_old.s,life,owner0),
        _branch_geometry(fast,low_new.s,life,owner0),
    ]
    high_geoms=[
        _branch_geometry(fast,high_old.s,life,owner0),
        _branch_geometry(fast,high_new.s,life,owner0),
    ]

    # Weakest-branch safety in each arm.
    low_boundary=min(g["boundary_distance"] for g in low_geoms)
    high_boundary=min(g["boundary_distance"] for g in high_geoms)
    low_prom=min(g["prominence_slack"] for g in low_geoms)
    high_prom=min(g["prominence_slack"] for g in high_geoms)

    # Treatment motion along each branch's baseline nearest cross-owner normal.
    low_proj=[]
    high_proj=[]
    for base,lo,hi,g in zip(
        (base_old,base_new),
        (low_old,low_new),
        (high_old,high_new),
        base_geoms,
    ):
        n=g["unit_normal"]
        low_proj.append(float((lo.s-base.s)@n))
        high_proj.append(float((hi.s-base.s)@n))

    # Positive means high-q50 arm moved more toward selected-owner safety than
    # low-q50 arm, under the baseline nearest cross-owner normals.
    normal_safety_contrast=float(np.mean(
        np.asarray(high_proj)-np.asarray(low_proj)
    ))

    primary=row["primary_state"]
    return {
        "root":root,
        "block":row["block"],
        "delta":float(primary["primary_delta"]),
        "rate_low":float(primary["rate_low"]),
        "rate_high":float(primary["rate_high"]),
        "q50_relative_gap":float(intervention["relative_gap"]),
        "q0":float(intervention["q0"]),
        "q_low":float(intervention["q_low"]),
        "q_high":float(intervention["q_high"]),
        "cross_owner_boundary_distance_low":low_boundary,
        "cross_owner_boundary_distance_high":high_boundary,
        "cross_owner_boundary_distance_contrast":high_boundary-low_boundary,
        "prominence_slack_low":low_prom,
        "prominence_slack_high":high_prom,
        "prominence_slack_contrast":high_prom-low_prom,
        "baseline_normal_safety_projection_contrast":normal_safety_contrast,
        "baseline_old_boundary_distance":base_geoms[0]["boundary_distance"],
        "baseline_new_boundary_distance":base_geoms[1]["boundary_distance"],
        "candidate_axis_count":int(intervention["candidate_axis_count"]),
        "chosen_axis":int(intervention["axis"]),
    }


def _rho(rows,key):
    x=np.asarray([r[key] for r in rows],dtype=float)
    y=np.asarray([r["delta"] for r in rows],dtype=float)
    result=spearmanr(x,y)
    return {
        "rho":float(result.statistic),
        "p_two_sided_descriptive":float(result.pvalue),
    }


def _bootstrap_rho(rows,key,seed=13013013,reps=20000):
    rng=np.random.default_rng(seed)
    x=np.asarray([r[key] for r in rows],dtype=float)
    y=np.asarray([r["delta"] for r in rows],dtype=float)
    n=len(rows)
    vals=[]
    for _ in range(reps):
        idx=rng.integers(0,n,size=n)
        xb=x[idx]
        yb=y[idx]
        if np.all(xb==xb[0]) or np.all(yb==yb[0]):
            continue
        vals.append(float(spearmanr(xb,yb).statistic))
    arr=np.asarray(vals,dtype=float)
    return {
        "bootstrap_reps_requested":reps,
        "bootstrap_reps_valid":len(arr),
        "ci95":[
            float(np.quantile(arr,.025)),
            float(np.quantile(arr,.975)),
        ],
    }


def main():
    raw=[
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    primary=[
        row for row in raw
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_run,primary)

    keys=[
        "q50_relative_gap",
        "cross_owner_boundary_distance_contrast",
        "prominence_slack_contrast",
        "baseline_normal_safety_projection_contrast",
    ]

    associations={}
    for i,key in enumerate(keys):
        associations[key]={
            **_rho(rows,key),
            **_bootstrap_rho(rows,key,seed=13013013+i),
        }

    # Fixed quartile descriptive summaries, no optimized cutpoints.
    quartiles={}
    for key in keys:
        vals=np.asarray([r[key] for r in rows],dtype=float)
        q1,q2,q3=np.quantile(vals,[.25,.5,.75])
        bins=[[],[],[],[]]
        for row in rows:
            v=row[key]
            index=0 if v<=q1 else 1 if v<=q2 else 2 if v<=q3 else 3
            bins[index].append(row["delta"])
        quartiles[key]={
            "cutpoints":[float(q1),float(q2),float(q3)],
            "n":[len(b) for b in bins],
            "mean_delta":[
                float(np.mean(b)) if b else None
                for b in bins
            ],
        }

    result={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "formal_ei_basin013_verdict":"SUPPORT_UNCHANGED",
        "states":len(rows),
        "associations":associations,
        "quartiles":quartiles,
        "feature_summaries":{
            key:{
                "min":float(np.min([r[key] for r in rows])),
                "median":float(np.median([r[key] for r in rows])),
                "mean":float(np.mean([r[key] for r in rows])),
                "max":float(np.max([r[key] for r in rows])),
            }
            for key in keys
        },
        "rows":rows,
    }

    print(json.dumps({
        "states":result["states"],
        "associations":result["associations"],
        "quartiles":result["quartiles"],
        "feature_summaries":result["feature_summaries"],
    },indent=2,sort_keys=True))

    Path(
        "runs/ei-basin013-slow-geometry-heldout-v1/"
        "mechanism_decomposition_v1.json"
    ).write_text(
        json.dumps(result,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
