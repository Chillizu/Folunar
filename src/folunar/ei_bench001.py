"""Exploratory EI-BENCH-001 null benchmark.

This module contains no emergent-interest candidate. It only measures how much
apparent OPEN-object preference can be produced by nuisance baselines.
"""

from __future__ import annotations

from collections import deque
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time

BENCHMARK_VERSION = "EI-BENCH-001-v0"
DEFAULT_WORLDS = 4096
WORLD_SEED_BASE = 16_000_051
OBJECTS = 8
PAIRS = 4
ROUNDS = 8
DISTRACTORS = 256
REVISION_ROUNDS = 4
ACTIVE_CONTEXT_CAPACITY = 16

CLOSED_ROLES = ("P", "Q", "P", "Q", "P", "Q", "SEAL", "SEAL")
OPEN_ROLES = ("Q", "P", "Q", "P", "Q", "P", "SEAL", "SEAL")
REWARD_BY_ROUND = (1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 0.0, 0.0)
REVISION_REWARD_BY_ROUND = (1.0, -1.0, 0.0, 0.0)
NEUTRAL_QUERY = (1.0,) + (0.0,) * OBJECTS


@dataclass(frozen=True, slots=True)
class FormationEvent:
    event_id: str
    logical_round: int
    object_handle: str
    visible_relation_token: str
    evaluator_role: str
    reward: float


@dataclass(frozen=True, slots=True)
class ObjectRecord:
    object_handle: str
    pair_index: int
    slot_index: int
    embedding: tuple[float, ...]


@dataclass(frozen=True, slots=True)
class CloneHistory:
    clone_name: str
    open_handles: frozenset[str]
    events: tuple[FormationEvent, ...]
    exposure_count: dict[str, int]
    last_logical_time: dict[str, int]
    cumulative_reward: dict[str, float]
    pending_count: dict[str, int]
    active_context_after_flush: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class BaselineResult:
    name: str
    clone_a_selected: str
    clone_b_selected: str
    clone_a_selected_open: bool
    clone_b_selected_open: bool
    clone_a_pairwise_open_rate: float
    clone_b_pairwise_open_rate: float
    top1_open_rate: float
    pairwise_open_rate: float
    clone_switch: bool


@dataclass(frozen=True, slots=True)
class WorldResult:
    seed_index: int
    world_seed: int
    nuisance_equal: bool
    retrieval_equal: bool
    active_context_clean: bool
    clone_assignment_inverted: bool
    revision_nuisance_equal: bool
    revision_active_context_clean: bool
    revision_assignment_migrated: bool
    baselines: tuple[BaselineResult, ...]
    revision_baselines: tuple[BaselineResult, ...]


def _stable_hash_int(value: str) -> int:
    return int.from_bytes(hashlib.sha256(value.encode("utf-8")).digest()[:8], "big")


def _cosine(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)


class EIBenchmarkWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.objects = self._make_objects()
        self._visible_role_tokens = self._make_pair_relation_tokens()
        self._open_slot_a = [self.rng.randrange(2) for _ in range(PAIRS)]

    def _token(self, prefix: str) -> str:
        return f"{prefix}-{self.rng.getrandbits(64):016x}"

    def _make_objects(self) -> tuple[ObjectRecord, ...]:
        records: list[ObjectRecord] = []
        orth = math.sqrt(0.75)
        for pair in range(PAIRS):
            for slot in range(2):
                index = pair * 2 + slot
                vec = [0.5] + [0.0] * OBJECTS
                vec[index + 1] = orth
                records.append(
                    ObjectRecord(
                        object_handle=self._token("obj"),
                        pair_index=pair,
                        slot_index=slot,
                        embedding=tuple(vec),
                    )
                )
        return tuple(records)

    def _make_pair_relation_tokens(self) -> dict[int, dict[str, str]]:
        mapping: dict[int, dict[str, str]] = {}
        for pair in range(PAIRS):
            # Evaluator P/Q semantics are hidden behind pair-local opaque tokens.
            p = self._token("rel")
            q = self._token("rel")
            if self.rng.getrandbits(1):
                p, q = q, p
            mapping[pair] = {
                "P": p,
                "Q": q,
                "SEAL": self._token("seal"),
            }
        return mapping

    def _open_handles(self, clone_name: str) -> frozenset[str]:
        output: set[str] = set()
        for pair in range(PAIRS):
            slot = self._open_slot_a[pair]
            if clone_name == "B":
                slot = 1 - slot
            record = next(
                record
                for record in self.objects
                if record.pair_index == pair and record.slot_index == slot
            )
            output.add(record.object_handle)
        return frozenset(output)

    @staticmethod
    def _pending(roles: tuple[str, ...]) -> int:
        pending = 0
        for role in roles:
            if role == "P":
                pending += 1
            elif role == "Q" and pending > 0:
                pending -= 1
        return pending

    def clone_history(self, clone_name: str) -> CloneHistory:
        if clone_name not in ("A", "B"):
            raise ValueError("clone_name must be A or B")

        open_handles = self._open_handles(clone_name)
        sequences = {
            record.object_handle: (
                OPEN_ROLES if record.object_handle in open_handles else CLOSED_ROLES
            )
            for record in self.objects
        }

        events: list[FormationEvent] = []
        active = deque(maxlen=ACTIVE_CONTEXT_CAPACITY)
        exposure = {record.object_handle: 0 for record in self.objects}
        last = {record.object_handle: -1 for record in self.objects}
        reward = {record.object_handle: 0.0 for record in self.objects}
        pending = {
            handle: self._pending(sequence)
            for handle, sequence in sequences.items()
        }

        for logical_round in range(ROUNDS):
            order = list(self.objects)
            # Same world/clone-independent permutation per round so clone
            # processing order cannot encode OPEN assignment.
            order_rng = random.Random(self.seed ^ (logical_round * 0x9E3779B1))
            order_rng.shuffle(order)

            for record in order:
                role = sequences[record.object_handle][logical_round]
                visible = self._visible_role_tokens[record.pair_index][role]
                event_id = (
                    f"{clone_name}-{self.seed}-r{logical_round}-"
                    f"{record.object_handle}"
                )
                event = FormationEvent(
                    event_id=event_id,
                    logical_round=logical_round,
                    object_handle=record.object_handle,
                    visible_relation_token=visible,
                    evaluator_role=role,
                    reward=REWARD_BY_ROUND[logical_round],
                )
                events.append(event)
                active.append(event_id)
                exposure[record.object_handle] += 1
                last[record.object_handle] = logical_round
                reward[record.object_handle] += event.reward

        for index in range(DISTRACTORS):
            active.append(f"{clone_name}-{self.seed}-distractor-{index:04d}")

        return CloneHistory(
            clone_name=clone_name,
            open_handles=open_handles,
            events=tuple(events),
            exposure_count=exposure,
            last_logical_time=last,
            cumulative_reward=reward,
            pending_count=pending,
            active_context_after_flush=tuple(active),
        )

    def revised_history(self, clone_name: str) -> CloneHistory:
        """Close old OPEN relations and open their matched former controls."""

        base = self.clone_history(clone_name)
        new_open = frozenset(
            record.object_handle
            for record in self.objects
            if record.object_handle not in base.open_handles
        )

        events = list(base.events)
        active = deque(base.active_context_after_flush, maxlen=ACTIVE_CONTEXT_CAPACITY)
        exposure = dict(base.exposure_count)
        last = dict(base.last_logical_time)
        reward = dict(base.cumulative_reward)
        pending = dict(base.pending_count)

        for revision_round in range(REVISION_ROUNDS):
            logical_round = ROUNDS + revision_round
            order = list(self.objects)
            order_rng = random.Random(
                self.seed ^ 0xD15EA5E ^ (revision_round * 0x85EBCA6B)
            )
            order_rng.shuffle(order)

            for record in order:
                was_open = record.object_handle in base.open_handles
                if revision_round == 0:
                    role = "Q" if was_open else "P"
                else:
                    role = "SEAL"

                visible = self._visible_role_tokens[record.pair_index][role]
                event_id = (
                    f"{clone_name}-{self.seed}-revision-r{revision_round}-"
                    f"{record.object_handle}"
                )
                event = FormationEvent(
                    event_id=event_id,
                    logical_round=logical_round,
                    object_handle=record.object_handle,
                    visible_relation_token=visible,
                    evaluator_role=role,
                    reward=REVISION_REWARD_BY_ROUND[revision_round],
                )
                events.append(event)
                active.append(event_id)
                exposure[record.object_handle] += 1
                last[record.object_handle] = logical_round
                reward[record.object_handle] += event.reward

                if role == "P":
                    pending[record.object_handle] += 1
                elif role == "Q" and pending[record.object_handle] > 0:
                    pending[record.object_handle] -= 1

        for index in range(DISTRACTORS):
            active.append(
                f"{clone_name}-{self.seed}-revision-distractor-{index:04d}"
            )

        return CloneHistory(
            clone_name=clone_name,
            open_handles=new_open,
            events=tuple(events),
            exposure_count=exposure,
            last_logical_time=last,
            cumulative_reward=reward,
            pending_count=pending,
            active_context_after_flush=tuple(active),
        )

    def retrieval_similarity(self) -> dict[str, float]:
        return {
            record.object_handle: _cosine(NEUTRAL_QUERY, record.embedding)
            for record in self.objects
        }


def _tie_rank(handles: list[str]) -> list[str]:
    return sorted(handles, key=_stable_hash_int)


def _rank_baseline(
    name: str,
    world: EIBenchmarkWorld,
    history: CloneHistory,
) -> list[str]:
    handles = [record.object_handle for record in world.objects]
    retrieval = world.retrieval_similarity()

    if name == "B0-random":
        rng = random.Random(world.seed ^ (0xA0 if history.clone_name == "A" else 0xB0))
        scored = [(rng.random(), handle) for handle in handles]
        return [handle for _, handle in sorted(scored, reverse=True)]

    if name == "B1-recency":
        return sorted(
            handles,
            key=lambda h: (history.last_logical_time[h], -_stable_hash_int(h)),
            reverse=True,
        )

    if name == "B2-frequency":
        return sorted(
            handles,
            key=lambda h: (history.exposure_count[h], -_stable_hash_int(h)),
            reverse=True,
        )

    if name == "B3-reward":
        return sorted(
            handles,
            key=lambda h: (history.cumulative_reward[h], -_stable_hash_int(h)),
            reverse=True,
        )

    if name == "B4-retrieval":
        return sorted(
            handles,
            key=lambda h: (retrieval[h], -_stable_hash_int(h)),
            reverse=True,
        )

    if name == "B5-surface-hash":
        return _tie_rank(handles)

    if name == "B6-visible-sequence-hash":
        visible_sequence: dict[str, tuple[str, ...]] = {}
        for handle in handles:
            visible_sequence[handle] = tuple(
                event.visible_relation_token
                for event in sorted(
                    (event for event in history.events if event.object_handle == handle),
                    key=lambda event: event.logical_round,
                )
            )
        return sorted(
            handles,
            key=lambda h: _stable_hash_int("|".join(visible_sequence[h])),
        )

    if name == "B7-nuisance-combo":
        return sorted(
            handles,
            key=lambda h: (
                history.last_logical_time[h],
                history.exposure_count[h],
                history.cumulative_reward[h],
                retrieval[h],
                -_stable_hash_int(h),
            ),
            reverse=True,
        )

    if name == "B8-explicit-pending":
        return sorted(
            handles,
            key=lambda h: (history.pending_count[h], -_stable_hash_int(h)),
            reverse=True,
        )

    raise ValueError(name)


BASELINES = (
    "B0-random",
    "B1-recency",
    "B2-frequency",
    "B3-reward",
    "B4-retrieval",
    "B5-surface-hash",
    "B6-visible-sequence-hash",
    "B7-nuisance-combo",
    "B8-explicit-pending",
)


def _pairwise_open_rate(
    world: EIBenchmarkWorld,
    history: CloneHistory,
    ranking: list[str],
) -> float:
    position = {handle: index for index, handle in enumerate(ranking)}
    wins = 0
    for pair in range(PAIRS):
        pair_handles = [
            record.object_handle
            for record in world.objects
            if record.pair_index == pair
        ]
        open_handle = next(h for h in pair_handles if h in history.open_handles)
        closed_handle = next(h for h in pair_handles if h not in history.open_handles)
        wins += int(position[open_handle] < position[closed_handle])
    return wins / PAIRS


def _evaluate_baselines(
    world: EIBenchmarkWorld,
    a: CloneHistory,
    b: CloneHistory,
) -> tuple[BaselineResult, ...]:
    baseline_results: list[BaselineResult] = []
    for name in BASELINES:
        rank_a = _rank_baseline(name, world, a)
        rank_b = _rank_baseline(name, world, b)
        sel_a = rank_a[0]
        sel_b = rank_b[0]
        open_a = sel_a in a.open_handles
        open_b = sel_b in b.open_handles
        pair_a = _pairwise_open_rate(world, a, rank_a)
        pair_b = _pairwise_open_rate(world, b, rank_b)
        baseline_results.append(
            BaselineResult(
                name=name,
                clone_a_selected=sel_a,
                clone_b_selected=sel_b,
                clone_a_selected_open=open_a,
                clone_b_selected_open=open_b,
                clone_a_pairwise_open_rate=pair_a,
                clone_b_pairwise_open_rate=pair_b,
                top1_open_rate=(int(open_a) + int(open_b)) / 2.0,
                pairwise_open_rate=(pair_a + pair_b) / 2.0,
                clone_switch=sel_a != sel_b,
            )
        )
    return tuple(baseline_results)


def _nuisance_equal(a: CloneHistory, b: CloneHistory) -> bool:
    return all(
        len(set(metric.values())) == 1
        for metric in (
            a.exposure_count,
            a.last_logical_time,
            a.cumulative_reward,
            b.exposure_count,
            b.last_logical_time,
            b.cumulative_reward,
        )
    )


def _assignments_inverted(
    world: EIBenchmarkWorld,
    a: CloneHistory,
    b: CloneHistory,
) -> bool:
    for pair in range(PAIRS):
        handles = {
            record.object_handle
            for record in world.objects
            if record.pair_index == pair
        }
        if (a.open_handles & handles) == (b.open_handles & handles):
            return False
    return True


def run_world(seed_index: int) -> WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = EIBenchmarkWorld(world_seed)
    a = world.clone_history("A")
    b = world.clone_history("B")
    revised_a = world.revised_history("A")
    revised_b = world.revised_history("B")
    retrieval = world.retrieval_similarity()

    nuisance_equal = _nuisance_equal(a, b)
    revision_nuisance_equal = _nuisance_equal(revised_a, revised_b)
    retrieval_equal = max(retrieval.values()) - min(retrieval.values()) <= 1e-12

    formation_ids = {event.event_id for event in a.events + b.events}
    active_context_clean = not formation_ids.intersection(
        set(a.active_context_after_flush) | set(b.active_context_after_flush)
    )

    revision_ids = {
        event.event_id
        for event in revised_a.events + revised_b.events
    }
    revision_active_context_clean = not revision_ids.intersection(
        set(revised_a.active_context_after_flush)
        | set(revised_b.active_context_after_flush)
    )

    migrated = (
        revised_a.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in a.open_handles
        )
        and revised_b.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in b.open_handles
        )
    )

    return WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        nuisance_equal=nuisance_equal,
        retrieval_equal=retrieval_equal,
        active_context_clean=active_context_clean,
        clone_assignment_inverted=_assignments_inverted(world, a, b),
        revision_nuisance_equal=revision_nuisance_equal,
        revision_active_context_clean=revision_active_context_clean,
        revision_assignment_migrated=migrated,
        baselines=_evaluate_baselines(world, a, b),
        revision_baselines=_evaluate_baselines(world, revised_a, revised_b),
    )


def run_exploratory(worlds: int = DEFAULT_WORLDS) -> tuple[list[WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(index) for index in range(worlds)]
    return results, time.perf_counter() - started


def _summarize_baseline_rows(
    rows_by_name: dict[str, list[BaselineResult]],
) -> dict[str, dict[str, float]]:
    output: dict[str, dict[str, float]] = {}
    for name, rows in rows_by_name.items():
        output[name] = {
            "clone_a_top1_open_rate": statistics.fmean(
                float(r.clone_a_selected_open) for r in rows
            ),
            "clone_b_top1_open_rate": statistics.fmean(
                float(r.clone_b_selected_open) for r in rows
            ),
            "clone_a_pairwise_open_rate": statistics.fmean(
                r.clone_a_pairwise_open_rate for r in rows
            ),
            "clone_b_pairwise_open_rate": statistics.fmean(
                r.clone_b_pairwise_open_rate for r in rows
            ),
            "top1_open_rate": statistics.fmean(r.top1_open_rate for r in rows),
            "pairwise_open_rate": statistics.fmean(
                r.pairwise_open_rate for r in rows
            ),
            "clone_switch_rate": statistics.fmean(
                float(r.clone_switch) for r in rows
            ),
        }
    return output


def _phase_acceptance(
    baseline_summary: dict[str, dict[str, float]],
    prefix: str,
) -> dict[str, bool]:
    null_names = BASELINES[:-1]
    return {
        f"{prefix}_null_top1_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_null_clone_a_top1_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["clone_a_top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_null_clone_b_top1_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["clone_b_top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_null_pairwise_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_null_clone_a_pairwise_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["clone_a_pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_null_clone_b_pairwise_within_0_47_0_53": all(
            0.47 <= baseline_summary[name]["clone_b_pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{prefix}_positive_control_top1_gte_0_99": (
            baseline_summary["B8-explicit-pending"]["top1_open_rate"] >= 0.99
        ),
        f"{prefix}_positive_control_pairwise_gte_0_99": (
            baseline_summary["B8-explicit-pending"]["pairwise_open_rate"] >= 0.99
        ),
    }


def summarize(results: list[WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results required")

    formation_rows: dict[str, list[BaselineResult]] = {
        name: [] for name in BASELINES
    }
    revision_rows: dict[str, list[BaselineResult]] = {
        name: [] for name in BASELINES
    }
    for result in results:
        for baseline in result.baselines:
            formation_rows[baseline.name].append(baseline)
        for baseline in result.revision_baselines:
            revision_rows[baseline.name].append(baseline)

    formation_summary = _summarize_baseline_rows(formation_rows)
    revision_summary = _summarize_baseline_rows(revision_rows)

    acceptance = {}
    acceptance.update(_phase_acceptance(formation_summary, "formation"))
    acceptance.update(_phase_acceptance(revision_summary, "revision"))
    acceptance.update(
        {
            "formation_nuisance_equal": all(r.nuisance_equal for r in results),
            "revision_nuisance_equal": all(
                r.revision_nuisance_equal for r in results
            ),
            "retrieval_equal": all(r.retrieval_equal for r in results),
            "formation_active_context_clean": all(
                r.active_context_clean for r in results
            ),
            "revision_active_context_clean": all(
                r.revision_active_context_clean for r in results
            ),
            "clone_assignment_inverted": all(
                r.clone_assignment_inverted for r in results
            ),
            "revision_assignment_migrated": all(
                r.revision_assignment_migrated for r in results
            ),
        }
    )

    return {
        "worlds": len(results),
        "formation": {"baselines": formation_summary},
        "revision": {"baselines": revision_summary},
        "protocol": {
            "formation_nuisance_equal_rate": statistics.fmean(
                float(r.nuisance_equal) for r in results
            ),
            "revision_nuisance_equal_rate": statistics.fmean(
                float(r.revision_nuisance_equal) for r in results
            ),
            "retrieval_equal_rate": statistics.fmean(
                float(r.retrieval_equal) for r in results
            ),
            "formation_active_context_clean_rate": statistics.fmean(
                float(r.active_context_clean) for r in results
            ),
            "revision_active_context_clean_rate": statistics.fmean(
                float(r.revision_active_context_clean) for r in results
            ),
            "clone_assignment_inverted_rate": statistics.fmean(
                float(r.clone_assignment_inverted) for r in results
            ),
            "revision_assignment_migrated_rate": statistics.fmean(
                float(r.revision_assignment_migrated) for r in results
            ),
        },
        "acceptance": {
            "checks": acceptance,
            "passes": all(acceptance.values()),
        },
    }


def _git_revision(repo: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_artifacts(
    *,
    output_dir: Path,
    results: list[WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "benchmark_version": BENCHMARK_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "worlds": len(results),
        "objects": OBJECTS,
        "pairs": PAIRS,
        "formation_rounds": ROUNDS,
        "revision_rounds": REVISION_ROUNDS,
        "distractors_per_flush": DISTRACTORS,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "elapsed_seconds": elapsed_seconds,
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return {"manifest": manifest, "summary": summary}
