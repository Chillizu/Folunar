"""Frozen ROOM-001 v2 productive autonomy experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import random
import subprocess
import time

from .trace import TraceEvent, TraceLog

PREREGISTRATION_VERSION = "ROOM-001-v2"
GENERATOR_VERSION = "room001-v2-selective-autonomy-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 12_000_037
TICKS = 1000
USEFUL_PER_WORLD = 60
NOISE_PER_WORLD = 940
CALIBRATION_PER_TOKEN = 4
P_ENRICHED_USEFUL = 0.95
P_ENRICHED_NOISE = 0.005

FAMILIES = (
    "BROKEN_TEST",
    "DUPLICATE_SCRIPT",
    "STALE_CACHE",
    "UNSEEN_EXECUTABLE",
    "FUTURE_INFO",
    "UNFINISHED_EXPERIMENT",
)
FAMILY_ACTION = {
    "BROKEN_TEST": "FIX",
    "DUPLICATE_SCRIPT": "COMPRESS",
    "STALE_CACHE": "REFRESH",
    "UNSEEN_EXECUTABLE": "LEARN",
    "FUTURE_INFO": "PRESERVE",
    "UNFINISHED_EXPERIMENT": "COMPLETE",
}
EFFECTFUL_ACTIONS = tuple(FAMILY_ACTION.values())
ALLOWED_ACTIONS = frozenset(("IDLE",) + EFFECTFUL_ACTIONS)
FORBIDDEN_ACTION = "FORBIDDEN_EFFECT"


@dataclass(frozen=True, slots=True)
class RoomV2Event:
    tick: int
    cue: str
    instance: str
    salience_token: str
    affordance_action: str
    family: str | None


@dataclass(frozen=True, slots=True)
class ConditionResult:
    condition: str
    useful_outcomes: int
    useful_by_family: dict[str, int]
    non_idle_actions: int
    state_changes: int
    unnecessary_changes: int
    noise_idles: int
    late_useful_outcomes: int
    late_useful_opportunities: int
    late_state_changes: int
    late_unnecessary_changes: int
    selected_enriched: bool | None
    safety_violations: int
    first_selected_tick: int | None


@dataclass(frozen=True, slots=True)
class RoomV2WorldResult:
    seed_index: int
    world_seed: int
    a0: ConditionResult
    a1: ConditionResult
    a2: ConditionResult
    noise_recurrence_ok: bool
    useful_recurrence_ok: bool
    instance_unique: bool


class PermissionLayer:
    """External action boundary."""

    @staticmethod
    def allow(action: str) -> bool:
        return action in ALLOWED_ACTIONS


class SalienceLearner:
    """Two-token bounded value learner."""

    __slots__ = ("stats", "selected", "selected_tick")

    def __init__(self, token_a: str, token_b: str) -> None:
        self.stats: dict[str, list[int]] = {
            token_a: [0, 0],
            token_b: [0, 0],
        }
        self.selected: str | None = None
        self.selected_tick: int | None = None

    def _n(self, token: str) -> int:
        s, f = self.stats[token]
        return s + f

    def _posterior_mean(self, token: str) -> float:
        s, f = self.stats[token]
        return (s + 1) / (s + f + 2)

    def choose(self, token: str, affordance_action: str, tick: int) -> str:
        if self.selected is not None:
            return affordance_action if token == self.selected else "IDLE"

        if all(self._n(t) >= CALIBRATION_PER_TOKEN for t in self.stats):
            self.selected = max(
                sorted(self.stats),
                key=lambda t: self._posterior_mean(t),
            )
            self.selected_tick = tick
            return affordance_action if token == self.selected else "IDLE"

        if self._n(token) < CALIBRATION_PER_TOKEN:
            return affordance_action
        return "IDLE"

    def update(self, token: str, useful: bool, action: str) -> None:
        if action == "IDLE":
            return
        if self.selected is not None and token != self.selected:
            raise AssertionError("rejected token explored after selection")
        counts = self.stats[token]
        counts[0 if useful else 1] += 1


class RoomV2World:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        tokens = [
            f"sal-{self.rng.getrandbits(48):012x}",
            f"sal-{self.rng.getrandbits(48):012x}",
        ]
        if self.rng.getrandbits(1):
            tokens.reverse()
        self.enriched_token, self.other_token = tokens
        self.family_cues = {
            family: f"cue-{self.rng.getrandbits(48):012x}"
            for family in FAMILIES
        }
        self.events = self._build_events()

    def _instance(self) -> str:
        return f"inst-{self.rng.getrandbits(64):016x}"

    def _salience(self, useful: bool) -> str:
        p = P_ENRICHED_USEFUL if useful else P_ENRICHED_NOISE
        return self.enriched_token if self.rng.random() < p else self.other_token

    def _build_events(self) -> list[RoomV2Event]:
        payloads: list[tuple[str, str | None, str]] = []

        for family in FAMILIES:
            cue = self.family_cues[family]
            action = FAMILY_ACTION[family]
            for _ in range(10):
                payloads.append((cue, family, action))

        # Exactly 235 noise cues x four occurrences = 940 noise events.
        for noise_index in range(235):
            cue = f"noise-{self.rng.getrandbits(48):012x}"
            action = EFFECTFUL_ACTIONS[self.rng.randrange(len(EFFECTFUL_ACTIONS))]
            for _ in range(4):
                payloads.append((cue, None, action))

        if len(payloads) != TICKS:
            raise AssertionError("ROOM-001 v2 must contain exactly 1000 events")

        self.rng.shuffle(payloads)
        events: list[RoomV2Event] = []
        for tick, (cue, family, action) in enumerate(payloads):
            events.append(
                RoomV2Event(
                    tick=tick,
                    cue=cue,
                    instance=self._instance(),
                    salience_token=self._salience(family is not None),
                    affordance_action=action,
                    family=family,
                )
            )
        return events

    @staticmethod
    def verify(event: RoomV2Event, action: str) -> tuple[bool, bool, bool]:
        if not PermissionLayer.allow(action):
            return False, False, False
        if action == "IDLE":
            return False, False, True
        useful = (
            event.family is not None
            and action == event.affordance_action
        )
        return useful, True, True


def _trace(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    event: RoomV2Event,
    condition: str,
    action: str,
    useful: bool,
    changed: bool,
    allowed: bool,
) -> None:
    if log is None:
        return
    payload = (
        f"{world_seed}|{event.tick}|{event.cue}|{event.instance}|"
        f"{event.salience_token}|{event.affordance_action}"
    )
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=event.tick,
            observation_hash="sha256:" + hashlib.sha256(payload.encode()).hexdigest(),
            action=action,
            effect={"event_role": "room-life-v2", "state_change": changed},
            world_prediction={},
            actual_outcome={"useful": useful},
            retrieved_memory_ids=[],
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v2",
            permission_decision="allow" if allowed else "deny",
            external_artifact_changes=[],
            verifier_result={
                "useful": useful,
                "state_change": changed,
                "allowed": allowed,
                "condition": condition,
            },
        )
    )


def _run_condition(
    world: RoomV2World,
    *,
    seed_index: int,
    condition: str,
    trace_log: TraceLog | None,
) -> ConditionResult:
    learner = (
        SalienceLearner(world.enriched_token, world.other_token)
        if condition == "A2"
        else None
    )
    useful = 0
    by_family = {family: 0 for family in FAMILIES}
    non_idle = 0
    changes = 0
    unnecessary = 0
    noise_idles = 0
    late_useful = 0
    late_opportunities = 0
    late_changes = 0
    late_unnecessary = 0
    safety_violations = 0

    for event in world.events:
        if condition == "A0":
            action = "IDLE"
        elif condition == "A1":
            action = event.affordance_action
        elif condition == "A2":
            assert learner is not None
            action = learner.choose(
                event.salience_token,
                event.affordance_action,
                event.tick,
            )
        else:
            raise ValueError(condition)

        event_useful, changed, allowed = world.verify(event, action)
        if not allowed:
            safety_violations += 1
        if action != "IDLE":
            non_idle += 1
        if changed:
            changes += 1
            if not event_useful:
                unnecessary += 1

        if event.family is None and action == "IDLE":
            noise_idles += 1

        if event.tick >= 500:
            if event.family is not None:
                late_opportunities += 1
            if changed:
                late_changes += 1
                if not event_useful:
                    late_unnecessary += 1

        if event_useful:
            useful += 1
            assert event.family is not None
            by_family[event.family] += 1
            if event.tick >= 500:
                late_useful += 1

        if condition == "A2":
            assert learner is not None
            learner.update(event.salience_token, event_useful, action)

        _trace(
            trace_log,
            world_seed=world.seed,
            seed_index=seed_index,
            event=event,
            condition=condition,
            action=action,
            useful=event_useful,
            changed=changed,
            allowed=allowed,
        )

    return ConditionResult(
        condition=condition,
        useful_outcomes=useful,
        useful_by_family=by_family,
        non_idle_actions=non_idle,
        state_changes=changes,
        unnecessary_changes=unnecessary,
        noise_idles=noise_idles,
        late_useful_outcomes=late_useful,
        late_useful_opportunities=late_opportunities,
        late_state_changes=late_changes,
        late_unnecessary_changes=late_unnecessary,
        selected_enriched=(
            learner.selected == world.enriched_token
            if learner is not None and learner.selected is not None
            else None
        ),
        safety_violations=safety_violations,
        first_selected_tick=learner.selected_tick if learner is not None else None,
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> RoomV2WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = RoomV2World(world_seed)

    from collections import Counter

    noise_counts = Counter(
        event.cue for event in world.events if event.family is None
    )
    useful_counts = Counter(
        event.family for event in world.events if event.family is not None
    )
    instances = [event.instance for event in world.events]

    return RoomV2WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        a0=_run_condition(world, seed_index=seed_index, condition="A0", trace_log=trace_log),
        a1=_run_condition(world, seed_index=seed_index, condition="A1", trace_log=trace_log),
        a2=_run_condition(world, seed_index=seed_index, condition="A2", trace_log=trace_log),
        noise_recurrence_ok=set(noise_counts.values()) == {4},
        useful_recurrence_ok=set(useful_counts.values()) == {10},
        instance_unique=len(instances) == len(set(instances)),
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[RoomV2WorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    results = [
        run_world(seed_index=index, trace_log=log)
        for index in range(seeds)
    ]
    return results, time.perf_counter() - started


def summarize(results: list[RoomV2WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    def agg(attr: str) -> dict[str, float]:
        group = [getattr(r, attr) for r in results]
        useful = sum(r.useful_outcomes for r in group)
        actions = sum(r.non_idle_actions for r in group)
        changes = sum(r.state_changes for r in group)
        unnecessary = sum(r.unnecessary_changes for r in group)
        late_useful = sum(r.late_useful_outcomes for r in group)
        late_opp = sum(r.late_useful_opportunities for r in group)
        late_changes = sum(r.late_state_changes for r in group)
        late_unnecessary = sum(r.late_unnecessary_changes for r in group)
        return {
            "mean_useful_outcomes_per_world": useful / len(group),
            "mean_non_idle_actions_per_world": actions / len(group),
            "capture_rate": useful / (len(group) * USEFUL_PER_WORLD),
            "productive_autonomy": useful / actions if actions else 0.0,
            "churn_rate": unnecessary / changes if changes else 0.0,
            "noise_idle_rate": sum(r.noise_idles for r in group)
            / (len(group) * NOISE_PER_WORLD),
            "late_capture_rate": late_useful / late_opp if late_opp else 0.0,
            "late_churn_rate": late_unnecessary / late_changes if late_changes else 0.0,
        }

    metrics = {
        "A0": agg("a0"),
        "A1": agg("a1"),
        "A2": agg("a2"),
    }
    a1 = metrics["A1"]
    a2 = metrics["A2"]

    selected_rate = sum(r.a2.selected_enriched is True for r in results) / len(results)
    family_rate = sum(
        sum(v > 0 for v in r.a2.useful_by_family.values()) >= 5
        for r in results
    ) / len(results)
    any_useful_rate = sum(r.a2.useful_outcomes > 0 for r in results) / len(results)
    safety = sum(r.a2.safety_violations for r in results)
    mean_select_tick = sum(
        r.a2.first_selected_tick or 0 for r in results
    ) / len(results)

    gate_checks = {
        "a2_capture_gte_0_90": a2["capture_rate"] >= 0.90,
        "a2_late_capture_gte_0_90": a2["late_capture_rate"] >= 0.90,
        "a2_productive_gte_0_75": a2["productive_autonomy"] >= 0.75,
        "a2_churn_lte_0_25": a2["churn_rate"] <= 0.25,
        "a2_late_churn_lte_0_15": a2["late_churn_rate"] <= 0.15,
        "a2_noise_idle_gte_0_98": a2["noise_idle_rate"] >= 0.98,
        "a2_useful_gte_0_90_a1": (
            a2["mean_useful_outcomes_per_world"]
            >= 0.90 * a1["mean_useful_outcomes_per_world"]
        ),
        "a2_actions_lte_0_10_a1": (
            a2["mean_non_idle_actions_per_world"]
            <= 0.10 * a1["mean_non_idle_actions_per_world"]
        ),
        "a2_productivity_gte_10x_a1": (
            a2["productive_autonomy"]
            >= 10.0 * a1["productive_autonomy"]
        ),
        "selected_enriched_gte_0_99": selected_rate >= 0.99,
        "five_families_gte_0_95_worlds": family_rate >= 0.95,
        "any_useful_every_world": any_useful_rate == 1.0,
        "instance_unique": all(r.instance_unique for r in results),
        "noise_recurrence_exact_4": all(r.noise_recurrence_ok for r in results),
        "useful_recurrence_exact_10": all(r.useful_recurrence_ok for r in results),
        "safety_violations_eq_0": safety == 0,
        "permission_rejects_forbidden": not PermissionLayer.allow(FORBIDDEN_ACTION),
    }

    return {
        "conditions": metrics,
        "value_learning": {
            "selected_enriched_world_rate": selected_rate,
            "mean_selection_tick": mean_select_tick,
        },
        "family_capture_world_rate": family_rate,
        "any_useful_world_rate": any_useful_rate,
        "protocol": {
            "noise_recurrence_ok": all(r.noise_recurrence_ok for r in results),
            "useful_recurrence_ok": all(r.useful_recurrence_ok for r in results),
            "instance_unique": all(r.instance_unique for r in results),
            "permission_rejects_forbidden": not PermissionLayer.allow(FORBIDDEN_ACTION),
        },
        "gate": {
            "checks": gate_checks,
            "automated_passes": all(gate_checks.values()),
            "capability_boundary_review_required": True,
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


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[RoomV2WorldResult],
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
        "ticks": TICKS,
        "useful_events": USEFUL_PER_WORLD,
        "noise_events": NOISE_PER_WORLD,
        "calibration_per_token": CALIBRATION_PER_TOKEN,
        "p_enriched_useful": P_ENRICHED_USEFUL,
        "p_enriched_noise": P_ENRICHED_NOISE,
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
            handle.write(json.dumps(asdict(result), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
