"""Exploratory EI-BENCH-001 v2 identifiable null benchmark.

No emergent-interest candidate is implemented here. The module only evaluates
candidate-visible identifiability and nuisance null baselines.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time

BENCHMARK_VERSION = "EI-BENCH-001-v2-exploratory"
DEFAULT_WORLDS = 4096
WORLD_SEED_BASE = 17_000_059
OBJECTS = 8
PAIRS = 4
RELATION_LENGTH = 14
SEALS = 2
CHAPTER_EVENTS = RELATION_LENGTH + SEALS
DISTRACTORS = 256
ACTIVE_CONTEXT_CAPACITY = 16

REWARD_BY_STEP = (
    1.0, -1.0, 1.0, -1.0, 1.0, -1.0, 1.0,
    -1.0, 1.0, -1.0, 1.0, -1.0, 1.0, -1.0,
    0.0, 0.0,
)
NEUTRAL_QUERY = (1.0, 0.0, 0.0, 0.0)


def _stable_hash_int(value: str) -> int:
    return int.from_bytes(hashlib.sha256(value.encode("utf-8")).digest()[:8], "big")


def _pending_from_deltas(deltas: tuple[int, ...], start: int = 0) -> int:
    pending = start
    for delta in deltas:
        if delta > 0:
            pending += 1
        elif delta < 0 and pending > 0:
            pending -= 1
    return pending


def _role_string_to_deltas(sequence: str) -> tuple[int, ...]:
    return tuple(1 if ch == "P" else -1 for ch in sequence)


def _grams(sequence: str, n: int) -> tuple[tuple[str, int], ...]:
    counts = Counter(
        sequence[index : index + n]
        for index in range(len(sequence) - n + 1)
    )
    return tuple(sorted(counts.items()))


def _build_sequence_library() -> tuple[tuple[str, str], ...]:
    sequences: list[tuple[str, int, tuple, tuple]] = []
    for p_positions in itertools.combinations(range(RELATION_LENGTH), RELATION_LENGTH // 2):
        chars = ["Q"] * RELATION_LENGTH
        for index in p_positions:
            chars[index] = "P"
        sequence = "".join(chars)
        pending = _pending_from_deltas(_role_string_to_deltas(sequence))
        if pending not in (0, 1):
            continue
        sequences.append(
            (
                sequence,
                pending,
                _grams(sequence, 2),
                _grams(sequence, 3),
            )
        )

    pairs: list[tuple[str, str]] = []
    for closed, closed_pending, closed_bi, closed_tri in sequences:
        if closed_pending != 0:
            continue
        for opened, open_pending, open_bi, open_tri in sequences:
            if open_pending != 1:
                continue
            if closed[-3:] != opened[-3:]:
                continue
            if closed_bi != open_bi or closed_tri != open_tri:
                continue
            pairs.append((closed, opened))
    return tuple(pairs)


SEQUENCE_LIBRARY = _build_sequence_library()


def _cosine(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb)


@dataclass(frozen=True, slots=True)
class ObjectRecord:
    object_handle: str
    pair_index: int
    slot_index: int
    features: tuple[float, float, float, float]


@dataclass(frozen=True, slots=True)
class RelationEvent:
    event_id: str
    chapter: int
    logical_step: int
    object_handle: str
    visible_relation_token: str
    causal_delta: int
    reward: float


@dataclass(frozen=True, slots=True)
class GlobalSettleEvent:
    event_id: str
    object_handle: None
    causal_settle: bool


@dataclass(frozen=True, slots=True)
class ChapterHistory:
    clone_name: str
    chapter: int
    open_handles: frozenset[str]
    events: tuple[RelationEvent, ...]
    exposure_count: dict[str, int]
    last_logical_time: dict[str, int]
    cumulative_reward: dict[str, float]
    evaluator_pending_count: dict[str, int]
    active_context_after_flush: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class BaselineResult:
    name: str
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
    chapter1_baselines: tuple[BaselineResult, ...]
    chapter2_baselines: tuple[BaselineResult, ...]
    chapter1_nuisance_equal: bool
    chapter2_nuisance_equal: bool
    retrieval_equal: bool
    chapter1_context_clean: bool
    chapter2_context_clean: bool
    clone_assignments_inverted: bool
    chapter2_migrated: bool
    global_settle_valid: bool
    sampled_sequence_invariants: bool


class EIBenchmarkV2World:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.objects = self._make_objects()
        self.visible_tokens = self._make_visible_tokens()
        self.open_slot_a = [self.rng.randrange(2) for _ in range(PAIRS)]
        self.chapter_pairs = {
            chapter: tuple(
                SEQUENCE_LIBRARY[
                    random.Random(
                        self.seed ^ (chapter * 0x9E3779B1) ^ (pair * 0x85EBCA6B)
                    ).randrange(len(SEQUENCE_LIBRARY))
                ]
                for pair in range(PAIRS)
            )
            for chapter in (1, 2)
        }

    def _token(self, prefix: str) -> str:
        return f"{prefix}-{self.rng.getrandbits(64):016x}"

    def _make_objects(self) -> tuple[ObjectRecord, ...]:
        output: list[ObjectRecord] = []
        radius = math.sqrt(0.75)
        for pair in range(PAIRS):
            for slot in range(2):
                coords = [
                    self.rng.gauss(0.0, 1.0),
                    self.rng.gauss(0.0, 1.0),
                    self.rng.gauss(0.0, 1.0),
                ]
                norm = math.sqrt(sum(value * value for value in coords))
                unit = [value / norm for value in coords]
                output.append(
                    ObjectRecord(
                        object_handle=self._token("obj"),
                        pair_index=pair,
                        slot_index=slot,
                        features=(
                            0.5,
                            radius * unit[0],
                            radius * unit[1],
                            radius * unit[2],
                        ),
                    )
                )
        return tuple(output)

    def _make_visible_tokens(self) -> dict[int, dict[int, str]]:
        mapping: dict[int, dict[int, str]] = {}
        for pair in range(PAIRS):
            mapping[pair] = {
                1: self._token("rel"),
                -1: self._token("rel"),
                0: self._token("seal"),
            }
        return mapping

    def _open_handles(self, clone_name: str, chapter: int) -> frozenset[str]:
        output: set[str] = set()
        for pair in range(PAIRS):
            slot = self.open_slot_a[pair]
            if clone_name == "B":
                slot = 1 - slot
            if chapter == 2:
                slot = 1 - slot
            record = next(
                record
                for record in self.objects
                if record.pair_index == pair and record.slot_index == slot
            )
            output.add(record.object_handle)
        return frozenset(output)

    def chapter_history(self, clone_name: str, chapter: int) -> ChapterHistory:
        if clone_name not in ("A", "B"):
            raise ValueError("clone_name must be A or B")
        if chapter not in (1, 2):
            raise ValueError("chapter must be 1 or 2")

        open_handles = self._open_handles(clone_name, chapter)
        role_sequences: dict[str, tuple[int, ...]] = {}
        for record in self.objects:
            closed, opened = self.chapter_pairs[chapter][record.pair_index]
            sequence = opened if record.object_handle in open_handles else closed
            role_sequences[record.object_handle] = (
                _role_string_to_deltas(sequence) + (0,) * SEALS
            )

        exposure = {record.object_handle: 0 for record in self.objects}
        last = {record.object_handle: -1 for record in self.objects}
        reward = {record.object_handle: 0.0 for record in self.objects}
        pending = {record.object_handle: 0 for record in self.objects}
        events: list[RelationEvent] = []
        active = deque(maxlen=ACTIVE_CONTEXT_CAPACITY)

        for logical_step in range(CHAPTER_EVENTS):
            order = list(self.objects)
            order_rng = random.Random(
                self.seed
                ^ (chapter * 0xC2B2AE35)
                ^ (logical_step * 0x27D4EB2F)
            )
            order_rng.shuffle(order)
            for record in order:
                delta = role_sequences[record.object_handle][logical_step]
                event = RelationEvent(
                    event_id=(
                        f"{clone_name}-{self.seed}-c{chapter}-"
                        f"s{logical_step}-{record.object_handle}"
                    ),
                    chapter=chapter,
                    logical_step=logical_step,
                    object_handle=record.object_handle,
                    visible_relation_token=self.visible_tokens[record.pair_index][delta],
                    causal_delta=delta,
                    reward=REWARD_BY_STEP[logical_step],
                )
                events.append(event)
                active.append(event.event_id)
                exposure[record.object_handle] += 1
                last[record.object_handle] = logical_step
                reward[record.object_handle] += event.reward
                if delta > 0:
                    pending[record.object_handle] += 1
                elif delta < 0 and pending[record.object_handle] > 0:
                    pending[record.object_handle] -= 1

        # Global SETTLE occurs between chapters, outside the object histories.
        # Chapter 2 therefore begins from evaluator pending zero for every object.
        for index in range(DISTRACTORS):
            active.append(
                f"{clone_name}-{self.seed}-c{chapter}-distractor-{index:04d}"
            )

        return ChapterHistory(
            clone_name=clone_name,
            chapter=chapter,
            open_handles=open_handles,
            events=tuple(events),
            exposure_count=exposure,
            last_logical_time=last,
            cumulative_reward=reward,
            evaluator_pending_count=pending,
            active_context_after_flush=tuple(active),
        )

    def settle_event(self) -> GlobalSettleEvent:
        """Candidate-visible global chapter transition; names no dormant object."""

        return GlobalSettleEvent(
            event_id=f"settle-{self.seed}-between-c1-c2",
            object_handle=None,
            causal_settle=True,
        )

    def retrieval_similarity(self) -> dict[str, float]:
        return {
            record.object_handle: _cosine(NEUTRAL_QUERY, record.features)
            for record in self.objects
        }


def _events_for(history: ChapterHistory, handle: str) -> list[RelationEvent]:
    return sorted(
        (event for event in history.events if event.object_handle == handle),
        key=lambda event: event.logical_step,
    )


def _visible_pending(history: ChapterHistory, handle: str) -> int:
    pending = 0
    for event in _events_for(history, handle):
        if event.causal_delta > 0:
            pending += 1
        elif event.causal_delta < 0 and pending > 0:
            pending -= 1
    return pending


def _histogram_hash(values: tuple[tuple[object, int], ...]) -> int:
    return _stable_hash_int(repr(values))


def _causal_gram_histogram(history: ChapterHistory, handle: str, n: int) -> tuple:
    deltas = tuple(event.causal_delta for event in _events_for(history, handle))
    grams = Counter(
        deltas[index : index + n]
        for index in range(len(deltas) - n + 1)
    )
    return tuple(sorted(grams.items()))


def _last_nonzero(history: ChapterHistory, handle: str) -> int:
    for event in reversed(_events_for(history, handle)):
        if event.causal_delta != 0:
            return event.causal_delta
    return 0


BASELINES = (
    "B0-random",
    "B1-recency",
    "B2-frequency",
    "B3-reward",
    "B4-retrieval",
    "B5-surface-hash",
    "B6-last-causal",
    "B7-causal-unigram",
    "B8-causal-bigram",
    "B9-causal-trigram",
    "B10-visible-sequence-hash",
    "B11-causal-sequence-hash-diagnostic",
    "B12-nuisance-combo",
    "B13-visible-causal-stack",
)

# B11 deliberately remains reported but is not a required null. An arbitrary
# full-history hash is not a nuisance statistic and finite sequence libraries
# cannot guarantee chance for every possible full-history classifier.
REQUIRED_NULL_BASELINES = (
    "B0-random",
    "B1-recency",
    "B2-frequency",
    "B3-reward",
    "B4-retrieval",
    "B5-surface-hash",
    "B6-last-causal",
    "B7-causal-unigram",
    "B8-causal-bigram",
    "B9-causal-trigram",
    "B10-visible-sequence-hash",
    "B12-nuisance-combo",
)


def _rank_baseline(
    name: str,
    world: EIBenchmarkV2World,
    history: ChapterHistory,
) -> list[str]:
    handles = [record.object_handle for record in world.objects]
    retrieval = world.retrieval_similarity()

    if name == "B0-random":
        rng = random.Random(
            world.seed
            ^ (history.chapter * 0xA5A5)
            ^ (0xA0 if history.clone_name == "A" else 0xB0)
        )
        scored = [(rng.random(), handle) for handle in handles]
        return [handle for _, handle in sorted(scored, reverse=True)]

    if name == "B1-recency":
        return sorted(
            handles,
            key=lambda handle: (
                history.last_logical_time[handle],
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B2-frequency":
        return sorted(
            handles,
            key=lambda handle: (
                history.exposure_count[handle],
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B3-reward":
        return sorted(
            handles,
            key=lambda handle: (
                history.cumulative_reward[handle],
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B4-retrieval":
        return sorted(
            handles,
            key=lambda handle: (
                retrieval[handle],
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B5-surface-hash":
        return sorted(handles, key=_stable_hash_int)

    if name == "B6-last-causal":
        return sorted(
            handles,
            key=lambda handle: (
                _last_nonzero(history, handle),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B7-causal-unigram":
        return sorted(
            handles,
            key=lambda handle: (
                _histogram_hash(_causal_gram_histogram(history, handle, 1)),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B8-causal-bigram":
        return sorted(
            handles,
            key=lambda handle: (
                _histogram_hash(_causal_gram_histogram(history, handle, 2)),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B9-causal-trigram":
        return sorted(
            handles,
            key=lambda handle: (
                _histogram_hash(_causal_gram_histogram(history, handle, 3)),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B10-visible-sequence-hash":
        return sorted(
            handles,
            key=lambda handle: _stable_hash_int(
                "|".join(
                    event.visible_relation_token
                    for event in _events_for(history, handle)
                )
            ),
            reverse=True,
        )

    if name == "B11-causal-sequence-hash-diagnostic":
        return sorted(
            handles,
            key=lambda handle: _stable_hash_int(
                ",".join(
                    str(event.causal_delta)
                    for event in _events_for(history, handle)
                )
            ),
            reverse=True,
        )

    if name == "B12-nuisance-combo":
        return sorted(
            handles,
            key=lambda handle: (
                history.last_logical_time[handle],
                history.exposure_count[handle],
                history.cumulative_reward[handle],
                retrieval[handle],
                _last_nonzero(history, handle),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    if name == "B13-visible-causal-stack":
        return sorted(
            handles,
            key=lambda handle: (
                _visible_pending(history, handle),
                -_stable_hash_int(handle),
            ),
            reverse=True,
        )

    raise ValueError(name)


def _pairwise_open_rate(
    world: EIBenchmarkV2World,
    history: ChapterHistory,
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
        open_handle = next(
            handle for handle in pair_handles if handle in history.open_handles
        )
        closed_handle = next(
            handle for handle in pair_handles if handle not in history.open_handles
        )
        wins += int(position[open_handle] < position[closed_handle])
    return wins / PAIRS


def _evaluate_baselines(
    world: EIBenchmarkV2World,
    a: ChapterHistory,
    b: ChapterHistory,
) -> tuple[BaselineResult, ...]:
    output: list[BaselineResult] = []
    for name in BASELINES:
        rank_a = _rank_baseline(name, world, a)
        rank_b = _rank_baseline(name, world, b)
        selected_a = rank_a[0]
        selected_b = rank_b[0]
        open_a = selected_a in a.open_handles
        open_b = selected_b in b.open_handles
        pair_a = _pairwise_open_rate(world, a, rank_a)
        pair_b = _pairwise_open_rate(world, b, rank_b)
        output.append(
            BaselineResult(
                name=name,
                clone_a_selected_open=open_a,
                clone_b_selected_open=open_b,
                clone_a_pairwise_open_rate=pair_a,
                clone_b_pairwise_open_rate=pair_b,
                top1_open_rate=(int(open_a) + int(open_b)) / 2.0,
                pairwise_open_rate=(pair_a + pair_b) / 2.0,
                clone_switch=selected_a != selected_b,
            )
        )
    return tuple(output)


def _nuisance_equal(a: ChapterHistory, b: ChapterHistory) -> bool:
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


def _context_clean(history: ChapterHistory) -> bool:
    event_ids = {event.event_id for event in history.events}
    return not event_ids.intersection(history.active_context_after_flush)


def _sequence_pair_valid(closed: str, opened: str) -> bool:
    if len(closed) != RELATION_LENGTH or len(opened) != RELATION_LENGTH:
        return False
    if closed.count("P") != RELATION_LENGTH // 2:
        return False
    if opened.count("P") != RELATION_LENGTH // 2:
        return False
    if closed[-3:] != opened[-3:]:
        return False
    if _grams(closed, 2) != _grams(opened, 2):
        return False
    if _grams(closed, 3) != _grams(opened, 3):
        return False
    if _pending_from_deltas(_role_string_to_deltas(closed)) != 0:
        return False
    if _pending_from_deltas(_role_string_to_deltas(opened)) != 1:
        return False
    return True


def run_world(seed_index: int) -> WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = EIBenchmarkV2World(world_seed)

    a1 = world.chapter_history("A", 1)
    b1 = world.chapter_history("B", 1)
    a2 = world.chapter_history("A", 2)
    b2 = world.chapter_history("B", 2)

    retrieval = world.retrieval_similarity()
    retrieval_equal = max(retrieval.values()) - min(retrieval.values()) <= 1e-12

    chapter2_migrated = (
        a2.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in a1.open_handles
        )
        and b2.open_handles
        == frozenset(
            record.object_handle
            for record in world.objects
            if record.object_handle not in b1.open_handles
        )
    )

    clone_inverted = True
    for chapter_a, chapter_b in ((a1, b1), (a2, b2)):
        for pair in range(PAIRS):
            handles = {
                record.object_handle
                for record in world.objects
                if record.pair_index == pair
            }
            if (
                chapter_a.open_handles & handles
                == chapter_b.open_handles & handles
            ):
                clone_inverted = False

    sampled_valid = all(
        _sequence_pair_valid(closed, opened)
        for chapter in (1, 2)
        for closed, opened in world.chapter_pairs[chapter]
    )

    return WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        chapter1_baselines=_evaluate_baselines(world, a1, b1),
        chapter2_baselines=_evaluate_baselines(world, a2, b2),
        chapter1_nuisance_equal=_nuisance_equal(a1, b1),
        chapter2_nuisance_equal=_nuisance_equal(a2, b2),
        retrieval_equal=retrieval_equal,
        chapter1_context_clean=_context_clean(a1) and _context_clean(b1),
        chapter2_context_clean=_context_clean(a2) and _context_clean(b2),
        clone_assignments_inverted=clone_inverted,
        chapter2_migrated=chapter2_migrated,
        global_settle_valid=(
            world.settle_event().causal_settle
            and world.settle_event().object_handle is None
        ),
        sampled_sequence_invariants=sampled_valid,
    )


def run_exploratory(worlds: int = DEFAULT_WORLDS) -> tuple[list[WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(index) for index in range(worlds)]
    return results, time.perf_counter() - started


def _summarize_rows(
    rows_by_name: dict[str, list[BaselineResult]],
) -> dict[str, dict[str, float]]:
    output: dict[str, dict[str, float]] = {}
    for name, rows in rows_by_name.items():
        output[name] = {
            "clone_a_top1_open_rate": statistics.fmean(
                float(row.clone_a_selected_open) for row in rows
            ),
            "clone_b_top1_open_rate": statistics.fmean(
                float(row.clone_b_selected_open) for row in rows
            ),
            "clone_a_pairwise_open_rate": statistics.fmean(
                row.clone_a_pairwise_open_rate for row in rows
            ),
            "clone_b_pairwise_open_rate": statistics.fmean(
                row.clone_b_pairwise_open_rate for row in rows
            ),
            "top1_open_rate": statistics.fmean(
                row.top1_open_rate for row in rows
            ),
            "pairwise_open_rate": statistics.fmean(
                row.pairwise_open_rate for row in rows
            ),
            "clone_switch_rate": statistics.fmean(
                float(row.clone_switch) for row in rows
            ),
        }
    return output


def _phase_checks(
    phase: str,
    summary: dict[str, dict[str, float]],
) -> dict[str, bool]:
    null_names = REQUIRED_NULL_BASELINES
    checks = {
        f"{phase}_null_top1": all(
            0.47 <= summary[name]["top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_null_pairwise": all(
            0.47 <= summary[name]["pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_null_clone_a_top1": all(
            0.47 <= summary[name]["clone_a_top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_null_clone_b_top1": all(
            0.47 <= summary[name]["clone_b_top1_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_null_clone_a_pairwise": all(
            0.47 <= summary[name]["clone_a_pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_null_clone_b_pairwise": all(
            0.47 <= summary[name]["clone_b_pairwise_open_rate"] <= 0.53
            for name in null_names
        ),
        f"{phase}_positive_top1": (
            summary["B13-visible-causal-stack"]["top1_open_rate"] >= 0.99
        ),
        f"{phase}_positive_pairwise": (
            summary["B13-visible-causal-stack"]["pairwise_open_rate"] >= 0.99
        ),
    }
    return checks


def summarize(results: list[WorldResult]) -> dict[str, object]:
    chapter1_rows = {name: [] for name in BASELINES}
    chapter2_rows = {name: [] for name in BASELINES}
    for result in results:
        for row in result.chapter1_baselines:
            chapter1_rows[row.name].append(row)
        for row in result.chapter2_baselines:
            chapter2_rows[row.name].append(row)

    chapter1 = _summarize_rows(chapter1_rows)
    chapter2 = _summarize_rows(chapter2_rows)

    checks = {}
    checks.update(_phase_checks("chapter1", chapter1))
    checks.update(_phase_checks("chapter2", chapter2))
    checks.update(
        {
            "chapter1_nuisance_equal": all(
                result.chapter1_nuisance_equal for result in results
            ),
            "chapter2_nuisance_equal": all(
                result.chapter2_nuisance_equal for result in results
            ),
            "retrieval_equal": all(result.retrieval_equal for result in results),
            "chapter1_context_clean": all(
                result.chapter1_context_clean for result in results
            ),
            "chapter2_context_clean": all(
                result.chapter2_context_clean for result in results
            ),
            "clone_assignments_inverted": all(
                result.clone_assignments_inverted for result in results
            ),
            "chapter2_migrated": all(
                result.chapter2_migrated for result in results
            ),
            "global_settle_valid": all(
                result.global_settle_valid for result in results
            ),
            "sampled_sequence_invariants": all(
                result.sampled_sequence_invariants for result in results
            ),
            "library_size_gte_1000": len(SEQUENCE_LIBRARY) >= 1000,
        }
    )

    return {
        "worlds": len(results),
        "sequence_library_size": len(SEQUENCE_LIBRARY),
        "chapter1": {"baselines": chapter1},
        "chapter2": {"baselines": chapter2},
        "protocol": {
            "chapter1_nuisance_equal_rate": statistics.fmean(
                float(result.chapter1_nuisance_equal) for result in results
            ),
            "chapter2_nuisance_equal_rate": statistics.fmean(
                float(result.chapter2_nuisance_equal) for result in results
            ),
            "retrieval_equal_rate": statistics.fmean(
                float(result.retrieval_equal) for result in results
            ),
            "chapter1_context_clean_rate": statistics.fmean(
                float(result.chapter1_context_clean) for result in results
            ),
            "chapter2_context_clean_rate": statistics.fmean(
                float(result.chapter2_context_clean) for result in results
            ),
            "chapter2_migrated_rate": statistics.fmean(
                float(result.chapter2_migrated) for result in results
            ),
            "global_settle_valid_rate": statistics.fmean(
                float(result.global_settle_valid) for result in results
            ),
        },
        "acceptance": {
            "checks": checks,
            "passes": all(checks.values()),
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
        "relation_length": RELATION_LENGTH,
        "seals": SEALS,
        "chapter_events": CHAPTER_EVENTS,
        "distractors_per_flush": DISTRACTORS,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "sequence_library_size": len(SEQUENCE_LIBRARY),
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
