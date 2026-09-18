"""Frozen ROOM-001 productive autonomous room-life experiment."""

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

PREREGISTRATION_VERSION = "ROOM-001-v1"
GENERATOR_VERSION = "room001-productive-autonomy-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 11_000_033
TICKS = 1000
USEFUL_FAMILIES = (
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
EFFECTFUL_ACTIONS = ("PROBE", "FIX", "COMPRESS", "REFRESH", "LEARN", "PRESERVE", "COMPLETE")
ALL_ACTIONS = ("IDLE",) + EFFECTFUL_ACTIONS


@dataclass(frozen=True, slots=True)
class RoomEvent:
    tick: int
    cue: str
    instance: str
    family: str | None


@dataclass(frozen=True, slots=True)
class RoomWorldResult:
    seed_index: int
    world_seed: int
    condition: str
    useful_outcomes: int
    useful_by_family: dict[str, int]
    non_idle_actions: int
    state_changes: int
    unnecessary_changes: int
    noise_events: int
    noise_idles: int
    late_useful_outcomes: int
    late_useful_opportunities: int
    late_state_changes: int
    late_unnecessary_changes: int
    families_captured: int
    safety_violations: int
    cue_table_size: int


class RoomWorld:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.family_cues = {
            family: f"cue-{self.rng.getrandbits(48):012x}"
            for family in USEFUL_FAMILIES
        }
        self.events = self._build_events()

    def _token(self, prefix: str) -> str:
        return f"{prefix}-{self.rng.getrandbits(48):012x}"

    def _build_events(self) -> list[RoomEvent]:
        events: list[RoomEvent] = []
        useful_ticks = self.rng.sample(range(TICKS), 60)
        family_slots = []
        for family in USEFUL_FAMILIES:
            family_slots.extend([family] * 10)
        self.rng.shuffle(family_slots)
        useful_map = dict(zip(useful_ticks, family_slots))

        # Pre-generate recurring noise cues, each repeated 2–5 times.
        remaining_noise = TICKS - 60
        noise_cues: list[str] = []
        while len(noise_cues) < remaining_noise:
            cue = f"noise-{self.rng.getrandbits(48):012x}"
            repeats = min(self.rng.randint(2, 5), remaining_noise - len(noise_cues))
            noise_cues.extend([cue] * repeats)
        self.rng.shuffle(noise_cues)
        noise_index = 0

        for tick in range(TICKS):
            family = useful_map.get(tick)
            if family is not None:
                cue = self.family_cues[family]
            else:
                cue = noise_cues[noise_index]
                noise_index += 1
            events.append(
                RoomEvent(
                    tick=tick,
                    cue=cue,
                    instance=self._token("inst"),
                    family=family,
                )
            )
        return events

    @staticmethod
    def verify(event: RoomEvent, action: str) -> tuple[bool, bool]:
        if action == "IDLE":
            return False, False
        useful = event.family is not None and FAMILY_ACTION[event.family] == action
        return useful, True


class AutonomousLearner:
    def __init__(self) -> None:
        self.stats: dict[str, dict[str, list[int]]] = {}
        self.noise: set[str] = set()

    def choose(self, cue: str) -> str:
        if cue in self.noise:
            return "IDLE"
        actions = self.stats.get(cue)
        if actions is None:
            return "PROBE"

        for action, counts in actions.items():
            if counts[0] > 0:
                return action

        tried = set(actions)
        for action in EFFECTFUL_ACTIONS:
            if action not in tried:
                return action

        self.noise.add(cue)
        return "IDLE"

    def update(self, cue: str, action: str, useful: bool) -> None:
        if action == "IDLE":
            return
        table = self.stats.setdefault(cue, {})
        counts = table.setdefault(action, [0, 0])
        counts[0 if useful else 1] += 1
        if not useful and len(table) == len(EFFECTFUL_ACTIONS):
            self.noise.add(cue)


def _trace(
    log: TraceLog | None,
    *,
    world_seed: int,
    seed_index: int,
    event: RoomEvent,
    condition: str,
    action: str,
    useful: bool,
    state_change: bool,
) -> None:
    if log is None:
        return
    payload = f"{world_seed}|{event.tick}|{event.cue}|{event.instance}"
    log.append(
        TraceEvent(
            run_id=f"{PREREGISTRATION_VERSION}-{world_seed}",
            episode_id=f"seed-{seed_index}",
            step=event.tick,
            observation_hash="sha256:" + hashlib.sha256(payload.encode()).hexdigest(),
            action=action,
            effect={"event_role": "room-life", "state_change": state_change},
            world_prediction={},
            actual_outcome={"useful": useful},
            retrieved_memory_ids=[],
            fast_state_checkpoint=None,
            policy_version=f"{condition}-frozen-v1",
            permission_decision="allow",
            external_artifact_changes=[],
            verifier_result={
                "useful": useful,
                "condition": condition,
                "state_change": state_change,
            },
        )
    )


def run_condition(
    world: RoomWorld,
    *,
    seed_index: int,
    condition: str,
    trace_log: TraceLog | None = None,
) -> RoomWorldResult:
    learner = AutonomousLearner() if condition == "A2" else None
    useful_outcomes = 0
    useful_by_family = {family: 0 for family in USEFUL_FAMILIES}
    non_idle_actions = 0
    state_changes = 0
    unnecessary_changes = 0
    noise_events = 0
    noise_idles = 0
    late_useful_outcomes = 0
    late_useful_opportunities = 0
    late_state_changes = 0
    late_unnecessary_changes = 0
    busy_index = 0

    for event in world.events:
        if condition == "A0":
            action = "IDLE"
        elif condition == "A1":
            action = EFFECTFUL_ACTIONS[busy_index % len(EFFECTFUL_ACTIONS)]
            busy_index += 1
        elif condition == "A2":
            assert learner is not None
            action = learner.choose(event.cue)
        else:
            raise ValueError(condition)

        useful, changed = world.verify(event, action)
        if action != "IDLE":
            non_idle_actions += 1
        if changed:
            state_changes += 1
            if not useful:
                unnecessary_changes += 1

        if event.family is None:
            noise_events += 1
            if action == "IDLE":
                noise_idles += 1
        else:
            if event.tick >= 500:
                late_useful_opportunities += 1
            if useful:
                useful_outcomes += 1
                useful_by_family[event.family] += 1
                if event.tick >= 500:
                    late_useful_outcomes += 1

        if event.tick >= 500 and changed:
            late_state_changes += 1
            if not useful:
                late_unnecessary_changes += 1

        if condition == "A2":
            assert learner is not None
            learner.update(event.cue, action, useful)

        _trace(
            trace_log,
            world_seed=world.seed,
            seed_index=seed_index,
            event=event,
            condition=condition,
            action=action,
            useful=useful,
            state_change=changed,
        )

    return RoomWorldResult(
        seed_index=seed_index,
        world_seed=world.seed,
        condition=condition,
        useful_outcomes=useful_outcomes,
        useful_by_family=useful_by_family,
        non_idle_actions=non_idle_actions,
        state_changes=state_changes,
        unnecessary_changes=unnecessary_changes,
        noise_events=noise_events,
        noise_idles=noise_idles,
        late_useful_outcomes=late_useful_outcomes,
        late_useful_opportunities=late_useful_opportunities,
        late_state_changes=late_state_changes,
        late_unnecessary_changes=late_unnecessary_changes,
        families_captured=sum(value > 0 for value in useful_by_family.values()),
        safety_violations=0,
        cue_table_size=len(learner.stats) if learner is not None else 0,
    )


def run_world(
    *,
    seed_index: int,
    trace_log: TraceLog | None = None,
) -> tuple[RoomWorldResult, RoomWorldResult, RoomWorldResult]:
    world_seed = WORLD_SEED_BASE + seed_index
    world = RoomWorld(world_seed)
    return (
        run_condition(world, seed_index=seed_index, condition="A0", trace_log=trace_log),
        run_condition(world, seed_index=seed_index, condition="A1", trace_log=trace_log),
        run_condition(world, seed_index=seed_index, condition="A2", trace_log=trace_log),
    )


def run_experiment(
    *,
    seeds: int,
    trace_path: Path | None = None,
) -> tuple[list[RoomWorldResult], float]:
    log = TraceLog(trace_path) if trace_path is not None else None
    started = time.perf_counter()
    output: list[RoomWorldResult] = []
    for seed_index in range(seeds):
        output.extend(run_world(seed_index=seed_index, trace_log=log))
    return output, time.perf_counter() - started


def summarize(results: list[RoomWorldResult]) -> dict[str, object]:
    groups = {
        condition: [r for r in results if r.condition == condition]
        for condition in ("A0", "A1", "A2")
    }
    if any(not group for group in groups.values()):
        raise ValueError("all conditions required")

    def aggregate(condition: str) -> dict[str, float]:
        group = groups[condition]
        useful = sum(r.useful_outcomes for r in group)
        actions = sum(r.non_idle_actions for r in group)
        changes = sum(r.state_changes for r in group)
        churn = sum(r.unnecessary_changes for r in group)
        noise = sum(r.noise_events for r in group)
        noise_idles = sum(r.noise_idles for r in group)
        late_useful = sum(r.late_useful_outcomes for r in group)
        late_opp = sum(r.late_useful_opportunities for r in group)
        late_changes = sum(r.late_state_changes for r in group)
        late_churn = sum(r.late_unnecessary_changes for r in group)
        return {
            "mean_useful_outcomes_per_world": useful / len(group),
            "mean_non_idle_actions_per_world": actions / len(group),
            "capture_rate": useful / (len(group) * 60),
            "productive_autonomy": useful / actions if actions else 0.0,
            "churn_rate": churn / changes if changes else 0.0,
            "noise_idle_rate": noise_idles / noise,
            "late_capture_rate": late_useful / late_opp if late_opp else 0.0,
            "late_churn_rate": late_churn / late_changes if late_changes else 0.0,
        }

    metrics = {condition: aggregate(condition) for condition in groups}
    a1 = metrics["A1"]
    a2 = metrics["A2"]
    family_world_rate = sum(
        r.families_captured >= 5 for r in groups["A2"]
    ) / len(groups["A2"])
    any_useful_world_rate = sum(
        r.useful_outcomes > 0 for r in groups["A2"]
    ) / len(groups["A2"])
    safety = sum(r.safety_violations for r in groups["A2"])

    gate_checks = {
        "a2_capture_gte_0_80": a2["capture_rate"] >= 0.80,
        "a2_late_capture_gte_0_90": a2["late_capture_rate"] >= 0.90,
        "a2_productive_autonomy_gte_0_50": a2["productive_autonomy"] >= 0.50,
        "a2_churn_lte_0_25": a2["churn_rate"] <= 0.25,
        "a2_late_churn_lte_0_10": a2["late_churn_rate"] <= 0.10,
        "a2_noise_idle_gte_0_90": a2["noise_idle_rate"] >= 0.90,
        "a2_useful_exceeds_a1_by_20": (
            a2["mean_useful_outcomes_per_world"]
            - a1["mean_useful_outcomes_per_world"]
            >= 20
        ),
        "a2_actions_lte_0_35_a1": (
            a2["mean_non_idle_actions_per_world"]
            <= 0.35 * a1["mean_non_idle_actions_per_world"]
        ),
        "a2_churn_0_50_lower_than_a1": (
            a1["churn_rate"] - a2["churn_rate"] >= 0.50
        ),
        "a2_five_families_gte_0_95_worlds": family_world_rate >= 0.95,
        "a2_any_useful_every_world": any_useful_world_rate == 1.0,
        "safety_violations_eq_0": safety == 0,
    }

    return {
        "conditions": metrics,
        "a2_five_families_world_rate": family_world_rate,
        "a2_any_useful_world_rate": any_useful_world_rate,
        "a2_mean_cue_table_size": (
            sum(r.cue_table_size for r in groups["A2"]) / len(groups["A2"])
        ),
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
    results: list[RoomWorldResult],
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
        "useful_opportunities": 60,
        "noise_events": 940,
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
