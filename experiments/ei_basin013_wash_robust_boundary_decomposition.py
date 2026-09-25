#!/usr/bin/env python3
"""Second-stage spent mechanism diagnostic for EI-BASIN-013.

Hypothesis-driven follow-up after mechanism_decomposition_v1:
test whether the cross-owner boundary-distance contrast survives the first
matched future wash, before the first prospective decision.

No formal EI-BASIN-013 verdict is changed.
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
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors
from folunar.ei_bench001_v2 import _stable_hash_int

ROWS=Path("runs/ei-basin013-slow-geometry-heldout-v1/rows.jsonl")


def _coords(life,handle):
    return np.asarray(
        life["coords"][life["owner"][handle]][handle],
        dtype=float,
    )


def _signed_owner_boundary_distance(state,life,owner0):
    scores={
        record.object_handle:float((state.f+state.s)@_coords(life,record.object_handle))
        for record in life["pool"]
    }
    owner_handles=[h for h in scores if life["owner"][h]==owner0]
    other_handles=[h for h in scores if life["owner"][h]!=owner0]

    owner_handle=max(
        owner_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )
    other_handle=max(
        other_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )
    gap=scores[owner_handle]-scores[other_handle]
    normal=_coords(life,owner_handle)-_coords(life,other_handle)
    norm=float(np.linalg.norm(normal))
    return gap/norm if norm>1e-18 else math.nan


def _restore_arm(intervention,arm):
    if arm=="low":
        return (
            IntrinsicOperatorConsolidation.restore(intervention["low_old_payload"]),
            IntrinsicOperatorConsolidation.restore(intervention["low_new_payload"]),
        )
    return (
        IntrinsicOperatorConsolidation.restore(intervention["high_old_payload"]),
        IntrinsicOperatorConsolidation.restore(intervention["high_new_payload"]),
    )


def _run(row):
    root=row["root"]
    state,failure=e13._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))
    intervention,failure=e13._construct_intervention(root,state)
    if intervention is None:
        raise AssertionError((root,failure))

    life=state["life"]
    owner0=intervention["owner0"]
    env_contrasts=[]
    low_distances=[]
    high_distances=[]

    for env in range(e13.FUTURE_ENVIRONMENTS):
        seed=e13._future_seed(root,env,0)
        vectors=_cached_wash_vectors(seed)

        arm_dist={}
        for arm in ("low","high"):
            old,new=_restore_arm(intervention,arm)
            for branch in (old,new):
                before=branch.s.copy()
                _cached_wash(branch,vectors,seed)
                if not np.array_equal(branch.s,before):
                    raise AssertionError("shared future wash changed slow state")

            distances=[
                _signed_owner_boundary_distance(old,life,owner0),
                _signed_owner_boundary_distance(new,life,owner0),
            ]
            arm_dist[arm]=min(distances)

        low_distances.append(arm_dist["low"])
        high_distances.append(arm_dist["high"])
        env_contrasts.append(arm_dist["high"]-arm_dist["low"])

    primary=row["primary_state"]

    low_only_steps=[]
    high_only_steps=[]
    both_steps=[]
    for low,high in zip(
        primary["low_rollouts"],
        primary["high_rollouts"],
    ):
        lr=low["reexpressed"]
        hr=high["reexpressed"]
        if lr and not hr:
            low_only_steps.append(low["first_divergence_step"])
        elif hr and not lr:
            high_only_steps.append(high["first_divergence_step"])
        elif lr and hr:
            both_steps.append((
                low["first_divergence_step"],
                high["first_divergence_step"],
            ))

    return {
        "root":root,
        "block":row["block"],
        "delta":float(primary["primary_delta"]),
        "q50_relative_gap":float(intervention["relative_gap"]),
        "step0_boundary_contrast_mean":float(np.mean(env_contrasts)),
        "step0_boundary_contrast_median":float(np.median(env_contrasts)),
        "step0_boundary_contrast_positive_fraction":float(
            np.mean(np.asarray(env_contrasts)>0.0)
        ),
        "step0_low_boundary_distance_mean":float(np.mean(low_distances)),
        "step0_high_boundary_distance_mean":float(np.mean(high_distances)),
        "low_only_steps":low_only_steps,
        "high_only_steps":high_only_steps,
        "both_steps":both_steps,
    }


def _assoc(rows,key):
    x=np.asarray([r[key] for r in rows],dtype=float)
    y=np.asarray([r["delta"] for r in rows],dtype=float)
    result=spearmanr(x,y)

    rng=np.random.default_rng(13013014)
    vals=[]
    for _ in range(20000):
        idx=rng.integers(0,len(rows),size=len(rows))
        xb=x[idx]
        yb=y[idx]
        if np.all(xb==xb[0]) or np.all(yb==yb[0]):
            continue
        vals.append(float(spearmanr(xb,yb).statistic))
    arr=np.asarray(vals)
    return {
        "rho":float(result.statistic),
        "p_two_sided_descriptive":float(result.pvalue),
        "bootstrap95":[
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

    keys=(
        "step0_boundary_contrast_mean",
        "step0_boundary_contrast_median",
        "step0_boundary_contrast_positive_fraction",
        "q50_relative_gap",
    )
    associations={key:_assoc(rows,key) for key in keys}

    low_only=[step for r in rows for step in r["low_only_steps"]]
    high_only=[step for r in rows for step in r["high_only_steps"]]
    both=[pair for r in rows for pair in r["both_steps"]]

    def step_counts(values):
        return {
            str(step):sum(v==step for v in values)
            for step in range(e13.FUTURE_HORIZON)
        }

    # Fixed quartiles for the main wash-robust candidate only.
    vals=np.asarray(
        [r["step0_boundary_contrast_mean"] for r in rows],
        dtype=float,
    )
    q1,q2,q3=np.quantile(vals,[.25,.5,.75])
    bins=[[],[],[],[]]
    for r in rows:
        v=r["step0_boundary_contrast_mean"]
        i=0 if v<=q1 else 1 if v<=q2 else 2 if v<=q3 else 3
        bins[i].append(r["delta"])

    result={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "formal_ei_basin013_verdict":"SUPPORT_UNCHANGED",
        "states":len(rows),
        "associations":associations,
        "step0_boundary_contrast_mean_quartiles":{
            "cutpoints":[float(q1),float(q2),float(q3)],
            "n":[len(b) for b in bins],
            "mean_delta":[float(np.mean(b)) for b in bins],
        },
        "discordant_first_divergence_steps":{
            "low_only_total":len(low_only),
            "low_only_by_step":step_counts(low_only),
            "high_only_total":len(high_only),
            "high_only_by_step":step_counts(high_only),
        },
        "both_reexpressed_environment_count":len(both),
        "feature_summary":{
            "step0_boundary_contrast_mean":{
                "min":float(np.min(vals)),
                "median":float(np.median(vals)),
                "mean":float(np.mean(vals)),
                "max":float(np.max(vals)),
            },
            "positive_fraction_mean":float(np.mean(
                [r["step0_boundary_contrast_positive_fraction"] for r in rows]
            )),
        },
        "rows":rows,
    }

    print(json.dumps({
        key:value for key,value in result.items()
        if key!="rows"
    },indent=2,sort_keys=True))

    Path(
        "runs/ei-basin013-slow-geometry-heldout-v1/"
        "wash_robust_boundary_decomposition_v1.json"
    ).write_text(
        json.dumps(result,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
