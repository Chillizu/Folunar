#!/usr/bin/env python3
"""Spent EI-BASIN-016 context-compression development.

Fixed, outcome-independent nested context order:
    1  -> [15]
    4  -> [15,10,2,0]
    8  -> [15,10,2,0,13,1,4,12]
    16 -> all 16 in the same hash-derived order

No context subset is selected from outcomes.

Compression pass criteria (fixed before running):
1) Spearman(B_k, B_16) >= 0.90
2) frozen boundary-model mean log-loss degradation vs k=16 <= 0.01
3) frozen boundary_k model still beats frozen q50 model with one-sided
   block-stratified bootstrap 95% lower bound > 0

The smallest k satisfying all three is the prospective EI-BASIN-017 candidate.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin016_observational_validation as e16
import ei_basin014_boundary_calibration_dev as bdev

OUTCOME_ROWS=Path(
    "runs/ei-basin016-observational-heldout-v1/outcome_rows.jsonl"
)
OUT=Path(
    "runs/ei-basin016-observational-heldout-v1/"
    "context_compression_development_v1.json"
)

ORDER=[15,10,2,0,13,1,4,12,6,3,14,8,7,9,5,11]
SIZES=(1,4,8,16)
MAX_DEGRADATION=0.01
MIN_COORD_RHO=0.90
BOOTSTRAP_REPS=100_000
BOOTSTRAP_SEED=3_701_701_701


def _context_boundaries(row):
    root=row["root"]
    state,failure=e16._with_discovery_namespace(root)
    if state is None:
        raise AssertionError((root,failure))

    life=state["life"]
    fast0=state["selected"]["fast_mid"].copy()
    owner_pair=e16.e9.e6.observability._decision_pair(
        fast0,state["old"].s,state["new"].s,life
    )
    if owner_pair[0]!=owner_pair[1]:
        raise AssertionError("state not dormant")
    owner0=owner_pair[0]

    fasts=e16._calibration_fasts(state,root)
    vals=[
        bdev._pair_boundary_distance(
            fast,
            state["old"].s,
            state["new"].s,
            life,
            owner0,
        )
        for fast in fasts
    ]
    arr=np.asarray(vals,dtype=float)
    if not np.all(np.isfinite(arr)):
        raise AssertionError("nonfinite boundary context")
    return {
        "root":root,
        "block":row["block"],
        "context_boundaries":[float(x) for x in arr],
    }


def _log_loss(k,p):
    return -(
        k*math.log(p)+(e16.FUTURE_ENVIRONMENTS-k)*math.log1p(-p)
    )/e16.FUTURE_ENVIRONMENTS


def _stratified_bootstrap(values,blocks,seed):
    values=np.asarray(values,dtype=float)
    blocks=np.asarray(blocks,dtype=int)
    rng=np.random.default_rng(seed)
    by_block={
        b:np.where(blocks==b)[0]
        for b in range(4)
    }
    means=np.empty(BOOTSTRAP_REPS,dtype=float)
    done=0
    chunk=5000
    while done<BOOTSTRAP_REPS:
        nrep=min(chunk,BOOTSTRAP_REPS-done)
        sums=np.zeros(nrep,dtype=float)
        total=0
        for b in range(4):
            idx=by_block[b]
            draws=rng.integers(
                0,len(idx),size=(nrep,len(idx))
            )
            sums+=np.sum(values[idx[draws]],axis=1)
            total+=len(idx)
        means[done:done+nrep]=sums/total
        done+=nrep
    return {
        "mean":float(np.mean(values)),
        "lower95_one_sided":float(np.quantile(means,.05)),
        "two_sided_ci95":[
            float(np.quantile(means,.025)),
            float(np.quantile(means,.975)),
        ],
    }


def main():
    rows=[
        json.loads(x)
        for x in OUTCOME_ROWS.read_text().splitlines()
        if x.strip() and json.loads(x).get("primary_eligible")
    ]
    if len(rows)!=195:
        raise AssertionError(f"expected 195 primary rows, got {len(rows)}")

    with get_context("fork").Pool(4) as pool:
        contexts=pool.map(_context_boundaries,rows)
    by_root={r["root"]:r for r in contexts}

    results={}
    blocks=np.asarray([r["block"] for r in rows],dtype=int)

    # q50 frozen loss is common to all comparisons.
    q50_loss=np.asarray([
        _log_loss(
            r["reexpression_count"],
            r["predictions"]["q50"],
        )
        for r in rows
    ],dtype=float)

    b16=None
    loss16=None

    for j,k in enumerate(SIZES):
        subset=ORDER[:k]
        bvals=[]
        losses=[]
        probs=[]

        for row in rows:
            vals=np.asarray(
                by_root[row["root"]]["context_boundaries"],
                dtype=float,
            )
            bk=float(np.mean(vals[subset]))
            tmp=dict(row)
            tmp["boundary_mean"]=bk
            p=e16._predict(tmp,"boundary")
            bvals.append(bk)
            probs.append(p)
            losses.append(_log_loss(row["reexpression_count"],p))

        bvals=np.asarray(bvals,dtype=float)
        losses=np.asarray(losses,dtype=float)
        probs=np.asarray(probs,dtype=float)

        if k==16:
            b16=bvals.copy()
            loss16=losses.copy()

        results[str(k)]={
            "subset_indices":subset,
            "mean_log_loss":float(np.mean(losses)),
            "mean_predicted_probability":float(np.mean(probs)),
            "q50_advantage_bootstrap":_stratified_bootstrap(
                q50_loss-losses,
                blocks,
                BOOTSTRAP_SEED+j,
            ),
            "_bvals":bvals,
            "_losses":losses,
        }

    assert b16 is not None and loss16 is not None

    candidate=None
    for k in SIZES:
        r=results[str(k)]
        bvals=r.pop("_bvals")
        losses=r.pop("_losses")

        rho=spearmanr(bvals,b16)
        degradation=float(np.mean(losses-loss16))
        bootstrap_vs_16=_stratified_bootstrap(
            loss16-losses,
            blocks,
            BOOTSTRAP_SEED+100+k,
        )
        # loss16-lossk: negative means k is worse.
        r["coordinate_fidelity_to_16"]={
            "spearman_rho":float(rho.statistic),
            "p_two_sided_descriptive":float(rho.pvalue),
        }
        r["mean_log_loss_degradation_vs_16"]=degradation
        r["loss16_minus_lossk_bootstrap"]=bootstrap_vs_16
        passes=(
            float(rho.statistic)>=MIN_COORD_RHO
            and degradation<=MAX_DEGRADATION
            and r["q50_advantage_bootstrap"]["lower95_one_sided"]>0.0
        )
        r["passes_fixed_compression_gate"]=passes
        if candidate is None and passes:
            candidate=k

    output={
        "status":"SPENT_DEVELOPMENT_ONLY",
        "formal_ei_basin016_verdict":"SUPPORT_UNCHANGED",
        "fixed_hash_order":ORDER,
        "fixed_nested_subsets":{
            str(k):ORDER[:k] for k in SIZES
        },
        "compression_gate":{
            "min_spearman_to_B16":MIN_COORD_RHO,
            "max_mean_log_loss_degradation_vs_16":MAX_DEGRADATION,
            "q50_advantage_lower95_must_exceed_zero":True,
        },
        "primary_states":len(rows),
        "results":results,
        "smallest_passing_k":candidate,
        "interpretation":(
            "The selected k is a spent-development candidate only. "
            "Fresh validation is required before claiming compression."
        ),
    }

    print(json.dumps(output,indent=2,sort_keys=True))
    OUT.write_text(
        json.dumps(output,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
