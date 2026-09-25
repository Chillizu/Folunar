#!/usr/bin/env python3
"""Exact local decision-stability diagnostic for spent EI-BASIN-013 states.

Extends the cross-owner boundary coordinate with the owner-vs-None prominence
boundary. For a branch with baseline owner o:

  cross_distance =
    (best_score_owner_o - best_score_other_owner)
    / ||z_owner - z_other||

  prominence_distance =
    (best_score_owner_o - mean_score - threshold)
    / ||z_owner - mean_z||

  stability_distance = min(cross_distance, prominence_distance)

The pair coordinate is the weaker branch's stability distance.
Contrast C* = B*_high - B*_low.

Descriptive only; formal EI-BASIN-013 SUPPORT is unchanged.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, spearmanr

import ei_basin013_slow_geometry_causal as e13
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei005 import PROMINENCE_THRESHOLD
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors
from folunar.ei_bench001_v2 import _stable_hash_int

ROWS=Path("runs/ei-basin013-slow-geometry-heldout-v1/rows.jsonl")


def _coords(life,handle):
    return np.asarray(
        life["coords"][life["owner"][handle]][handle],
        dtype=float,
    )


def _branch_stability(state,life,owner0):
    handles=[record.object_handle for record in life["pool"]]
    coords={h:_coords(life,h) for h in handles}
    full=state.f+state.s
    scores={h:float(full@coords[h]) for h in handles}

    owner_handles=[h for h in handles if life["owner"][h]==owner0]
    other_handles=[h for h in handles if life["owner"][h]!=owner0]

    owner_handle=max(
        owner_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )
    other_handle=max(
        other_handles,
        key=lambda h:(scores[h],-_stable_hash_int(h)),
    )

    z_owner=coords[owner_handle]
    z_other=coords[other_handle]

    cross_gap=scores[owner_handle]-scores[other_handle]
    cross_normal=z_owner-z_other
    cross_norm=float(np.linalg.norm(cross_normal))
    cross_distance=(
        cross_gap/cross_norm if cross_norm>1e-18 else math.nan
    )

    mean_score=float(np.mean([scores[h] for h in handles]))
    mean_z=np.mean(np.stack([coords[h] for h in handles]),axis=0)
    prominence_slack=(
        scores[owner_handle]-mean_score-PROMINENCE_THRESHOLD
    )
    prom_normal=z_owner-mean_z
    prom_norm=float(np.linalg.norm(prom_normal))
    prominence_distance=(
        prominence_slack/prom_norm if prom_norm>1e-18 else math.nan
    )

    return {
        "stability_distance":min(
            cross_distance,prominence_distance
        ),
        "cross_distance":cross_distance,
        "prominence_distance":prominence_distance,
        "limiting_boundary":(
            "cross_owner"
            if cross_distance<=prominence_distance
            else "prominence"
        ),
    }


def _restore(intervention,arm):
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
    primary=row["primary_state"]

    envs=[]
    for env in range(e13.FUTURE_ENVIRONMENTS):
        seed=e13._future_seed(root,env,0)
        vectors=_cached_wash_vectors(seed)

        arm={}
        for label in ("low","high"):
            old,new=_restore(intervention,label)
            for branch in (old,new):
                before=branch.s.copy()
                _cached_wash(branch,vectors,seed)
                if not np.array_equal(branch.s,before):
                    raise AssertionError("wash changed slow state")
            gs=[
                _branch_stability(old,life,owner0),
                _branch_stability(new,life,owner0),
            ]
            weak=min(gs,key=lambda g:g["stability_distance"])
            arm[label]={
                "pair_stability":weak["stability_distance"],
                "weak_branch_limiting_boundary":weak["limiting_boundary"],
                "branch_stabilities":gs,
            }

        low_roll=primary["low_rollouts"][env]
        high_roll=primary["high_rollouts"][env]
        low0=low_roll["reexpressed"] and low_roll["first_divergence_step"]==0
        high0=high_roll["reexpressed"] and high_roll["first_divergence_step"]==0

        if low0 and not high0:
            label=1
            cls="low_only_step0"
        elif high0 and not low0:
            label=-1
            cls="high_only_step0"
        elif low0 and high0:
            label=0
            cls="both_step0"
        else:
            label=0
            cls="not_step0_discordant"

        envs.append({
            "environment":env,
            "stability_low":arm["low"]["pair_stability"],
            "stability_high":arm["high"]["pair_stability"],
            "contrast":(
                arm["high"]["pair_stability"]
                -arm["low"]["pair_stability"]
            ),
            "low_limiting_boundary":arm["low"][
                "weak_branch_limiting_boundary"
            ],
            "high_limiting_boundary":arm["high"][
                "weak_branch_limiting_boundary"
            ],
            "label":label,
            "class":cls,
        })

    contrasts=np.asarray([e["contrast"] for e in envs])
    return {
        "root":root,
        "block":row["block"],
        "delta":float(primary["primary_delta"]),
        "mean_contrast":float(np.mean(contrasts)),
        "median_contrast":float(np.median(contrasts)),
        "positive_fraction":float(np.mean(contrasts>0)),
        "envs":envs,
    }


def _bootstrap_rho(rows,key,seed):
    x=np.asarray([r[key] for r in rows])
    y=np.asarray([r["delta"] for r in rows])
    obs=spearmanr(x,y)
    rng=np.random.default_rng(seed)
    vals=[]
    for _ in range(20000):
        idx=rng.integers(0,len(rows),size=len(rows))
        xb=x[idx]; yb=y[idx]
        if np.all(xb==xb[0]) or np.all(yb==yb[0]):
            continue
        vals.append(float(spearmanr(xb,yb).statistic))
    arr=np.asarray(vals)
    return {
        "rho":float(obs.statistic),
        "p_two_sided_descriptive":float(obs.pvalue),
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
        states=pool.map(_run,primary)

    envs=[e for s in states for e in s["envs"]]
    discord=[e for e in envs if e["label"]!=0]
    low=[e["contrast"] for e in discord if e["label"]==1]
    high=[e["contrast"] for e in discord if e["label"]==-1]

    correct=sum(
        (e["contrast"]>0 and e["label"]==1)
        or (e["contrast"]<0 and e["label"]==-1)
        for e in discord
    )
    ties=sum(e["contrast"]==0 for e in discord)

    u=mannwhitneyu(low,high,alternative="two-sided").statistic
    auc=float(u/(len(low)*len(high)))

    all_corr=spearmanr(
        [e["contrast"] for e in envs],
        [e["label"] for e in envs],
    )

    class_summary={}
    for cls in (
        "low_only_step0",
        "high_only_step0",
        "both_step0",
        "not_step0_discordant",
    ):
        vals=np.asarray(
            [e["contrast"] for e in envs if e["class"]==cls],
            dtype=float,
        )
        class_summary[cls]={
            "n":len(vals),
            "median":float(np.median(vals)) if len(vals) else None,
            "mean":float(np.mean(vals)) if len(vals) else None,
            "positive_fraction":float(np.mean(vals>0)) if len(vals) else None,
        }

    limiting={
        "low_cross_owner":sum(
            e["low_limiting_boundary"]=="cross_owner" for e in envs
        ),
        "low_prominence":sum(
            e["low_limiting_boundary"]=="prominence" for e in envs
        ),
        "high_cross_owner":sum(
            e["high_limiting_boundary"]=="cross_owner" for e in envs
        ),
        "high_prominence":sum(
            e["high_limiting_boundary"]=="prominence" for e in envs
        ),
    }

    result={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "formal_ei_basin013_verdict":"SUPPORT_UNCHANGED",
        "states":len(states),
        "environment_count":len(envs),
        "state_level_associations":{
            "mean_stability_contrast":_bootstrap_rho(states,"mean_contrast",13013015),
            "median_stability_contrast":_bootstrap_rho(states,"median_contrast",13013016),
            "positive_fraction":_bootstrap_rho(states,"positive_fraction",13013017),
        },
        "step0_discordant_count":len(discord),
        "low_only_step0_count":len(low),
        "high_only_step0_count":len(high),
        "zero_threshold_direction_accuracy":correct/len(discord),
        "zero_threshold_correct":correct,
        "zero_threshold_ties":ties,
        "auc_low_only_vs_high_only":auc,
        "all_environment_spearman":{
            "rho":float(all_corr.statistic),
            "p_two_sided_descriptive":float(all_corr.pvalue),
        },
        "class_summary":class_summary,
        "limiting_boundary_counts":limiting,
        "states_rows":states,
    }

    print(json.dumps({
        key:value for key,value in result.items()
        if key!="states_rows"
    },indent=2,sort_keys=True))

    Path(
        "runs/ei-basin013-slow-geometry-heldout-v1/"
        "exact_decision_stability_coordinate_v1.json"
    ).write_text(
        json.dumps(result,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
