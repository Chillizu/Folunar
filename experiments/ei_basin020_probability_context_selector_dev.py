#!/usr/bin/env python3
"""Outcome-independent probability-preserving context selector development.

This is a separate development stage after the geometry-only B8G candidate was
frozen. It does not alter B8G.

Inputs:
- spent N6/N8/N10 eligibility rows only;
- cached 16-context boundary geometry;
- frozen EI-BASIN-016 boundary-model parameters.

No future outcome, re-expression count/rate, rollout, log loss, or Brier score
is read.

For each 8-of-16 subset S, compare the frozen-model probability p(B_S) with the
frozen full-context probability p(B16).

Primary objective:
    minimize the worst RMSE across all 12 regime x block cells.

Secondary:
    minimize mean RMSE across the 12 cells.

Final tie-break:
    lexicographically smallest subset.
"""

from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np

MODEL_PATH=Path(
    "docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json"
)
CACHE=Path(
    "runs/ei-basin019-geometry-only-context-selector-geometry-cache-v1.json"
)
OUT=Path(
    "runs/ei-basin020-probability-context-selector-dev-v1.json"
)

ELIGIBILITY={
    "n6":Path("runs/ei-basin019-poolsize-n6-heldout-v1/eligibility_rows.jsonl"),
    "n8":Path("runs/ei-basin018-eight-context-heldout-v1/eligibility_rows.jsonl"),
    "n10":Path("runs/ei-basin019-poolsize-n10-heldout-v1/eligibility_rows.jsonl"),
}

OLD_B8=(15,10,2,0,13,1,4,12)
GEOMETRY_B8G=(0,1,2,3,4,7,10,11)
K=8


def _load_eligibility():
    out={}
    for regime,path in ELIGIBILITY.items():
        rows=[
            json.loads(x)
            for x in path.read_text().splitlines()
            if x.strip()
        ]
        out[regime]={
            int(r["root"]):r
            for r in rows
            if r["primary_eligible"]
        }
    return out


def _sigmoid(z):
    z=np.asarray(z,dtype=float)
    out=np.empty_like(z)
    pos=z>=0
    out[pos]=1.0/(1.0+np.exp(-z[pos]))
    ez=np.exp(z[~pos])
    out[~pos]=ez/(1.0+ez)
    return np.clip(out,1e-12,1-1e-12)


def _dataset():
    geom=json.loads(CACHE.read_text())
    elig=_load_eligibility()
    model=json.loads(MODEL_PATH.read_text())["models"]["boundary"]
    means=np.asarray(model["means"],dtype=float)
    scales=np.asarray(model["scales"],dtype=float)
    beta=np.asarray(model["coefficients"],dtype=float)

    rows=[]
    for g in geom:
        regime=g["regime"]
        e=elig[regime][int(g["root"])]
        base=np.asarray([
            math.log(max(float(e["slow_separation"]),1e-12)),
            float(e["discovery_step"]),
            float(e["owner_divergent_steps_before_selection"]),
        ],dtype=float)
        z=(base-means[:3])/scales[:3]
        fixed=float(beta[0]+z@beta[1:4])
        rows.append({
            "regime":regime,
            "block":int(g["block"]),
            "root":int(g["root"]),
            "values":g["values"],
            "fixed_logit":fixed,
        })

    return rows,means,scales,beta


def _prepare(rows,means,scales,beta):
    cells={}
    for regime in ("n6","n8","n10"):
        for block in range(4):
            rr=[
                r for r in rows
                if r["regime"]==regime and r["block"]==block
            ]
            V=np.asarray([r["values"] for r in rr],dtype=float)
            fixed=np.asarray([r["fixed_logit"] for r in rr],dtype=float)
            b16=np.mean(V,axis=1)
            z16=fixed+beta[4]*((b16-means[3])/scales[3])
            p16=_sigmoid(z16)
            cells[(regime,block)]=(V,fixed,p16)
    return cells


def _metrics(cells,subset,means,scales,beta):
    per={}
    vals=[]
    for key,(V,fixed,p16) in cells.items():
        bs=np.mean(V[:,subset],axis=1)
        zs=fixed+beta[4]*((bs-means[3])/scales[3])
        ps=_sigmoid(zs)
        err=ps-p16
        rmse=float(np.sqrt(np.mean(err*err)))
        mae=float(np.mean(np.abs(err)))
        bias=float(np.mean(err))
        per[f"{key[0]}:b{key[1]}"]={
            "n":int(len(p16)),
            "rmse":rmse,
            "mae":mae,
            "bias":bias,
        }
        vals.append(rmse)
    return {
        "per_cell":per,
        "worst_cell_rmse":float(max(vals)),
        "mean_cell_rmse":float(np.mean(vals)),
    }


def _select(cells,means,scales,beta):
    best=None
    top=[]
    for subset in itertools.combinations(range(16),K):
        m=_metrics(cells,subset,means,scales,beta)
        key=(m["worst_cell_rmse"],m["mean_cell_rmse"],subset)
        if best is None or key<best[0]:
            best=(key,subset,m)
        top.append((key,subset,m))
    top.sort(key=lambda x:x[0])
    return best,[
        {
            "subset":list(s),
            "worst_cell_rmse":m["worst_cell_rmse"],
            "mean_cell_rmse":m["mean_cell_rmse"],
        }
        for _,s,m in top[:20]
    ]


def main():
    rows,means,scales,beta=_dataset()
    cells=_prepare(rows,means,scales,beta)

    (key,subset,metrics),top20=_select(
        cells,means,scales,beta
    )

    old=_metrics(cells,OLD_B8,means,scales,beta)
    geo=_metrics(cells,GEOMETRY_B8G,means,scales,beta)

    # Leave-one-block-out selector stability.
    folds=[]
    selected=[]
    for held in range(4):
        train={k:v for k,v in cells.items() if k[1]!=held}
        test={k:v for k,v in cells.items() if k[1]==held}
        (_,s,train_m),_=_select(train,means,scales,beta)
        test_m=_metrics(test,s,means,scales,beta)
        old_test=_metrics(test,OLD_B8,means,scales,beta)
        selected.append(tuple(s))
        folds.append({
            "heldout_block":held,
            "selected_subset":list(s),
            "train_metrics":train_m,
            "heldout_metrics":test_m,
            "old_b8_heldout_metrics":old_test,
            "heldout_worst_improvement_vs_old":(
                old_test["worst_cell_rmse"]
                -test_m["worst_cell_rmse"]
            ),
        })

    # Leave-one-regime-out sensitivity.
    regime_folds=[]
    for held in ("n6","n8","n10"):
        train={k:v for k,v in cells.items() if k[0]!=held}
        test={k:v for k,v in cells.items() if k[0]==held}
        (_,s,train_m),_=_select(train,means,scales,beta)
        test_m=_metrics(test,s,means,scales,beta)
        regime_folds.append({
            "heldout_regime":held,
            "selected_subset":list(s),
            "heldout_metrics":test_m,
        })

    output={
        "status":"OUTCOME_INDEPENDENT_PROBABILITY_DEVELOPMENT",
        "outcomes_read":False,
        "k":K,
        "objective":{
            "primary":"minimize worst RMSE of p(B_subset)-p(B16) across 12 regime x block cells",
            "secondary":"minimize mean RMSE across 12 cells",
            "final_tiebreak":"lexicographic subset",
        },
        "old_b8":list(OLD_B8),
        "geometry_b8g":list(GEOMETRY_B8G),
        "old_b8_metrics":old,
        "geometry_b8g_metrics":geo,
        "candidate_subset":list(subset),
        "candidate_metrics":metrics,
        "improvement_vs_old":{
            "worst_cell_rmse":old["worst_cell_rmse"]-metrics["worst_cell_rmse"],
            "mean_cell_rmse":old["mean_cell_rmse"]-metrics["mean_cell_rmse"],
        },
        "block_holdout_folds":folds,
        "block_holdout_unique_subsets":[
            list(x) for x in sorted(set(selected))
        ],
        "leave_one_regime_out":regime_folds,
        "top20":top20,
    }

    OUT.write_text(
        json.dumps(output,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    print(json.dumps(output,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
