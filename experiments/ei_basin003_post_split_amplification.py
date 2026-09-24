#!/usr/bin/env python3
"""Retrospective post-split amplification audit for EI-BASIN-003 k=45.

Consumes the spent-root k=45 landscape and crossing-dynamics outputs. It
separates:
1. capture-metric gating,
2. latent slow-state amplification after the first owner split,
3. behavioral persistence/reconvergence.

No fresh rollout and no prospective threshold.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import statistics


def _load(path: Path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]


def _capture_duration(owners, selected_owner):
    n = 0
    for owner in owners:
        if owner == selected_owner:
            n += 1
        else:
            break
    return n


def _runs(bits):
    out = []
    current = 0
    for bit in bits:
        if bit:
            current += 1
        elif current:
            out.append(current)
            current = 0
    if current:
        out.append(current)
    return out


def summarize(landscape_rows, dynamics_rows):
    selected = {
        int(row["root"]): int(row["selected_owner"])
        for row in landscape_rows
        if row.get("reason") == "ok"
    }

    records = []
    for world in dynamics_rows:
        root = int(world["root"])
        selected_owner = selected[root]
        for env in world["environments"]:
            if not env["owner_sequence_divergence"]:
                continue
            steps = env["steps"]
            first = int(env["first_owner_divergence"])
            old_owners = [s["old_owner"] for s in steps]
            new_owners = [s["new_owner"] for s in steps]
            old_capture = _capture_duration(old_owners, selected_owner)
            new_capture = _capture_duration(new_owners, selected_owner)

            pre_capture_streak = all(
                old_owners[i] == selected_owner and new_owners[i] == selected_owner
                for i in range(first)
            )
            exactly_one_selected_at_split = (
                (old_owners[first] == selected_owner)
                != (new_owners[first] == selected_owner)
            )
            capture_gate = pre_capture_streak and exactly_one_selected_at_split

            bits = [old_owners[i] != new_owners[i] for i in range(first, len(steps))]
            runs = _runs(bits)
            post_split_diff_count = sum(bits)
            remaining = len(bits)

            current_sep = float(steps[first]["slow_state_separation_norm"])
            if first + 1 < len(steps):
                next_sep = float(steps[first + 1]["slow_state_separation_norm"])
                slow_gain = next_sep / current_sep if current_sep > 0 else None
                next_owner_diff = bool(steps[first + 1]["owner_diff"])
                next_boundary = float(
                    steps[first + 1]["nearest_full_owner_boundary_abs_t"]
                )
            else:
                next_sep = None
                slow_gain = None
                next_owner_diff = None
                next_boundary = None

            reconvergence = None
            for i in range(first + 1, len(steps)):
                if old_owners[i] == new_owners[i]:
                    reconvergence = i
                    break

            records.append({
                "root": root,
                "environment": int(env["environment"]),
                "selected_owner": selected_owner,
                "first_owner_divergence": first,
                "capture_residual": bool(env["capture_residual"]),
                "capture_abs_diff": abs(old_capture - new_capture),
                "old_capture": old_capture,
                "new_capture": new_capture,
                "pre_capture_streak": pre_capture_streak,
                "exactly_one_selected_at_split": exactly_one_selected_at_split,
                "capture_gate": capture_gate,
                "split_owners": [old_owners[first], new_owners[first]],
                "post_split_owner_diff_count": post_split_diff_count,
                "post_split_remaining_steps": remaining,
                "post_split_owner_diff_fraction": post_split_diff_count / remaining,
                "longest_divergence_run": max(runs) if runs else 0,
                "first_reconvergence_step": reconvergence,
                "split_slow_separation": current_sep,
                "next_slow_separation": next_sep,
                "next_step_slow_separation_gain": slow_gain,
                "next_step_owner_diff": next_owner_diff,
                "next_step_owner_boundary_abs_t": next_boundary,
            })

    capture = [r for r in records if r["capture_residual"]]
    noncapture = [r for r in records if not r["capture_residual"]]
    with_next = [r for r in records if r["next_step_owner_diff"] is not None]
    immediately_persistent = [r for r in with_next if r["next_step_owner_diff"]]
    immediately_reconverged = [r for r in with_next if not r["next_step_owner_diff"]]

    gains = [
        float(r["next_step_slow_separation_gain"])
        for r in with_next
        if r["next_step_slow_separation_gain"] is not None
    ]

    return {
        "status": "EXPLORATORY_SPENT_FORMAL_ROOTS_ONLY",
        "interpretation_guard": (
            "Retrospective metric/persistence audit only; no fresh rollout, "
            "prospective threshold, or rescue of EI-BASIN-003 38/40 NO-GO."
        ),
        "population": {
            "owner_divergent_futures": len(records),
            "capture_residual_futures": len(capture),
            "capture_neutral_owner_divergent_futures": len(noncapture),
        },
        "capture_metric_gate": {
            "gate_matches_capture_residual_all_cases": all(
                bool(r["capture_residual"]) == bool(r["capture_gate"])
                for r in records
            ),
            "capture_residual_gate_true": sum(r["capture_gate"] for r in capture),
            "capture_neutral_gate_true": sum(r["capture_gate"] for r in noncapture),
            "description": (
                "capture differs iff all pre-split steps are selected-owner on "
                "both branches and exactly one branch remains selected-owner at "
                "the first split"
            ),
        },
        "latent_slow_amplification": {
            "with_next_step": len(with_next),
            "gain_gt_10_count": sum(g > 10.0 for g in gains),
            "gain_median": statistics.median(gains),
            "gain_min": min(gains),
            "gain_max": max(gains),
            "capture_gain_values": [
                r["next_step_slow_separation_gain"]
                for r in capture
                if r["next_step_slow_separation_gain"] is not None
            ],
            "capture_neutral_gain_values": [
                r["next_step_slow_separation_gain"]
                for r in noncapture
                if r["next_step_slow_separation_gain"] is not None
            ],
        },
        "behavioral_persistence": {
            "immediately_persistent": len(immediately_persistent),
            "immediately_reconverged": len(immediately_reconverged),
            "immediately_persistent_slow_gain_values": [
                r["next_step_slow_separation_gain"] for r in immediately_persistent
            ],
            "immediately_reconverged_slow_gain_values": [
                r["next_step_slow_separation_gain"] for r in immediately_reconverged
            ],
            "persistent_next_boundary_inside_count": sum(
                float(r["next_step_owner_boundary_abs_t"]) <= 1.0
                for r in immediately_persistent
            ),
            "reconverged_next_boundary_inside_count": sum(
                float(r["next_step_owner_boundary_abs_t"]) <= 1.0
                for r in immediately_reconverged
            ),
            "post_split_diff_fractions": [
                r["post_split_owner_diff_fraction"] for r in records
            ],
            "capture_post_split_diff_fractions": [
                r["post_split_owner_diff_fraction"] for r in capture
            ],
            "capture_neutral_post_split_diff_fractions": [
                r["post_split_owner_diff_fraction"] for r in noncapture
            ],
        },
        "records": records,
    }


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--landscape-rows", type=Path, required=True)
    p.add_argument("--dynamics-rows", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()

    summary = summarize(_load(a.landscape_rows), _load(a.dynamics_rows))
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (a.output / "records.jsonl").open("w", encoding="utf-8") as f:
        for row in summary["records"]:
            f.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "records"}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
