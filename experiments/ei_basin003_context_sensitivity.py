#!/usr/bin/env python3
"""Spent-root state-only context sensitivity for silent EI-BASIN-003 pairs."""

from __future__ import annotations
import argparse, json, math
from pathlib import Path
import numpy as np

import ei_basin003_chapter_write_geometry as wg
from folunar.ei_basin002 import _apply_s_only, _owner_for_handle
from folunar.ei005 import PROMINENCE_THRESHOLD
from folunar.ei_basin003_equalgap import _future_seeds
from folunar.ei_geom002 import _cached_chapter, _cached_wash, _cached_wash_vectors

EPS=1e-9; H=8

def load(p):
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

def owners(f,s1,s2,life):
    return (wg._decision_owner_from_full(f+s1,life),
            wg._decision_owner_from_full(f+s2,life))

def top(full,life):
    xs=[]
    for r in life["pool"]:
        h=r.object_handle; z=wg.prior._coords_for_handle(life,h)
        xs.append((float(full@z),h,z))
    xs.sort(key=lambda x:(-x[0],x[1]))
    return xs[0],xs

def mean_z(life):
    return np.mean(np.stack([wg.prior._coords_for_handle(life,r.object_handle)
                             for r in life["pool"]]),axis=0)

def radius(f,s1,s2,life):
    base=owners(f,s1,s2,life)
    if base[0]!=base[1]:
        return {"radius":0.0,"kind":"fast_masked","shift":[0.0]*len(f),
                "owners_after":list(base)}
    mz=mean_z(life); cand=[]
    for bi,s in enumerate((s1,s2)):
        full=f+s; (score0,h0,z0),scored=top(full,life)
        o0=_owner_for_handle(life,h0)
        for _,h,z in scored:
            if _owner_for_handle(life,h)==o0: continue
            n=z-z0; nn=float(n@n)
            if nn<=1e-18: continue
            d=-(float(full@n)/nn)*n; u=n/math.sqrt(nn)
            for sg in (1.0,-1.0):
                dd=d+sg*EPS*u; oo=owners(f+dd,s1,s2,life)
                if oo[0]!=oo[1]:
                    cand.append((float(np.linalg.norm(dd)),"owner",bi,h,dd,oo)); break
        n=z0-mz; nn=float(n@n)
        if nn>1e-18:
            v=float(full@n)-PROMINENCE_THRESHOLD
            d=-(v/nn)*n; u=n/math.sqrt(nn)
            for sg in (1.0,-1.0):
                dd=d+sg*EPS*u; oo=owners(f+dd,s1,s2,life)
                if oo[0]!=oo[1]:
                    cand.append((float(np.linalg.norm(dd)),"prominence",bi,None,dd,oo)); break
    if not cand:
        return {"radius":math.inf,"kind":"none","shift":[math.nan]*len(f),
                "owners_after":list(base)}
    r,k,b,h,d,oo=min(cand,key=lambda x:x[0])
    return {"radius":r,"kind":k,"branch":b,"target_handle":h,
            "shift":[float(x) for x in d],"owners_after":list(oo)}

def slab_radius(f,s1,s2,life):
    if owners(f,s1,s2,life)[0]!=owners(f,s1,s2,life)[1]: return 0.0
    hs=[(r.object_handle,wg.prior._coords_for_handle(life,r.object_handle),_owner_for_handle(life,r.object_handle)) for r in life["pool"]]
    best=math.inf
    for i,(ha,za,oa) in enumerate(hs):
        for hb,zb,ob in hs[i+1:]:
            if oa==ob: continue
            n=za-zb; nn=float(n@n)
            if nn<=1e-18: continue
            y=float(f@n); lo,hi=sorted((-float(s1@n),-float(s2@n)))
            target=lo+EPS if y<lo else hi-EPS if y>hi else y
            d=((target-y)/nn)*n
            for mult in (1.0,1.000001,0.999999):
                dd=d*mult; oo=owners(f+dd,s1,s2,life)
                if oo[0]!=oo[1]: best=min(best,float(np.linalg.norm(dd))); break
    return best

def decision_pair(a,b,life):
    da=a.decide(life["pool"]); db=b.decide(life["pool"])
    return (_owner_for_handle(life,da.object_handle),
            _owner_for_handle(life,db.object_handle))

def audit(row,envrow):
    ctx,od,nd=wg._reconstruct(row); life=ctx["life"]
    env=int(envrow["environment"]); first=int(envrow["first_owner_divergence"])
    seeds=_future_seeds(int(row["root"]),env)
    vec={s:_cached_wash_vectors(s) for s in seeds}
    a,_=_apply_s_only(ctx["post_payload"],od); b,_=_apply_s_only(ctx["post_payload"],nd)
    _cached_wash(a,vec[seeds[0]],seeds[0]); _cached_wash(b,vec[seeds[0]],seeds[0])
    out=[]
    for step in range(H):
        cur=decision_pair(a,b,life); same=cur[0]==cur[1]
        f0=.5*(a.f+b.f); s1=a.s.copy(); s2=b.s.copy()
        rec=radius(f0,s1,s2,life) if step>=first and same and step<H-1 else None
        slab=slab_radius(f0,s1,s2,life) if rec is not None else None
        if cur[0] is not None:
            _cached_chapter(a,life["worlds"][cur[0]],life["coords"][cur[0]],quiet=True)
        if cur[1] is not None:
            _cached_chapter(b,life["worlds"][cur[1]],life["coords"][cur[1]],quiet=True)
        if step>=H-1: break
        ws=seeds[step+1]; _cached_wash(a,vec[ws],ws); _cached_wash(b,vec[ws],ws)
        nxt=decision_pair(a,b,life); f1=.5*(a.f+b.f)
        if rec is not None:
            move=f1-f0; rr=float(rec["radius"]); sh=np.asarray(rec["shift"],float)
            prog=(float(move@(sh/rr)) if rr>0 and math.isfinite(rr) else math.nan)
            out.append({"step":step,"current_owners":list(cur),
                        "shared_midpoint_owners":list(owners(f0,s1,s2,life)),
                        "fast_masked_now":rec["kind"]=="fast_masked",
                        "slow_separation_norm":float(np.linalg.norm(s2-s1)),
                        "context_radius":rr,"context_radius_kind":rec["kind"],
                        "all_pair_slab_radius":slab,
                        "radius_crosscheck_abs_diff":abs(rr-slab) if math.isfinite(rr) and math.isfinite(slab) else math.nan,
                        "next_owners":list(nxt),"next_owner_diff":nxt[0]!=nxt[1],
                        "shared_fast_move_norm":float(np.linalg.norm(move)),
                        "signed_progress_to_local_boundary":prog,
                        "move_over_radius":float(np.linalg.norm(move))/rr if rr>0 and math.isfinite(rr) else math.inf,
                        "context_only_next_owners":list(owners(f1,s1,s2,life)),
                        "context_only_next_owner_diff":owners(f1,s1,s2,life)[0]!=owners(f1,s1,s2,life)[1]})
    return {"root":row["root"],"environment":env,"records":out}

def q(vals):
    vals=[float(x) for x in vals if math.isfinite(float(x))]
    if not vals:return {}
    a=np.asarray(vals); return {str(x):float(np.quantile(a,x)) for x in (0,.05,.25,.5,.75,.95,1)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--landscape-rows",type=Path,required=True)
    p.add_argument("--dynamics-rows",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True); a=p.parse_args()
    geom={int(r["root"]):r for r in load(a.landscape_rows) if r.get("reason")=="ok"}
    worlds=[]
    for w in load(a.dynamics_rows):
        for e in w["environments"]:
            if e["owner_sequence_divergence"]:
                worlds.append(audit(geom[int(w["root"])],e))
    rs=[{"root":w["root"],"environment":w["environment"],**r} for w in worlds for r in w["records"]]
    masked=[r for r in rs if r["fast_masked_now"]]; dormant=[r for r in rs if not r["fast_masked_now"]]
    rex=[r for r in dormant if r["next_owner_diff"]]; quiet=[r for r in dormant if not r["next_owner_diff"]]
    sr=sorted(dormant,key=lambda r:r["context_radius"])
    rank={(r["root"],r["environment"],r["step"]):i+1 for i,r in enumerate(sr)}
    for r in rs:r["dormant_radius_rank"]=rank.get((r["root"],r["environment"],r["step"]))
    summary={"status":"EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
      "interpretation_guard":"R_ctx is a current-state validated local active-cell radius, not a proven global minimum or formal threshold.",
      "population":{"silent":len(rs),"fast_masked":len(masked),"dormant":len(dormant),"dormant_reexpress":len(rex),"dormant_quiet":len(quiet)},
      "dormant":{"radius_quantiles":q(r["context_radius"] for r in dormant),
                 "reexpress":[{"root":r["root"],"environment":r["environment"],"step":r["step"],"radius":r["context_radius"],"rank":r["dormant_radius_rank"],"move_norm":r["shared_fast_move_norm"],"move_over_radius":r["move_over_radius"],"signed_progress":r["signed_progress_to_local_boundary"],"context_only_next_owner_diff":r["context_only_next_owner_diff"]} for r in rex],
                 "quiet_radius_quantiles":q(r["context_radius"] for r in quiet),
                 "context_only_next_diff_count":sum(r["context_only_next_owner_diff"] for r in dormant),
                 "actual_next_diff_count":sum(r["next_owner_diff"] for r in dormant),
                 "context_only_matches_actual_count":sum(r["context_only_next_owner_diff"]==r["next_owner_diff"] for r in dormant),
                 "max_active_vs_all_pair_radius_abs_diff":max(r["radius_crosscheck_abs_diff"] for r in dormant)},
      "fast_masking":{"count":len(masked),"next_reexpress":sum(r["next_owner_diff"] for r in masked)},
      "records":rs}
    a.output.mkdir(parents=True,exist_ok=False)
    (a.output/"summary.json").write_text(json.dumps(summary,indent=2,sort_keys=True)+"\n")
    with (a.output/"records.jsonl").open("w") as f:
        for r in rs:f.write(json.dumps(r,sort_keys=True)+"\n")
    print(json.dumps({k:v for k,v in summary.items() if k!="records"},indent=2,sort_keys=True))
if __name__=="__main__": main()
