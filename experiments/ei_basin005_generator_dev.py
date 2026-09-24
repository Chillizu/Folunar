#!/usr/bin/env python3
from __future__ import annotations
import collections, hashlib, math, statistics
import numpy as np
import ei_basin004_context_observability as e4
import ei_basin003_context_sensitivity as cs
import ei_basin003_context_observability as obs
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

LABEL="EI-BASIN-005-generator-dev-v1:conditioning"
NS=1_800_000_000+(int.from_bytes(hashlib.sha256(LABEL.encode()).digest()[:8],"big")%100_000_000)

def owner(st,life):
    d=st.decide(life["pool"])
    return _owner_for_handle(life,d.object_handle)

def profile(fast,s_old,s_new,life):
    rctx=float(cs.radius(fast,s_old,s_new,life)["radius"])
    if not (math.isfinite(rctx) and rctx>0):
        return None
    p=obs._profile_state(fast,s_old,s_new,life,rctx)
    q50=p["rho_quantiles"].get("0.5")
    return {"R_ctx":rctx,"finite_ray_fraction":p["finite_ray_fraction"],"q50":q50}

def finish(source,cond_index,rr,pre,post,fast,old,new,life):
    p=profile(fast,old.s,new.s,life)
    if p is None:
        return {"reason":"profile_invalid","source":source,"cond_index":cond_index}
    return {"reason":"ok","source":source,"cond_index":cond_index,
            "gain":post/pre,"R_induce":rr,**p}

def run(root,block,idx,max_cond=16):
    pair,fail=e4._build_k45_pair(root,block,idx)
    if pair is None:
        return {"reason":fail["reason"]}
    life=pair["life"]
    old,_=_apply_s_only(pair["post_payload"],pair["old_delta"])
    new,_=_apply_s_only(pair["post_payload"],pair["new_delta"])
    fbar=.5*(old.f+new.f)
    base=obs._decision_pair(fbar,old.s,new.s,life)
    if base[0]!=base[1]:
        rr=0.0; fsplit=fbar.copy()
    else:
        dat=cs.radius(fbar,old.s,new.s,life)
        rr=float(dat["radius"])
        if not math.isfinite(rr) or rr<=0:
            return {"reason":"no_induction_boundary"}
        fsplit=fbar+np.asarray(dat["shift"],float)
    old.f=fsplit.copy(); new.f=fsplit.copy()
    oo=owner(old,life); no=owner(new,life)
    if oo==no:
        return {"reason":"induction_validation_failed","R":rr}
    pre=float(np.linalg.norm(new.s-old.s))
    _cached_chapter(old,life["worlds"][oo],life["coords"][oo],quiet=True)
    _cached_chapter(new,life["worlds"][no],life["coords"][no],quiet=True)
    post=float(np.linalg.norm(new.s-old.s))
    postbar=.5*(old.f+new.f)
    shared=obs._decision_pair(postbar,old.s,new.s,life)
    if shared[0]==shared[1]:
        return finish("post_chapter_midpoint",-1,rr,pre,post,postbar,old,new,life)
    for j in range(max_cond):
        carrier,_=_apply_s_only(pair["post_payload"],np.zeros_like(old.s))
        carrier.f=postbar.copy()
        seed=root+NS+j
        s0=carrier.s.copy()
        _cached_wash(carrier,_cached_wash_vectors(seed),seed)
        assert np.array_equal(carrier.s,s0)
        shared=obs._decision_pair(carrier.f,old.s,new.s,life)
        if shared[0]==shared[1]:
            return finish("conditioning_wash",j,rr,pre,post,carrier.f,old,new,life)
    return {"reason":"no_dormant_context","gain":post/pre,"R_induce":rr}

def main():
    rows=[]
    for b,base in enumerate(e4.BLOCK_BASES):
        for i in range(e4.WORLDS_PER_BLOCK):
            root=base+1000*i
            rows.append({"root":root,"block":b,**run(root,b,i)})
    print("namespace",NS)
    print("reasons",dict(collections.Counter(r["reason"] for r in rows)))
    ok=[r for r in rows if r["reason"]=="ok"]
    print("ok",len(ok),"blocks",dict(collections.Counter(r["block"] for r in ok)))
    print("source",dict(collections.Counter(r["source"] for r in ok)))
    print("cond_index",dict(collections.Counter(r["cond_index"] for r in ok)))
    if ok:
        gains=[r["gain"] for r in ok]
        print("gain median/min/max",statistics.median(gains),min(gains),max(gains))
        print("gain_gt10",sum(g>10 for g in gains),"/",len(gains))
        primary=[r for r in ok if r["q50"] is not None and r["finite_ray_fraction"]>=.5]
        print("primary_profile_eligible",len(primary),"/",len(ok))
        fr=[r["finite_ray_fraction"] for r in ok]
        print("finite fraction min/med/max",min(fr),statistics.median(fr),max(fr))
        q=[r["q50"] for r in primary]
        print("q50 min/med/max",min(q),statistics.median(q),max(q))

if __name__=="__main__":
    main()
