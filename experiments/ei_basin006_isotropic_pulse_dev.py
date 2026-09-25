#!/usr/bin/env python3
from __future__ import annotations
import collections, hashlib, math, statistics
import numpy as np

import ei_basin003_context_observability as obs
import ei_basin005_controlled_observability as e5

RADII=(0.25,0.5,1.0,2.0)
PULSES=64
LABEL="EI-BASIN-006-isotropic-pulse-development-v1"

def pulse_seed(root,index):
    h=hashlib.sha256(f"{LABEL}:{root}:{index}".encode()).digest()
    return int.from_bytes(h[:8],"big")%(2**32)

def rebuild_state(root,block,idx):
    pair,fail=e5.e4._build_k45_pair(root,block,idx)
    if pair is None:
        return None,fail["reason"]
    written,fail=e5._induce_and_write(pair)
    if written is None:
        return None,fail["reason"]
    dormant,fail=e5._select_dormant_context(pair,written)
    if dormant is None:
        return None,fail["reason"]
    profile=e5._observability_profile(pair,written,dormant)
    if not profile["primary_eligible"]:
        return None,"insufficient_finite_probe_rays"
    return (pair,written,dormant,profile),None

def directions(root,life):
    basis,_,_=obs._canonical_basis(life)
    out=[]
    for i in range(PULSES):
        rng=np.random.default_rng(pulse_seed(root,i))
        coeff=rng.normal(size=len(basis))
        n=float(np.linalg.norm(coeff))
        if n<=1e-18: raise AssertionError("zero Gaussian pulse")
        out.append((coeff/n)@basis)
    return out

def main():
    state_count=0
    block_counts=collections.Counter()
    summaries={r:[] for r in RADII}
    endpoint_pair_diversity={r:[] for r in RADII}
    for block,base in enumerate(e5.BLOCK_BASES):
        for idx in range(e5.WORLDS_PER_BLOCK):
            root=base+1000*idx
            rebuilt,reason=rebuild_state(root,block,idx)
            if rebuilt is None: continue
            pair,written,dormant,profile=rebuilt
            state_count+=1; block_counts[block]+=1
            dirs=directions(root,pair["life"])
            for radius in RADII:
                hits=0; pairs=set()
                for d in dirs:
                    owners=obs._decision_pair(
                        dormant["fast"]+radius*d,
                        written["old"].s,
                        written["new"].s,
                        pair["life"],
                    )
                    pairs.add(owners)
                    hits+=int(owners[0]!=owners[1])
                summaries[radius].append(hits/PULSES)
                endpoint_pair_diversity[radius].append(len(pairs))
    print("states",state_count,"blocks",dict(block_counts))
    for radius in RADII:
        vals=summaries[radius]
        print("radius",radius,
              "mean",statistics.fmean(vals),
              "median",statistics.median(vals),
              "zero",sum(v==0 for v in vals),
              "one",sum(v==1 for v in vals),
              "q10/q90",float(np.quantile(vals,.1)),float(np.quantile(vals,.9)),
              "pair_div_median",statistics.median(endpoint_pair_diversity[radius]))

if __name__=="__main__":
    main()
