#!/usr/bin/env python3
"""Geometry-only EI-BASIN-014 calibration-bank development.

Uses spent EI-BASIN-013 natural dormant states. No future behavioral outcome is
read.

Bank A selects and labels a 15-degree invariant-preserving slow rotation using
only the owner-boundary reaction coordinate. Disjoint Bank B measures geometry
generalization of that frozen selection.
"""

from __future__ import annotations

import json
import math
import statistics
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import ei_basin013_slow_geometry_causal as e13
import ei_basin009_incremental_validity as e9
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_geom002 import _cached_wash, _cached_wash_vectors
from folunar.ei_bench001_v2 import _stable_hash_int

ROWS=Path("runs/ei-basin013-slow-geometry-heldout-v1/rows.jsonl")

CALIBRATION_A_NAMESPACE=2_463_844_588
CALIBRATION_B_NAMESPACE=2_554_113_669
CALIBRATION_CONTEXTS=16
ANGLE_DEG=15.0
THETA=math.radians(ANGLE_DEG)
TOL=1e-12
INVARIANT_TOL=1e-9


def _calibration_seed(root:int,bank:str,index:int)->int:
    namespace=(
        CALIBRATION_A_NAMESPACE
        if bank=="A"
        else CALIBRATION_B_NAMESPACE
    )
    return root+namespace+index*20


def _coords(life,handle):
    return np.asarray(
        life["coords"][life["owner"][handle]][handle],
        dtype=float,
    )


def _pair_boundary_distance(fast,s_old,s_new,life,owner0):
    handles=[record.object_handle for record in life["pool"]]
    coords={h:_coords(life,h) for h in handles}

    def branch(s):
        full=fast+s
        scores={h:float(full@coords[h]) for h in handles}
        owner_handles=[h for h in handles if life["owner"][h]==owner0]
        other_handles=[h for h in handles if life["owner"][h]!=owner0]
        ho=max(
            owner_handles,
            key=lambda h:(scores[h],-_stable_hash_int(h)),
        )
        hx=max(
            other_handles,
            key=lambda h:(scores[h],-_stable_hash_int(h)),
        )
        gap=scores[ho]-scores[hx]
        normal=coords[ho]-coords[hx]
        norm=float(np.linalg.norm(normal))
        return gap/norm if norm>1e-18 else math.nan

    return min(branch(s_old),branch(s_new))


def _rotation_geometry(m,d,axis_vector):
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
    }


def _rotated_targets(s_old,s_new,geom,sign):
    m=.5*(s_old+s_new)
    rp=(
        math.cos(THETA)*geom["d_perp"]
        +sign*math.sin(THETA)*geom["d_perp_norm"]*geom["u"]
    )
    d_new=geom["d_parallel"]+rp
    return m-.5*d_new,m+.5*d_new


def _max_invariant_error(s_old,s_new,t_old,t_new):
    m=.5*(s_old+s_new)
    d=s_new-s_old
    return max(
        float(np.linalg.norm(.5*(t_old+t_new)-m)),
        abs(float(np.linalg.norm(t_new-t_old))-float(np.linalg.norm(d))),
        abs(float(np.linalg.norm(t_old))-float(np.linalg.norm(s_old))),
        abs(float(np.linalg.norm(t_new))-float(np.linalg.norm(s_new))),
    )


def _postwash_fast_contexts(state,root,bank):
    fast0=state["selected"]["fast_mid"].copy()
    base=IntrinsicOperatorConsolidation.restore(
        state["old"].serialize()
    )
    base.f=fast0.copy()

    out=[]
    for index in range(CALIBRATION_CONTEXTS):
        seed=_calibration_seed(root,bank,index)
        branch=IntrinsicOperatorConsolidation.restore(base.serialize())
        before_s=branch.s.copy()
        _cached_wash(branch,_cached_wash_vectors(seed),seed)
        if not np.array_equal(branch.s,before_s):
            raise AssertionError("calibration wash changed slow state")
        out.append(branch.f.copy())
    return out


def _evaluate_rotation(fasts,s_plus_old,s_plus_new,s_minus_old,s_minus_new,life,owner0):
    plus=[]
    minus=[]
    for fast in fasts:
        plus.append(
            _pair_boundary_distance(
                fast,s_plus_old,s_plus_new,life,owner0
            )
        )
        minus.append(
            _pair_boundary_distance(
                fast,s_minus_old,s_minus_new,life,owner0
            )
        )
    return np.asarray(plus),np.asarray(minus)


def _run(item):
    root,block=item
    state,failure=e13._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    obs=e13.e9._observability(root,state)
    if not obs["primary_eligible"]:
        raise AssertionError((root,"unexpected ineligible spent state"))

    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    s_old=state["old"].s.copy()
    s_new=state["new"].s.copy()
    owner0=e9.e6.observability._decision_pair(
        fast0,s_old,s_new,life
    )
    if owner0[0]!=owner0[1]:
        raise AssertionError("baseline state not dormant")
    owner0=owner0[0]

    fasts_a=_postwash_fast_contexts(state,root,"A")
    fasts_b=_postwash_fast_contexts(state,root,"B")

    m=.5*(s_old+s_new)
    d=s_new-s_old
    basis,_,_=e9.e6.observability._canonical_basis(life)

    candidates=[]
    max_error=0.0

    for axis,vector in enumerate(basis):
        geom=_rotation_geometry(m,d,vector)
        if geom is None:
            continue

        po,pn=_rotated_targets(s_old,s_new,geom,+1)
        mo,mn=_rotated_targets(s_old,s_new,geom,-1)

        err=max(
            _max_invariant_error(s_old,s_new,po,pn),
            _max_invariant_error(s_old,s_new,mo,mn),
        )
        max_error=max(max_error,err)
        if err>INVARIANT_TOL:
            continue

        owner_plus=e9.e6.observability._decision_pair(
            fast0,po,pn,life
        )
        owner_minus=e9.e6.observability._decision_pair(
            fast0,mo,mn,life
        )
        if owner_plus!=(owner0,owner0) or owner_minus!=(owner0,owner0):
            continue

        plus_a,minus_a=_evaluate_rotation(
            fasts_a,po,pn,mo,mn,life,owner0
        )
        mean_plus=float(np.mean(plus_a))
        mean_minus=float(np.mean(minus_a))

        if mean_plus<=mean_minus:
            risk_sign="plus"
            risk_a=plus_a
            safe_a=minus_a
        else:
            risk_sign="minus"
            risk_a=minus_a
            safe_a=plus_a

        contrast_a=safe_a-risk_a
        candidates.append({
            "axis":axis,
            "risk_sign":risk_sign,
            "mean_contrast_a":float(np.mean(contrast_a)),
            "median_contrast_a":float(np.median(contrast_a)),
            "positive_fraction_a":float(np.mean(contrast_a>0.0)),
            "po":po,"pn":pn,"mo":mo,"mn":mn,
        })

    if not candidates:
        return {
            "root":root,
            "block":block,
            "eligible":False,
            "reason":"no_owner_preserving_rotation",
            "max_invariant_error":max_error,
        }

    chosen=max(
        candidates,
        key=lambda r:(r["mean_contrast_a"],-r["axis"]),
    )

    plus_b,minus_b=_evaluate_rotation(
        fasts_b,
        chosen["po"],chosen["pn"],
        chosen["mo"],chosen["mn"],
        life,owner0,
    )
    if chosen["risk_sign"]=="plus":
        risk_b=plus_b
        safe_b=minus_b
        risk_old,risk_new=chosen["po"],chosen["pn"]
        safe_old,safe_new=chosen["mo"],chosen["mn"]
    else:
        risk_b=minus_b
        safe_b=plus_b
        risk_old,risk_new=chosen["mo"],chosen["mn"]
        safe_old,safe_new=chosen["po"],chosen["pn"]
    contrast_b=safe_b-risk_b

    q0=float(obs["primary_X_q50"])
    q_risk=e13._q50(fast0,risk_old,risk_new,life)
    q_safe=e13._q50(fast0,safe_old,safe_new,life)

    return {
        "root":root,
        "block":block,
        "eligible":True,
        "candidate_axis_count":len(candidates),
        "chosen_axis":chosen["axis"],
        "risk_sign":chosen["risk_sign"],
        "mean_contrast_a":chosen["mean_contrast_a"],
        "median_contrast_a":chosen["median_contrast_a"],
        "positive_fraction_a":chosen["positive_fraction_a"],
        "mean_contrast_b":float(np.mean(contrast_b)),
        "median_contrast_b":float(np.median(contrast_b)),
        "positive_fraction_b":float(np.mean(contrast_b>0.0)),
        "bank_b_mean_positive":bool(np.mean(contrast_b)>0.0),
        "baseline_q0":q0,
        "q_risk":q_risk,
        "q_safe":q_safe,
        "risk_is_lower_q50":bool(q_risk<q_safe),
        "q50_signed_safe_minus_risk":q_safe-q_risk,
        "max_invariant_error":max_error,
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
    print("states",len(rows),"eligible",len(eligible))
    print("max_invariant_error",max(r["max_invariant_error"] for r in rows))

    a=np.asarray([r["mean_contrast_a"] for r in eligible])
    b=np.asarray([r["mean_contrast_b"] for r in eligible])
    pfa=np.asarray([r["positive_fraction_a"] for r in eligible])
    pfb=np.asarray([r["positive_fraction_b"] for r in eligible])

    print(
        "A mean contrast q10/median/q90",
        float(np.quantile(a,.10)),float(np.median(a)),float(np.quantile(a,.90))
    )
    print(
        "B mean contrast q10/median/q90",
        float(np.quantile(b,.10)),float(np.median(b)),float(np.quantile(b,.90))
    )
    print("B mean positive",int(np.sum(b>0)),"/",len(b))
    print(
        "A positive_fraction median/q10",
        float(np.median(pfa)),float(np.quantile(pfa,.10))
    )
    print(
        "B positive_fraction median/q10",
        float(np.median(pfb)),float(np.quantile(pfb,.10))
    )
    print("corr A-B mean contrast",float(np.corrcoef(a,b)[0,1]))
    print(
        "risk_is_lower_q50",
        sum(r["risk_is_lower_q50"] for r in eligible),
        "/",
        len(eligible),
    )
    selected03=[r for r in eligible if r["mean_contrast_a"]>=.03]
    print(
        "gate03 risk_is_lower_q50",
        sum(r["risk_is_lower_q50"] for r in selected03),
        "/",
        len(selected03),
        "q50_safe_minus_risk median",
        float(np.median([r["q50_signed_safe_minus_risk"] for r in selected03])),
    )

    for frac in (.50,.625,.75,.875):
        selected=[
            r for r in eligible
            if r["positive_fraction_a"]>=frac
        ]
        print(
            "gate_A_posfrac",frac,
            "n",len(selected),
            "blocks",{k:sum(r["block"]==k for r in selected) for k in range(4)},
            "B_mean_positive",sum(r["mean_contrast_b"]>0 for r in selected),
            "B_posfrac_median",(
                float(np.median([r["positive_fraction_b"] for r in selected]))
                if selected else None
            ),
            "B_mean_median",(
                float(np.median([r["mean_contrast_b"] for r in selected]))
                if selected else None
            ),
        )

    # Fixed absolute A-contrast thresholds for geometry-only development.
    for threshold in (.005,.010,.020,.030,.050):
        selected=[
            r for r in eligible
            if r["mean_contrast_a"]>=threshold
        ]
        print(
            "gate_A_mean",threshold,
            "n",len(selected),
            "blocks",{k:sum(r["block"]==k for r in selected) for k in range(4)},
            "B_mean_positive",sum(r["mean_contrast_b"]>0 for r in selected),
            "B_mean_median",(
                float(np.median([r["mean_contrast_b"] for r in selected]))
                if selected else None
            ),
        )

    Path(
        "runs/ei-basin013-slow-geometry-heldout-v1/"
        "ei_basin014_calibration_bank_dev_v1.json"
    ).write_text(
        json.dumps(rows,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
