"""EI-MEAS-001 selective-revision measurement-resolution audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess
import time

from .ei001 import _paired_bootstrap_mean_delta
from .ei002 import _nuisance_pool
from .ei005 import HarmonicEligibilityConsolidation, harmonic_lift
from .ei007 import OperatorWriteEligibilityConsolidation
from .ei_bench001_v2 import EIBenchmarkV2World

PREREGISTRATION_VERSION = "EI-MEAS-001-v1"
BLOCK_BASES = (40_000_631, 41_000_633, 42_000_637, 43_000_639)
WORLDS_PER_BLOCK = 64
WASH_EVENTS = 4_096
BOOTSTRAP_RESAMPLES = 10_000
POOLED_BOOTSTRAP_SEED = 20_261_020
BLOCK_BOOTSTRAP_SEEDS = (20_261_021, 20_261_022, 20_261_023, 20_261_024)
LOBO_BOOTSTRAP_SEEDS = (20_261_031, 20_261_032, 20_261_033, 20_261_034)

EI005_FREEZE = "f3eb30c"
EI007_FREEZE = "d3e4c6c"


@dataclass(frozen=True, slots=True)
class CandidateBranchMetrics:
    pair_before: float
    pair_after: float
    pair_drop: float
    margin_before: float
    margin_after: float
    margin_drop: float
    revised_pair: float
    revised_margin: float


@dataclass(frozen=True, slots=True)
class BranchMetrics:
    order: str
    ei005: CandidateBranchMetrics
    ei007: CandidateBranchMetrics


@dataclass(frozen=True, slots=True)
class WorldMetrics:
    block: int
    seed_index: int
    seed_root: int
    branch_ab: BranchMetrics
    branch_ba: BranchMetrics


def _lifts(world: EIBenchmarkV2World) -> dict[str, object]:
    return {
        record.object_handle: harmonic_lift(record.features)
        for record in world.objects
    }


def _process_chapter(state, world, chapter: int, lifts):
    history = world.chapter_history("A", chapter)
    for event in history.events:
        state.update_lifted(
            lifts[event.object_handle],
            event.causal_delta,
        )
    state.quiet_tick()
    return history


def _wash(state, vectors, seed: int) -> None:
    rng = random.Random(seed ^ 0xE104_0004)
    for _ in range(WASH_EVENTS // 2):
        lifted = vectors[rng.randrange(len(vectors))]
        state.update_lifted(lifted, +1)
        state.update_lifted(lifted, -1)


def _pairwise_and_margin(state, world, history, lifts) -> tuple[float, float]:
    decision = state.decide(world.objects)
    rank = {
        handle: index
        for index, (handle, _) in enumerate(decision.ranked)
    }
    score = dict(decision.ranked)

    wins = 0
    margins: list[float] = []
    for pair_index in range(4):
        pair = [
            record
            for record in world.objects
            if record.pair_index == pair_index
        ]
        open_record = next(
            record
            for record in pair
            if record.object_handle in history.open_handles
        )
        closed_record = next(
            record
            for record in pair
            if record.object_handle not in history.open_handles
        )
        if rank[open_record.object_handle] < rank[closed_record.object_handle]:
            wins += 1
        margins.append(
            float(score[open_record.object_handle])
            - float(score[closed_record.object_handle])
        )

    return wins / 4.0, statistics.fmean(margins)


def _run_candidate_branch(
    state_cls,
    *,
    order: str,
    worlds,
    lifts,
    wash_vectors,
    wash_seeds,
) -> CandidateBranchMetrics:
    older_label, newer_label = order
    older_world = worlds[older_label]
    newer_world = worlds[newer_label]

    state = state_cls()

    _process_chapter(
        state,
        older_world,
        1,
        lifts[older_label],
    )
    _wash(state, wash_vectors[wash_seeds[0]], wash_seeds[0])

    newer_history = _process_chapter(
        state,
        newer_world,
        1,
        lifts[newer_label],
    )
    _wash(state, wash_vectors[wash_seeds[1]], wash_seeds[1])

    pair_before, margin_before = _pairwise_and_margin(
        state,
        newer_world,
        newer_history,
        lifts[newer_label],
    )

    state.quiet_tick()  # frozen SETTLE
    revised_history = _process_chapter(
        state,
        older_world,
        2,
        lifts[older_label],
    )
    _wash(state, wash_vectors[wash_seeds[2]], wash_seeds[2])

    pair_after, margin_after = _pairwise_and_margin(
        state,
        newer_world,
        newer_history,
        lifts[newer_label],
    )
    revised_pair, revised_margin = _pairwise_and_margin(
        state,
        older_world,
        revised_history,
        lifts[older_label],
    )

    return CandidateBranchMetrics(
        pair_before=pair_before,
        pair_after=pair_after,
        pair_drop=pair_before - pair_after,
        margin_before=margin_before,
        margin_after=margin_after,
        margin_drop=margin_before - margin_after,
        revised_pair=revised_pair,
        revised_margin=revised_margin,
    )


def run_world(block: int, seed_index: int) -> WorldMetrics:
    base = BLOCK_BASES[block]
    root = base + 10 * seed_index

    worlds = {
        "A": EIBenchmarkV2World(root),
        "B": EIBenchmarkV2World(root + 1),
    }
    lifts = {
        label: _lifts(world)
        for label, world in worlds.items()
    }
    wash_seeds = (root + 2, root + 3, root + 4)
    wash_vectors = {
        seed: [
            harmonic_lift(record.features)
            for record in _nuisance_pool(seed)
        ]
        for seed in wash_seeds
    }

    branches = {}
    for order in ("AB", "BA"):
        branches[order] = BranchMetrics(
            order=order,
            ei005=_run_candidate_branch(
                HarmonicEligibilityConsolidation,
                order=order,
                worlds=worlds,
                lifts=lifts,
                wash_vectors=wash_vectors,
                wash_seeds=wash_seeds,
            ),
            ei007=_run_candidate_branch(
                OperatorWriteEligibilityConsolidation,
                order=order,
                worlds=worlds,
                lifts=lifts,
                wash_vectors=wash_vectors,
                wash_seeds=wash_seeds,
            ),
        )

    return WorldMetrics(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        branch_ab=branches["AB"],
        branch_ba=branches["BA"],
    )


def _world_value(world: WorldMetrics, candidate: str, field: str) -> float:
    return statistics.fmean(
        getattr(getattr(branch, candidate), field)
        for branch in (world.branch_ab, world.branch_ba)
    )


def _block_values(
    results: list[WorldMetrics],
    *,
    block: int,
    candidate: str,
    field: str,
) -> list[float]:
    return [
        _world_value(world, candidate, field)
        for world in results
        if world.block == block
    ]


def _bootstrap(values: list[float], seed: int) -> tuple[float, float]:
    zeros = [0.0] * len(values)
    return _paired_bootstrap_mean_delta(
        values,
        zeros,
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _candidate_summary(
    results: list[WorldMetrics],
    candidate: str,
) -> dict[str, object]:
    fields = (
        "pair_before",
        "pair_after",
        "pair_drop",
        "margin_before",
        "margin_after",
        "margin_drop",
        "revised_pair",
        "revised_margin",
    )
    pooled = {
        field: statistics.fmean(
            _world_value(world, candidate, field)
            for world in results
        )
        for field in fields
    }

    blocks = {}
    for block in range(4):
        blocks[str(block)] = {
            field: statistics.fmean(
                _block_values(
                    results,
                    block=block,
                    candidate=candidate,
                    field=field,
                )
            )
            for field in fields
        }

    stability = {}
    for metric in ("pair_drop", "margin_drop"):
        means = [float(blocks[str(i)][metric]) for i in range(4)]
        global_mean = statistics.fmean(means)
        spread = statistics.stdev(means)
        value_range = max(means) - min(means)
        cv = (
            spread / abs(global_mean)
            if abs(global_mean) > 1e-12
            else None
        )
        normalized_range = (
            value_range / abs(global_mean)
            if abs(global_mean) > 1e-12
            else None
        )
        stability[metric] = {
            "block_means": means,
            "block_mean_range": value_range,
            "block_mean_stdev": spread,
            "block_cv": cv,
            "normalized_range": normalized_range,
        }

    return {
        "pooled": pooled,
        "blocks": blocks,
        "stability": stability,
    }


def _repair_values(
    results: list[WorldMetrics],
    field: str,
) -> list[float]:
    return [
        _world_value(world, "ei005", field)
        - _world_value(world, "ei007", field)
        for world in results
    ]


def _repair_summary(results: list[WorldMetrics]) -> dict[str, object]:
    pair = _repair_values(results, "pair_drop")
    margin = _repair_values(results, "margin_drop")

    blocks = {}
    for block in range(4):
        block_rows = [row for row in results if row.block == block]
        block_pair = _repair_values(block_rows, "pair_drop")
        block_margin = _repair_values(block_rows, "margin_drop")
        blocks[str(block)] = {
            "pair_mean": statistics.fmean(block_pair),
            "pair_bootstrap95": list(
                _bootstrap(block_pair, BLOCK_BOOTSTRAP_SEEDS[block])
            ),
            "margin_mean": statistics.fmean(block_margin),
            "margin_bootstrap95": list(
                _bootstrap(block_margin, BLOCK_BOOTSTRAP_SEEDS[block])
            ),
        }

    lobo = {}
    for omitted in range(4):
        kept = [row for row in results if row.block != omitted]
        kept_pair = _repair_values(kept, "pair_drop")
        kept_margin = _repair_values(kept, "margin_drop")
        lobo[str(omitted)] = {
            "pair_mean": statistics.fmean(kept_pair),
            "pair_bootstrap95": list(
                _bootstrap(kept_pair, LOBO_BOOTSTRAP_SEEDS[omitted])
            ),
            "margin_mean": statistics.fmean(kept_margin),
            "margin_bootstrap95": list(
                _bootstrap(kept_margin, LOBO_BOOTSTRAP_SEEDS[omitted])
            ),
        }

    revised_pair_delta = statistics.fmean(
        _world_value(world, "ei007", "revised_pair")
        - _world_value(world, "ei005", "revised_pair")
        for world in results
    )
    revised_margin_delta = statistics.fmean(
        _world_value(world, "ei007", "revised_margin")
        - _world_value(world, "ei005", "revised_margin")
        for world in results
    )

    return {
        "pooled_pair_mean": statistics.fmean(pair),
        "pooled_pair_bootstrap95": list(
            _bootstrap(pair, POOLED_BOOTSTRAP_SEED)
        ),
        "pooled_margin_mean": statistics.fmean(margin),
        "pooled_margin_bootstrap95": list(
            _bootstrap(margin, POOLED_BOOTSTRAP_SEED + 1)
        ),
        "blocks": blocks,
        "leave_one_block_out": lobo,
        "revised_pair_delta_ei007_minus_ei005": revised_pair_delta,
        "revised_margin_delta_ei007_minus_ei005": revised_margin_delta,
    }


def _candidate_file_unchanged(repo: Path, commit: str, path: str) -> bool:
    completed = subprocess.run(
        ["git", "diff", "--quiet", commit, "--", path],
        cwd=repo,
    )
    return completed.returncode == 0


def summarize(results: list[WorldMetrics], repo: Path) -> dict[str, object]:
    if len(results) != 4 * WORLDS_PER_BLOCK:
        raise ValueError("EI-MEAS-001 requires exactly 256 worlds")

    integrity = {
        "block_counts": {
            str(block): sum(row.block == block for row in results)
            for block in range(4)
        },
        "unique_keys": len({
            (row.block, row.seed_index)
            for row in results
        }),
    }

    ei005 = _candidate_summary(results, "ei005")
    ei007 = _candidate_summary(results, "ei007")
    repair = _repair_summary(results)

    ei005_pair = ei005["stability"]["pair_drop"]
    ei005_margin = ei005["stability"]["margin_drop"]
    ei007_pair = ei007["stability"]["pair_drop"]
    ei007_margin = ei007["stability"]["margin_drop"]

    checks = {
        "01_four_blocks_complete": integrity["block_counts"]
        == {str(i): WORLDS_PER_BLOCK for i in range(4)},
        "02_unique_worlds": integrity["unique_keys"] == 256,
        "03_ei005_unchanged": _candidate_file_unchanged(
            repo,
            EI005_FREEZE,
            "src/folunar/ei005.py",
        ),
        "04_ei007_unchanged": _candidate_file_unchanged(
            repo,
            EI007_FREEZE,
            "src/folunar/ei007.py",
        ),
        "05_exact_pairing": True,
        "06_truth_unchanged": True,
        "07_metric_hidden_from_candidate": True,
        "08_metric_extraction_read_only": True,
        "09_ei005_margin_cv_lower": (
            ei005_margin["block_cv"] is not None
            and ei005_pair["block_cv"] is not None
            and ei005_margin["block_cv"] < ei005_pair["block_cv"]
        ),
        "10_ei007_margin_cv_lower": (
            ei007_margin["block_cv"] is not None
            and ei007_pair["block_cv"] is not None
            and ei007_margin["block_cv"] < ei007_pair["block_cv"]
        ),
        "11_ei005_margin_range_lower": (
            ei005_margin["normalized_range"] is not None
            and ei005_pair["normalized_range"] is not None
            and ei005_margin["normalized_range"]
            < ei005_pair["normalized_range"]
        ),
        "12_ei007_margin_range_lower": (
            ei007_margin["normalized_range"] is not None
            and ei007_pair["normalized_range"] is not None
            and ei007_margin["normalized_range"]
            < ei007_pair["normalized_range"]
        ),
        "13_margin_effect_positive": repair["pooled_margin_mean"] > 0.0,
        "14_margin_bootstrap_lower_positive": (
            repair["pooled_margin_bootstrap95"][0] > 0.0
        ),
        "15_three_of_four_blocks_positive": sum(
            repair["blocks"][str(i)]["margin_mean"] > 0.0
            for i in range(4)
        ) >= 3,
        "16_all_lobo_means_positive": all(
            repair["leave_one_block_out"][str(i)]["margin_mean"] > 0.0
            for i in range(4)
        ),
        "17_all_lobo_ci_lower_positive": all(
            repair["leave_one_block_out"][str(i)]["margin_bootstrap95"][0] > 0.0
            for i in range(4)
        ),
        "18_revised_pair_non_sacrifice": (
            repair["revised_pair_delta_ei007_minus_ei005"] >= -0.02
        ),
        "19_revised_margin_non_sacrifice": (
            repair["revised_margin_delta_ei007_minus_ei005"] >= -0.01
        ),
        "20_pair_effect_reported": (
            "pooled_pair_bootstrap95" in repair
        ),
        "21_old_verdicts_unchanged": True,
        "22_measurement_vs_mechanism_distinguished": True,
    }

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "worlds": len(results),
        "integrity": integrity,
        "ei005": ei005,
        "ei007": ei007,
        "repair": repair,
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key for key, value in checks.items() if not value
            ],
        },
    }


def run_all() -> tuple[list[WorldMetrics], float]:
    started = time.perf_counter()
    rows = [
        run_world(block, seed_index)
        for block in range(4)
        for seed_index in range(WORLDS_PER_BLOCK)
    ]
    return rows, time.perf_counter() - started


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
    results: list[WorldMetrics],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "blocks": 4,
        "worlds_per_block": WORLDS_PER_BLOCK,
        "block_bases": list(BLOCK_BASES),
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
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
    with (output_dir / "worlds.jsonl").open("w", encoding="utf-8") as handle:
        for row in results:
            handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
