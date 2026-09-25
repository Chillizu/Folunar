#!/usr/bin/env python3
"""Development-only targeted slow-geometry intervention feasibility.

Fixed rotation angle = 15 degrees. For each spent natural dormant state,
enumerate frozen canonical basis axes, construct invariant-preserving slow-pair
rotations, and choose the owner-preserving bracketing axis with largest
pre-outcome q50 contrast.

No future outcome is read.
"""

from __future__ import annotations

import json
import math
import statistics
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import ei_basin012_postwash_causal as e12
import ei_basin009_incremental_validity as e9

ROWS=Path("runs/ei-basin012-postwash-causal-heldout-v1/rows.jsonl")
ANGLE_DEG=15.0
THETA=math.radians(ANGLE_DEG)
TOL=1e-12


def _q50(fast,s_old,s_new,life):
    basis,_,_=e9.e6.observability._canonical_basis(life)
    finite=[]
    for vector in basis:
        for sign in (+1,-1):
            rho=e9.e6.observability._first_ray_exposure(
                fast,s_old,s_new,sign*vector,life
            )
            if math.isfinite(rho):
                finite.append(float(rho))
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite),.5))


def _axis_rotation_geometry(m,d,axis_vector):
    mnorm=float(np.linalg.norm(m))
    mhat=m/mnorm if mnorm>TOL else None

    if mhat is None:
        d_parallel=np.zeros_like(d)
        d_perp=d.copy()
    else:
        d_parallel=float(d@mhat)*mhat
        d_perp=d-d_parallel

    pnorm=float(np.linalg.norm(d_perp))
    if pnorm<=TOL:
        return None
    phat=d_perp/pnorm

    residual=np.asarray(axis_vector,dtype=float).copy()
    if mhat is not None:
        residual-=float(residual@mhat)*mhat
    residual-=float(residual@phat)*phat
    rnorm=float(np.linalg.norm(residual))
    if rnorm<=1e-10:
        return None

    return {
        "d_parallel":d_parallel,
        "d_perp":d_perp,
        "d_perp_norm":pnorm,
        "u":residual/rnorm,
        "transverse_residual_norm":rnorm,
    }


def _rotate(s_old,s_new,geom,sign):
    m=.5*(s_old+s_new)
    rotated_perp=(
        math.cos(THETA)*geom["d_perp"]
        +sign*math.sin(THETA)*geom["d_perp_norm"]*geom["u"]
    )
    d_new=geom["d_parallel"]+rotated_perp
    return m-.5*d_new,m+.5*d_new


def _run(item):
    root,block=item
    state,failure=e12._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))
    obs=e12.e9._observability(root,state)
    if not obs["primary_eligible"]:
        raise AssertionError((root,"unexpected ineligible"))

    life=state["life"]
    fast=state["selected"]["fast_mid"].copy()
    s_old=state["old"].s.copy()
    s_new=state["new"].s.copy()
    owner0=e9.e6.observability._decision_pair(
        fast,s_old,s_new,life
    )
    if owner0[0]!=owner0[1]:
        raise AssertionError("baseline not dormant")

    q0=float(obs["primary_X_q50"])
    m=.5*(s_old+s_new)
    d=s_new-s_old
    basis,_,_=e9.e6.observability._canonical_basis(life)

    candidates=[]
    invariant_max=0.0

    for axis,vector in enumerate(basis):
        geom=_axis_rotation_geometry(m,d,vector)
        if geom is None:
            continue

        sp_old,sp_new=_rotate(s_old,s_new,geom,+1)
        sm_old,sm_new=_rotate(s_old,s_new,geom,-1)

        checks=[]
        for a,b in ((sp_old,sp_new),(sm_old,sm_new)):
            checks.extend([
                float(np.linalg.norm(.5*(a+b)-m)),
                abs(float(np.linalg.norm(b-a))-float(np.linalg.norm(d))),
                abs(float(np.linalg.norm(a))-float(np.linalg.norm(s_old))),
                abs(float(np.linalg.norm(b))-float(np.linalg.norm(s_new))),
            ])
        invariant_max=max(invariant_max,max(checks))

        op=e9.e6.observability._decision_pair(
            fast,sp_old,sp_new,life
        )
        om=e9.e6.observability._decision_pair(
            fast,sm_old,sm_new,life
        )
        if op!=owner0 or om!=owner0:
            continue

        qp=_q50(fast,sp_old,sp_new,life)
        qm=_q50(fast,sm_old,sm_new,life)
        if not (math.isfinite(qp) and math.isfinite(qm)):
            continue

        lo=min(qp,qm); hi=max(qp,qm)
        if not (lo<q0<hi):
            continue

        rel=(hi-lo)/q0 if q0>TOL else math.inf
        candidates.append({
            "axis":axis,
            "q_plus":qp,
            "q_minus":qm,
            "q_low":lo,
            "q_high":hi,
            "relative_gap":rel,
            "transverse_residual_norm":geom[
                "transverse_residual_norm"
            ],
        })

    if not candidates:
        return {
            "root":root,
            "block":block,
            "eligible":False,
            "reason":"no_owner_preserving_bracketing_axis",
            "q0":q0,
            "invariant_max_error":invariant_max,
        }

    chosen=max(
        candidates,
        key=lambda row:(row["relative_gap"],-row["axis"]),
    )
    return {
        "root":root,
        "block":block,
        "eligible":True,
        "q0":q0,
        "candidate_axis_count":len(candidates),
        "chosen":chosen,
        "invariant_max_error":invariant_max,
    }


def main():
    raw=[
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    items=[
        (row["root"],row["block"])
        for row in raw
        if row.get("natural_state_found")
        and row.get("natural_state") is not None
        and row["natural_state"].get("primary_eligible")
    ]

    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_run,items)

    eligible=[r for r in rows if r["eligible"]]
    gap05=[
        r for r in eligible
        if r["chosen"]["relative_gap"]>=.05
    ]
    gap10=[
        r for r in eligible
        if r["chosen"]["relative_gap"]>=.10
    ]
    gap20=[
        r for r in eligible
        if r["chosen"]["relative_gap"]>=.20
    ]

    print("states",len(rows))
    print("owner_preserving_bracketing_axis",len(eligible))
    print("gap05",len(gap05),"blocks",{
        b:sum(r["block"]==b for r in gap05)
        for b in range(4)
    })
    print("gap10",len(gap10),"blocks",{
        b:sum(r["block"]==b for r in gap10)
        for b in range(4)
    })
    print("gap20",len(gap20),"blocks",{
        b:sum(r["block"]==b for r in gap20)
        for b in range(4)
    })
    if eligible:
        gaps=[r["chosen"]["relative_gap"] for r in eligible]
        axes=[r["candidate_axis_count"] for r in eligible]
        print(
            "best_gap q10/median/q90/max",
            float(np.quantile(gaps,.10)),
            statistics.median(gaps),
            float(np.quantile(gaps,.90)),
            max(gaps),
        )
        print(
            "candidate_axis_count min/median/max",
            min(axes),statistics.median(axes),max(axes),
        )
    print(
        "max_invariant_error",
        max(r["invariant_max_error"] for r in rows),
    )

    Path("runs/ei-basin012-postwash-causal-heldout-v1/slow_geometry_targeted_feasibility.json").write_text(
        json.dumps(rows,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
