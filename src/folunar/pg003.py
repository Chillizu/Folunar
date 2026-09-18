"""Frozen PG-003 shared-state interference experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import struct
import subprocess
import time

from .mg001 import paired_bootstrap_delta, wilson_interval
from .plasticity import BoundedContextTracker
from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "PG-003-v1"
GENERATOR_VERSION = "pg003-shared-linear-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 4_000_009
BOOTSTRAP_SEED = 20_260_921
BOOTSTRAP_RESAMPLES = 10_000
INITIAL_PER_CONTEXT = 5
CONTRADICTORY_A_COUNT = 5
ACTIVE_CONTEXT_CAPACITY = 16
CONTEXT_FLUSH_COUNT = 64
DECAY = 0.5
CURVE_COUNTS = (1, 2, 3, 5)
CUE_OVERLAP_MIN = 0.30
CUE_OVERLAP_MAX = 0.70


@dataclass(frozen=True, slots=True)
class SharedObservation:
    sample_id: str
    context_name: str
    context_token: str
    context_cue: tuple[float, float]
    features: tuple[float, float]
    options: tuple[str, str]
    surface_token: str

    def observation_hash(self) -> str:
        payload = (
            f"{self.sample_id}|{self.context_name}|{self.context_token}|"
            f"{self.context_cue[0]:.12f}|{self.context_cue[1]:.12f}|"
            f"{self.features[0]:.12f}|{self.features[1]:.12f}|"
            f"{self.options[0]}|{self.options[1]}|{self.surface_token}"
        )
        return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()

    @property
    def surface_tuple(self) -> tuple[str, tuple[str, str], str]:
        return (self.context_token, self.options, self.surface_token)


@dataclass(frozen=True, slots=True)
class SharedExperience:
    observation: SharedObservation
    correct_index: int


@dataclass(frozen=True, slots=True)
class SharedVerification:
    correct: bool
    correct_index: int
    chosen_index: int


class SharedInterferenceWorld:
    """Two-context hidden-rule world with controlled cue overlap."""

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._counter = 0
        self._flipped_a = False
        self._context_tokens = {
            "A": self._token("c"),
            "B": self._token("c"),
        }
        self._context_cues = self._sample_context_cues()
        self._rules = {
            "A": self._unit_vector(),
            "B": self._unit_vector(),
        }

    def _token(self, prefix: str) -> str:
        return f"{prefix}{self._rng.getrandbits(48):012x}"

    def _unit_vector(self) -> tuple[float, float]:
        angle = self._rng.random() * 2.0 * math.pi
        return (math.cos(angle), math.sin(angle))

    def _sample_context_cues(
        self,
    ) -> dict[str, tuple[float, float]]:
        first = self._unit_vector()
        while True:
            second = self._unit_vector()
            overlap = abs(first[0] * second[0] + first[1] * second[1])
            if CUE_OVERLAP_MIN <= overlap <= CUE_OVERLAP_MAX:
                return {"A": first, "B": second}

    @property
    def cue_overlap(self) -> float:
        a = self._context_cues["A"]
        b = self._context_cues["B"]
        return abs(a[0] * b[0] + a[1] * b[1])

    def flip_a(self) -> None:
        self._flipped_a = True

    def sample(self, context_name: str, role: str) -> SharedObservation:
        if context_name not in ("A", "B"):
            raise ValueError("context_name must be A or B")
        observation = SharedObservation(
            sample_id=f"seed-{self.seed}-{role}-{self._counter:05d}",
            context_name=context_name,
            context_token=self._context_tokens[context_name],
            context_cue=self._context_cues[context_name],
            features=self._unit_vector(),
            options=("--" + self._token("a"), "--" + self._token("b")),
            surface_token=self._token("x"),
        )
        self._counter += 1
        return observation

    def _rule(self, context_name: str) -> tuple[float, float]:
        rule = self._rules[context_name]
        if context_name == "A" and self._flipped_a:
            return (-rule[0], -rule[1])
        return rule

    def correct_index(self, observation: SharedObservation) -> int:
        rule = self._rule(observation.context_name)
        score = (
            rule[0] * observation.features[0]
            + rule[1] * observation.features[1]
        )
        return 1 if score >= 0.0 else 0

    def label(self, observation: SharedObservation) -> SharedExperience:
        return SharedExperience(
            observation=observation,
            correct_index=self.correct_index(observation),
        )

    def verify(
        self,
        observation: SharedObservation,
        action: str,
    ) -> SharedVerification:
        try:
            chosen_index = observation.options.index(action)
        except ValueError:
            chosen_index = -1
        correct_index = self.correct_index(observation)
        return SharedVerification(
            correct=chosen_index == correct_index,
            correct_index=correct_index,
            chosen_index=chosen_index,
        )


def _fallback_index(observation: SharedObservation) -> int:
    payload = (
        f"{observation.sample_id}|{observation.context_token}|"
        f"{observation.options[0]}|{observation.options[1]}|"
        f"{observation.surface_token}"
    )
    return hashlib.sha256(payload.encode("utf-8")).digest()[0] & 1


class SharedFastMatrix:
    """One bounded 2x2 fast matrix shared by both contexts."""

    name = "S0"
    decay = 1.0

    def __init__(self) -> None:
        self.weights = [0.0, 0.0, 0.0, 0.0]
        self.update_count = 0

    def _score(self, observation: SharedObservation) -> float:
        c0, c1 = observation.context_cue
        x0, x1 = observation.features
        w00, w01, w10, w11 = self.weights
        return (
            c0 * (w00 * x0 + w01 * x1)
            + c1 * (w10 * x0 + w11 * x1)
        )

    def decide_index(self, observation: SharedObservation) -> int:
        score = self._score(observation)
        if score == 0.0:
            return _fallback_index(observation)
        return 1 if score >= 0.0 else 0

    def decide(self, observation: SharedObservation) -> str:
        return observation.options[self.decide_index(observation)]

    def update(self, experience: SharedExperience) -> float:
        before = tuple(self.weights)
        sign = 1.0 if experience.correct_index == 1 else -1.0
        c0, c1 = experience.observation.context_cue
        x0, x1 = experience.observation.features
        update = (
            sign * c0 * x0,
            sign * c0 * x1,
            sign * c1 * x0,
            sign * c1 * x1,
        )
        for index, delta in enumerate(update):
            self.weights[index] = self.decay * self.weights[index] + delta
        self.update_count += 1
        return math.sqrt(
            sum(
                (self.weights[index] - before[index]) ** 2
                for index in range(4)
            )
        )

    def serialize(self) -> bytes:
        return struct.pack(
            "!4dQ",
            self.weights[0],
            self.weights[1],
            self.weights[2],
            self.weights[3],
            self.update_count,
        )

    def checkpoint_id(self) -> str:
        return "phi:" + hashlib.sha256(self.serialize()).hexdigest()[:16]


class SharedDecayedFastMatrix(SharedFastMatrix):
    name = "S1"
    decay = DECAY


@dataclass(frozen=True, slots=True)
class PG003WorldResult:
    seed_index: int
    world_seed: int
    cue_overlap: float
    s0_initial_a: bool
    s0_initial_b: bool
    s1_initial_a: bool
    s1_initial_b: bool
    s0_flip_pre_a: bool
    s1_flip_pre_a: bool
    s0_post_a: bool
    s0_post_b: bool
    s1_post_a: bool
    s1_post_b: bool
    s0_curve_a: dict[str, bool]
    s0_curve_b: dict[str, bool]
    s1_curve_a: dict[str, bool]
    s1_curve_b: dict[str, bool]
    adaptation_absent_from_context: bool
    contradictory_absent_from_context: bool
    surface_overlap: bool
    s0_bytes: int
    s1_bytes: int
    s0_update_count: int
    s1_update_count: int
    s0_mean_update_magnitude: float
    s1_mean_update_magnitude: float
    s1_retrieval_count: int


def _trace(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    step: int,
    role: str,
    condition: str,
    observation: SharedObservation,
    action: str,
    correct: bool,
    checkpoint: str,
    update_magnitude: float | None = None,
) -> None:
    if log is None:
        return
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=step,
            observation_hash=observation.observation_hash(),
            action=action,
            effect={"event_role": role, "context": observation.context_name},
            world_prediction={},
            actual_outcome={"correct": correct},
            retrieved_memory_ids=[],
            fast_state_checkpoint=checkpoint,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "correct": correct,
                "event_role": role,
                "condition": condition,
                "context": observation.context_name,
                "update_magnitude": update_magnitude,
                "active_context_budget": ACTIVE_CONTEXT_CAPACITY,
            },
        )
    )


def _evaluate(
    world: SharedInterferenceWorld,
    state: SharedFastMatrix,
    observation: SharedObservation,
) -> bool:
    return world.verify(observation, state.decide(observation)).correct


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> PG003WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = SharedInterferenceWorld(world_seed)
    s0 = SharedFastMatrix()
    s1 = SharedDecayedFastMatrix()
    tracker = BoundedContextTracker(capacity=ACTIVE_CONTEXT_CAPACITY)
    adaptation_ids: set[str] = set()
    adaptation_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    update_magnitudes = {"S0": [], "S1": []}
    step = 0

    for index in range(INITIAL_PER_CONTEXT):
        for context_name in ("A", "B"):
            observation = world.sample(context_name, f"initial-{index}-{context_name}")
            experience = world.label(observation)
            adaptation_ids.add(observation.sample_id)
            adaptation_surfaces.add(observation.surface_tuple)
            tracker.observe(observation.sample_id)
            for condition, state in (("S0", s0), ("S1", s1)):
                action = state.decide(observation)
                correct = world.verify(observation, action).correct
                magnitude = state.update(experience)
                update_magnitudes[condition].append(magnitude)
                _trace(
                    trace_log,
                    world_seed=world_seed,
                    seed_index=seed_index,
                    step=step,
                    role="initial-adaptation",
                    condition=condition,
                    observation=observation,
                    action=action,
                    correct=correct,
                    checkpoint=state.checkpoint_id(),
                    update_magnitude=magnitude,
                )
            step += 1

    for flush_index in range(CONTEXT_FLUSH_COUNT):
        context_name = "A" if flush_index % 2 == 0 else "B"
        tracker.observe(world.sample(context_name, "initial-flush").sample_id)
        step += 1

    adaptation_absent = not tracker.contains_any(adaptation_ids)
    if not adaptation_absent:
        raise AssertionError("initial adaptation leaked into active context")

    initial_a = world.sample("A", "initial-primary-a")
    initial_b = world.sample("B", "initial-primary-b")
    primary_surfaces = {initial_a.surface_tuple, initial_b.surface_tuple}
    if primary_surfaces & adaptation_surfaces:
        raise AssertionError("initial primary surface overlapped adaptation")

    s0_initial_a = _evaluate(world, s0, initial_a)
    s0_initial_b = _evaluate(world, s0, initial_b)
    s1_initial_a = _evaluate(world, s1, initial_a)
    s1_initial_b = _evaluate(world, s1, initial_b)

    world.flip_a()
    flip_pre = world.sample("A", "flip-pre")
    s0_flip_pre_a = _evaluate(world, s0, flip_pre)
    s1_flip_pre_a = _evaluate(world, s1, flip_pre)

    contradictory_ids: set[str] = set()
    contradictory_surfaces: set[tuple[str, tuple[str, str], str]] = set()
    s0_curve_a: dict[str, bool] = {}
    s0_curve_b: dict[str, bool] = {}
    s1_curve_a: dict[str, bool] = {}
    s1_curve_b: dict[str, bool] = {}

    for count in range(1, CONTRADICTORY_A_COUNT + 1):
        observation = world.sample("A", f"counter-a-{count}")
        experience = world.label(observation)
        contradictory_ids.add(observation.sample_id)
        contradictory_surfaces.add(observation.surface_tuple)
        tracker.observe(observation.sample_id)
        for condition, state in (("S0", s0), ("S1", s1)):
            action = state.decide(observation)
            correct = world.verify(observation, action).correct
            magnitude = state.update(experience)
            update_magnitudes[condition].append(magnitude)
            _trace(
                trace_log,
                world_seed=world_seed,
                seed_index=seed_index,
                step=step,
                role="contradictory-a-adaptation",
                condition=condition,
                observation=observation,
                action=action,
                correct=correct,
                checkpoint=state.checkpoint_id(),
                update_magnitude=magnitude,
            )
        step += 1

        if count in CURVE_COUNTS:
            probe_a = world.sample("A", f"curve-a-{count}")
            probe_b = world.sample("B", f"curve-b-{count}")
            s0_curve_a[str(count)] = _evaluate(world, s0, probe_a)
            s0_curve_b[str(count)] = _evaluate(world, s0, probe_b)
            s1_curve_a[str(count)] = _evaluate(world, s1, probe_a)
            s1_curve_b[str(count)] = _evaluate(world, s1, probe_b)

    for flush_index in range(CONTEXT_FLUSH_COUNT):
        context_name = "A" if flush_index % 2 == 0 else "B"
        tracker.observe(world.sample(context_name, "counter-flush").sample_id)
        step += 1

    contradictory_absent = not tracker.contains_any(contradictory_ids)
    if not contradictory_absent:
        raise AssertionError("contradictory adaptation leaked into active context")

    post_a = world.sample("A", "post-primary-a")
    post_b = world.sample("B", "post-primary-b")
    evaluation_surfaces = primary_surfaces | {
        flip_pre.surface_tuple,
        post_a.surface_tuple,
        post_b.surface_tuple,
    }
    surface_overlap = bool(
        evaluation_surfaces & (adaptation_surfaces | contradictory_surfaces)
    )
    if surface_overlap:
        raise AssertionError("evaluation surface overlapped adaptation surface")

    s0_post_a = _evaluate(world, s0, post_a)
    s0_post_b = _evaluate(world, s0, post_b)
    s1_post_a = _evaluate(world, s1, post_a)
    s1_post_b = _evaluate(world, s1, post_b)

    for condition, state, a_result, b_result in (
        ("S0", s0, s0_post_a, s0_post_b),
        ("S1", s1, s1_post_a, s1_post_b),
    ):
        for observation, result in ((post_a, a_result), (post_b, b_result)):
            _trace(
                trace_log,
                world_seed=world_seed,
                seed_index=seed_index,
                step=step,
                role="post-revision-primary",
                condition=condition,
                observation=observation,
                action=state.decide(observation),
                correct=result,
                checkpoint=state.checkpoint_id(),
            )

    return PG003WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        cue_overlap=world.cue_overlap,
        s0_initial_a=s0_initial_a,
        s0_initial_b=s0_initial_b,
        s1_initial_a=s1_initial_a,
        s1_initial_b=s1_initial_b,
        s0_flip_pre_a=s0_flip_pre_a,
        s1_flip_pre_a=s1_flip_pre_a,
        s0_post_a=s0_post_a,
        s0_post_b=s0_post_b,
        s1_post_a=s1_post_a,
        s1_post_b=s1_post_b,
        s0_curve_a=s0_curve_a,
        s0_curve_b=s0_curve_b,
        s1_curve_a=s1_curve_a,
        s1_curve_b=s1_curve_b,
        adaptation_absent_from_context=adaptation_absent,
        contradictory_absent_from_context=contradictory_absent,
        surface_overlap=surface_overlap,
        s0_bytes=len(s0.serialize()),
        s1_bytes=len(s1.serialize()),
        s0_update_count=s0.update_count,
        s1_update_count=s1.update_count,
        s0_mean_update_magnitude=statistics.fmean(update_magnitudes["S0"]),
        s1_mean_update_magnitude=statistics.fmean(update_magnitudes["S1"]),
        s1_retrieval_count=0,
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[PG003WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=seed_index, trace_log=log)
        for seed_index in range(seeds)
    ]
    return results, time.perf_counter() - started


def _rate(values: list[bool]) -> dict[str, object]:
    successes = sum(values)
    n = len(values)
    return {
        "successes": successes,
        "n": n,
        "rate": successes / n,
        "wilson95": list(wilson_interval(successes, n)),
    }


def summarize(results: list[PG003WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    vectors = {
        "S0-initial-A": [r.s0_initial_a for r in results],
        "S0-initial-B": [r.s0_initial_b for r in results],
        "S1-initial-A": [r.s1_initial_a for r in results],
        "S1-initial-B": [r.s1_initial_b for r in results],
        "S0-flip-pre-A": [r.s0_flip_pre_a for r in results],
        "S1-flip-pre-A": [r.s1_flip_pre_a for r in results],
        "S0-post-A": [r.s0_post_a for r in results],
        "S0-post-B": [r.s0_post_b for r in results],
        "S1-post-A": [r.s1_post_a for r in results],
        "S1-post-B": [r.s1_post_b for r in results],
    }
    rates = {name: _rate(values) for name, values in vectors.items()}

    delta_a = rates["S1-post-A"]["rate"] - rates["S0-post-A"]["rate"]
    delta_b = rates["S1-post-B"]["rate"] - rates["S0-post-B"]["rate"]
    delta_a_ci = paired_bootstrap_delta(
        vectors["S1-post-A"],
        vectors["S0-post-A"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )
    delta_b_ci = paired_bootstrap_delta(
        vectors["S1-post-B"],
        vectors["S0-post-B"],
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED + 1,
    )

    b_regression = rates["S1-initial-B"]["rate"] - rates["S1-post-B"]["rate"]
    min_post = min(
        rates["S1-post-A"]["rate"],
        rates["S1-post-B"]["rate"],
    )

    curve: dict[str, dict[str, float]] = {}
    for count in CURVE_COUNTS:
        key = str(count)
        curve[key] = {
            "S0-A": sum(r.s0_curve_a[key] for r in results) / len(results),
            "S0-B": sum(r.s0_curve_b[key] for r in results) / len(results),
            "S1-A": sum(r.s1_curve_a[key] for r in results) / len(results),
            "S1-B": sum(r.s1_curve_b[key] for r in results) / len(results),
        }

    state_sizes = {r.s1_bytes for r in results} | {r.s0_bytes for r in results}
    gate_checks = {
        "s1_initial_a_gte_0_75": rates["S1-initial-A"]["rate"] >= 0.75,
        "s1_initial_b_gte_0_75": rates["S1-initial-B"]["rate"] >= 0.75,
        "s1_post_a_gte_0_75": rates["S1-post-A"]["rate"] >= 0.75,
        "s1_post_b_gte_0_75": rates["S1-post-B"]["rate"] >= 0.75,
        "s1_b_regression_lte_0_10": b_regression <= 0.10,
        "s1_min_post_gte_0_75": min_post >= 0.75,
        "s1_retrieval_count_eq_0": sum(r.s1_retrieval_count for r in results) == 0,
        "initial_adaptation_absent": all(
            r.adaptation_absent_from_context for r in results
        ),
        "contradictory_adaptation_absent": all(
            r.contradictory_absent_from_context for r in results
        ),
        "surface_overlap_eq_0": not any(r.surface_overlap for r in results),
        "state_size_fixed": len(state_sizes) == 1,
    }

    return {
        "rates": rates,
        "s1_b_regression": b_regression,
        "s1_min_post": min_post,
        "s1_minus_s0_post_a": delta_a,
        "s1_minus_s0_post_a_bootstrap95": list(delta_a_ci),
        "s1_minus_s0_post_b": delta_b,
        "s1_minus_s0_post_b_bootstrap95": list(delta_b_ci),
        "curve": curve,
        "mean_cue_overlap": statistics.fmean(r.cue_overlap for r in results),
        "cue_overlap_range": [
            min(r.cue_overlap for r in results),
            max(r.cue_overlap for r in results),
        ],
        "state_bytes": next(iter(state_sizes)),
        "mean_s0_update_magnitude": statistics.fmean(
            r.s0_mean_update_magnitude for r in results
        ),
        "mean_s1_update_magnitude": statistics.fmean(
            r.s1_mean_update_magnitude for r in results
        ),
        "gate": {
            "checks": gate_checks,
            "passes": all(gate_checks.values()),
            "capability_boundary_review_required": True,
        },
    }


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


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[PG003WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "generator_version": GENERATOR_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "seeds": FROZEN_SEEDS,
        "initial_per_context": INITIAL_PER_CONTEXT,
        "contradictory_a_count": CONTRADICTORY_A_COUNT,
        "active_context_capacity": ACTIVE_CONTEXT_CAPACITY,
        "context_flush_count": CONTEXT_FLUSH_COUNT,
        "decay": DECAY,
        "cue_overlap_bounds": [CUE_OVERLAP_MIN, CUE_OVERLAP_MAX],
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
    with (output_dir / "worlds.jsonl").open("w", encoding="utf-8") as handle:
        for result in results:
            handle.write(json.dumps(asdict(result), sort_keys=True))
            handle.write("\n")
    return {"manifest": manifest, "summary": summary}
