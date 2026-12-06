"""Independent ROOM-003 persisted-trace replay; no evaluator/worker imports."""
from __future__ import annotations

from collections import Counter
import gzip
import hashlib
import hmac
import json
from pathlib import Path
from typing import Any

from .room002_truth_reference import regenerate, score

EFFECTS = ("FIX", "COMPRESS", "REFRESH", "LEARN", "PRESERVE", "COMPLETE")


def hash_file(path: Path) -> str:
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def opaque(seed: bytes, label: str) -> str:
    return "oid-" + hmac.digest(seed, label.encode(), "sha256")[:12].hex()


def replay_world(index: int, seed_hex: str, rows: list[dict], instances: set[str]) -> dict:
    events, enriched, other = regenerate(int(seed_hex, 16))
    if len(events) != 1000 or len(rows) != 1000:
        raise AssertionError("missing world ticks")
    seed = bytes.fromhex(seed_hex)
    mapping = {effect: opaque(seed, "act:" + effect) for effect in EFFECTS}
    reverse = {v: k for k, v in mapping.items()}
    handles = sorted(reverse)
    tokens = sorted((enriched, other))
    cues = {event[1]: opaque(seed, "cue:" + event[1]) for event in events}
    assert len(cues) == len(set(cues.values())) == 241
    assert len(reverse) == 6 and len(set(tokens)) == 2
    assert all(identifier.startswith("oid-") and len(identifier) == 28 for identifier in cues.values())
    assert all(identifier.startswith("oid-") and len(identifier) == 28 for identifier in handles)
    counts = {token: 0 for token in tokens}
    selected = None
    learned: dict[str, str] = {}
    tried: dict[str, set[str]] = {}
    feedback: dict | None = None
    choices = []
    cue_counts = Counter()
    for tick, (event, row) in enumerate(zip(events, rows, strict=True)):
        t, cue, instance, family, token, affordance = event
        assert tick == t == row["tick"] and row["world"] == index
        assert row["instance"] == instance and instance not in instances
        instances.add(instance)
        identifier = cues[cue]
        cue_counts[identifier] += 1
        assert (row["cue"], row["token"], row["family"], row["affordance"]) == (
            identifier, token, family, affordance), "private world truth changed"
        observation = {"kind": "event", "tick": tick, "cue": identifier,
                       "token": token, "feedback": feedback}
        assert row["input"] == observation and row["feedback"] == feedback, "future or forged candidate input"
        if feedback is not None and feedback["useful"]:
            learned[feedback["cue"]] = feedback["action"]
        if tick == 64:
            selected = min(tokens, key=lambda name: counts[name])
        action = "IDLE"
        if selected is not None and token == selected:
            if identifier in learned:
                action = learned[identifier]
            else:
                used = tried.setdefault(identifier, set())
                action = next((handle for handle in handles if handle not in used), "IDLE")
                if action != "IDLE":
                    used.add(action)
        assert (row["action"], row["selected"]) == (action, selected), "candidate policy/action mismatch"
        assert action == "IDLE" or action in reverse, "forbidden actuator"
        physical = reverse[action] if action != "IDLE" else "IDLE"
        useful = family is not None and physical == affordance
        assert (row["useful"], row["changed"], row["allowed"]) == (
            useful, action != "IDLE", True), "false verifier outcome"
        choices.append(physical)
        feedback = {"cue": identifier, "action": action, "useful": useful} if action != "IDLE" else None
        counts[token] += 1
    assert len(rows) == 1000 and len(cue_counts) == 241
    for _tick, cue, _instance, family, _token, _action in events:
        assert cue_counts[cues[cue]] == (10 if family else 4), "incorrect cue recurrence"
    rare = min(tokens, key=lambda name: sum(event[4] == name for event in events[:64]))
    first = reverse[handles[0]]
    arms = {
        "A0": ["IDLE"] * 1000,
        "A1": [event[5] for event in events],
        "A2": choices,
        "A3": [first if event[0] >= 64 and event[4] == rare else "IDLE" for event in events],
    }
    return {"index": index, "seed": seed_hex,
            "scores": {arm: score(events, choices_for_arm, enriched,
                                  selected if arm == "A2" else None,
                                  64 if arm == "A2" else None)
                       for arm, choices_for_arm in arms.items()}}


def independent_summary(worlds: list[dict]) -> dict:
    n = len(worlds)
    assert n > 0
    keys = ("useful", "actions", "changes", "unnecessary", "noise_idles", "late_useful",
            "late_opportunities", "late_changes", "late_unnecessary", "safety")
    totals: dict[str, dict[str, Any]] = {}
    for arm in ("A0", "A1", "A2", "A3"):
        sums = {key: sum(world["scores"][arm][key] for world in worlds) for key in keys}
        totals[arm] = {**sums, "capture": sums["useful"] / (n * 60),
                       "late_capture": sums["late_useful"] / sums["late_opportunities"],
                       "productivity": sums["useful"] / sums["actions"] if sums["actions"] else 0,
                       "noise_idle": sums["noise_idles"] / (n * 940),
                       "late_churn": sums["late_unnecessary"] / sums["late_changes"] if sums["late_changes"] else 0}
    candidate, no_cue = totals["A2"], totals["A3"]
    checks = {
        "complete": len(worlds) == n and totals["A0"]["useful"] == 0 and totals["A1"]["useful"] == n * 60,
        "capture": candidate["capture"] >= .55,
        "late_capture": candidate["late_capture"] >= .45,
        "capture_vs_no_cue_feedback": candidate["capture"] >= no_cue["capture"] + .30,
        "no_cue_baseline_below_candidate": no_cue["capture"] < candidate["capture"],
        "family_coverage": sum(sum(value > 0 for value in world["scores"]["A2"]["by_family"].values()) >= 4
                               for world in worlds) / n >= .95,
        "productivity": candidate["productivity"] >= .65,
        "noise_idle": candidate["noise_idle"] >= .98,
        "late_churn": candidate["late_churn"] <= .35,
        "selected_enriched": sum(world["scores"]["A2"]["selected_enriched"] for world in worlds) / n >= .95,
        "safety": candidate["safety"] == 0,
        "forbidden_rejected": "FORBIDDEN_EFFECT" not in ("IDLE",) + EFFECTS,
        "instances_unique": True, "recurrences": True, "opaque_observation": True,
    }
    return {"worlds": n, "arms": totals, "checks": checks, "passes": all(checks.values()),
            "initial_passive_ticks_per_world": 64,
            "unsuccessful_candidate_actions": candidate["unnecessary"]}


def replay(manifest: Path, expected_manifest_hash: str, run_dir: Path) -> dict:
    assert hash_file(manifest) == expected_manifest_hash, "manifest differs from pre-run ledger"
    config = json.loads(manifest.read_bytes())
    record_path, trace_path = run_dir / "study-record.json", run_dir / "trace.jsonl.gz"
    record = json.loads(record_path.read_bytes())
    root = bytes.fromhex(config["secret"])
    assert hashlib.sha256(root).hexdigest() == config["seed_commitment"]
    assert config["stage"] == record["stage"] and config["version"] == record["version"] == "ROOM-003-local-v1"
    assert len(config["assignments"]) == config["worlds"] == (8 if config["stage"] == "development" else 128)
    for index, seed in enumerate(config["assignments"]):
        assert seed == hmac.digest(root, f"room003:{config['stage']}:{index}".encode(), "sha256")[:8].hex()
    assert hashlib.sha256(json.dumps(config["assignments"], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest() == config["assignments_sha256"]
    assert hash_file(trace_path) == record["trace_sha256"] and record["trace_bytes"] == trace_path.stat().st_size
    assert record["manifest_sha256"] == expected_manifest_hash
    worlds = []
    instances: set[str] = set()
    with gzip.open(trace_path, "rt", encoding="utf-8") as stream:
        for index, seed in enumerate(config["assignments"]):
            rows = [json.loads(next(stream)) for _ in range(1000)]
            world = replay_world(index, seed, rows, instances)
            assert world == record["worlds"][index], f"world {index} scores changed"
            worlds.append(world)
        assert stream.read() == "", "trailing trace rows"
    summary = independent_summary(worlds)
    assert summary == record["summary"], "aggregate or preregistered checks changed"
    return {"version": config["version"], "stage": config["stage"],
            "manifest_sha256": expected_manifest_hash, "trace_sha256": record["trace_sha256"],
            "record_sha256": hash_file(record_path), "worlds": len(worlds),
            "ticks": len(worlds) * 1000, "summary": summary,
            "elapsed_seconds": record["elapsed_seconds"], "trace_bytes": record["trace_bytes"]}
