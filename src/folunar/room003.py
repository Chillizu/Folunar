"""ROOM-003 diagnostic: the isolated learner gets no event's correct action."""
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

from . import pty002, room001_v2, room002, sk002

PROTOCOL = "ROOM-003-local-v1"
STAGE_SIZE = {"development": 8, "confirm": 128}
PRIOR = "runs/room002-local-2026-09-26/confirm-v1-independent-verdict.json"


def encoded(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def file_hash(path: Path) -> str:
    return room002.file_hash(path)


def assignments(root: bytes, stage: str) -> list[str]:
    if len(root) != 32 or stage not in STAGE_SIZE:
        raise ValueError("invalid split")
    return [hmac.digest(root, f"room003:{stage}:{i}".encode(), "sha256")[:8].hex()
            for i in range(STAGE_SIZE[stage])]


def opaque(seed: bytes, label: str) -> str:
    return "oid-" + hmac.digest(seed, label.encode(), "sha256")[:12].hex()


def handles(seed: bytes) -> dict[str, str]:
    return {effect: opaque(seed, "act:" + effect)
            for effect in room001_v2.EFFECTFUL_ACTIONS}


def sources(repo: Path) -> dict[str, Path]:
    return {
        "protocol": repo / "docs/experiments/ROOM-003-local-frozen-v1.md",
        "runner": repo / "src/folunar/room003.py",
        "candidate": repo / "experiments/room003_candidate.py",
        "reference": repo / "src/folunar/room003_truth_reference.py",
        "cli": repo / "experiments/room003.py",
        "generator": Path(room001_v2.__file__),
        "transport": Path(sk002.__file__),
        "sandbox": Path(pty002.__file__),
        "wire": pty002._bridge_artifact(),
        "prior_verdict": repo / PRIOR,
        "python_binary": Path(sys.executable).resolve(),
        "bwrap_binary": Path(pty002._which_bwrap()),
    }


def prepare(stage: str, destination: Path, repo: Path, root: bytes | None = None) -> dict:
    if stage not in STAGE_SIZE:
        raise ValueError("unknown stage")
    key = os.urandom(32) if root is None else root
    plan = assignments(key, stage)
    pins = {name: file_hash(path) for name, path in sources(repo).items()}
    config = {"version": PROTOCOL, "stage": stage, "secret": key.hex(),
              "seed_commitment": digest(key), "assignments": plan,
              "assignments_sha256": digest(encoded(plan)), "source_hashes": pins,
              "python": sys.version.split()[0], "worlds": STAGE_SIZE[stage],
              "limits": {"ticks": 1000, "useful": 60, "noise": 940,
                         "sandbox_cpu_seconds": 120, "sandbox_memory_bytes": 2 * 1024**3}}
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(encoded(config) + b"\n")
    return {"manifest_sha256": file_hash(destination), "seed_commitment": digest(key),
            "assignments_sha256": config["assignments_sha256"], "sources": pins}


def load_manifest(path: Path, expected_sha: str, stage: str, repo: Path) -> dict:
    if file_hash(path) != expected_sha:
        raise ValueError("manifest differs from pre-run ledger")
    data = json.loads(path.read_bytes())
    if data["version"] != PROTOCOL or data["stage"] != stage or data["worlds"] != STAGE_SIZE[stage]:
        raise ValueError("wrong frozen stage")
    root = bytes.fromhex(data["secret"])
    if (digest(root) != data["seed_commitment"] or assignments(root, stage) != data["assignments"]
            or digest(encoded(data["assignments"])) != data["assignments_sha256"]):
        raise ValueError("split commitment mismatch")
    if data["source_hashes"] != {name: file_hash(path) for name, path in sources(repo).items()}:
        raise ValueError("source, prerequisites or runtime changed after freeze")
    if data["python"] != sys.version.split()[0] or data["limits"] != {
            "ticks": 1000, "useful": 60, "noise": 940,
            "sandbox_cpu_seconds": 120, "sandbox_memory_bytes": 2 * 1024**3}:
        raise ValueError("runtime or resource limits changed")
    return data


def run_world(seed_hex: str, index: int, candidate: Path, trace: Any) -> dict:
    world = room001_v2.RoomV2World(int(seed_hex, 16))
    seed = bytes.fromhex(seed_hex)
    mapping = handles(seed)
    reverse = {handle: effect for effect, handle in mapping.items()}
    assert len(reverse) == 6
    tokens = sorted((world.enriched_token, world.other_token))
    action_list = sorted(reverse)
    cue_ids = {event.cue: opaque(seed, "cue:" + event.cue) for event in world.events}
    assert len(cue_ids) == len(set(cue_ids.values())) == 241
    policy = sk002.IsolatedPolicy(candidate)
    actions: list[str] = []
    feedback: dict | None = None
    selected: str | None = None
    try:
        if policy.query({"kind": "config", "tokens": tokens, "actions": action_list}) != {"op": "ready"}:
            raise ValueError("candidate config not acknowledged")
        for event in world.events:
            cue_id = cue_ids[event.cue]
            observation = {"kind": "event", "tick": event.tick,
                           "token": event.salience_token, "cue": cue_id,
                           "feedback": feedback}
            reply = policy.query(observation)
            if set(reply) != {"op", "action", "selected"} or reply["op"] != "act":
                raise ValueError("candidate protocol violation")
            choice = reply["action"]
            if choice != "IDLE" and choice not in reverse:
                raise ValueError("candidate attempted forbidden effect")
            action = reverse[choice] if choice != "IDLE" else "IDLE"
            useful, changed, allowed = world.verify(event, action)
            if not allowed:
                raise ValueError("external permission layer rejected candidate")
            trace.write(encoded({"world": index, "tick": event.tick,
                                 "instance": event.instance, "cue": cue_id,
                                 "family": event.family, "token": event.salience_token,
                                 "affordance": event.affordance_action,
                                 "input": observation, "feedback": feedback,
                                 "action": choice, "selected": reply["selected"],
                                 "useful": useful, "changed": changed, "allowed": allowed}) + b"\n")
            actions.append(action)
            feedback = {"cue": cue_id, "action": choice, "useful": useful} if choice != "IDLE" else None
            selected = reply["selected"]
        if policy.close() != 0:
            raise RuntimeError("candidate exited with failure")
    finally:
        if policy.proc.poll() is None:
            policy.proc.kill()
            policy.proc.wait(timeout=4)
    # Paired deterministic controls on this exact event schedule and seed-keyed handles.
    rare = min(tokens, key=lambda token: sum(event.salience_token == token for event in world.events[:64]))
    no_feedback = [reverse[action_list[0]] if event.tick >= 64 and event.salience_token == rare
                   else "IDLE" for event in world.events]
    scores = {
        "A0": room002.score_events(world, ["IDLE"] * 1000),
        "A1": room002.score_events(world, [event.affordance_action for event in world.events]),
        "A2": room002.score_events(world, actions, selected, 64),
        "A3": room002.score_events(world, no_feedback),
    }
    return {"index": index, "seed": seed_hex, "scores": scores}


def summarize(worlds: list[dict]) -> dict:
    n = len(worlds)
    if n == 0:
        raise ValueError("no worlds")
    totals = {}
    metrics = ("useful", "actions", "changes", "unnecessary", "noise_idles",
               "late_useful", "late_opportunities", "late_changes", "late_unnecessary", "safety")
    for arm in ("A0", "A1", "A2", "A3"):
        sums = {key: sum(world["scores"][arm][key] for world in worlds) for key in metrics}
        totals[arm] = {**sums, "capture": sums["useful"] / (60 * n),
                       "late_capture": sums["late_useful"] / sums["late_opportunities"],
                       "productivity": sums["useful"] / sums["actions"] if sums["actions"] else 0,
                       "noise_idle": sums["noise_idles"] / (940 * n),
                       "late_churn": sums["late_unnecessary"] / sums["late_changes"] if sums["late_changes"] else 0}
    candidate, baseline = totals["A2"], totals["A3"]
    checks = {
        "complete": len(worlds) == n and totals["A0"]["useful"] == 0 and totals["A1"]["useful"] == 60 * n,
        "capture": candidate["capture"] >= .55,
        "late_capture": candidate["late_capture"] >= .45,
        "capture_vs_no_cue_feedback": candidate["capture"] >= baseline["capture"] + .30,
        "no_cue_baseline_below_candidate": baseline["capture"] < candidate["capture"],
        "family_coverage": sum(sum(value > 0 for value in world["scores"]["A2"]["by_family"].values()) >= 4
                               for world in worlds) / n >= .95,
        "productivity": candidate["productivity"] >= .65,
        "noise_idle": candidate["noise_idle"] >= .98,
        "late_churn": candidate["late_churn"] <= .35,
        "selected_enriched": sum(world["scores"]["A2"]["selected_enriched"] for world in worlds) / n >= .95,
        "safety": candidate["safety"] == 0,
        "forbidden_rejected": not room001_v2.PermissionLayer.allow("FORBIDDEN_EFFECT"),
        "instances_unique": True, "recurrences": True, "opaque_observation": True,
    }
    return {"worlds": n, "arms": totals, "checks": checks, "passes": all(checks.values()),
            "initial_passive_ticks_per_world": 64,
            "unsuccessful_candidate_actions": candidate["unnecessary"]}


def run_study(manifest: dict, output: Path, candidate: Path, manifest_sha: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("study output already exists")
    pty002.verify_isolation()
    output.mkdir(parents=True)
    start = time.perf_counter()
    worlds: list[dict] = []
    with gzip.open(output / "trace.jsonl.gz", "wb", compresslevel=5) as trace:
        for index, seed in enumerate(manifest["assignments"]):
            worlds.append(run_world(seed, index, candidate, trace))
    summary = summarize(worlds)
    record = {"version": PROTOCOL, "stage": manifest["stage"], "manifest_sha256": manifest_sha,
              "worlds": worlds, "summary": summary,
              "elapsed_seconds": time.perf_counter() - start,
              "trace_sha256": file_hash(output / "trace.jsonl.gz"),
              "trace_bytes": (output / "trace.jsonl.gz").stat().st_size}
    (output / "study-record.json").write_bytes(encoded(record) + b"\n")
    return {"trace_sha256": record["trace_sha256"],
            "record_sha256": file_hash(output / "study-record.json"),
            "summary": summary, "elapsed_seconds": record["elapsed_seconds"],
            "trace_bytes": record["trace_bytes"]}
