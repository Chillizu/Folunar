"""Pre-result interpretation guard for EI-BASIN-003 spent-root probes.

This module classifies an already-produced exploratory summary into the
decision bands frozen in
`docs/experiments/EI-BASIN-003-local-reaction-coordinate-decision-draft.md`.

It does not create a formal PASS/NO-GO verdict and must not be used to
retroactively redefine confirmatory thresholds.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


MIN_ELIGIBILITY_RATE = 0.50

BAND_A_MAX_MEAN_CAPTURE_DIFF = 0.10
BAND_A_MAX_CAPTURE_DIFF_FRACTION = 0.05
BAND_A_MAX_MEAN_OCCUPANCY_DIFF = 0.15
BAND_A_MAX_OCCUPANCY_DIFF_FRACTION = 0.08
BAND_A_MAX_FIRST_OWNER_DIFF_FRACTION = 0.025
BAND_A_MAX_NEXT_SAME_DIFF_FRACTION = 0.01
BAND_A_MAX_BLOCK_MEAN_CAPTURE_DIFF = 0.25
BAND_A_MAX_ENV_MEAN_CAPTURE_DIFF = 0.25

BAND_B_MAX_MEAN_CAPTURE_DIFF = 0.25
BAND_B_MAX_CAPTURE_DIFF_FRACTION = 0.10
BAND_B_MAX_FIRST_OWNER_DIFF_FRACTION = 0.05


@dataclass(frozen=True, slots=True)
class Decision:
    band: str
    interpretation: str
    integrity_ok: bool
    geometry_ok: bool
    failed_band_a: tuple[str, ...]
    failed_band_b: tuple[str, ...]

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


def _integrity_ok(summary: dict[str, Any]) -> bool:
    integrity = summary.get("integrity", {})
    required = (
        "all_equal_gap",
        "all_only_s",
        "all_post_replay_q_clear",
        "all_post_replay_rank_clear",
        "all_retrieval_zero",
        "all_state_bytes_20000",
    )
    return all(bool(integrity.get(key, False)) for key in required)


def _geometry_ok(summary: dict[str, Any]) -> bool:
    population = summary.get("population", {})
    active = int(population.get("active", 0))
    eligible = int(population.get("eligible", 0))
    if active <= 0:
        return False
    return eligible / active >= MIN_ELIGIBILITY_RATE


def classify(summary: dict[str, Any]) -> Decision:
    integrity_ok = _integrity_ok(summary)
    geometry_ok = _geometry_ok(summary)
    if not integrity_ok:
        return Decision(
            band="INVALID",
            interpretation="integrity failure; do not interpret trajectory sufficiency",
            integrity_ok=False,
            geometry_ok=geometry_ok,
            failed_band_a=("integrity",),
            failed_band_b=("integrity",),
        )
    if not geometry_ok:
        return Decision(
            band="GEOMETRY_BOUNDARY",
            interpretation=(
                "fewer than half of active worlds remain geometry-eligible; "
                "treat this as a local-domain boundary"
            ),
            integrity_ok=True,
            geometry_ok=False,
            failed_band_a=("eligibility",),
            failed_band_b=("eligibility",),
        )

    d = summary["same_gap_same_norm_divergence"]
    by_block = summary.get("by_block", {})
    by_environment = summary.get("by_environment", {})

    failed_a: list[str] = []
    if float(d["mean_pair_capture_abs_diff"]) > BAND_A_MAX_MEAN_CAPTURE_DIFF:
        failed_a.append("mean_pair_capture_abs_diff")
    if float(d["capture_diff_fraction"]) > BAND_A_MAX_CAPTURE_DIFF_FRACTION:
        failed_a.append("capture_diff_fraction")
    if float(d["mean_pair_occupancy_abs_diff"]) > BAND_A_MAX_MEAN_OCCUPANCY_DIFF:
        failed_a.append("mean_pair_occupancy_abs_diff")
    if float(d["occupancy_diff_fraction"]) > BAND_A_MAX_OCCUPANCY_DIFF_FRACTION:
        failed_a.append("occupancy_diff_fraction")
    if float(d["first_owner_diff_fraction"]) > BAND_A_MAX_FIRST_OWNER_DIFF_FRACTION:
        failed_a.append("first_owner_diff_fraction")
    if float(d["next_same_diff_fraction"]) > BAND_A_MAX_NEXT_SAME_DIFF_FRACTION:
        failed_a.append("next_same_diff_fraction")

    max_block = max(
        (float(x["mean_pair_capture_abs_diff"]) for x in by_block.values()),
        default=0.0,
    )
    if max_block > BAND_A_MAX_BLOCK_MEAN_CAPTURE_DIFF:
        failed_a.append("block_mean_pair_capture_abs_diff")

    max_environment = max(
        (
            float(x["mean_pair_capture_abs_diff"])
            for x in by_environment.values()
        ),
        default=0.0,
    )
    if max_environment > BAND_A_MAX_ENV_MEAN_CAPTURE_DIFF:
        failed_a.append("environment_mean_pair_capture_abs_diff")

    if not failed_a:
        return Decision(
            band="A",
            interpretation=(
                "strong local reaction-coordinate feasibility; a fresh-seed "
                "formal local-sufficiency contract is scientifically plausible"
            ),
            integrity_ok=True,
            geometry_ok=True,
            failed_band_a=(),
            failed_band_b=(),
        )

    failed_b: list[str] = []
    if float(d["mean_pair_capture_abs_diff"]) > BAND_B_MAX_MEAN_CAPTURE_DIFF:
        failed_b.append("mean_pair_capture_abs_diff")
    if float(d["capture_diff_fraction"]) > BAND_B_MAX_CAPTURE_DIFF_FRACTION:
        failed_b.append("capture_diff_fraction")
    if float(d["first_owner_diff_fraction"]) > BAND_B_MAX_FIRST_OWNER_DIFF_FRACTION:
        failed_b.append("first_owner_diff_fraction")

    if not failed_b:
        return Decision(
            band="B",
            interpretation=(
                "G remains a useful scalar coordinate but higher-dimensional "
                "residue is visible; characterize the residual instead of "
                "preregistering scalar sufficiency"
            ),
            integrity_ok=True,
            geometry_ok=True,
            failed_band_a=tuple(failed_a),
            failed_band_b=(),
        )

    return Decision(
        band="C",
        interpretation=(
            "the scalar approximation materially breaks in the tested "
            "neighborhood; target residual-coordinate identification"
        ),
        integrity_ok=True,
        geometry_ok=True,
        failed_band_a=tuple(failed_a),
        failed_band_b=tuple(failed_b),
    )
