#!/usr/bin/env python3
"""Spent-state EI-BASIN-012 step-0 slow-imprint diagnostic.

Descriptive only. Does not alter EI-BASIN-012 NO-SUPPORT verdict.
"""

from __future__ import annotations

import json
import statistics
from pathlib import Path

import numpy as np

import ei_basin012_postwash_causal as e12

ROWS=Path("runs/ei-basin012-postwash-causal-heldout-v1/rows.jsonl")


def main():
    raw=[
        json.loads(line)
        for line in ROWS.read_text().splitlines()
        if line.strip()
    ]
    primary=[
        row for row in raw
        if row.get("primary_state") is not None
        and row.get("primary_exclusion_reason") is None
    ]

    old_slow=[]
    new_slow=[]
    pair_state=[]
    old_fast=[]
    new_fast=[]
    selected_envs=0

    for row in primary:
        root=row["root"]
        state,failure=e12._with_discovery_namespace(root)
        if state is None:
            raise AssertionError((root,failure))

        expected=row["primary_state"]["selected_environment_indices"]
        for environment in expected:
            intervention,failure=e12._postwash_intervention(
                root,environment,state
            )
            if intervention is None:
                raise AssertionError((root,environment,failure))

            low_old,low_new,_=e12._apply_step0_common_chapter(
                state,intervention,"low"
            )
            high_old,high_new,_=e12._apply_step0_common_chapter(
                state,intervention,"high"
            )

            d_old=float(np.linalg.norm(low_old.s-high_old.s))
            d_new=float(np.linalg.norm(low_new.s-high_new.s))
            d_pair=float(np.linalg.norm(
                np.concatenate([low_old.s,low_new.s])
                -np.concatenate([high_old.s,high_new.s])
            ))
            f_old=float(np.linalg.norm(low_old.f-high_old.f))
            f_new=float(np.linalg.norm(low_new.f-high_new.f))

            old_slow.append(d_old)
            new_slow.append(d_new)
            pair_state.append(d_pair)
            old_fast.append(f_old)
            new_fast.append(f_new)
            selected_envs+=1

    def summary(values):
        arr=np.asarray(values,dtype=float)
        return {
            "min":float(np.min(arr)),
            "q10":float(np.quantile(arr,.10)),
            "median":float(np.median(arr)),
            "mean":float(np.mean(arr)),
            "q90":float(np.quantile(arr,.90)),
            "max":float(np.max(arr)),
            "zero_count":int(np.sum(arr<=1e-15)),
        }

    result={
        "states":len(primary),
        "selected_environments":selected_envs,
        "corresponding_old_branch_slow_arm_distance":summary(old_slow),
        "corresponding_new_branch_slow_arm_distance":summary(new_slow),
        "joint_slow_pair_arm_distance":summary(pair_state),
        "corresponding_old_branch_fast_arm_distance":summary(old_fast),
        "corresponding_new_branch_fast_arm_distance":summary(new_fast),
    }

    print(json.dumps(result,indent=2,sort_keys=True))
    Path(
        "runs/ei-basin012-postwash-causal-heldout-v1/"
        "step0_slow_imprint_diagnostic.json"
    ).write_text(
        json.dumps(result,indent=2,sort_keys=True)+"\n",
        encoding="utf-8",
    )


if __name__=="__main__":
    main()
