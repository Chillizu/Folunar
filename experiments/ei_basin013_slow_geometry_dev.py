#!/usr/bin/env python3
"""Development-only slow-pair geometry intervention feasibility audit.

Uses spent EI-BASIN-012 natural dormant states. No future outcome is read.

The intervention preserves:
- slow midpoint exactly;
- slow-pair separation norm exactly;
- each branch slow-state norm exactly (up to numerical precision).

It changes only the orientation of the slow-pair difference inside the
subspace orthogonal to the slow midpoint.
"""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

import numpy as np

import ei_basin012_postwash_causal as e12
import ei_basin009_incremental_validity as e9

ROWS=Path("runs/ei-basin012-postwash-causal-heldout-v1/rows.jsonl")
ANGLES_DEG=(5.0,10.0,15.0,20.0,30.0)
TOL=1e-12


def _transverse_direction(m,d,life):
    basis,_,_=e9.e6.observability._canonical_basis(life)

    mnorm=float(np.linalg.norm(m))
    mhat=(m/mnorm) if mnorm>TOL else None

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

    candidates=[]
    for axis,e in enumerate(basis):
        residual=np.asarray(e,dtype=float).copy()
        if mhat is not None:
            residual-=float(residual@mhat)*mhat
        residual-=float(residual@phat)*phat
        norm=float(np.linalg.norm(residual))
        candidates.append((norm,axis,residual))

    norm,axis,residual=max(
        candidates,
        key=lambda row:(row[0],-row[1]),
    )
    if norm<=1e-10:
        return None

    u=residual/norm
    return {
        "axis":axis,
        "u":u,
        "mhat":mhat,
        "d_parallel":d_parallel,
        "d_perp":d_perp,
        "d_perp_norm":pnorm,
        "transverse_residual_norm":norm,
    }


def _rotate_pair(s_old,s_new,life,theta_rad,sign):
    m=0.5*(s_old+s_new)
    d=s_new-s_old
    geom=_transverse_direction(m,d,life)
    if geom is None:
        return None

    d_perp=geom["d_perp"]
    pnorm=geom["d_perp_norm"]
    u=geom["u"]
    rotated_perp=(
        math.cos(theta_rad)*d_perp
        + sign*math.sin(theta_rad)*pnorm*u
    )
    d_new=geom["d_parallel"]+rotated_perp

    out_old=m-0.5*d_new
    out_new=m+0.5*d_new

    return out_old,out_new,{
        "axis":geom["axis"],
        "transverse_residual_norm":geom["transverse_residual_norm"],
        "midpoint_error":float(np.linalg.norm(
            0.5*(out_old+out_new)-m
        )),
        "separation_error":abs(
            float(np.linalg.norm(out_new-out_old))
            - float(np.linalg.norm(d))
        ),
        "old_norm_error":abs(
            float(np.linalg.norm(out_old))
            - float(np.linalg.norm(s_old))
        ),
        "new_norm_error":abs(
            float(np.linalg.norm(out_new))
            - float(np.linalg.norm(s_new))
        ),
    }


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
    return float(np.quantile(np.asarray(finite),0.5))


def _reconstruct(root):
    state,failure=e12._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))
    obs=e12.e9._observability(root,state)
    if not obs["primary_eligible"]:
        raise AssertionError((root,"unexpected ineligible spent natural state"))
    return state,obs


def main():
    raw=[
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    roots_blocks=[
        (row["root"],row["block"])
        for row in raw
        if row.get("natural_state_found")
        and row.get("natural_state") is not None
        and row["natural_state"].get("primary_eligible")
    ]

    summaries={angle:[] for angle in ANGLES_DEG}
    max_errors={
        "midpoint":0.0,
        "separation":0.0,
        "old_norm":0.0,
        "new_norm":0.0,
    }
    transverse_fail=0

    for n,(root,block) in enumerate(roots_blocks,1):
        state,obs=_reconstruct(root)
        life=state["life"]
        selected=state["selected"]
        fast=selected["fast_mid"].copy()
        s_old=state["old"].s.copy()
        s_new=state["new"].s.copy()

        owner0=e9.e6.observability._decision_pair(
            fast,s_old,s_new,life
        )
        if owner0[0]!=owner0[1]:
            raise AssertionError("baseline natural state not dormant")

        q0=float(obs["primary_X_q50"])
        base_geom=_transverse_direction(
            0.5*(s_old+s_new),s_new-s_old,life
        )
        if base_geom is None:
            transverse_fail+=1
            for angle in ANGLES_DEG:
                summaries[angle].append({
                    "root":root,
                    "block":block,
                    "feasible":False,
                    "reason":"no_transverse_direction",
                })
            continue

        for angle in ANGLES_DEG:
            theta=math.radians(angle)
            plus=_rotate_pair(s_old,s_new,life,theta,+1)
            minus=_rotate_pair(s_old,s_new,life,theta,-1)
            if plus is None or minus is None:
                summaries[angle].append({
                    "root":root,
                    "block":block,
                    "feasible":False,
                    "reason":"rotation_failed",
                })
                continue

            sp_old,sp_new,gp=plus
            sm_old,sm_new,gm=minus
            for g in (gp,gm):
                max_errors["midpoint"]=max(max_errors["midpoint"],g["midpoint_error"])
                max_errors["separation"]=max(max_errors["separation"],g["separation_error"])
                max_errors["old_norm"]=max(max_errors["old_norm"],g["old_norm_error"])
                max_errors["new_norm"]=max(max_errors["new_norm"],g["new_norm_error"])

            owner_plus=e9.e6.observability._decision_pair(
                fast,sp_old,sp_new,life
            )
            owner_minus=e9.e6.observability._decision_pair(
                fast,sm_old,sm_new,life
            )
            if owner_plus!=owner0 or owner_minus!=owner0:
                summaries[angle].append({
                    "root":root,
                    "block":block,
                    "feasible":False,
                    "reason":"owner_changed",
                })
                continue

            q_plus=_q50(fast,sp_old,sp_new,life)
            q_minus=_q50(fast,sm_old,sm_new,life)
            if not (math.isfinite(q_plus) and math.isfinite(q_minus)):
                summaries[angle].append({
                    "root":root,
                    "block":block,
                    "feasible":False,
                    "reason":"q50_nonfinite",
                })
                continue

            q_low=min(q_plus,q_minus)
            q_high=max(q_plus,q_minus)
            rel=(q_high-q_low)/q0 if q0>TOL else math.inf
            summaries[angle].append({
                "root":root,
                "block":block,
                "feasible":True,
                "q0":q0,
                "q_plus":q_plus,
                "q_minus":q_minus,
                "q_low":q_low,
                "q_high":q_high,
                "relative_gap":rel,
                "brackets":q_low<q0<q_high,
                "axis":base_geom["axis"],
                "transverse_residual_norm":base_geom[
                    "transverse_residual_norm"
                ],
            })

        if n%20==0:
            print("processed",n,"/",len(roots_blocks),flush=True)

    print("states",len(roots_blocks),"transverse_fail",transverse_fail)
    print("max_invariant_errors",max_errors)

    for angle in ANGLES_DEG:
        rows=summaries[angle]
        feas=[r for r in rows if r.get("feasible")]
        bracket=[r for r in feas if r["brackets"]]
        gap05=[r for r in bracket if r["relative_gap"]>=0.05]
        gap10=[r for r in bracket if r["relative_gap"]>=0.10]
        block05={
            b:sum(r["block"]==b for r in gap05)
            for b in range(4)
        }
        rel=[r["relative_gap"] for r in feas]
        print("angle",angle)
        print(" feasible",len(feas),"/",len(rows))
        print(" bracket",len(bracket),"gap05",len(gap05),"gap10",len(gap10))
        print(" gap05_blocks",block05)
        if rel:
            print(
                " rel_gap q10/median/q90",
                float(np.quantile(rel,.10)),
                statistics.median(rel),
                float(np.quantile(rel,.90)),
            )


if __name__=="__main__":
    main()
