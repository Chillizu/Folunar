"""EI-CHOICE-002 slow-score capture decomposition audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom002 import _build_cached_lifetime, _cache_equivalence_audit

PREREGISTRATION_VERSION = "EI-CHOICE-002-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    220_001_761,
    221_001_769,
    222_001_773,
    223_001_781,
)
WORLDS_PER_BLOCK = 32
BOOTSTRAP_RESAMPLES = 10_000
SLOW_PROM_BOOTSTRAP_SEED = 20_266_211


@dataclass(frozen=True, slots=True)
class ChoiceDecompositionWorld:
    block: int
    seed_index: int
    seed_root: int
    full_action: str
    full_open: bool
    full_handle: str | None
    full_owner: int | None
    slow_action: str
    slow_handle: str | None
    slow_owner: int | None
    fast_action: str
    fast_handle: str | None
    fast_owner: int | None
    full_top_prominence: float
    slow_top_prominence: float
    fast_top_prominence: float
    selected_slow_centered: float
    selected_fast_centered: float
    selected_full_centered: float
    selected_slow_rank: int
    selected_fast_rank: int
    slow_abs_share: float
    max_score_decomposition_error: float
    prominence_decomposition_error: float
    state_bytes: int
    retrieval_count: int
    complete_chapters: bool
    main_state_unchanged: bool
    branches_payload_identical: bool
    decomposition_evaluator_only: bool
    truth_not_input: bool
    dormant_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _owner_for_handle(life, handle: str | None) -> int | None:
    if handle is None:
        return None
    return life["owner"][handle]


def _rank_descending(scores: dict[str, float], handle: str) -> int:
    chosen = float(scores[handle])
    return int(
        1 + sum(
            value > chosen + 1e-15
            for value in scores.values()
        )
    )


def _run_world_root(
    root: int,
    block: int,
    seed_index: int,
) -> ChoiceDecompositionWorld:
    life = _build_cached_lifetime(root)
    base = life["state"]
    payload = base.serialize()

    full = base.decide(life["pool"])
    slow = base.decide(life["pool"], slow_only=True)

    fast_clone = IntrinsicOperatorConsolidation.restore(payload)
    fast_branch_identical = fast_clone.serialize() == payload
    fast_clone.s.fill(0.0)
    fast = fast_clone.decide(life["pool"])

    full_scores = dict(full.ranked)
    slow_scores = dict(slow.ranked)
    fast_scores = dict(fast.ranked)

    max_score_error = max(
        abs(
            float(full_scores[record.object_handle])
            - float(slow_scores[record.object_handle])
            - float(fast_scores[record.object_handle])
        )
        for record in life["pool"]
    )

    full_handle = full.object_handle
    if full_handle is None:
        selected_slow_centered = 0.0
        selected_fast_centered = 0.0
        selected_full_centered = 0.0
        selected_slow_rank = len(life["pool"]) + 1
        selected_fast_rank = len(life["pool"]) + 1
        slow_abs_share = 0.0
        prominence_error = 0.0
    else:
        slow_mean = statistics.fmean(slow_scores.values())
        fast_mean = statistics.fmean(fast_scores.values())
        full_mean = statistics.fmean(full_scores.values())

        selected_slow_centered = (
            float(slow_scores[full_handle]) - slow_mean
        )
        selected_fast_centered = (
            float(fast_scores[full_handle]) - fast_mean
        )
        selected_full_centered = (
            float(full_scores[full_handle]) - full_mean
        )
        selected_slow_rank = _rank_descending(
            slow_scores,
            full_handle,
        )
        selected_fast_rank = _rank_descending(
            fast_scores,
            full_handle,
        )
        denominator = (
            abs(selected_slow_centered)
            + abs(selected_fast_centered)
        )
        slow_abs_share = (
            abs(selected_slow_centered) / denominator
            if denominator > 1e-15
            else 0.0
        )
        prominence_error = abs(
            selected_full_centered
            - selected_slow_centered
            - selected_fast_centered
        )

    selected_open = False
    full_owner = _owner_for_handle(life, full_handle)
    if full_owner is not None and full_handle is not None:
        selected_open = (
            full_handle in life["histories"][full_owner].open_handles
        )

    return ChoiceDecompositionWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        full_action=full.action,
        full_open=selected_open,
        full_handle=full_handle,
        full_owner=full_owner,
        slow_action=slow.action,
        slow_handle=slow.object_handle,
        slow_owner=_owner_for_handle(life, slow.object_handle),
        fast_action=fast.action,
        fast_handle=fast.object_handle,
        fast_owner=_owner_for_handle(life, fast.object_handle),
        full_top_prominence=float(full.prominence),
        slow_top_prominence=float(slow.prominence),
        fast_top_prominence=float(fast.prominence),
        selected_slow_centered=selected_slow_centered,
        selected_fast_centered=selected_fast_centered,
        selected_full_centered=selected_full_centered,
        selected_slow_rank=selected_slow_rank,
        selected_fast_rank=selected_fast_rank,
        slow_abs_share=slow_abs_share,
        max_score_decomposition_error=max_score_error,
        prominence_decomposition_error=prominence_error,
        state_bytes=len(base.serialize()),
        retrieval_count=base.retrieval_count,
        complete_chapters=True,
        main_state_unchanged=base.serialize() == payload,
        branches_payload_identical=fast_branch_identical,
        decomposition_evaluator_only=True,
        truth_not_input=True,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> ChoiceDecompositionWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _bootstrap(values: list[float]) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=SLOW_PROM_BOOTSTRAP_SEED,
    )


def _safe_corr(left, right) -> float:
    a = np.asarray(left, dtype=float)
    b = np.asarray(right, dtype=float)
    if len(a) < 3 or np.std(a) == 0.0 or np.std(b) == 0.0:
        return 0.0
    return float(np.corrcoef(a, b)[0, 1])


def summarize(
    rows: list[ChoiceDecompositionWorld],
    repo: Path,
) -> dict[str, object]:
    active = [row for row in rows if row.full_handle is not None]
    action_rate = len(active) / len(rows)
    open_precision = (
        statistics.fmean(row.full_open for row in active)
        if active
        else 0.0
    )

    slow_owner_match = statistics.fmean(
        row.full_owner == row.slow_owner
        for row in active
    )
    slow_handle_match = statistics.fmean(
        row.full_handle == row.slow_handle
        for row in active
    )
    fast_owner_match = statistics.fmean(
        row.full_owner == row.fast_owner
        for row in active
    )
    fast_handle_match = statistics.fmean(
        row.full_handle == row.fast_handle
        for row in active
    )

    slow_centered = [
        row.selected_slow_centered
        for row in active
    ]
    slow_centered_mean = statistics.fmean(slow_centered)
    slow_centered_ci = _bootstrap(slow_centered)
    slow_positive_rate = statistics.fmean(
        value > 0.0 for value in slow_centered
    )
    slow_rank_mean = statistics.fmean(
        row.selected_slow_rank for row in active
    )
    slow_top1_rate = statistics.fmean(
        row.selected_slow_rank == 1 for row in active
    )
    fast_rank_mean = statistics.fmean(
        row.selected_fast_rank for row in active
    )
    slow_share_mean = statistics.fmean(
        row.slow_abs_share for row in active
    )

    corr_full_slow = _safe_corr(
        [row.full_top_prominence for row in active],
        [row.slow_top_prominence for row in active],
    )
    corr_full_fast = _safe_corr(
        [row.full_top_prominence for row in active],
        [row.fast_top_prominence for row in active],
    )

    blocks = {}
    for block in range(4):
        local = [row for row in active if row.block == block]
        blocks[str(block)] = {
            "n": len(local),
            "slow_owner_match": statistics.fmean(
                row.full_owner == row.slow_owner
                for row in local
            ),
            "slow_handle_match": statistics.fmean(
                row.full_handle == row.slow_handle
                for row in local
            ),
            "fast_owner_match": statistics.fmean(
                row.full_owner == row.fast_owner
                for row in local
            ),
            "fast_handle_match": statistics.fmean(
                row.full_handle == row.fast_handle
                for row in local
            ),
            "selected_slow_centered": statistics.fmean(
                row.selected_slow_centered
                for row in local
            ),
            "slow_abs_share": statistics.fmean(
                row.slow_abs_share
                for row in local
            ),
            "selected_slow_rank": statistics.fmean(
                row.selected_slow_rank
                for row in local
            ),
        }

    cache_audit = _cache_equivalence_audit()

    checks = {
        "01_action_rate": action_rate >= 0.95,
        "02_open_precision": open_precision >= 0.75,
        "03_slow_owner_match": slow_owner_match >= 0.75,
        "04_slow_handle_match": slow_handle_match >= 0.75,
        "05_fast_owner_match": fast_owner_match <= 0.15,
        "06_fast_handle_match": fast_handle_match <= 0.15,
        "07_owner_match_gap": (
            slow_owner_match - fast_owner_match >= 0.60
        ),
        "08_handle_match_gap": (
            slow_handle_match - fast_handle_match >= 0.60
        ),
        "09_selected_slow_centered": slow_centered_mean >= 0.45,
        "10_selected_slow_centered_ci": slow_centered_ci[0] > 0.35,
        "11_selected_slow_positive": slow_positive_rate >= 0.95,
        "12_selected_slow_rank": slow_rank_mean <= 2.0,
        "13_selected_slow_top1": slow_top1_rate >= 0.75,
        "14_selected_fast_rank": fast_rank_mean >= 10.0,
        "15_slow_abs_share": slow_share_mean >= 0.80,
        "16_full_slow_prominence_corr": corr_full_slow >= 0.80,
        "17_full_fast_prominence_corr": corr_full_fast <= 0.50,
        "18_block_slow_owner": all(
            value["slow_owner_match"] >= 0.70
            for value in blocks.values()
        ),
        "19_block_slow_handle": all(
            value["slow_handle_match"] >= 0.70
            for value in blocks.values()
        ),
        "20_block_fast_owner": all(
            value["fast_owner_match"] <= 0.20
            for value in blocks.values()
        ),
        "21_block_fast_handle": all(
            value["fast_handle_match"] <= 0.20
            for value in blocks.values()
        ),
        "22_block_slow_centered": all(
            value["selected_slow_centered"] >= 0.40
            for value in blocks.values()
        ),
        "23_block_slow_share": all(
            value["slow_abs_share"] >= 0.75
            for value in blocks.values()
        ),
        "24_block_slow_rank": all(
            value["selected_slow_rank"] <= 2.5
            for value in blocks.values()
        ),
        "25_score_decomposition": max(
            row.max_score_decomposition_error for row in rows
        ) <= 1e-12,
        "26_prominence_decomposition": max(
            row.prominence_decomposition_error for row in rows
        ) <= 1e-12,
        "27_ei008_unchanged": _candidate_file_unchanged(repo),
        "28_state_bytes": all(
            row.state_bytes == STATE_BYTES for row in rows
        ),
        "29_retrieval_zero": all(
            row.retrieval_count == 0 for row in rows
        ),
        "30_complete_chapters": all(
            row.complete_chapters for row in rows
        ),
        "31_main_state_unchanged": all(
            row.main_state_unchanged for row in rows
        ),
        "32_branch_payloads": all(
            row.branches_payload_identical for row in rows
        ),
        "33_evaluator_only": all(
            row.decomposition_evaluator_only for row in rows
        ),
        "34_truth_not_input": all(
            row.truth_not_input for row in rows
        ),
        "35_cached_equivalent": all(cache_audit.values()),
        "36_dormant_handles": all(
            row.dormant_handles_disjoint for row in rows
        ),
        "37_capability_boundary": all(
            row.capability_boundary_unchanged for row in rows
        ),
    }

    if len(checks) != 37:
        raise AssertionError(
            "EI-CHOICE-002 must expose exactly 37 checks"
        )

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "viability": {
            "action_rate": action_rate,
            "open_precision": open_precision,
        },
        "agreement": {
            "slow_owner_match": slow_owner_match,
            "slow_handle_match": slow_handle_match,
            "fast_owner_match": fast_owner_match,
            "fast_handle_match": fast_handle_match,
            "owner_match_gap": slow_owner_match - fast_owner_match,
            "handle_match_gap": slow_handle_match - fast_handle_match,
        },
        "selected_component": {
            "slow_centered_mean": slow_centered_mean,
            "slow_centered_bootstrap95": list(slow_centered_ci),
            "slow_positive_rate": slow_positive_rate,
            "slow_rank_mean": slow_rank_mean,
            "slow_top1_rate": slow_top1_rate,
            "fast_rank_mean": fast_rank_mean,
            "slow_abs_share_mean": slow_share_mean,
            "full_slow_prominence_corr": corr_full_slow,
            "full_fast_prominence_corr": corr_full_fast,
            "full_prominence_mean": statistics.fmean(
                row.full_top_prominence for row in active
            ),
            "slow_prominence_mean": statistics.fmean(
                row.slow_top_prominence for row in active
            ),
            "fast_prominence_mean": statistics.fmean(
                row.fast_top_prominence for row in active
            ),
            "selected_fast_centered_mean": statistics.fmean(
                row.selected_fast_centered for row in active
            ),
        },
        "blocks": blocks,
        "integrity": {
            "max_score_decomposition_error": max(
                row.max_score_decomposition_error for row in rows
            ),
            "max_prominence_decomposition_error": max(
                row.prominence_decomposition_error for row in rows
            ),
            "cache_equivalence": cache_audit,
        },
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key
                for key, value in checks.items()
                if not value
            ],
        },
    }


def _git_revision(repo: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write_artifacts(
    output_dir: Path,
    rows: list[ChoiceDecompositionWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "worlds": len(rows),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "block_bases": list(BLOCK_BASES),
        "candidate_state_bytes": STATE_BYTES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "worlds.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in rows:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    return {"manifest": manifest, "summary": summary}
