#!/usr/bin/env python3
"""Development-only q50-ray-anchored slow-geometry feasibility audit.

Uses spent EI-BASIN-012 natural dormant states. No future outcomes are read.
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
ANGLES_DEG=(5.0,10.0,15.0,20.0,30.0)
TOL=1e-12


def _canonical_rows(fast,s_old,s_new,life):
    basis,_,_=e9.e6.observability._canonical_basis(life)
    rows=[]
    for axis,vector in enumerate(basis):
        for sign in (+1,-1):
            rho=e9.e6.observability._first_ray_exposure(
                fast,s_old,s_new,sign*vector,life
            )
            rows.append({
                "axis":axis,
                "sign":sign,
                "direction":sign*np.asarray(vector,dtype=float),
                "rho":float(rho),
            })
    return rows


def _q50_from_rows(rows):
    finite=[r["rho"] for r in rows if math.isfinite(r["rho"])]
    if not finite:
        return math.inf
    return float(np.quantile(np.asarray(finite),.5))


def _q50(fast,s_old,s_new,life):
    return _q50_from_rows(_canonical_rows(fast,s_old,s_new,life))


def _rotation_geometry(m,d,anchor):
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

    residual=np.asarray(anchor,dtype=float).copy()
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


def _rotate(s_old,s_new,geom,theta,sign):
    m=.5*(s_old+s_new)
    rotated_perp=(
        math.cos(theta)*geom["d_perp"]
        +sign*math.sin(theta)*geom["d_perp_norm"]*geom["u"]
    )
    d_new=geom["d_parallel"]+rotated_perp
    out_old=m-.5*d_new
    out_new=m+.5*d_new
    return out_old,out_new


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

    rows=_canonical_rows(fast,s_old,s_new,life)
    q0=_q50_from_rows(rows)
    finite=[r for r in rows if math.isfinite(r["rho"])]
    anchor=min(
        finite,
        key=lambda r:(
            abs(r["rho"]-q0),
            r["axis"],
            0 if r["sign"]==+1 else 1,
        ),
    )

    m=.5*(s_old+s_new)
    d=s_new-s_old
    geom=_rotation_geometry(m,d,anchor["direction"])
    if geom is None:
        return {
            "root":root,
            "block":block,
            "anchor_axis":anchor["axis"],
            "anchor_sign":anchor["sign"],
            "q0":q0,
            "rotation_available":False,
            "angles":{},
        }

    max_errors={
        "midpoint":0.0,
        "separation":0.0,
        "old_norm":0.0,
        "new_norm":0.0,
    }
    angle_rows={}
    for angle in ANGLES_DEG:
        theta=math.radians(angle)
        sp_old,sp_new=_rotate(s_old,s_new,geom,theta,+1)
        sm_old,sm_new=_rotate(s_old,s_new,geom,theta,-1)

        for a,b in ((sp_old,sp_new),(sm_old,sm_new)):
            max_errors["midpoint"]=max(
                max_errors["midpoint"],
                float(np.linalg.norm(.5*(a+b)-m)),
            )
            max_errors["separation"]=max(
                max_errors["separation"],
                abs(float(np.linalg.norm(b-a))-float(np.linalg.norm(d))),
            )
            max_errors["old_norm"]=max(
                max_errors["old_norm"],
                abs(float(np.linalg.norm(a))-float(np.linalg.norm(s_old))),
            )
            max_errors["new_norm"]=max(
                max_errors["new_norm"],
                abs(float(np.linalg.norm(b))-float(np.linalg.norm(s_new))),
            )

        op=e9.e6.observability._decision_pair(
            fast,sp_old,sp_new,life
        )
        om=e9.e6.observability._decision_pair(
            fast,sm_old,sm_new,life
        )
        if op!=owner0 or om!=owner0:
            angle_rows[str(angle)]={
                "feasible":False,
                "reason":"owner_changed",
            }
            continue

        qp=_q50(fast,sp_old,sp_new,life)
        qm=_q50(fast,sm_old,sm_new,life)
        if not (math.isfinite(qp) and math.isfinite(qm)):
            angle_rows[str(angle)]={
                "feasible":False,
                "reason":"q50_nonfinite",
            }
            continue

        lo=min(qp,qm); hi=max(qp,qm)
        angle_rows[str(angle)]={
            "feasible":True,
            "q_plus":qp,
            "q_minus":qm,
            "q_low":lo,
            "q_high":hi,
            "brackets":lo<q0<hi,
            "relative_gap":(hi-lo)/q0 if q0>TOL else math.inf,
        }

    return {
        "root":root,
        "block":block,
        "anchor_axis":anchor["axis"],
        "anchor_sign":anchor["sign"],
        "anchor_rho":anchor["rho"],
        "q0":q0,
        "rotation_available":True,
        "transverse_residual_norm":geom["transverse_residual_norm"],
        "max_errors":max_errors,
        "angles":angle_rows,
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

    print("states",len(rows))
    print("rotation_available",sum(r["rotation_available"] for r in rows))
    errs={k:0.0 for k in ("midpoint","separation","old_norm","new_norm")}
    for row in rows:
        for k,v in row.get("max_errors",{}).items():
            errs[k]=max(errs[k],v)
    print("max_invariant_errors",errs)

    for angle in ANGLES_DEG:
        key=str(angle)
        valid=[
            r for r in rows
            if r["rotation_available"] and r["angles"].get(key,{}).get("feasible")
        ]
        bracket=[
            r for r in valid
            if r["angles"][key]["brackets"]
        ]
        gap05=[
            r for r in bracket
            if r["angles"][key]["relative_gap"]>=.05
        ]
        gap10=[
            r for r in bracket
            if r["angles"][key]["relative_gap"]>=.10
        ]
        blocks={
            b:sum(r["block"]==b for r in gap05)
            for b in range(4)
        }
        rel=[r["angles"][key]["relative_gap"] for r in valid]
        print("angle",angle)
        print(" feasible",len(valid),"/",len(rows))
        print(" bracket",len(bracket),"gap05",len(gap05),"gap10",len(gap10))
        print(" gap05_blocks",blocks)
        if rel:
            print(
                " rel_gap q10/median/q90",
                float(np.quantile(rel,.10)),
                statistics.median(rel),
                float(np.quantile(rel,.90)),
            )

    Path("runs/ei-basin012-postwash-causal-heldout-v1/slow_geometry_q50ray_feasibility.json").write_text(
        json.dumps(rows,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
