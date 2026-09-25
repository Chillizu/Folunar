#!/usr/bin/env python3
"""Development-only naturalistic dormant-memory occurrence audit."""

from __future__ import annotations

import collections
import hashlib
import math
import statistics

import numpy as np

import ei_basin006_isotropic_transfer as e6
import ei_basin007_exogenous_memory_transfer as e7
from folunar.ei008 import IntrinsicOperatorConsolidation
from folunar.ei_basin002 import _owner_for_handle
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter, _cached_wash, _cached_wash_vectors

LABEL="EI-BASIN-008-naturalistic-occurrence-dev-v1"
PAIR_COUNT=4
HORIZONS=(8,16,24,32)


def _seed(root:int,pair:int,branch:int,step:int)->int:
    text=f"{LABEL}:{root}:{pair}:{branch}:{step}"
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8],"big")%(2**31-1)


def _owner(state,life):
    decision=state.decide(life["pool"])
    return _owner_for_handle(life,decision.object_handle)


def _profile(root,life,payload,old,new,fast):
    pseudo_pair={"life":life,"post_payload":payload,"base":{"root":root}}
    written={"old":old,"new":new}
    dormant={"fast":fast}
    return e6._transfer_observability_profile(pseudo_pair,written,dormant)


def _pair_candidates(root:int,pair_index:int,max_horizon:int):
    life=_build_cached_lifetime(root)
    payload=life["state"].serialize()
    old=IntrinsicOperatorConsolidation.restore(payload)
    new=IntrinsicOperatorConsolidation.restore(payload)

    seen_owner_divergence=False
    history=[]
    candidates=[]

    for step in range(max_horizon):
        for branch,state in enumerate((old,new)):
            seed=_seed(root,pair_index,branch,step)
            s_before=state.s.copy()
            _cached_wash(state,_cached_wash_vectors(seed),seed)
            if not np.array_equal(state.s,s_before):
                raise AssertionError("natural wash changed slow state")

        old_owner=_owner(old,life)
        new_owner=_owner(new,life)
        history.append((old_owner,new_owner))
        if old_owner!=new_owner:
            seen_owner_divergence=True

        if old_owner is not None:
            _cached_chapter(
                old,life["worlds"][old_owner],life["coords"][old_owner],quiet=True
            )
        if new_owner is not None:
            _cached_chapter(
                new,life["worlds"][new_owner],life["coords"][new_owner],quiet=True
            )

        slow_sep=float(np.linalg.norm(new.s-old.s))
        if seen_owner_divergence and slow_sep>1e-12:
            fast_mid=.5*(old.f+new.f)
            shared=e6.observability._decision_pair(
                fast_mid,old.s,new.s,life
            )
            if shared[0]==shared[1]:
                candidates.append({
                    "pair_index":pair_index,
                    "step":step,
                    "slow_separation":slow_sep,
                    "shared_owner":shared[0],
                    "fast_mid":fast_mid.copy(),
                    "old":old.serialize(),
                    "new":new.serialize(),
                    "history":list(history),
                })
                # Earliest candidate for this pair is enough for all horizon audits.
                break
    return payload,life,candidates


def _run_root(root:int,block:int):
    pair_data=[]
    for pair_index in range(PAIR_COUNT):
        payload,life,candidates=_pair_candidates(
            root,pair_index,max(HORIZONS)
        )
        if candidates:
            pair_data.append((pair_index,payload,life,candidates[0]))

    out={"root":root,"block":block}
    for horizon in HORIZONS:
        eligible=[
            data for data in pair_data
            if data[3]["step"]<horizon
        ]
        if not eligible:
            out[str(horizon)]={"found":False}
            continue

        pair_index,payload,life,candidate=min(
            eligible,key=lambda x:(x[3]["step"],x[0])
        )
        old=IntrinsicOperatorConsolidation.restore(candidate["old"])
        new=IntrinsicOperatorConsolidation.restore(candidate["new"])
        prof=_profile(
            root,life,payload,old,new,candidate["fast_mid"]
        )
        out[str(horizon)]={
            "found":True,
            "pair_index":pair_index,
            "step":candidate["step"],
            "slow_separation":candidate["slow_separation"],
            "history_owner_divergence_count":sum(
                a!=b for a,b in candidate["history"]
            ),
            "finite_ray_fraction":prof["profile"]["finite_ray_fraction"],
            "q50":prof["primary_X_q50"],
            "primary_eligible":prof["primary_eligible"],
            "R_ctx_valid":prof["R_ctx_valid"],
        }
    return out


def main():
    rows=[]
    for block,base in enumerate(e7.BLOCK_BASES):
        for index in range(e7.WORLDS_PER_BLOCK):
            rows.append(_run_root(base+1000*index,block))

    for horizon in HORIZONS:
        vals=[row[str(horizon)] for row in rows if row[str(horizon)]["found"]]
        eligible=[v for v in vals if v["primary_eligible"]]
        print("horizon",horizon)
        print(" found",len(vals),"/",len(rows))
        print(" blocks",dict(collections.Counter(
            row["block"] for row in rows if row[str(horizon)]["found"]
        )))
        print(" primary_eligible",len(eligible),"/",len(vals))
        if vals:
            steps=[v["step"] for v in vals]
            print(" step min/median/q90/max",
                  min(steps),statistics.median(steps),
                  float(np.quantile(steps,.9)),max(steps))
            seps=[v["slow_separation"] for v in vals]
            print(" slow_sep median",statistics.median(seps))
        if eligible:
            q=[v["q50"] for v in eligible]
            ff=[v["finite_ray_fraction"] for v in eligible]
            print(" q50 min/median/max",min(q),statistics.median(q),max(q))
            print(" finite_fraction min/median",min(ff),statistics.median(ff))


if __name__=="__main__":
    main()
