#!/usr/bin/env python3
"""Geometry-only cross-regime eight-context selector development.

No future outcome is read or used.

For each already-spent N6/N8/N10 natural primary state, reconstruct the frozen
16-context owner-boundary vector. For every 8-of-16 subset S, approximate:

    B16 = mean(all 16 contexts)
    B8(S) = mean(contexts in S)

Within each owner-count regime compute normalized RMSE:

    nRMSE_r(S) = RMSE(B8(S), B16) / SD_r(B16)

Primary geometry objective:

    minimize max_r nRMSE_r(S)

Secondary tie-break:
    minimize mean_r nRMSE_r(S)

Final deterministic tie-break:
    lexicographically smallest subset.

The selector is evaluated with leave-one-block-out geometry folds, then fit
once on all spent geometry to produce a candidate subset for a future fresh
experiment.

No re-expression count/rate/rollout/prediction loss is read.
"""

from __future__ import annotations

import itertools
import json
from multiprocessing import get_context
from pathlib import Path

import numpy as np

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin009_incremental_validity as e9

OLD_B8=tuple(e18.B8_INDICES)
K=8

SOURCES={
    "n6":Path("runs/ei-basin019-poolsize-n6-heldout-v1/eligibility_rows.jsonl"),
    "n8":Path("runs/ei-basin018-eight-context-heldout-v1/eligibility_rows.jsonl"),
    "n10":Path("runs/ei-basin019-poolsize-n10-heldout-v1/eligibility_rows.jsonl"),
}

OUT=Path(
    "runs/ei-basin019-geometry-only-context-selector-dev-v1.json"
)
CACHE=Path(
    "runs/ei-basin019-geometry-only-context-selector-geometry-cache-v1.json"
)


def _load_primary(path):
    rows=[
        json.loads(x)
        for x in path.read_text().splitlines()
        if x.strip()
    ]
    return [r for r in rows if r["primary_eligible"]]


def _reconstruct(job):
    regime,row=job
    root=row["root"]

    if regime=="n8":
        old=e9.DISCOVERY_NAMESPACE
        e9.DISCOVERY_NAMESPACE=e18.DISCOVERY_NAMESPACE
        try:
            state,fail=e9._selected_candidate(root)
        finally:
            e9.DISCOVERY_NAMESPACE=old
        if state is None:
            raise AssertionError((regime,root,fail))
        vals=e18._boundary_values(state,root)
    else:
        cfg=e19._cfg(regime)
        state,fail=e19._selected_candidate(root,cfg)
        if state is None:
            raise AssertionError((regime,root,fail))
        vals=e19._boundary_values(root,state,cfg)

    if vals is None:
        raise AssertionError((regime,root,"nonfinite boundary vector"))

    vals=np.asarray(vals,dtype=float)
    if vals.shape!=(16,) or not np.all(np.isfinite(vals)):
        raise AssertionError((regime,root,vals.shape))

    return {
        "regime":regime,
        "block":int(row["block"]),
        "root":int(root),
        "values":[float(x) for x in vals],
        "b16":float(np.mean(vals)),
    }


def _arrays(rows,include_blocks):
    out={}
    for regime in ("n6","n8","n10"):
        rr=[
            r for r in rows
            if r["regime"]==regime and r["block"] in include_blocks
        ]
        V=np.asarray([r["values"] for r in rr],dtype=float)
        target=np.mean(V,axis=1)
        scale=float(np.std(target,ddof=0))
        if scale<=1e-12:
            raise AssertionError((regime,"degenerate target scale"))
        out[regime]=(V,target,scale)
    return out


def _metrics_for_subset(arrays,subset):
    per={}
    for regime,(V,target,scale) in arrays.items():
        approx=np.mean(V[:,subset],axis=1)
        err=approx-target
        rmse=float(np.sqrt(np.mean(err*err)))
        mae=float(np.mean(np.abs(err)))
        bias=float(np.mean(err))
        per[regime]={
            "n":int(len(target)),
            "target_sd":scale,
            "rmse":rmse,
            "mae":mae,
            "bias":bias,
            "normalized_rmse":rmse/scale,
            "normalized_mae":mae/scale,
        }
    vals=[per[r]["normalized_rmse"] for r in sorted(per)]
    return {
        "per_regime":per,
        "worst_normalized_rmse":float(max(vals)),
        "mean_normalized_rmse":float(np.mean(vals)),
    }


def _select(arrays):
    best=None
    best_key=None
    ranked=[]
    for subset in itertools.combinations(range(16),K):
        metrics=_metrics_for_subset(arrays,subset)
        key=(
            metrics["worst_normalized_rmse"],
            metrics["mean_normalized_rmse"],
            subset,
        )
        if best_key is None or key<best_key:
            best_key=key
            best=(subset,metrics)
        ranked.append((key,subset,metrics))

    ranked.sort(key=lambda x:x[0])
    top=[
        {
            "subset":list(subset),
            "worst_normalized_rmse":metrics["worst_normalized_rmse"],
            "mean_normalized_rmse":metrics["mean_normalized_rmse"],
            "per_regime":metrics["per_regime"],
        }
        for _,subset,metrics in ranked[:20]
    ]
    return best,top


def main():
    source_rows={k:_load_primary(v) for k,v in SOURCES.items()}
    jobs=[
        (regime,row)
        for regime,rows in source_rows.items()
        for row in rows
    ]

    if CACHE.exists():
        rows=json.loads(CACHE.read_text())
    else:
        with get_context("fork").Pool(8) as pool:
            rows=pool.map(_reconstruct,jobs)
        CACHE.write_text(
            json.dumps(rows,indent=2,sort_keys=True)+"\n",
            encoding="utf-8",
        )

    folds=[]
    selected_subsets=[]
    for heldout in range(4):
        train_blocks={0,1,2,3}-{heldout}
        test_blocks={heldout}
        train=_arrays(rows,train_blocks)
        test=_arrays(rows,test_blocks)
        (subset,train_metrics),_= _select(train)
        test_metrics=_metrics_for_subset(test,subset)
        old_test=_metrics_for_subset(test,OLD_B8)
        selected_subsets.append(tuple(subset))
        folds.append({
            "heldout_block":heldout,
            "selected_subset":list(subset),
            "train_metrics":train_metrics,
            "heldout_metrics":test_metrics,
            "old_b8_heldout_metrics":old_test,
            "heldout_worst_improvement_vs_old":(
                old_test["worst_normalized_rmse"]
                -test_metrics["worst_normalized_rmse"]
            ),
        })

    full=_arrays(rows,{0,1,2,3})
    (final_subset,final_metrics),top20=_select(full)
    old_full=_metrics_for_subset(full,OLD_B8)

    # Geometry-only leave-one-regime-out sensitivity.
    regime_sensitivity=[]
    for omitted in ("n6","n8","n10"):
        train={k:v for k,v in full.items() if k!=omitted}
        # selector expects any regime dictionary; objective over available keys.
        best=None
        best_key=None
        for subset in itertools.combinations(range(16),K):
            per={}
            vals=[]
            for regime,(V,target,scale) in train.items():
                approx=np.mean(V[:,subset],axis=1)
                err=approx-target
                nrmse=float(np.sqrt(np.mean(err*err))/scale)
                vals.append(nrmse)
                per[regime]=nrmse
            key=(max(vals),float(np.mean(vals)),subset)
            if best_key is None or key<best_key:
                best_key=key
                best=(subset,per)
        subset,_=best
        held=_metrics_for_subset({omitted:full[omitted]},subset)
        regime_sensitivity.append({
            "omitted_regime":omitted,
            "selected_subset":list(subset),
            "heldout_metrics":held,
        })

    output={
        "status":"GEOMETRY_ONLY_DEVELOPMENT",
        "outcomes_read":False,
        "k":K,
        "objective":{
            "primary":"minimize maximum normalized RMSE to B16 across regimes",
            "secondary":"minimize mean normalized RMSE across regimes",
            "final_tiebreak":"lexicographic subset",
        },
        "population":{
            regime:{
                "n":sum(r["regime"]==regime for r in rows),
                "by_block":{
                    str(b):sum(
                        r["regime"]==regime and r["block"]==b
                        for r in rows
                    )
                    for b in range(4)
                },
            }
            for regime in ("n6","n8","n10")
        },
        "old_b8":list(OLD_B8),
        "old_b8_full_geometry_metrics":old_full,
        "block_holdout_folds":folds,
        "block_holdout_unique_subsets":[
            list(x) for x in sorted(set(selected_subsets))
        ],
        "final_candidate_subset":list(final_subset),
        "final_candidate_metrics":final_metrics,
        "final_improvement_vs_old":{
            "worst_normalized_rmse":(
                old_full["worst_normalized_rmse"]
                -final_metrics["worst_normalized_rmse"]
            ),
            "mean_normalized_rmse":(
                old_full["mean_normalized_rmse"]
                -final_metrics["mean_normalized_rmse"]
            ),
        },
        "top20":top20,
        "leave_one_regime_out_sensitivity":regime_sensitivity,
        "rows":rows,
    }

    OUT.write_text(
        json.dumps(output,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    print(json.dumps({
        k:v for k,v in output.items() if k not in ("rows","top20")
    },indent=2,sort_keys=True))


if __name__=="__main__":
    main()
