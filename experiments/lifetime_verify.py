#!/usr/bin/env python3
"""Core evidence verdict for a sealed seven-day Folunar PTY lifetime.

Developmental phenomena remain observations, not individual pass conditions.
Read-only verifier: it never modifies the lifetime or runs tools on its Room.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import select
import sys

from folunar import pty002

REQUIRED_SECONDS = 604800
MAX_GAP_SECONDS = 10800
MAX_STATE_BYTES = 8192


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open("rb") as source:
        return [json.loads(raw) for raw in source if raw.strip()]


def decide(snapshot: Path, state: dict) -> dict:
    """Re-play one decision in the same disconnected candidate boundary, never on the host."""
    process, _ = pty002._spawn_sandbox(
        command_args=("/candidate/lifetime_candidate.py",), candidate_path=snapshot,
        candidate_mount_path="/candidate/lifetime_candidate.py")
    try:
        assert process.stdin is not None and process.stdout is not None
        process.stdin.write(compact({"state": state, "last": None}) + b"\n")
        process.stdin.close()
        process.stdin = None
        if not select.select([process.stdout], [], [], 10)[0]:
            raise RuntimeError("bounded candidate control did not answer")
        raw = process.stdout.readline(16385)
        stdout, stderr = process.communicate(timeout=10)
        if process.returncode or not raw.endswith(b"\n") or stdout:
            raise RuntimeError("isolated candidate control failed: " + stderr.decode(errors="replace")[:300])
        return json.loads(raw)["action"]
    finally:
        if process.poll() is None:
            process.kill()
            process.communicate()


def evaluate(root: Path, manifest: dict) -> dict:
    report: dict = {"identity": manifest.get("identity"), "version": manifest.get("version"),
                    "elapsed_wall_seconds": 0, "subverdicts": {}, "evidence": {}}

    def record(name: str, passed: bool, evidence: object) -> None:
        report["subverdicts"][name] = bool(passed)
        report["evidence"][name] = evidence

    required_files = {"candidate.py": "candidate_sha256", "supervisor.py": "supervisor_sha256",
                      "pty_sandbox.py": "pty_sandbox_sha256", "verifier.py": "verifier_sha256",
                      "cli.py": "cli_sha256"}
    snapshots = {name: root / "source" / name for name in required_files}
    source_valid = manifest.get("version") == 2 and all(
        snapshots[name].is_file() and digest(snapshots[name].read_bytes()) == manifest.get(field)
        for name, field in required_files.items())
    record("sealed_sources", source_valid, {"source_files": {name: str(path) for name, path in snapshots.items()},
                                            "manifest": str(root / "manifest.json")})

    events = lines(root / "events.jsonl")
    room = lines(root / "room-events.jsonl")
    current = json.loads((root / "state.json").read_bytes()) if (root / "state.json").exists() else {}
    sequence = [e.get("seq") for e in events]
    identity = manifest.get("identity")
    same_identity = bool(events) and sequence == list(range(1, len(events) + 1)) and all(
        e.get("identity") == identity and isinstance(e.get("session"), int) for e in events)
    if same_identity:
        sessions = [e["session"] for e in events]
        same_identity = sessions == sorted(sessions) and len(set(sessions)) >= 2
    else:
        sessions = []
    tail = events[-1] if events else None
    state_matches = bool(tail) and current.get("identity") == identity and current.get("seq") == len(events)
    if state_matches:
        state_matches = (current.get("candidate") == tail["state"] and
                         current.get("last") == (None if tail["action"]["kind"] == "idle" else tail["effect"]) and
                         current.get("last_event_sha256") == digest(compact(tail)))
    no_pending = not any((root / name).exists() for name in ("effect-pending.json", "room-pending.json"))
    record("cross_session_identity", same_identity and state_matches and no_pending,
           {"events": str(root / "events.jsonl"), "event_count": len(events),
            "session_count": len(set(sessions)), "state": str(root / "state.json"),
            "pending_effect": not no_pending})

    moments = [datetime.fromisoformat(e["utc"]) for e in events]
    created = datetime.fromisoformat(manifest["created_utc"])
    if moments:
        report["elapsed_wall_seconds"] = round((moments[-1] - created).total_seconds(), 3)
    gaps = [(b - a).total_seconds() for a, b in zip(moments, moments[1:])]
    chronology = bool(moments) and created <= moments[0] and all(gap >= 0 for gap in gaps)
    chronology = chronology and moments[-1] <= datetime.now(timezone.utc)
    duration = chronology and report["elapsed_wall_seconds"] >= REQUIRED_SECONDS
    duration = duration and (not gaps or max(gaps) <= MAX_GAP_SECONDS)
    record("real_elapsed_lifetime", duration,
           {"first_event": events[0]["utc"] if events else None,
            "last_event": tail["utc"] if tail else None, "max_gap_seconds": max(gaps) if gaps else None,
            "required_seconds": REQUIRED_SECONDS, "allowed_gap_seconds": MAX_GAP_SECONDS})

    bounded = all(len(compact(e.get("state"))) <= MAX_STATE_BYTES and
                  len(compact({"state": e.get("state"), "last": e.get("effect")})) <= 16384
                  for e in events)
    phi_changed = any(e.get("state", {}).get("phi") for e in events)
    phi_retained = any(a.get("state", {}).get("phi") == b.get("state", {}).get("phi") and
                       bool(a.get("state", {}).get("phi")) and b.get("session") != a.get("session")
                       for a, b in zip(events, events[1:]))
    record("bounded_persistent_disposition", bounded and phi_changed and phi_retained,
           {"max_state_bytes": max((len(compact(e["state"])) for e in events), default=0),
            "phi_across_adjacent_sessions": phi_retained, "terminal_phi": current.get("candidate", {}).get("phi") if current.get("candidate") else {}})

    event_by_seq = {e["seq"]: e for e in events if isinstance(e.get("seq"), int)}
    success = [r for r in room if r.get("event") == "physical_success"]
    independent = bool(success)
    matched_success: list[int] = []
    for r in success:
        e = event_by_seq.get(r.get("seq"))
        valid = (e is not None and e.get("identity") == r.get("identity") == identity and
                 e.get("action") == r.get("action") and e.get("effect", {}).get("exit") == 0 and
                 any(change.get("path") == "items/" + r["item"] and change.get("before") != change.get("after")
                     for change in e.get("effect", {}).get("changes", [])))
        independent = independent and valid
        if valid:
            matched_success.append(r["seq"])
    physical = all(e["effect"].get("pid") is None if e["action"].get("kind") == "idle" else
                   isinstance(e["effect"].get("pid"), int) and e["effect"].get("cpu_seconds", -1) >= 0
                   for e in events)
    deltas = all(all(c.get("before") == e["workspace_before"].get(c["path"]) and
                         c.get("after") == e["workspace_after"].get(c["path"])
                         for c in e["effect"].get("changes", [])) for e in events)
    record("independent_pty_effect", independent and physical and deltas,
           {"matched_success_seqs": matched_success, "room_events": str(root / "room-events.jsonl"),
            "process_and_filesystem_diffs": str(root / "events.jsonl")})

    wanted_boundary = ("fork_denied", "socket_denied", "home_absent", "run_absent", "workspace")
    host_namespace = os.readlink("/proc/self/ns/net")
    isolation = bool(events) and all(all(e.get("isolation", {}).get(k) is True for k in wanted_boundary)
                                     and e["isolation"].get("network_namespace") != host_namespace
                                     for e in events)
    record("user_mode_isolation", isolation,
           {"scope": "PTY user-mode isolation only; not host/deployment safety",
            "host_network_namespace": host_namespace, "observations": str(root / "events.jsonl")})

    new_tools = [r["tool"] for r in room if r.get("event") == "new_tool"]
    discovered = any(e["action"].get("name") in new_tools and e["action"].get("kind") == "run" and
                     e["action"].get("directory") == "tools" for e in events)
    sealed_success = any(r.get("target") == "sealed" for r in success)
    record("unseen_affordance", bool(new_tools and discovered and sealed_success),
           {"new_tools": new_tools, "sealed_success_seqs": [r["seq"] for r in success if r.get("target") == "sealed"]})

    writes = {directory: [e["seq"] for e in events if e["action"].get("kind") == "write" and
               e["action"].get("directory") == directory and e["effect"].get("changes")]
              for directory in ("notes", "skills", "tools")}
    applied = [e["seq"] for e in events if e["action"].get("kind") == "run" and
               e["action"].get("directory") == "skills" and e["effect"].get("exit") == 0 and
               any(c["path"].startswith("items/") for c in e["effect"].get("changes", []))]
    record("externalized_skill_tool_notes", bool(all(writes.values()) and applied),
           {"write_seqs": writes, "skill_effect_seqs": applied})

    t0_idle = next((e["utc"] for e in events if e["action"].get("kind") == "idle" and
                    e["session"] == 1), None)
    first_task = next((r["utc"] for r in room if r.get("event") == "new_item"), None)
    report["observations"] = {"t0_empty_room_idle": bool(t0_idle and first_task and t0_idle < first_task),
                              "tool_reversal": [r["day"] for r in room if r.get("event") == "tool_reversal"],
                              "external_episodes_removed": [r["day"] for r in room if r.get("event") == "external_memory_removed"]}

    # Matched, read-only counterfactual at an episode-unavailable decision. Both
    # states have the same context (and no note hint); only plastic phi differs.
    contrast = None
    if source_valid and no_pending:
        candidate = snapshots["candidate.py"]
        for e in events:
            a, state = e["action"], e["state"]
            goal = state.get("current") if isinstance(state, dict) else None
            if (a.get("kind") != "run" or a.get("help") or not goal or
                    not state.get("note_checked") or state.get("memory_hint") is not None or
                    not state.get("phi", {}).get(goal.get("target"))):
                continue
            replay = deepcopy(state)
            replay["pending"] = None
            replay["recent"] = []  # no episode text in either matched branch
            baseline = deepcopy(replay)
            baseline["phi"] = {}
            try:
                actual, without_phi = decide(candidate, replay), decide(candidate, baseline)
            except (ValueError, RuntimeError, TimeoutError, OSError):
                continue
            if actual != a:
                continue
            if without_phi != actual:
                contrast = {"seq": e["seq"], "actual_action": actual, "phi_absent_action": without_phi,
                            "episode_note_hint": None, "candidate_source": str(candidate)}
                break
    record("experience_beyond_retrieval", contrast is not None,
           contrast or {"reason": "No matched decision changed when only phi was removed with the episode unavailable",
                        "event_log": str(root / "events.jsonl")})
    report["goal_met"] = all(report["subverdicts"].values())
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--run", required=True, type=Path)
    args = parser.parse_args()
    root = args.run.resolve(strict=True)
    manifest_path = args.manifest.resolve(strict=True)
    if manifest_path != root / "manifest.json":
        raise ValueError("--manifest must name the chosen run's original manifest")
    manifest = json.loads(manifest_path.read_bytes())
    result = evaluate(root, manifest)
    print(json.dumps(result, ensure_ascii=True, sort_keys=True))
    return 0 if result["goal_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
