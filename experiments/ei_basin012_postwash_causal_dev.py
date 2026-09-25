#!/usr/bin/env python3
"""Development-only post-wash decision-time causal feasibility audit.

Uses spent EI-BASIN-011 causal states. Does not inspect future outcomes.
"""

from __future__ import annotations

import collections
import json
import math
from multiprocessing import get_context
from pathlib import Path
import statistics

import numpy as np

import ei_basin011_causal_geometry as e11
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors

ROWS=Path("runs/ei-basin011-causal-geometry-heldout-v1/rows.jsonl")
ALPHA=0.25
MIN_RELATIVE_Q50_GAP=0.05


def _postwash_context(root:int,environment:int,state):
    selected=state["selected"]
    old=IntrinsicOperatorConsolidation.restore(selected["old_payload"])
    new=IntrinsicOperatorConsolidation.restore(selected["new_payload"])
    old.f=selected["fast_mid"].copy()
    new.f=selected["fast_mid"].copy()

    seed=e11._future_seed(root,environment,0)
    vectors=_cached_wash_vectors(seed)
    for branch in (old,new):
        before=branch.s.copy()
        _cached_wash(branch,vectors,seed)
        if not np.array_equal(branch.s,before):
            raise AssertionError("postwash feasibility wash changed slow state")

    if not np.array_equal(old.f,new.f):
        raise AssertionError("shared wash did not produce shared fast context")

    return old,new,old.f.copy()


def _construct_postwash_intervention(root:int,environment:int,state):
    life=state["life"]
    old,new,fast0=_postwash_context(root,environment,state)
    owner0=e11.e9.e6.observability._decision_pair(
        fast0,old.s,new.s,life
    )
    if owner0[0]!=owner0[1]:
        return None,{"reason":"postwash_baseline_reexpressed"}

    rows=e11._canonical_ray_rows(fast0,old.s,new.s,life)
    q0=e11._q50_from_rows(rows)
    if not (math.isfinite(q0) and q0>1e-12):
        return None,{"reason":"postwash_q50_invalid"}

    finite=[row for row in rows if math.isfinite(row["rho"])]
    chosen=min(
        finite,
        key=lambda row:(
            abs(row["rho"]-q0),
            row["axis"],
            0 if row["sign"]==+1 else 1,
        ),
    )
    direction=np.asarray(chosen["direction"],dtype=float)
    delta=ALPHA*q0
    plus=fast0+delta*direction
    minus=fast0-delta*direction

    owner_plus=e11.e9.e6.observability._decision_pair(
        plus,old.s,new.s,life
    )
    owner_minus=e11.e9.e6.observability._decision_pair(
        minus,old.s,new.s,life
    )
    if owner_plus!=owner0 or owner_minus!=owner0:
        return None,{"reason":"postwash_intervention_owner_changed"}

    q_plus=e11._q50_at(plus,old.s,new.s,life)
    q_minus=e11._q50_at(minus,old.s,new.s,life)
    if not (math.isfinite(q_plus) and math.isfinite(q_minus)):
        return None,{"reason":"postwash_intervention_q50_nonfinite"}

    q_low=min(q_plus,q_minus)
    q_high=max(q_plus,q_minus)
    if not (q_low<q0<q_high):
        return None,{"reason":"postwash_intervention_not_bracketing"}

    rel=(q_high-q_low)/q0
    if rel<MIN_RELATIVE_Q50_GAP:
        return None,{"reason":"postwash_intervention_gap_too_small"}

    return {
        "q0":q0,
        "q_low":q_low,
        "q_high":q_high,
        "relative_gap":rel,
        "owner0":owner0[0],
        "delta":delta,
    },None


def _run_root(root:int):
    state,failure=e11._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))
    obs=e11.e9._observability(root,state)
    if not obs["primary_eligible"]:
        raise AssertionError((root,"unexpected spent ineligible"))

    envs=[]
    for environment in range(e11.FUTURE_ENVIRONMENTS):
        intervention,failure=_construct_postwash_intervention(
            root,environment,state
        )
        envs.append({
            "environment":environment,
            "eligible":intervention is not None,
            "intervention":intervention,
            "failure":failure,
        })
    return {"root":root,"envs":envs}


def main():
    raw=[
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    roots=[
        row["root"]
        for row in raw
        if row.get("natural_state_found")
        and row.get("natural_state") is not None
        and row["natural_state"].get("primary_eligible")
    ]

    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_run_root,roots)

    eligible_counts=[]
    reasons=collections.Counter()
    gaps=[]
    eligible_envs=0
    total_envs=0
    for row in rows:
        n=0
        for env in row["envs"]:
            total_envs+=1
            if env["eligible"]:
                n+=1
                eligible_envs+=1
                gaps.append(env["intervention"]["relative_gap"])
            else:
                reasons[env["failure"]["reason"]]+=1
        eligible_counts.append(n)

    print("states",len(rows))
    print("environment_pairs",total_envs)
    print("eligible_environments",eligible_envs,"/",total_envs,eligible_envs/total_envs)
    print("failure_reasons",dict(reasons))
    print("eligible_per_state min/q10/q25/median/q75/q90/max",
          min(eligible_counts),
          float(np.quantile(eligible_counts,.10)),
          float(np.quantile(eligible_counts,.25)),
          statistics.median(eligible_counts),
          float(np.quantile(eligible_counts,.75)),
          float(np.quantile(eligible_counts,.90)),
          max(eligible_counts))
    for threshold in (4,6,8,10,12):
        print("states_ge",threshold,sum(n>=threshold for n in eligible_counts))
    print("relative_gap min/q10/median/q90/max",
          min(gaps),
          float(np.quantile(gaps,.10)),
          statistics.median(gaps),
          float(np.quantile(gaps,.90)),
          max(gaps))

    out={
        "states":len(rows),
        "environment_pairs":total_envs,
        "eligible_environments":eligible_envs,
        "eligible_fraction":eligible_envs/total_envs,
        "failure_reasons":dict(reasons),
        "eligible_per_state":eligible_counts,
        "relative_gap_summary":{
            "min":min(gaps),
            "q10":float(np.quantile(gaps,.10)),
            "median":statistics.median(gaps),
            "q90":float(np.quantile(gaps,.90)),
            "max":max(gaps),
        },
    }
    Path("runs/ei-basin011-causal-geometry-heldout-v1/postwash_causal_feasibility.json").write_text(
        json.dumps(out,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
