#!/usr/bin/env python3
"""Spent EI-BASIN-019 transfer-failure decomposition.

Uses only already-spent N6/N8/N10 fresh populations. No new outcome namespace
is opened and no model is refit.
"""

from __future__ import annotations

import json
import math
from multiprocessing import get_context
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9

B8=set(e18.B8_INDICES)

SOURCES={
    "n6":Path("runs/ei-basin019-poolsize-n6-heldout-v1/outcome_rows.jsonl"),
    "n8":Path("runs/ei-basin018-eight-context-heldout-v1/outcome_rows.jsonl"),
    "n10":Path("runs/ei-basin019-poolsize-n10-heldout-v1/outcome_rows.jsonl"),
}
OUT=Path(
    "runs/ei-basin019-poolsize-transfer-diagnostic-v1.json"
)


def _load(path):
    return [
        json.loads(x)
        for x in path.read_text().splitlines()
        if x.strip()
    ]


def _restore(regime,row):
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
        raise AssertionError((regime,root,"nonfinite boundary values"))

    basis,kept,all_singular=e9.e6.observability._canonical_basis(
        state["life"]
    )
    return state,np.asarray(vals,dtype=float),kept,all_singular


def _state_diag(job):
    regime,row=job
    state,vals,kept,all_singular=_restore(regime,row)

    b8=float(np.mean(vals[list(e18.B8_INDICES)]))
    omitted=np.asarray(
        [vals[i] for i in range(len(vals)) if i not in B8],
        dtype=float,
    )
    b_omit=float(np.mean(omitted))
    b16=float(np.mean(vals))

    if abs(b8-float(row["b8"]))>1e-12:
        raise AssertionError((regime,row["root"],"b8 mismatch"))
    if abs(b16-float(row["b16"]))>1e-12:
        raise AssertionError((regime,row["root"],"b16 mismatch"))

    k=int(row["reexpression_count"])
    n=16
    observed=k/n

    losses={}
    for name,p in row["predictions"].items():
        losses[name]=-(
            k*math.log(p)+(n-k)*math.log1p(-p)
        )/n

    return {
        "regime":regime,
        "root":row["root"],
        "block":row["block"],
        "basis_rank":len(kept),
        "kept_singular_min":float(np.min(kept)),
        "kept_singular_max":float(np.max(kept)),
        "kept_condition_ratio":float(np.min(kept)/np.max(kept)),
        "context_mean":b16,
        "context_std":float(np.std(vals,ddof=0)),
        "context_iqr":float(np.quantile(vals,.75)-np.quantile(vals,.25)),
        "context_range":float(np.max(vals)-np.min(vals)),
        "context_positive_fraction":float(np.mean(vals>0)),
        "b8":b8,
        "b16":b16,
        "b8_minus_b16":b8-b16,
        "abs_b8_minus_b16":abs(b8-b16),
        "selected_mean":b8,
        "omitted_mean":b_omit,
        "selected_minus_omitted":b8-b_omit,
        "prediction_b8":float(row["predictions"]["b8"]),
        "prediction_b16":float(row["predictions"]["b16"]),
        "prediction_q50":float(row["predictions"]["q50"]),
        "prediction_abs_b8_b16":abs(
            float(row["predictions"]["b8"])
            -float(row["predictions"]["b16"])
        ),
        "observed_rate":observed,
        "calibration_bias_b8":float(row["predictions"]["b8"])-observed,
        "calibration_bias_b16":float(row["predictions"]["b16"])-observed,
        "calibration_bias_q50":float(row["predictions"]["q50"])-observed,
        "loss_q50":losses["q50"],
        "loss_b8":losses["b8"],
        "loss_b16":losses["b16"],
        "loss_b8_minus_b16":losses["b8"]-losses["b16"],
        "loss_q50_minus_b8":losses["q50"]-losses["b8"],
    }


def _q(xs,q):
    return float(np.quantile(np.asarray(xs,dtype=float),q))


def _rho(rows,a,b):
    rr=spearmanr([r[a] for r in rows],[r[b] for r in rows])
    return float(rr.statistic)


def _summary(rows,regime):
    rs=[r for r in rows if r["regime"]==regime]

    rank_counts={}
    for r in rs:
        rank_counts[str(r["basis_rank"])]=rank_counts.get(
            str(r["basis_rank"]),0
        )+1

    def mean(key):
        return float(np.mean([r[key] for r in rs]))

    def median(key):
        return float(np.median([r[key] for r in rs]))

    return {
        "regime":regime,
        "n":len(rs),
        "basis_rank_counts":rank_counts,
        "basis_rank_mean":mean("basis_rank"),
        "kept_condition_ratio_median":median("kept_condition_ratio"),
        "context_std":{
            "mean":mean("context_std"),
            "median":median("context_std"),
            "q90":_q([r["context_std"] for r in rs],.9),
        },
        "context_iqr_median":median("context_iqr"),
        "context_range_median":median("context_range"),
        "context_positive_fraction_mean":mean("context_positive_fraction"),
        "coordinate_compression_error":{
            "signed_b8_minus_b16_mean":mean("b8_minus_b16"),
            "abs_mean":mean("abs_b8_minus_b16"),
            "abs_median":median("abs_b8_minus_b16"),
            "abs_q90":_q([r["abs_b8_minus_b16"] for r in rs],.9),
            "selected_minus_omitted_mean":mean("selected_minus_omitted"),
            "prediction_abs_mean":mean("prediction_abs_b8_b16"),
            "prediction_abs_median":median("prediction_abs_b8_b16"),
        },
        "observed_rate_mean":mean("observed_rate"),
        "mean_predicted_probability":{
            "q50":mean("prediction_q50"),
            "b8":mean("prediction_b8"),
            "b16":mean("prediction_b16"),
        },
        "mean_calibration_bias":{
            "q50":mean("calibration_bias_q50"),
            "b8":mean("calibration_bias_b8"),
            "b16":mean("calibration_bias_b16"),
        },
        "mean_log_loss":{
            "q50":mean("loss_q50"),
            "b8":mean("loss_b8"),
            "b16":mean("loss_b16"),
        },
        "mean_loss_contrasts":{
            "q50_minus_b8":mean("loss_q50_minus_b8"),
            "b8_minus_b16":mean("loss_b8_minus_b16"),
        },
        "diagnostic_rank_correlations":{
            "context_std_vs_b8_minus_b16_loss":_rho(
                rs,"context_std","loss_b8_minus_b16"
            ),
            "abs_coordinate_error_vs_b8_minus_b16_loss":_rho(
                rs,"abs_b8_minus_b16","loss_b8_minus_b16"
            ),
            "prediction_abs_error_vs_b8_minus_b16_loss":_rho(
                rs,"prediction_abs_b8_b16","loss_b8_minus_b16"
            ),
        },
    }


def main():
    source_rows={
        regime:_load(path)
        for regime,path in SOURCES.items()
    }
    jobs=[
        (regime,row)
        for regime,rows in source_rows.items()
        for row in rows
        if row["primary_eligible"]
    ]

    with get_context("fork").Pool(8) as pool:
        rows=pool.map(_state_diag,jobs)

    summaries=[
        _summary(rows,regime)
        for regime in ("n6","n8","n10")
    ]

    output={
        "status":"SPENT_DIAGNOSTIC_ONLY",
        "fresh_verdicts_unchanged":{
            "n6":"TRANSFER-SUPPORT",
            "n8":"EI-BASIN-018 SUPPORT",
            "n10":"TRANSFER-NO-SUPPORT",
            "ei_basin019_overall":"NO-SUPPORT",
        },
        "questions":[
            "Does within-state calibration-context dispersion grow with pool size?",
            "Does B8-B16 compression error grow enough to explain N10 loss?",
            "Does canonical decision-relevant basis rank change with pool size?",
            "Does B16 itself retain useful frozen prediction in N10?",
        ],
        "summaries":summaries,
        "rows":rows,
    }

    OUT.write_text(
        json.dumps(output,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "status":output["status"],
        "summaries":summaries,
    },indent=2,sort_keys=True))


if __name__=="__main__":
    main()
