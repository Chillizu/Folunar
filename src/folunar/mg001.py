"""Execution and analysis for the frozen MG-001 v1 baseline ladder."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time
from typing import Iterable

from .baselines import EpisodicTopKBaseline, RecentContextBaseline
from .room import ROOM_GENERATOR_VERSION, RoomContinuumWorld
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "MG-001-v1"
FROZEN_DELAYS = (100, 1_000, 10_000, 100_000)
FROZEN_SEEDS_PER_DELAY = 128
B0_CAPACITY = 16
B1_CAPACITY = 64
B2_CAPACITY = 16
B2_TOP_K = 1
BOOTSTRAP_SEED = 20_260_918
BOOTSTRAP_RESAMPLES = 10_000


@dataclass(frozen=True, slots=True)
class TrialResult:
    delay: int
    seed_index: int
    world_seed: int
    baseline: str
    correct: bool
    action: str
    retrieval_hit: bool
    false_intrusion: bool
    retrieved_memory_ids: tuple[str, ...]
    active_context_size: int
    storage_size: int
    target_absent_from_active_context: bool


def derive_world_seed(delay_index: int, seed_index: int) -> int:
    return 1_000_003 * (delay_index + 1) + seed_index


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        raise ValueError("n must be > 0")
    p = successes / n
    denom = 1 + (z * z / n)
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n)
    return ((centre - margin) / denom, (centre + margin) / denom)


def paired_bootstrap_delta(
    candidate: list[bool],
    comparator: list[bool],
    *,
    resamples: int = BOOTSTRAP_RESAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> tuple[float, float]:
    if len(candidate) != len(comparator) or not candidate:
        raise ValueError("paired samples must have equal non-zero length")
    rng = random.Random(seed)
    n = len(candidate)
    deltas: list[float] = []
    for _ in range(resamples):
        total = 0
        for _ in range(n):
            index = rng.randrange(n)
            total += int(candidate[index]) - int(comparator[index])
        deltas.append(total / n)
    deltas.sort()
    lower = deltas[int(0.025 * (resamples - 1))]
    upper = deltas[int(0.975 * (resamples - 1))]
    return lower, upper


def _git_revision(repo: Path) -> str:
    try:
        completed = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return completed.stdout.strip()


def run_trial(
    *,
    delay: int,
    delay_index: int,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> list[TrialResult]:
    world_seed = derive_world_seed(delay_index, seed_index)
    world = RoomContinuumWorld(world_seed)
    agents = (
        RecentContextBaseline(name="B0", capacity=B0_CAPACITY),
        RecentContextBaseline(name="B1", capacity=B1_CAPACITY),
        EpisodicTopKBaseline(active_capacity=B2_CAPACITY, top_k=B2_TOP_K),
    )

    for rule in world.distractors(start_step=0, count=world.exposure_step):
        for agent in agents:
            agent.observe(rule)

    target = world.target_rule
    for agent in agents:
        agent.observe(target)

    for rule in world.distractors(
        start_step=world.exposure_step + 1,
        count=delay,
    ):
        for agent in agents:
            agent.observe(rule)

    opportunity = world.opportunity(delay)
    results: list[TrialResult] = []

    for agent in agents:
        target_absent = not agent.contains(target.memory_id)
        if not target_absent:
            raise AssertionError(
                f"{agent.name}: target exposure leaked into active context at delay {delay}"
            )

        decision = agent.decide(opportunity)
        verification = world.verify(opportunity, decision.action)
        trial = TrialResult(
            delay=delay,
            seed_index=seed_index,
            world_seed=world_seed,
            baseline=agent.name,
            correct=verification.correct,
            action=decision.action,
            retrieval_hit=decision.retrieval_hit,
            false_intrusion=decision.false_intrusion,
            retrieved_memory_ids=decision.retrieved_memory_ids,
            active_context_size=agent.active_context_size,
            storage_size=agent.storage_size,
            target_absent_from_active_context=target_absent,
        )
        results.append(trial)

        if trace_log is not None:
            trace_log.append(
                TraceEvent(
                    run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
                    episode_id=f"delay-{delay}-seed-{seed_index}",
                    step=opportunity.step,
                    observation_hash=opportunity.observation_hash(),
                    action=decision.action,
                    effect={"metadata_intact": verification.metadata_intact},
                    world_prediction={},
                    actual_outcome={
                        "metadata_intact": verification.metadata_intact,
                        "chosen_option": verification.chosen_option,
                    },
                    retrieved_memory_ids=list(decision.retrieved_memory_ids),
                    fast_state_checkpoint=None,
                    policy_version=f"{agent.name}-frozen-v1",
                    permission_decision="allow",
                    external_artifact_changes=(
                        []
                        if verification.metadata_intact
                        else [{"artifact": "metadata", "change": "corrupted"}]
                    ),
                    verifier_result={
                        "correct": verification.correct,
                        "target_memory_id": target.memory_id,
                        "target_causal_key_hash": _causal_key_hash(target.causal_key),
                    },
                )
            )

    return results


def _causal_key_hash(causal_key: tuple[str, str, str]) -> str:
    payload = "|".join(causal_key)
    return "sha256:" + __import__("hashlib").sha256(payload.encode("utf-8")).hexdigest()


def run_experiment(
    *,
    delays: Iterable[int],
    seeds_per_delay: int,
    trace_path: Path | None = None,
) -> tuple[list[TrialResult], float]:
    started = time.perf_counter()
    trace_log = TraceLog(trace_path) if trace_path is not None else None
    results: list[TrialResult] = []
    for delay_index, delay in enumerate(delays):
        for seed_index in range(seeds_per_delay):
            results.extend(
                run_trial(
                    delay=delay,
                    delay_index=delay_index,
                    seed_index=seed_index,
                    trace_log=trace_log,
                )
            )
    return results, time.perf_counter() - started


def summarize(results: list[TrialResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    delays = sorted({row.delay for row in results})
    by_delay: dict[str, object] = {}
    for delay in delays:
        rows = [row for row in results if row.delay == delay]
        baseline_stats: dict[str, object] = {}
        success_vectors: dict[str, list[bool]] = {}
        for baseline in ("B0", "B1", "B2"):
            baseline_rows = [row for row in rows if row.baseline == baseline]
            successes = sum(row.correct for row in baseline_rows)
            n = len(baseline_rows)
            success_vectors[baseline] = [row.correct for row in baseline_rows]
            interval = wilson_interval(successes, n)
            baseline_stats[baseline] = {
                "successes": successes,
                "n": n,
                "rate": successes / n,
                "wilson95": list(interval),
                "retrieval_hits": sum(row.retrieval_hit for row in baseline_rows),
                "false_intrusions": sum(row.false_intrusion for row in baseline_rows),
                "false_intrusion_rate": (
                    sum(row.false_intrusion for row in baseline_rows) / n
                ),
                "mean_storage_size": statistics.fmean(
                    row.storage_size for row in baseline_rows
                ),
                "active_context_capacity_observed": max(
                    row.active_context_size for row in baseline_rows
                ),
                "target_absent_all": all(
                    row.target_absent_from_active_context for row in baseline_rows
                ),
            }

        strongest = max(("B0", "B1"), key=lambda b: baseline_stats[b]["rate"])
        delta = baseline_stats["B2"]["rate"] - baseline_stats[strongest]["rate"]
        delta_ci = paired_bootstrap_delta(
            success_vectors["B2"],
            success_vectors[strongest],
        )
        by_delay[str(delay)] = {
            "baselines": baseline_stats,
            "strongest_recent_baseline": strongest,
            "b2_delta": delta,
            "b2_delta_paired_bootstrap95": list(delta_ci),
        }

    primary = by_delay.get("100000")
    gate: dict[str, object] | None = None
    if primary is not None:
        b2 = primary["baselines"]["B2"]
        gate_checks = {
            "b2_rate_gte_0_80": b2["rate"] >= 0.80,
            "delta_gte_0_10": primary["b2_delta"] >= 0.10,
            "delta_ci_lower_gt_0": primary["b2_delta_paired_bootstrap95"][0] > 0,
            "false_intrusion_lte_0_05": b2["false_intrusion_rate"] <= 0.05,
            "target_absent_from_active_context": b2["target_absent_all"],
        }
        gate = {
            "checks": gate_checks,
            "passes_numeric_and_leakage_checks": all(gate_checks.values()),
            "note": (
                "Evaluator/prompt leakage requires code-review confirmation and is "
                "reported separately from numeric checks."
            ),
        }

    return {"by_delay": by_delay, "primary_gate": gate}


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[TrialResult],
    elapsed_seconds: float,
    mode: str,
    repo: Path,
    seeds_per_delay: int,
    delays: tuple[int, ...],
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "mode": mode,
        "code_revision": _git_revision(repo),
        "generator_version": ROOM_GENERATOR_VERSION,
        "seed_derivation": "1000003 * (delay_index + 1) + seed_index",
        "delays": list(delays),
        "seeds_per_delay": seeds_per_delay,
        "baselines": {
            "B0": {"recent_context_capacity": B0_CAPACITY},
            "B1": {"recent_context_capacity": B1_CAPACITY},
            "B2": {
                "recent_context_capacity": B2_CAPACITY,
                "episodic_retrieval_top_k": B2_TOP_K,
            },
        },
        "bootstrap_seed": BOOTSTRAP_SEED,
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "elapsed_seconds": elapsed_seconds,
        "finished_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "trials.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(asdict(result), sort_keys=True))
            handle.write("\n")
    return {"manifest": manifest, "summary": summary}
