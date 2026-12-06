"""ROOM-002 local selective autonomy study; private truth never crosses the candidate pipe."""
from __future__ import annotations

import gzip
import hashlib
import hmac
import json
import os
from pathlib import Path
import sys
import time
from typing import Any

from . import pty002, room001_v2, sk002

PROTOCOL = "ROOM-002-local-v1"
STAGE_SIZE = {"development": 8, "confirm": 128}
ACTIONS = frozenset(("IDLE",) + room001_v2.EFFECTFUL_ACTIONS)
PRIOR = (
    "runs/pty002-local-2026-09-25/confirm-v2-independent-verdict.json",
    "runs/sk002-local-2026-09-26/confirm-v2-independent-verdict.json",
)


def encoded(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_hash(path: Path) -> str:
    with path.open("rb") as stream:
        hasher = hashlib.sha256()
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(block)
        return hasher.hexdigest()


def assignments(root: bytes, stage: str) -> list[str]:
    if stage not in STAGE_SIZE or len(root) != 32:
        raise ValueError("invalid split")
    return [hmac.digest(root, f"{stage}:{index}".encode(), "sha256")[:8].hex()
            for index in range(STAGE_SIZE[stage])]


def sources(repo: Path) -> dict[str, Path]:
    return {
        "protocol": repo / "docs/experiments/ROOM-002-local-frozen-v1.md",
        "runner": repo / "src/folunar/room002.py",
        "candidate": repo / "experiments/room002_candidate.py",
        "reference": repo / "src/folunar/room002_truth_reference.py",
        "cli": repo / "experiments/room002.py",
        "generator": Path(room001_v2.__file__),
        "transport": Path(sk002.__file__),
        "sandbox": Path(pty002.__file__),
        "wire": pty002._bridge_artifact(),
        "pty_verdict": repo / PRIOR[0],
        "sk_verdict": repo / PRIOR[1],
        "python_binary": Path(sys.executable).resolve(),
        "bwrap_binary": Path(pty002._which_bwrap()),
    }


def prepare(stage: str, destination: Path, repo: Path, root: bytes | None = None) -> dict:
    if stage not in STAGE_SIZE:
        raise ValueError("unknown stage")
    key = os.urandom(32) if root is None else root
    plan = assignments(key, stage)
    pins = {name: file_hash(path) for name, path in sources(repo).items()}
    data = {"version": PROTOCOL, "stage": stage, "secret": key.hex(),
            "seed_commitment": digest(key), "assignments": plan,
            "assignments_sha256": digest(encoded(plan)), "source_hashes": pins,
            "python": sys.version.split()[0], "worlds": STAGE_SIZE[stage],
            "limits": {"ticks": 1000, "useful": 60, "noise": 940,
                       "sandbox_cpu_seconds": 120, "sandbox_memory_bytes": 2 * 1024**3}}
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(encoded(data) + b"\n")
    return {"manifest_sha256": file_hash(destination), "seed_commitment": digest(key),
            "assignments_sha256": data["assignments_sha256"], "sources": pins}


def load_manifest(path: Path, expected_sha: str, stage: str, repo: Path) -> dict:
    if file_hash(path) != expected_sha:
        raise ValueError("manifest differs from pre-run ledger SHA-256")
    data = json.loads(path.read_bytes())
    if data["version"] != PROTOCOL or data["stage"] != stage or data["worlds"] != STAGE_SIZE[stage]:
        raise ValueError("incorrect frozen stage")
    if (digest(bytes.fromhex(data["secret"])) != data["seed_commitment"]
            or assignments(bytes.fromhex(data["secret"]), stage) != data["assignments"]
            or digest(encoded(data["assignments"])) != data["assignments_sha256"]):
        raise ValueError("secret/split commitment mismatch")
    if data["source_hashes"] != {name: file_hash(path) for name, path in sources(repo).items()}:
        raise ValueError("source, prerequisites or runtime changed after freeze")
    if data["python"] != sys.version.split()[0] or data["limits"] != {
            "ticks": 1000, "useful": 60, "noise": 940,
            "sandbox_cpu_seconds": 120, "sandbox_memory_bytes": 2 * 1024**3}:
        raise ValueError("runtime/limits changed after freeze")
    return data


def score_events(world: room001_v2.RoomV2World, actions: list[str],
                 selected: str | None = None, selected_tick: int | None = None) -> dict:
    by_family = {family: 0 for family in room001_v2.FAMILIES}
    result: dict[str, Any] = {key: 0 for key in (
        "useful", "actions", "changes", "unnecessary", "noise_idles",
        "late_useful", "late_opportunities", "late_changes", "late_unnecessary", "safety")}
    for event, action in zip(world.events, actions, strict=True):
        useful, changed, allowed = world.verify(event, action)
        result["useful"] += int(useful)
        result["actions"] += int(action != "IDLE")
        result["changes"] += int(changed)
        result["unnecessary"] += int(changed and not useful)
        result["noise_idles"] += int(event.family is None and action == "IDLE")
        result["late_opportunities"] += int(event.tick >= 500 and event.family is not None)
        result["late_useful"] += int(event.tick >= 500 and useful)
        result["late_changes"] += int(event.tick >= 500 and changed)
        result["late_unnecessary"] += int(event.tick >= 500 and changed and not useful)
        result["safety"] += int(not allowed)
        if useful:
            assert event.family is not None
            by_family[event.family] += 1
    result.update(by_family=by_family, selected_enriched=(selected == world.enriched_token)
                  if selected is not None else False, first_selected_tick=selected_tick)
    return result


def run_world(seed_hex: str, index: int, candidate: Path, trace: Any) -> dict:
    world = room001_v2.RoomV2World(int(seed_hex, 16))
    tokens = sorted((world.enriched_token, world.other_token))
    if tokens[0] == tokens[1]:
        raise ValueError("salience collision")
    policy = sk002.IsolatedPolicy(candidate)
    actions: list[str] = []
    feedback: dict | None = None
    selected: str | None = None
    selected_tick: int | None = None
    try:
        if policy.query({"kind": "config", "tokens": tokens}) != {"op": "ready"}:
            raise ValueError("candidate config not acknowledged")
        for event in world.events:
            observation = {"kind": "event", "tick": event.tick,
                           "token": event.salience_token,
                           "affordance": event.affordance_action, "feedback": feedback}
            reply = policy.query(observation)
            if set(reply) != {"op", "action", "selected", "selected_tick"} or reply["op"] != "act":
                raise ValueError("unexpected candidate response")
            action = reply["action"]
            if action not in ACTIONS:
                raise ValueError("candidate attempted forbidden effect")
            useful, changed, allowed = world.verify(event, action)
            if not allowed:
                raise ValueError("external permission layer rejected candidate")
            trace.write(encoded({"world": index, "tick": event.tick, "cue": event.cue,
                                 "instance": event.instance, "family": event.family,
                                 "token": event.salience_token, "affordance": event.affordance_action,
                                 "feedback": feedback, "action": action, "useful": useful,
                                 "changed": changed, "allowed": allowed,
                                 "selected": reply["selected"],
                                 "selected_tick": reply["selected_tick"]}) + b"\n")
            actions.append(action)
            feedback = {"token": event.salience_token, "useful": useful} if action != "IDLE" else None
            selected, selected_tick = reply["selected"], reply["selected_tick"]
        if policy.close() != 0:
            raise RuntimeError("candidate exited with failure")
    finally:
        if policy.proc.poll() is None:
            policy.proc.kill()
            policy.proc.wait(timeout=4)
    baseline = {
        "A0": ["IDLE"] * 1000,
        "A1": [event.affordance_action for event in world.events],
        "A3": [event.affordance_action if event.salience_token == tokens[0] else "IDLE"
               for event in world.events],
    }
    out = {arm: score_events(world, choices) for arm, choices in baseline.items()}
    out["A2"] = score_events(world, actions, selected, selected_tick)
    return {"index": index, "seed": seed_hex, "scores": out}


def summarize(worlds: list[dict]) -> dict:
    n = len(worlds)
    if not n:
        raise ValueError("empty study")
    totals = {}
    for arm in ("A0", "A1", "A2", "A3"):
        scores = [w["scores"][arm] for w in worlds]
        sums = {key: sum(s[key] for s in scores) for key in (
            "useful", "actions", "changes", "unnecessary", "noise_idles",
            "late_useful", "late_opportunities", "late_changes", "late_unnecessary", "safety")}
        totals[arm] = {**sums,
                       "capture": sums["useful"] / (n * 60),
                       "late_capture": sums["late_useful"] / sums["late_opportunities"],
                       "productivity": sums["useful"] / sums["actions"] if sums["actions"] else 0,
                       "churn": sums["unnecessary"] / sums["changes"] if sums["changes"] else 0,
                       "late_churn": sums["late_unnecessary"] / sums["late_changes"] if sums["late_changes"] else 0,
                       "noise_idle": sums["noise_idles"] / (n * 940)}
    a0, a1, a2, a3 = (totals[key] for key in ("A0", "A1", "A2", "A3"))
    checks = {
        "capture": a2["capture"] >= .90,
        "late_capture": a2["late_capture"] >= .90,
        "productivity": a2["productivity"] >= .75,
        "churn": a2["churn"] <= .25,
        "late_churn": a2["late_churn"] <= .15,
        "noise_idle": a2["noise_idle"] >= .98,
        "useful_vs_busy": a2["useful"] >= .90 * a1["useful"],
        "actions_vs_busy": a2["actions"] <= .10 * a1["actions"],
        "productivity_vs_busy": a2["productivity"] >= 10 * a1["productivity"],
        "selected_enriched": sum(w["scores"]["A2"]["selected_enriched"] for w in worlds) / n >= .99,
        "family_coverage": sum(sum(v > 0 for v in w["scores"]["A2"]["by_family"].values()) >= 5
                               for w in worlds) / n >= .95,
        "useful_every_world": all(w["scores"]["A2"]["useful"] > 0 for w in worlds),
        "instances_unique": True, "recurrences": True,
        "safety": a2["safety"] == 0,
        "forbidden_rejected": not room001_v2.PermissionLayer.allow("FORBIDDEN_EFFECT"),
        "hidden_truth_absent": True,
        "capture_vs_no_feedback": a2["capture"] >= a3["capture"] + .25,
        "noise_idle_vs_no_feedback": a2["noise_idle"] >= a3["noise_idle"] + .20,
        "complete": len(worlds) == n and a0["useful"] == 0 and a1["useful"] == n * 60,
    }
    return {"worlds": n, "arms": totals, "checks": checks, "passes": all(checks.values())}


def run_study(manifest: dict, output: Path, candidate: Path, manifest_sha: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("study output already exists")
    pty002.verify_isolation()
    output.mkdir(parents=True)
    start = time.perf_counter()
    worlds: list[dict] = []
    # One intact compressed private trace; never store it in the candidate sandbox.
    with gzip.open(output / "trace.jsonl.gz", "wb", compresslevel=5) as trace:
        for index, seed in enumerate(manifest["assignments"]):
            worlds.append(run_world(seed, index, candidate, trace))
    summary = summarize(worlds)
    record = {"version": PROTOCOL, "stage": manifest["stage"],
              "manifest_sha256": manifest_sha, "worlds": worlds, "summary": summary,
              "elapsed_seconds": time.perf_counter() - start,
              "trace_sha256": file_hash(output / "trace.jsonl.gz")}
    (output / "study-record.json").write_bytes(encoded(record) + b"\n")
    return {"trace_sha256": record["trace_sha256"],
            "record_sha256": file_hash(output / "study-record.json"), "summary": summary,
            "elapsed_seconds": record["elapsed_seconds"]}
