#!/usr/bin/env python3
"""Development-only calibration of prospective natural shared-future outcome."""

from __future__ import annotations

import collections
import hashlib
import statistics
from multiprocessing import get_context

import numpy as np

import ei_basin008_naturalistic_occurrence_dev as occ
import ei_basin007_exogenous_memory_transfer as e7
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

DISCOVERY_HORIZON=16
FUTURE_ENVIRONMENTS=16
FUTURE_HORIZONS=(4,8,12)
LABEL="EI-BASIN-008-naturalistic-outcome-dev-v1"


def _future_seed(root:int,env:int,step:int)->int:
    text=f"{LABEL}:{root}:{env}:{step}"
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],"big")%(2**31-1)


def _owner(state,life):
    decision=state.decide(life["pool"])
    return _owner_for_handle(life,decision.object_handle)


def _selected_candidate(root:int):
    choices=[]
    for pair_index in range(occ.PAIR_COUNT):
        payload,life,candidates=occ._pair_candidates(
            root,pair_index,DISCOVERY_HORIZON
        )
        if candidates:
            choices.append((candidates[0]["step"],pair_index,payload,life,candidates[0]))
    if not choices:
        return None
    _,pair_index,payload,life,candidate=min(choices,key=lambda x:(x[0],x[1]))
    return pair_index,payload,life,candidate


def _future_first_divergence(root:int,env:int,payload,life,candidate):
    old=IntrinsicOperatorConsolidation.restore(candidate["old"])
    new=IntrinsicOperatorConsolidation.restore(candidate["new"])
    old.f=candidate["fast_mid"].copy()
    new.f=candidate["fast_mid"].copy()

    # Candidate definition requires same exact decision under shared midpoint.
    if _owner(old,life)!=_owner(new,life):
        raise AssertionError("selected candidate is not dormant at baseline")

    for step in range(max(FUTURE_HORIZONS)):
        seed=_future_seed(root,env,step)
        vectors=_cached_wash_vectors(seed)
        for state in (old,new):
            before=state.s.copy()
            _cached_wash(state,vectors,seed)
            if not np.array_equal(state.s,before):
                raise AssertionError("future wash changed slow state")

        old_owner=_owner(old,life)
        new_owner=_owner(new,life)
        if old_owner!=new_owner:
            return step

        if old_owner is not None:
            _cached_chapter(
                old,life["worlds"][old_owner],life["coords"][old_owner],quiet=True
            )
        if new_owner is not None:
            _cached_chapter(
                new,life["worlds"][new_owner],life["coords"][new_owner],quiet=True
            )

    return None


def _run(job):
    block,index=job
    root=e7.BLOCK_BASES[block]+1000*index
    selected=_selected_candidate(root)
    if selected is None:
        return {"root":root,"block":block,"found":False}

    pair_index,payload,life,candidate=selected
    first=[
        _future_first_divergence(root,env,payload,life,candidate)
        for env in range(FUTURE_ENVIRONMENTS)
    ]
    rates={
        str(h):sum(step is not None and step<h for step in first)/FUTURE_ENVIRONMENTS
        for h in FUTURE_HORIZONS
    }
    return {
        "root":root,
        "block":block,
        "found":True,
        "pair_index":pair_index,
        "candidate_step":candidate["step"],
        "rates":rates,
    }


def main():
    jobs=[(b,i) for b in range(4) for i in range(e7.WORLDS_PER_BLOCK)]
    with get_context("fork").Pool(4) as pool:
        rows=pool.map(_run,jobs)

    found=[row for row in rows if row["found"]]
    print("states",len(found),"blocks",dict(collections.Counter(r["block"] for r in found)))
    for horizon in FUTURE_HORIZONS:
        vals=[r["rates"][str(horizon)] for r in found]
        print("future_horizon",horizon)
        print(" mean",statistics.fmean(vals),"median",statistics.median(vals))
        print(" zero",sum(v==0 for v in vals),"one",sum(v==1 for v in vals))
        print(" q10/q90",float(np.quantile(vals,.1)),float(np.quantile(vals,.9)))
        print(" nondegenerate",sum(0<v<1 for v in vals))


if __name__=="__main__":
    main()
