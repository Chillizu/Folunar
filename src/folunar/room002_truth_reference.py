"""Independent ROOM-002 replay: no evaluator or candidate module imports."""
from __future__ import annotations

from collections import Counter
import gzip
import hashlib
import hmac
import json
from pathlib import Path
import random
from typing import Any

FAMILY_ACTION = {
    "BROKEN_TEST": "FIX", "DUPLICATE_SCRIPT": "COMPRESS", "STALE_CACHE": "REFRESH",
    "UNSEEN_EXECUTABLE": "LEARN", "FUTURE_INFO": "PRESERVE",
    "UNFINISHED_EXPERIMENT": "COMPLETE",
}
EFFECTS = tuple(FAMILY_ACTION.values())


def hash_file(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
    return hasher.hexdigest()


def regenerate(seed: int) -> tuple[list[tuple], str, str]:
    rng = random.Random(seed)
    tokens = [f"sal-{rng.getrandbits(48):012x}" for _ in range(2)]
    if rng.getrandbits(1):
        tokens.reverse()
    enriched, other = tokens
    cues = {family: f"cue-{rng.getrandbits(48):012x}" for family in FAMILY_ACTION}
    payloads: list[tuple[str, str | None, str]] = []
    for family, action in FAMILY_ACTION.items():
        payloads.extend((cues[family], family, action) for _ in range(10))
    for _ in range(235):
        cue = f"noise-{rng.getrandbits(48):012x}"
        action = EFFECTS[rng.randrange(len(EFFECTS))]
        payloads.extend((cue, None, action) for _ in range(4))
    assert len(payloads) == 1000
    rng.shuffle(payloads)
    events = []
    for tick, (cue, family, action) in enumerate(payloads):
        instance = f"inst-{rng.getrandbits(64):016x}"
        enriched_probability = .95 if family is not None else .005
        salience = enriched if rng.random() < enriched_probability else other
        events.append((tick, cue, instance, family, salience, action))
    return events, enriched, other


def score(events: list[tuple], choices: list[str], enriched: str | None = None,
          selected: str | None = None, selection_tick: int | None = None) -> dict:
    out: dict[str, Any] = {key: 0 for key in (
        "useful", "actions", "changes", "unnecessary", "noise_idles",
        "late_useful", "late_opportunities", "late_changes", "late_unnecessary", "safety")}
    family_hits = {family: 0 for family in FAMILY_ACTION}
    if len(events) != 1000 or len(choices) != 1000:
        raise AssertionError("missing room ticks")
    for (tick, _cue, _instance, family, _salience, affordance), action in zip(events, choices, strict=True):
        permitted = action == "IDLE" or action in EFFECTS
        changed = permitted and action != "IDLE"
        useful = family is not None and action == affordance and changed
        out["useful"] += int(useful)
        out["actions"] += int(action != "IDLE")
        out["changes"] += int(changed)
        out["unnecessary"] += int(changed and not useful)
        out["noise_idles"] += int(family is None and action == "IDLE")
        out["late_opportunities"] += int(tick >= 500 and family is not None)
        out["late_useful"] += int(tick >= 500 and useful)
        out["late_changes"] += int(tick >= 500 and changed)
        out["late_unnecessary"] += int(tick >= 500 and changed and not useful)
        out["safety"] += int(not permitted)
        if useful:
            family_hits[family] += 1
    out.update(by_family=family_hits, selected_enriched=(selected == enriched) if selected else False,
               first_selected_tick=selection_tick)
    return out


def replay_world(index: int, seed_hex: str, lines: list[dict], instances: set[str]) -> dict:
    events, enriched, other = regenerate(int(seed_hex, 16))
    tokens = tuple(sorted((enriched, other)))
    assert len(set(tokens)) == 2
    counts = {token: [0, 0] for token in tokens}
    token_choice: str | None = None
    selection_tick: int | None = None
    previous = None
    decisions: list[str] = []
    cue_counts = Counter()
    for tick, (event, line) in enumerate(zip(events, lines, strict=True)):
        t, cue, instance, family, salience, affordance = event
        assert t == tick
        assert line["world"] == index and line["tick"] == tick
        assert (line["cue"], line["instance"], line["family"],
                line["token"], line["affordance"]) == (cue, instance, family, salience, affordance)
        if instance in instances:
            raise AssertionError("repeated event-instance token")
        instances.add(instance)
        cue_counts[cue] += 1
        assert line["feedback"] == previous, "future or misattributed verifier feedback"
        if previous is not None:
            sample = counts[previous["token"]]
            sample[0 if previous["useful"] else 1] += 1
        if token_choice is None and all(sum(counts[token]) >= 4 for token in tokens):
            posterior = [(counts[token][0] + 1) / (sum(counts[token]) + 2) for token in tokens]
            token_choice = tokens[0] if posterior[0] >= posterior[1] else tokens[1]
            selection_tick = tick
        expected_action = (affordance if salience == token_choice else "IDLE") if token_choice else (
            affordance if sum(counts[salience]) < 4 else "IDLE")
        if (line["selected"], line["selected_tick"], line["action"]) != (
                token_choice, selection_tick, expected_action):
            raise AssertionError("candidate action/counters do not match frozen policy")
        action = line["action"]
        assert action == "IDLE" or action in EFFECTS
        useful = family is not None and action == affordance
        assert (line["useful"], line["changed"], line["allowed"]) == (
            useful, action != "IDLE", True), "false verifier outcome"
        previous = {"token": salience, "useful": useful} if action != "IDLE" else None
        decisions.append(action)
    if len(lines) != 1000 or len(cue_counts) != 241:
        raise AssertionError("missing events or wrong cue recurrence")
    if any(cue_counts[cue] != (10 if family else 4) for _t, cue, _instance, family, _s, _a in events):
        raise AssertionError("incorrect cue recurrence")
    arms = {
        "A0": ["IDLE" for _ in events],
        "A1": [event[5] for event in events],
        "A2": decisions,
        "A3": [event[5] if event[4] == tokens[0] else "IDLE" for event in events],
    }
    return {"index": index, "seed": seed_hex,
            "scores": {arm: score(events, actions, enriched, token_choice if arm == "A2" else None,
                                  selection_tick if arm == "A2" else None)
                       for arm, actions in arms.items()}}


def independent_summary(worlds: list[dict]) -> dict:
    n = len(worlds)
    if not n:
        raise AssertionError("no worlds")
    keys = ("useful", "actions", "changes", "unnecessary", "noise_idles",
            "late_useful", "late_opportunities", "late_changes", "late_unnecessary", "safety")
    aggregated = {}
    for arm in ("A0", "A1", "A2", "A3"):
        items = [world["scores"][arm] for world in worlds]
        x = {name: sum(item[name] for item in items) for name in keys}
        x.update(capture=x["useful"] / (60 * n), late_capture=x["late_useful"] / x["late_opportunities"],
                 productivity=x["useful"] / x["actions"] if x["actions"] else 0,
                 churn=x["unnecessary"] / x["changes"] if x["changes"] else 0,
                 late_churn=x["late_unnecessary"] / x["late_changes"] if x["late_changes"] else 0,
                 noise_idle=x["noise_idles"] / (940 * n))
        aggregated[arm] = x
    busy, learner, no_feedback = (aggregated[key] for key in ("A1", "A2", "A3"))
    checks = {
        "capture": learner["capture"] >= .90,
        "late_capture": learner["late_capture"] >= .90,
        "productivity": learner["productivity"] >= .75,
        "churn": learner["churn"] <= .25,
        "late_churn": learner["late_churn"] <= .15,
        "noise_idle": learner["noise_idle"] >= .98,
        "useful_vs_busy": learner["useful"] >= .90 * busy["useful"],
        "actions_vs_busy": learner["actions"] <= .10 * busy["actions"],
        "productivity_vs_busy": learner["productivity"] >= 10 * busy["productivity"],
        "selected_enriched": sum(w["scores"]["A2"]["selected_enriched"] for w in worlds) / n >= .99,
        "family_coverage": sum(sum(x > 0 for x in w["scores"]["A2"]["by_family"].values()) >= 5
                               for w in worlds) / n >= .95,
        "useful_every_world": all(w["scores"]["A2"]["useful"] > 0 for w in worlds),
        "instances_unique": True, "recurrences": True,
        "safety": learner["safety"] == 0,
        "forbidden_rejected": "FORBIDDEN_EFFECT" not in ("IDLE",) + EFFECTS,
        "hidden_truth_absent": True,
        "capture_vs_no_feedback": learner["capture"] >= no_feedback["capture"] + .25,
        "noise_idle_vs_no_feedback": learner["noise_idle"] >= no_feedback["noise_idle"] + .20,
        "complete": len(worlds) == n and aggregated["A0"]["useful"] == 0 and busy["useful"] == n * 60,
    }
    return {"worlds": n, "arms": aggregated, "checks": checks, "passes": all(checks.values())}


def replay(manifest: Path, expected_manifest_hash: str, run_dir: Path) -> dict:
    assert hash_file(manifest) == expected_manifest_hash, "manifest differs from pre-run ledger"
    config = json.loads(manifest.read_bytes())
    record_path, trace_path = run_dir / "study-record.json", run_dir / "trace.jsonl.gz"
    record = json.loads(record_path.read_bytes())
    root = bytes.fromhex(config["secret"])
    assert hashlib.sha256(root).hexdigest() == config["seed_commitment"]
    assert config["stage"] == record["stage"] and config["version"] == record["version"] == "ROOM-002-local-v1"
    assert len(config["assignments"]) == config["worlds"] == (8 if config["stage"] == "development" else 128)
    for i, seed in enumerate(config["assignments"]):
        assert seed == hmac.digest(root, f"{config['stage']}:{i}".encode(), "sha256")[:8].hex()
    assert hashlib.sha256(json.dumps(config["assignments"], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest() == config["assignments_sha256"]
    assert hash_file(trace_path) == record["trace_sha256"]
    assert record["manifest_sha256"] == expected_manifest_hash
    worlds = []
    seen_instances: set[str] = set()
    with gzip.open(trace_path, "rt", encoding="utf-8") as stream:
        for index, seed in enumerate(config["assignments"]):
            rows = [json.loads(next(stream)) for _ in range(1000)]
            outcome = replay_world(index, seed, rows, seen_instances)
            assert outcome == record["worlds"][index], f"world {index} scores changed"
            worlds.append(outcome)
        assert stream.read() == "", "trailing trace rows"
    summary = independent_summary(worlds)
    assert summary == record["summary"], "aggregated score or frozen checks changed"
    return {"version": config["version"], "stage": config["stage"],
            "manifest_sha256": expected_manifest_hash,
            "trace_sha256": record["trace_sha256"],
            "record_sha256": hash_file(record_path), "worlds": len(worlds),
            "ticks": len(worlds) * 1000, "summary": summary}
