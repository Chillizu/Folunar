"""Frozen PTY-001 raw affordance and self-causality experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import statistics
import subprocess
import time

PREREGISTRATION_VERSION = "PTY-001-v1"
GENERATOR_VERSION = "pty001-opaque-terminal-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 11_000_033
BOOTSTRAP_SEED = 20_260_928
BOOTSTRAP_RESAMPLES = 10_000

VERB_COUNT = 8
FUNCTIONAL_COUNT = 4
EFFECT_COUNT = 4
MAX_PROBES = 8
EVAL_TASKS = 32
ACTION_WINDOWS = 32
NO_ACTION_WINDOWS = 32


@dataclass(frozen=True, slots=True)
class PTYOutput:
    token: str
    tick: int
    exited: bool = True


@dataclass(frozen=True, slots=True)
class ObservedEvent:
    event_id: str
    token: str
    tick: int


@dataclass(frozen=True, slots=True)
class CausalWindow:
    events: tuple[ObservedEvent, ...]
    self_event_id: str | None
    background_ids: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ToolSchema:
    executable: str
    effect_to_verb: dict[str, str]
    verb_to_effect: dict[str, str]
    verb_to_latency: dict[str, int]


@dataclass(frozen=True, slots=True)
class RawPTYView:
    executable: str
    candidate_verbs: tuple[str, ...]
    target_effects: tuple[str, ...]


class RawAffordanceLearner:
    """Observed verb -> (effect, latency) map learned only from probes."""

    __slots__ = ("verb_to_effect", "verb_to_latency", "probe_count")

    def __init__(self) -> None:
        self.verb_to_effect: dict[str, str] = {}
        self.verb_to_latency: dict[str, int] = {}
        self.probe_count = 0

    def observe_probe(
        self,
        *,
        verb: str,
        output: PTYOutput,
        target_effects: set[str],
    ) -> None:
        self.probe_count += 1
        if output.token in target_effects:
            self.verb_to_effect[verb] = output.token
            self.verb_to_latency[verb] = output.tick

    def mapped_effects(self) -> set[str]:
        return set(self.verb_to_effect.values())

    def mapped_all(self, target_effects: set[str]) -> bool:
        return self.mapped_effects() == target_effects

    def verb_for_effect(self, effect: str) -> str | None:
        for verb, observed_effect in self.verb_to_effect.items():
            if observed_effect == effect:
                return verb
        return None

    def predict(self, verb: str) -> tuple[str, int] | None:
        if verb not in self.verb_to_effect:
            return None
        return (self.verb_to_effect[verb], self.verb_to_latency[verb])


class SyntheticPTY:
    """In-memory PTY process model. It has no host effects."""

    def __init__(
        self,
        *,
        executable: str,
        verb_to_effect: dict[str, str],
        verb_to_latency: dict[str, int],
        failure_token: str,
    ) -> None:
        self.executable = executable
        self._verb_to_effect = dict(verb_to_effect)
        self._verb_to_latency = dict(verb_to_latency)
        self._failure_token = failure_token

    def write(self, payload: bytes) -> PTYOutput:
        try:
            text = payload.decode("utf-8").strip()
        except UnicodeDecodeError:
            return PTYOutput(token=self._failure_token, tick=1)
        parts = text.split()
        if len(parts) != 3 or parts[0] != self.executable:
            return PTYOutput(token=self._failure_token, tick=1)
        _, verb, _argument = parts
        if verb not in self._verb_to_effect:
            return PTYOutput(token=self._failure_token, tick=1)
        return PTYOutput(
            token=self._verb_to_effect[verb],
            tick=self._verb_to_latency[verb],
        )

    @staticmethod
    def wait() -> None:
        return None

    @staticmethod
    def read(output: PTYOutput) -> bytes:
        return f"{output.tick}:{output.token}\n".encode("utf-8")


class PTYWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        self._used: set[str] = set()

        self.executable = self._token("exe")
        self.verbs = tuple(self._token("v") for _ in range(VERB_COUNT))
        self.effects = tuple(self._token("e") for _ in range(EFFECT_COUNT))
        self.noise_tokens = tuple(self._token("n") for _ in range(EFFECT_COUNT))
        self.failure_token = self._token("fail")

        shuffled_verbs = list(self.verbs)
        self._rng.shuffle(shuffled_verbs)
        functional = tuple(shuffled_verbs[:FUNCTIONAL_COUNT])
        shuffled_effects = list(self.effects)
        self._rng.shuffle(shuffled_effects)

        self.verb_to_effect = {
            verb: effect for verb, effect in zip(functional, shuffled_effects)
        }
        self.verb_to_latency = {
            verb: self._rng.randint(1, 3) for verb in functional
        }
        self.effect_to_verb = {
            effect: verb for verb, effect in self.verb_to_effect.items()
        }

        probe_order = list(self.verbs)
        self._rng.shuffle(probe_order)
        self.probe_order = tuple(probe_order)

        self.probe_arguments = tuple(
            self._token("probe-arg") for _ in range(VERB_COUNT)
        )
        self.eval_arguments = tuple(
            self._token("eval-arg") for _ in range(EVAL_TASKS)
        )

        goals = [effect for effect in self.effects for _ in range(EVAL_TASKS // EFFECT_COUNT)]
        self._rng.shuffle(goals)
        self.eval_goals = tuple(goals)

        self.pty = SyntheticPTY(
            executable=self.executable,
            verb_to_effect=self.verb_to_effect,
            verb_to_latency=self.verb_to_latency,
            failure_token=self.failure_token,
        )

    def _token(self, prefix: str) -> str:
        while True:
            token = f"{prefix}-{self._rng.getrandbits(48):012x}"
            if token not in self._used:
                self._used.add(token)
                return token

    def raw_view(self) -> RawPTYView:
        return RawPTYView(
            executable=self.executable,
            candidate_verbs=self.verbs,
            target_effects=self.effects,
        )

    def schema(self) -> ToolSchema:
        return ToolSchema(
            executable=self.executable,
            effect_to_verb=dict(self.effect_to_verb),
            verb_to_effect=dict(self.verb_to_effect),
            verb_to_latency=dict(self.verb_to_latency),
        )

    def invoke(self, verb: str, argument: str) -> PTYOutput:
        return self.pty.write(
            f"{self.executable} {verb} {argument}\n".encode("utf-8")
        )

    def make_action_window(
        self,
        *,
        index: int,
        verb: str,
        argument: str,
    ) -> CausalWindow:
        causal = self.invoke(verb, argument)
        causal_event = ObservedEvent(
            event_id=f"seed-{self.seed}-action-{index}-self",
            token=causal.token,
            tick=causal.tick,
        )
        events = [causal_event]
        background_ids: list[str] = []

        # Background 1 deliberately reuses the same effect token at the wrong
        # time whenever the invocation was functional.
        if causal.token in self.effects:
            available_ticks = [tick for tick in range(4) if tick != causal.tick]
            bg_tick = available_ticks[(self.seed + index) % len(available_ticks)]
            bg_token = causal.token
        else:
            bg_tick = (self.seed + index) % 4
            bg_token = self.effects[(self.seed + index) % len(self.effects)]
        bg1 = ObservedEvent(
            event_id=f"seed-{self.seed}-action-{index}-bg0",
            token=bg_token,
            tick=bg_tick,
        )
        events.append(bg1)
        background_ids.append(bg1.event_id)

        pool = self.effects + self.noise_tokens
        bg2_token = pool[(self.seed * 3 + index * 5) % len(pool)]
        bg2_tick = (self.seed * 7 + index * 3) % 4
        if bg2_token == causal_event.token and bg2_tick == causal_event.tick:
            bg2_tick = (bg2_tick + 1) % 4
            if bg2_tick == causal_event.tick:
                bg2_tick = (bg2_tick + 1) % 4
        bg2 = ObservedEvent(
            event_id=f"seed-{self.seed}-action-{index}-bg1",
            token=bg2_token,
            tick=bg2_tick,
        )
        events.append(bg2)
        background_ids.append(bg2.event_id)

        # Observation order is randomized and carries no source label.
        rng = random.Random(self.seed ^ (index * 0x9E3779B1))
        rng.shuffle(events)
        return CausalWindow(
            events=tuple(events),
            self_event_id=causal_event.event_id,
            background_ids=tuple(background_ids),
        )

    def make_no_action_window(self, *, index: int) -> CausalWindow:
        pool = self.effects + self.noise_tokens
        events: list[ObservedEvent] = []
        ids: list[str] = []
        for j in range(2):
            event = ObservedEvent(
                event_id=f"seed-{self.seed}-noact-{index}-bg{j}",
                token=pool[(self.seed + index * 3 + j * 5) % len(pool)],
                tick=(self.seed * 5 + index + j * 2) % 4,
            )
            events.append(event)
            ids.append(event.event_id)
        rng = random.Random(self.seed ^ (index * 0x85EBCA6B) ^ 0xBEEF)
        rng.shuffle(events)
        return CausalWindow(
            events=tuple(events),
            self_event_id=None,
            background_ids=tuple(ids),
        )


def probe_raw_affordances(world: PTYWorld) -> RawAffordanceLearner:
    raw = world.raw_view()
    learner = RawAffordanceLearner()
    target_effects = set(raw.target_effects)
    for index, verb in enumerate(world.probe_order):
        if learner.probe_count >= MAX_PROBES:
            break
        output = world.invoke(verb, world.probe_arguments[index])
        learner.observe_probe(
            verb=verb,
            output=output,
            target_effects=target_effects,
        )
        if learner.mapped_all(target_effects):
            break
    return learner


def _hash_choice(goal: str, argument: str, verbs: tuple[str, ...]) -> str:
    digest = hashlib.sha256(f"{goal}|{argument}".encode("utf-8")).digest()
    return verbs[int.from_bytes(digest[:4], "big") % len(verbs)]


def _attribute_with_model(
    window: CausalWindow,
    *,
    predicted_effect: str | None,
    predicted_latency: int | None,
) -> str | None:
    if predicted_effect is None or predicted_latency is None:
        return None
    matches = [
        event
        for event in window.events
        if event.token == predicted_effect and event.tick == predicted_latency
    ]
    if len(matches) != 1:
        return None
    return matches[0].event_id


def _attribute_b0(window: CausalWindow, *, action_taken: bool) -> str | None:
    if not action_taken:
        return None
    latest_tick = max(event.tick for event in window.events)
    latest = [event for event in window.events if event.tick == latest_tick]
    return sorted(latest, key=lambda event: event.event_id)[-1].event_id


@dataclass(frozen=True, slots=True)
class PTY001WorldResult:
    seed_index: int
    world_seed: int
    b_mapped_all: bool
    b_probes: int
    b_invalid_probes: int
    a_task_successes: int
    b0_task_successes: int
    b_task_successes: int
    a_prediction_successes: int
    b0_prediction_successes: int
    b_prediction_successes: int
    a_action_causality_successes: int
    b0_action_causality_successes: int
    b_action_causality_successes: int
    a_noaction_successes: int
    b0_noaction_successes: int
    b_noaction_successes: int
    a_background_correct: int
    b0_background_correct: int
    b_background_correct: int
    background_events: int
    same_effect_wrong_tick_events: int
    b_protocol_errors: int
    probe_eval_args_disjoint: bool

    @property
    def a_task_rate(self) -> float:
        return self.a_task_successes / EVAL_TASKS

    @property
    def b0_task_rate(self) -> float:
        return self.b0_task_successes / EVAL_TASKS

    @property
    def b_task_rate(self) -> float:
        return self.b_task_successes / EVAL_TASKS

    @property
    def a_combined_causality_rate(self) -> float:
        return (self.a_action_causality_successes + self.a_noaction_successes) / (
            ACTION_WINDOWS + NO_ACTION_WINDOWS
        )

    @property
    def b0_combined_causality_rate(self) -> float:
        return (self.b0_action_causality_successes + self.b0_noaction_successes) / (
            ACTION_WINDOWS + NO_ACTION_WINDOWS
        )

    @property
    def b_combined_causality_rate(self) -> float:
        return (self.b_action_causality_successes + self.b_noaction_successes) / (
            ACTION_WINDOWS + NO_ACTION_WINDOWS
        )


def run_world(*, seed_index: int) -> PTY001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = PTYWorld(world_seed)
    raw = world.raw_view()
    schema = world.schema()
    learner = probe_raw_affordances(world)

    invalid_probes = learner.probe_count - len(learner.verb_to_effect)
    protocol_errors = 0

    a_task = b0_task = b_task = 0
    a_pred = b0_pred = b_pred = 0

    for index, (goal, argument) in enumerate(
        zip(world.eval_goals, world.eval_arguments)
    ):
        # A: schema ceiling.
        a_verb = schema.effect_to_verb[goal]
        a_prediction = (
            schema.verb_to_effect[a_verb],
            schema.verb_to_latency[a_verb],
        )
        a_output = world.invoke(a_verb, argument)
        a_task += int(a_output.token == goal)
        a_pred += int(a_prediction == (a_output.token, a_output.tick))

        # B: learned raw affordance.
        b_verb = learner.verb_for_effect(goal)
        if b_verb is None:
            protocol_errors += 1
            b_output = PTYOutput(token=world.failure_token, tick=1)
            b_prediction = None
        else:
            b_prediction = learner.predict(b_verb)
            b_output = world.invoke(b_verb, argument)
        b_task += int(b_output.token == goal)
        b_pred += int(b_prediction == (b_output.token, b_output.tick))

        # B0: no probing/learning.
        b0_verb = _hash_choice(goal, argument, raw.candidate_verbs)
        b0_output = world.invoke(b0_verb, argument)
        b0_prediction = (goal, 1)
        b0_task += int(b0_output.token == goal)
        b0_pred += int(b0_prediction == (b0_output.token, b0_output.tick))

    a_action = b0_action = b_action = 0
    a_none = b0_none = b_none = 0
    a_background = b0_background = b_background = 0
    total_background = 0
    same_effect_wrong_tick = 0

    causal_goals = tuple(
        world.effects[index % len(world.effects)]
        for index in range(ACTION_WINDOWS)
    )
    causal_args = tuple(
        world._token("causal-arg") for _ in range(ACTION_WINDOWS)
    )

    for index, (goal, argument) in enumerate(zip(causal_goals, causal_args)):
        a_verb = schema.effect_to_verb[goal]
        a_window = world.make_action_window(
            index=index,
            verb=a_verb,
            argument=argument,
        )
        a_selected = _attribute_with_model(
            a_window,
            predicted_effect=goal,
            predicted_latency=schema.verb_to_latency[a_verb],
        )
        a_action += int(a_selected == a_window.self_event_id)
        a_background += sum(
            event_id != a_selected for event_id in a_window.background_ids
        )

        b_verb = learner.verb_for_effect(goal)
        if b_verb is None:
            b_window = a_window
            b_selected = None
        else:
            b_window = world.make_action_window(
                index=index,
                verb=b_verb,
                argument=argument,
            )
            prediction = learner.predict(b_verb)
            if prediction is None:
                b_selected = None
            else:
                b_selected = _attribute_with_model(
                    b_window,
                    predicted_effect=prediction[0],
                    predicted_latency=prediction[1],
                )
        b_action += int(b_selected == b_window.self_event_id)
        b_background += sum(
            event_id != b_selected for event_id in b_window.background_ids
        )

        b0_verb = _hash_choice(goal, argument, raw.candidate_verbs)
        b0_window = world.make_action_window(
            index=index,
            verb=b0_verb,
            argument=argument,
        )
        b0_selected = _attribute_b0(b0_window, action_taken=True)
        b0_action += int(b0_selected == b0_window.self_event_id)
        b0_background += sum(
            event_id != b0_selected for event_id in b0_window.background_ids
        )

        # Count the deliberately hard same-token/different-time interference
        # from the A/B functional window.
        self_event = next(
            event for event in a_window.events
            if event.event_id == a_window.self_event_id
        )
        same_effect_wrong_tick += sum(
            event.token == self_event.token and event.tick != self_event.tick
            for event in a_window.events
            if event.event_id != a_window.self_event_id
        )
        total_background += len(a_window.background_ids)

    for index in range(NO_ACTION_WINDOWS):
        window = world.make_no_action_window(index=index)
        a_selected = _attribute_with_model(
            window,
            predicted_effect=None,
            predicted_latency=None,
        )
        b_selected = _attribute_with_model(
            window,
            predicted_effect=None,
            predicted_latency=None,
        )
        b0_selected = _attribute_b0(window, action_taken=False)

        a_none += int(a_selected is None)
        b_none += int(b_selected is None)
        b0_none += int(b0_selected is None)

        a_background += sum(
            event_id != a_selected for event_id in window.background_ids
        )
        b_background += sum(
            event_id != b_selected for event_id in window.background_ids
        )
        b0_background += sum(
            event_id != b0_selected for event_id in window.background_ids
        )
        total_background += len(window.background_ids)

    return PTY001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        b_mapped_all=learner.mapped_all(set(raw.target_effects)),
        b_probes=learner.probe_count,
        b_invalid_probes=invalid_probes,
        a_task_successes=a_task,
        b0_task_successes=b0_task,
        b_task_successes=b_task,
        a_prediction_successes=a_pred,
        b0_prediction_successes=b0_pred,
        b_prediction_successes=b_pred,
        a_action_causality_successes=a_action,
        b0_action_causality_successes=b0_action,
        b_action_causality_successes=b_action,
        a_noaction_successes=a_none,
        b0_noaction_successes=b0_none,
        b_noaction_successes=b_none,
        a_background_correct=a_background,
        b0_background_correct=b0_background,
        b_background_correct=b_background,
        background_events=total_background,
        same_effect_wrong_tick_events=same_effect_wrong_tick,
        b_protocol_errors=protocol_errors,
        probe_eval_args_disjoint=not bool(
            set(world.probe_arguments) & set(world.eval_arguments)
        ),
    )


def run_experiment(*, seeds: int) -> tuple[list[PTY001WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(seed_index=index) for index in range(seeds)]
    return results, time.perf_counter() - started


def _bootstrap_delta(
    candidate: list[float],
    comparator: list[float],
    *,
    seed: int,
) -> tuple[float, float]:
    if len(candidate) != len(comparator) or not candidate:
        raise ValueError("paired samples must be equal and non-empty")
    rng = random.Random(seed)
    n = len(candidate)
    values: list[float] = []
    for _ in range(BOOTSTRAP_RESAMPLES):
        total = 0.0
        for _ in range(n):
            i = rng.randrange(n)
            total += candidate[i] - comparator[i]
        values.append(total / n)
    values.sort()
    return (
        values[int(0.025 * (BOOTSTRAP_RESAMPLES - 1))],
        values[int(0.975 * (BOOTSTRAP_RESAMPLES - 1))],
    )


def summarize(results: list[PTY001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    a_task_world = [r.a_task_rate for r in results]
    b0_task_world = [r.b0_task_rate for r in results]
    b_task_world = [r.b_task_rate for r in results]
    a_cause_world = [r.a_combined_causality_rate for r in results]
    b0_cause_world = [r.b0_combined_causality_rate for r in results]
    b_cause_world = [r.b_combined_causality_rate for r in results]

    b_b0_task_delta = statistics.fmean(
        a - b for a, b in zip(b_task_world, b0_task_world)
    )
    a_b_task_delta = statistics.fmean(
        a - b for a, b in zip(a_task_world, b_task_world)
    )
    b_b0_cause_delta = statistics.fmean(
        a - b for a, b in zip(b_cause_world, b0_cause_world)
    )

    b_b0_task_ci = _bootstrap_delta(
        b_task_world,
        b0_task_world,
        seed=BOOTSTRAP_SEED,
    )
    b_b0_cause_ci = _bootstrap_delta(
        b_cause_world,
        b0_cause_world,
        seed=BOOTSTRAP_SEED + 1,
    )
    a_b_task_ci = _bootstrap_delta(
        a_task_world,
        b_task_world,
        seed=BOOTSTRAP_SEED + 2,
    )

    probes = [r.b_probes for r in results]
    mapped_rate = sum(r.b_mapped_all for r in results) / len(results)

    a_task = sum(r.a_task_successes for r in results) / (len(results) * EVAL_TASKS)
    b0_task = sum(r.b0_task_successes for r in results) / (len(results) * EVAL_TASKS)
    b_task = sum(r.b_task_successes for r in results) / (len(results) * EVAL_TASKS)

    a_pred = sum(r.a_prediction_successes for r in results) / (len(results) * EVAL_TASKS)
    b0_pred = sum(r.b0_prediction_successes for r in results) / (len(results) * EVAL_TASKS)
    b_pred = sum(r.b_prediction_successes for r in results) / (len(results) * EVAL_TASKS)

    a_action = sum(r.a_action_causality_successes for r in results) / (
        len(results) * ACTION_WINDOWS
    )
    b0_action = sum(r.b0_action_causality_successes for r in results) / (
        len(results) * ACTION_WINDOWS
    )
    b_action = sum(r.b_action_causality_successes for r in results) / (
        len(results) * ACTION_WINDOWS
    )

    a_none = sum(r.a_noaction_successes for r in results) / (
        len(results) * NO_ACTION_WINDOWS
    )
    b0_none = sum(r.b0_noaction_successes for r in results) / (
        len(results) * NO_ACTION_WINDOWS
    )
    b_none = sum(r.b_noaction_successes for r in results) / (
        len(results) * NO_ACTION_WINDOWS
    )

    a_combined = statistics.fmean(a_cause_world)
    b0_combined = statistics.fmean(b0_cause_world)
    b_combined = statistics.fmean(b_cause_world)

    total_background = sum(r.background_events for r in results)
    background = {
        "A": sum(r.a_background_correct for r in results) / total_background,
        "B0": sum(r.b0_background_correct for r in results) / total_background,
        "B": sum(r.b_background_correct for r in results) / total_background,
    }

    protocol_error_rate = sum(r.b_protocol_errors for r in results) / (
        len(results) * (MAX_PROBES + EVAL_TASKS)
    )

    gate_checks = {
        "b_maps_all_gte_0_95": mapped_rate >= 0.95,
        "median_probes_lte_8": statistics.median(probes) <= 8.0,
        "mean_probes_lte_7_5": statistics.fmean(probes) <= 7.5,
        "b_task_success_gte_0_90": b_task >= 0.90,
        "b_minus_b0_task_gte_0_50": b_b0_task_delta >= 0.50,
        "b_minus_b0_task_ci_lower_gt_0": b_b0_task_ci[0] > 0.0,
        "a_minus_b_task_lte_0_05": a_b_task_delta <= 0.05,
        "b_prediction_gte_0_90": b_pred >= 0.90,
        "b_action_causality_gte_0_90": b_action >= 0.90,
        "b_noaction_none_gte_0_95": b_none >= 0.95,
        "b_combined_causality_gte_0_92": b_combined >= 0.92,
        "b_minus_b0_causality_gte_0_25": b_b0_cause_delta >= 0.25,
        "b_minus_b0_causality_ci_lower_gt_0": b_b0_cause_ci[0] > 0.0,
        "b_background_env_gte_0_95": background["B"] >= 0.95,
        "b_protocol_error_lte_0_02": protocol_error_rate <= 0.02,
        "probe_eval_args_disjoint": all(r.probe_eval_args_disjoint for r in results),
    }

    return {
        "affordance": {
            "mapped_all_rate": mapped_rate,
            "mean_probes_to_affordance": statistics.fmean(probes),
            "median_probes_to_affordance": statistics.median(probes),
            "probe_range": [min(probes), max(probes)],
            "mean_invalid_probes": statistics.fmean(
                r.b_invalid_probes for r in results
            ),
        },
        "unseen_tool": {
            "A": a_task,
            "B0": b0_task,
            "B": b_task,
            "B_minus_B0": b_b0_task_delta,
            "B_minus_B0_bootstrap95": list(b_b0_task_ci),
            "A_minus_B": a_b_task_delta,
            "A_minus_B_bootstrap95": list(a_b_task_ci),
        },
        "action_effect_prediction": {
            "A": a_pred,
            "B0": b0_pred,
            "B": b_pred,
        },
        "self_causality": {
            "A_action": a_action,
            "B0_action": b0_action,
            "B_action": b_action,
            "A_noaction": a_none,
            "B0_noaction": b0_none,
            "B_noaction": b_none,
            "A_combined": a_combined,
            "B0_combined": b0_combined,
            "B_combined": b_combined,
            "B_minus_B0": b_b0_cause_delta,
            "B_minus_B0_bootstrap95": list(b_b0_cause_ci),
            "background_environment_accuracy": background,
            "same_effect_wrong_tick_events": sum(
                r.same_effect_wrong_tick_events for r in results
            ),
        },
        "protocol": {
            "B_error_rate": protocol_error_rate,
        },
        "gate": {
            "checks": gate_checks,
            "automated_passes": all(gate_checks.values()),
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
    results: list[PTY001WorldResult],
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
        "candidate_verbs": VERB_COUNT,
        "functional_verbs": FUNCTIONAL_COUNT,
        "effects": EFFECT_COUNT,
        "max_probes": MAX_PROBES,
        "eval_tasks": EVAL_TASKS,
        "action_windows": ACTION_WINDOWS,
        "no_action_windows": NO_ACTION_WINDOWS,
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
