#!/usr/bin/env python3
"""Environment-level step-0 boundary-coordinate diagnostic for EI-BASIN-013.

Uses only spent EI-BASIN-013 states. Formal SUPPORT verdict remains unchanged.

For each matched future environment:
- compute signed baseline-owner boundary distance in low/high arms after the
  first shared wash and before the first decision;
- define C = B_high - B_low;
- compare sign(C) with which arm uniquely re-expresses at step 0.

C > 0 predicts low-only step-0 divergence.
C < 0 predicts high-only step-0 divergence.
"""

from __future__ import annotations

import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu, spearmanr

import ei_basin013_slow_geometry_causal as e13
import ei_basin013_wash_robust_boundary_decomposition as prior
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

ROWS=Path("runs/ei-basin013-slow-geometry-heldout-v1/rows.jsonl")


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
    out=[]

    for env in range(e13.FUTURE_ENVIRONMENTS):
        seed=e13._future_seed(root,env,0)
        vectors=_cached_wash_vectors(seed)

        distances={}
        for arm in ("low","high"):
            old,new=prior._restore_arm(intervention,arm)
            for branch in (old,new):
                before=branch.s.copy()
                _cached_wash(branch,vectors,seed)
                if not np.array_equal(branch.s,before):
                    raise AssertionError("wash changed slow state")
            distances[arm]=min(
                prior._signed_owner_boundary_distance(old,life,owner0),
                prior._signed_owner_boundary_distance(new,life,owner0),
            )

        low_roll=primary["low_rollouts"][env]
        high_roll=primary["high_rollouts"][env]
        low_step0=(
            low_roll["reexpressed"]
            and low_roll["first_divergence_step"]==0
        )
        high_step0=(
            high_roll["reexpressed"]
            and high_roll["first_divergence_step"]==0
        )

        if low_step0 and not high_step0:
            label=1
            cls="low_only_step0"
        elif high_step0 and not low_step0:
            label=-1
            cls="high_only_step0"
        elif low_step0 and high_step0:
            label=0
            cls="both_step0"
        else:
            label=0
            cls="not_step0_discordant"

        out.append({
            "root":root,
            "block":row["block"],
            "environment":env,
            "boundary_low":distances["low"],
            "boundary_high":distances["high"],
            "contrast":distances["high"]-distances["low"],
            "label":label,
            "class":cls,
        })
    return out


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
        nested=pool.map(_run,primary)
    rows=[x for group in nested for x in group]

    discord=[r for r in rows if r["label"]!=0]
    low=[r["contrast"] for r in discord if r["label"]==1]
    high=[r["contrast"] for r in discord if r["label"]==-1]

    correct=sum(
        (r["contrast"]>0 and r["label"]==1)
        or (r["contrast"]<0 and r["label"]==-1)
        for r in discord
    )
    ties=sum(r["contrast"]==0 for r in discord)

    # AUC for contrast ranking low-only (+) above high-only (-).
    u=mannwhitneyu(low,high,alternative="two-sided").statistic
    auc=float(u/(len(low)*len(high)))

    # Across all environments, use +1/-1/0 discordance target descriptively.
    corr=spearmanr(
        [r["contrast"] for r in rows],
        [r["label"] for r in rows],
    )

    class_summary={}
    for cls in (
        "low_only_step0",
        "high_only_step0",
        "both_step0",
        "not_step0_discordant",
    ):
        vals=np.asarray(
            [r["contrast"] for r in rows if r["class"]==cls],
            dtype=float,
        )
        class_summary[cls]={
            "n":len(vals),
            "median":float(np.median(vals)) if len(vals) else None,
            "mean":float(np.mean(vals)) if len(vals) else None,
            "positive_fraction":float(np.mean(vals>0)) if len(vals) else None,
        }

    # Fixed zero-threshold confusion table on the discordant cases.
    confusion={
        "true_low_pred_low":sum(r["label"]==1 and r["contrast"]>0 for r in discord),
        "true_low_pred_high":sum(r["label"]==1 and r["contrast"]<0 for r in discord),
        "true_high_pred_high":sum(r["label"]==-1 and r["contrast"]<0 for r in discord),
        "true_high_pred_low":sum(r["label"]==-1 and r["contrast"]>0 for r in discord),
        "ties":ties,
    }

    result={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "formal_ei_basin013_verdict":"SUPPORT_UNCHANGED",
        "environment_count":len(rows),
        "step0_discordant_count":len(discord),
        "low_only_step0_count":len(low),
        "high_only_step0_count":len(high),
        "zero_threshold_direction_accuracy":correct/len(discord),
        "zero_threshold_correct":correct,
        "zero_threshold_ties":ties,
        "auc_low_only_vs_high_only":auc,
        "all_environment_spearman_contrast_vs_signed_step0_discordance":{
            "rho":float(corr.statistic),
            "p_two_sided_descriptive":float(corr.pvalue),
        },
        "confusion":confusion,
        "class_summary":class_summary,
        "rows":rows,
    }

    print(json.dumps({
        key:value for key,value in result.items()
        if key!="rows"
    },indent=2,sort_keys=True))

    Path(
        "runs/ei-basin013-slow-geometry-heldout-v1/"
        "step0_boundary_coordinate_v1.json"
    ).write_text(
        json.dumps(result,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
