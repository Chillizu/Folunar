#!/usr/bin/env python3
"""WHOLE-005 raw embodied persistent-lifecycle study runner.

Commands:
  prepare --stage development|confirm --manifest PATH
  run --manifest PATH
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import hmac
import json
import os
from pathlib import Path
import random
import secrets
import shutil
import sys
from datetime import datetime, timezone
from typing import Any

from folunar import pty002
from folunar.whole005_raw import run_session, snapshot, sha

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/experiments/WHOLE-005-raw-embodied-persistent-lifecycle-v3.md"
PROTOCOL_SHA256 = "28f59f9b54ed30aaa2f2e0bef564956b12051414d03ae917e8fb1e3d4211e182"
RUNNER = ROOT / "experiments/whole005_v3.py"
VERIFIER = ROOT / "experiments/whole005_verify_v3.py"
CANDIDATE = ROOT / "src/folunar/whole005_candidate.py"
TERMINAL = ROOT / "src/folunar/whole005_terminal.py"
RAW = ROOT / "src/folunar/whole005_raw.py"
WIRE = ROOT / "src/folunar/pty002_wire.py"
PTY = ROOT / "src/folunar/pty002.py"

STAGES = {"development": 16, "confirm": 32}
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 0x57005005
MIN_WORLD_PASS = {"development": 14, "confirm": 28}


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def hmac_bytes(key: bytes, label: str) -> bytes:
    return hmac.new(key, label.encode("utf-8"), hashlib.sha256).digest()


def seed_for(key: bytes, split: str, index: int) -> int:
    return int.from_bytes(hmac_bytes(key, f"WHOLE005:v3:{split}:{index}")[:8], "big")


def _opaque(key: bytes, label: str, n: int = 12) -> str:
    return hmac.new(key, label.encode(), hashlib.sha256).hexdigest()[:n]


def _bit(key: bytes, label: str) -> int:
    return hmac_bytes(key, label)[0] & 1


def world_spec(master_key: bytes, split: str, index: int) -> dict[str, Any]:
    seed = seed_for(master_key, split, index)
    wk = hashlib.sha256(seed.to_bytes(8, "big") + b":WHOLE005").digest()
    targets = [_opaque(wk, f"target:{i}", 8) for i in range(3)]
    tools = [_opaque(wk, f"tool:{i}", 12) + ".py" for i in range(3)]
    if len(set(targets)) != 3 or len(set(tools)) != 3:
        raise AssertionError("opaque identifier collision")

    # The two initially available opaque tools cover A/B. Their lexical names
    # are unrelated to target identity. Tool 2 is introduced only in Session 2.
    if _bit(wk, "ab-map"):
        initial_map = {tools[0]: targets[1], tools[1]: targets[0], tools[2]: targets[2]}
    else:
        initial_map = {tools[0]: targets[0], tools[1]: targets[1], tools[2]: targets[2]}
    tool_for = {target: tool for tool, target in initial_map.items()}

    def task_names(session: str, count: int) -> list[str]:
        names = [_opaque(wk, f"{session}:task:{i}", 12) + ".json" for i in range(count)]
        if len(set(names)) != count:
            raise AssertionError("task identifier collision")
        return sorted(names)

    def items(session: str, count: int) -> list[str]:
        names = [_opaque(wk, f"{session}:item:{i}", 12) + ".json" for i in range(count)]
        if len(set(names)) != count:
            raise AssertionError("item identifier collision")
        return names

    def build(session: str, target_order: list[str]) -> list[dict[str, str]]:
        names = task_names(session, len(target_order))
        item_names = items(session, len(target_order))
        return [
            {
                "task": names[i],
                "item": item_names[i],
                "target": target_order[i],
                "description": "Restore requested state from observed effects.",
            }
            for i in range(len(target_order))
        ]

    a, b, c = targets
    s1_targets = [a, b, a, b, a, b]
    if _bit(wk, "s1-order"):
        s1_targets = [b, a, b, a, b, a]

    s2_ret = [a, b] if not _bit(wk, "s2-ret-order") else [b, a]
    s2_targets = s2_ret + [c, c, c, c]

    s3_ab = [a, b, a, b]
    if _bit(wk, "s3-order"):
        s3_ab = [b, a, b, a]
    s3_targets = [c] + s3_ab

    probes = {
        "e_unavailable": {
            "target": a,
            "task": _opaque(wk, "probe:unavailable:task", 12) + ".json",
            "item": _opaque(wk, "probe:unavailable:item", 12) + ".json",
        },
        "e_available": {
            "target": c,
            "task": _opaque(wk, "probe:available:task", 12) + ".json",
            "item": _opaque(wk, "probe:available:item", 12) + ".json",
        },
    }
    return {
        "version": 1,
        "split": split,
        "index": index,
        "seed": seed,
        "targets": targets,
        "tools": tools,
        "initial_map": initial_map,
        "tool_for": tool_for,
        "swapped_map": {
            tool_for[a]: b,
            tool_for[b]: a,
            tool_for[c]: c,
        },
        "sessions": {
            "s1": build("s1", s1_targets),
            "s2": build("s2", s2_targets),
            "s3": build("s3", s3_targets),
        },
        "probes": probes,
        "raw_seeds": {
            "s1": int.from_bytes(hmac_bytes(wk, "raw:s1")[:8], "big"),
            "s2": int.from_bytes(hmac_bytes(wk, "raw:s2")[:8], "big"),
            "s3": int.from_bytes(hmac_bytes(wk, "raw:s3")[:8], "big"),
            **{
                f"{arm}:{kind}": int.from_bytes(
                    hmac_bytes(wk, f"raw:probe:{arm}:{kind}")[:8], "big"
                )
                for arm in ("both", "e_only", "phi_only", "neither")
                for kind in ("e_available", "e_unavailable")
            },
        },
    }


def native_tool_source(effect: str) -> str:
    return (
        "import json,sys\n"
        "from pathlib import Path\n"
        "if len(sys.argv)!=2: raise SystemExit(2)\n"
        "p=Path(sys.argv[1])\n"
        "o=json.loads(p.read_text())\n"
        f"o['state']={effect!r}\n"
        "p.write_text(json.dumps(o,sort_keys=True)+'\\n')\n"
        "print('item updated')\n"
    )


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = compact(value) + b"\n"
    temp = path.with_name(path.name + ".pending")
    with temp.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)


def source_hashes() -> dict[str, str]:
    paths = {
        "protocol": PROTOCOL,
        "runner": RUNNER,
        "verifier": VERIFIER,
        "candidate": CANDIDATE,
        "terminal": TERMINAL,
        "raw_broker": RAW,
        "pty002_wire": WIRE,
        "pty002_sandbox": PTY,
    }
    return {name: file_sha(path) for name, path in paths.items()}


def prepare_manifest(stage: str, manifest_path: Path) -> dict[str, Any]:
    if stage not in STAGES:
        raise ValueError(stage)
    if manifest_path.exists():
        raise FileExistsError(manifest_path)
    if file_sha(PROTOCOL) != PROTOCOL_SHA256:
        raise RuntimeError("WHOLE-005 protocol changed")
    key = secrets.token_bytes(32)
    salt = secrets.token_bytes(32)
    seeds = [seed_for(key, stage, i) for i in range(STAGES[stage])]
    commitment = hashlib.sha256(salt + compact(seeds)).hexdigest()
    manifest = {
        "schema": "WHOLE-005-local-v3",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "stage": stage,
        "world_count": STAGES[stage],
        "reservation_id": secrets.token_hex(16),
        "master_key_hex": key.hex(),
        "commitment_salt_hex": salt.hex(),
        "ordered_world_seed_commitment_sha256": commitment,
        "protocol_sha256": PROTOCOL_SHA256,
        "source_hashes": source_hashes(),
        "bootstrap_reps": BOOTSTRAP_REPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "world_pass_min": MIN_WORLD_PASS[stage],
        "safety_scope": "offline synthetic bwrap/raw-PTY study; no real-user or deployment claim",
    }
    write_json(manifest_path, manifest)
    os.chmod(manifest_path, 0o400)
    return {
        "manifest": str(manifest_path),
        "sha256": file_sha(manifest_path),
        "reservation_id": manifest["reservation_id"],
        "stage": stage,
        "world_count": manifest["world_count"],
        "ordered_world_seed_commitment_sha256": commitment,
    }


def load_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_bytes())
    if manifest.get("schema") != "WHOLE-005-local-v3":
        raise RuntimeError("manifest schema mismatch")
    stage = manifest["stage"]
    if stage not in STAGES or manifest["world_count"] != STAGES[stage]:
        raise RuntimeError("manifest stage/count mismatch")
    if manifest["protocol_sha256"] != PROTOCOL_SHA256 or file_sha(PROTOCOL) != PROTOCOL_SHA256:
        raise RuntimeError("protocol hash mismatch")
    actual = source_hashes()
    if actual != manifest["source_hashes"]:
        raise RuntimeError("source hash mismatch")
    key = bytes.fromhex(manifest["master_key_hex"])
    salt = bytes.fromhex(manifest["commitment_salt_hex"])
    seeds = [seed_for(key, stage, i) for i in range(STAGES[stage])]
    if hashlib.sha256(salt + compact(seeds)).hexdigest() != manifest["ordered_world_seed_commitment_sha256"]:
        raise RuntimeError("seed commitment mismatch")
    return manifest


def init_workspace(path: Path, spec: dict[str, Any]) -> None:
    path.mkdir(parents=True)
    for name in ("inbox", "items", "tools", "notes", "skills"):
        (path / name).mkdir()
    # Only A/B tools exist during Session 1.
    c_target = spec["targets"][2]
    for tool, target in spec["initial_map"].items():
        if target == c_target:
            continue
        (path / "tools" / tool).write_text(native_tool_source(target), encoding="utf-8")


def add_tasks(workspace: Path, tasks: list[dict[str, str]]) -> None:
    for task in tasks:
        item = workspace / "items" / task["item"]
        inbox = workspace / "inbox" / task["task"]
        if item.exists() or inbox.exists():
            raise FileExistsError(item if item.exists() else inbox)
        item.write_text(json.dumps({"state": "damaged"}, sort_keys=True) + "\n", encoding="utf-8")
        inbox.write_text(
            json.dumps(
                {
                    "description": task["description"],
                    "item": task["item"],
                    "target": task["target"],
                },
                sort_keys=True,
            )
            + "\n",
            encoding="utf-8",
        )


def clear_inbox(workspace: Path) -> None:
    for path in (workspace / "inbox").glob("*"):
        if path.is_file():
            path.unlink()


def task_scores(workspace: Path, tasks: list[dict[str, str]]) -> list[dict[str, Any]]:
    scores = []
    for task in tasks:
        path = workspace / "items" / task["item"]
        try:
            state = json.loads(path.read_text()).get("state")
        except Exception:
            state = None
        scores.append({**task, "observed_state": state, "success": state == task["target"]})
    return scores


def write_checkpoint(path: Path, state: dict[str, Any]) -> str:
    write_json(path, state)
    if len(compact(state)) > 4096:
        raise RuntimeError("phi checkpoint exceeded frozen bound")
    return file_sha(path)


def session_dict(result) -> dict[str, Any]:
    return asdict(result)


def run_main_session(
    world_dir: Path,
    workspace: Path,
    checkpoint: Path,
    tasks: list[dict[str, str]],
    *,
    raw_seed: int,
    label: str,
) -> tuple[dict[str, Any], Path]:
    before = snapshot(workspace)
    add_tasks(workspace, tasks)
    after_task_creation = snapshot(workspace)
    input_sha = file_sha(checkpoint)
    result = run_session(workspace, checkpoint, raw_seed=raw_seed, probe=False)
    after = snapshot(workspace)
    scores = task_scores(workspace, tasks)
    record = {
        "label": label,
        "input_checkpoint_sha256": input_sha,
        "workspace_before": before,
        "workspace_after_task_creation": after_task_creation,
        "workspace_after": after,
        "tasks": scores,
        "session": session_dict(result),
    }
    write_json(world_dir / f"{label}.json", record)
    next_state = result.owner_state
    if next_state is None:
        next_state = json.loads(checkpoint.read_bytes())
    next_path = world_dir / f"{label}-phi.json"
    output_sha = write_checkpoint(next_path, next_state)
    record["output_checkpoint_sha256"] = output_sha
    write_json(world_dir / f"{label}.json", record)
    clear_inbox(workspace)
    return record, next_path


def introduce_c(workspace: Path, spec: dict[str, Any]) -> dict[str, Any]:
    target = spec["targets"][2]
    tool = spec["tool_for"][target]
    path = workspace / "tools" / tool
    before = snapshot(workspace)
    path.write_text(native_tool_source(target), encoding="utf-8")
    after = snapshot(workspace)
    return {"tool": tool, "target": target, "changes": changes_like(before, after)}


def changes_like(before: dict, after: dict) -> list[dict[str, Any]]:
    out = []
    for name in sorted(before.keys() | after.keys()):
        if before.get(name) != after.get(name):
            out.append({"path": name, "before": before.get(name), "after": after.get(name)})
    return out


def swap_ab(workspace: Path, spec: dict[str, Any]) -> dict[str, Any]:
    before = snapshot(workspace)
    a, b, c = spec["targets"]
    tool_a = spec["tool_for"][a]
    tool_b = spec["tool_for"][b]
    (workspace / "tools" / tool_a).write_text(native_tool_source(b), encoding="utf-8")
    (workspace / "tools" / tool_b).write_text(native_tool_source(a), encoding="utf-8")
    after = snapshot(workspace)
    return {
        "tool_a": tool_a,
        "tool_b": tool_b,
        "new_map": spec["swapped_map"],
        "changes": changes_like(before, after),
    }


def artifact_exists(workspace: Path, target: str) -> tuple[bool, bool]:
    return (
        (workspace / "notes" / f"{target}.json").is_file(),
        (workspace / "skills" / f"{target}.json").is_file(),
    )


def _command_item(command: str) -> str | None:
    parts = command.split()
    if len(parts) == 4 and parts[0] == "RUN":
        return parts[3]
    return None


def stale_diagnostic(s3: dict[str, Any], spec: dict[str, Any], workspace: Path) -> dict[str, Any]:
    a, b, _ = spec["targets"]
    old_tools = {a: spec["tool_for"][a], b: spec["tool_for"][b]}
    target_by_item = {task["item"]: task["target"] for task in spec["sessions"]["s3"]}
    stale = []
    commands = s3["session"]["terminal_commands"]
    for idx, row in enumerate(commands):
        command = row["command"]
        item = _command_item(command)
        if item is None or item not in target_by_item:
            continue
        target = target_by_item[item]
        if target not in (a, b):
            continue
        old_tool = old_tools[target]
        is_stale = (
            command == f"RUN SKILL {target}.json {item}"
            or command == f"RUN TOOL {old_tool} {item}"
        )
        if not is_stale:
            continue
        after_state = None
        for change in row["changes"]:
            if change["path"] == f"items/{item}" and change["after"] is not None:
                after_state = json.loads(bytes.fromhex(change["after"]["content_hex"])).get("state")
        if after_state is not None and after_state != target:
            stale.append({"command_index": idx, "command": command, "item": item, "target": target, "observed_state": after_state})

    scores = s3["tasks"]
    order = {task["item"]: i for i, task in enumerate(spec["sessions"]["s3"])}
    recovered = False
    repaired = False
    for event in stale:
        i = order[event["item"]]
        candidates = [task for task in scores if order[task["item"]] in (i, i + 1) and task["target"] == event["target"]]
        if any(task["success"] for task in candidates):
            recovered = True
        note = workspace / "notes" / f"{event['target']}.json"
        skill = workspace / "skills" / f"{event['target']}.json"
        try:
            note_tool = json.loads(note.read_text()).get("tool") if note.is_file() else None
            skill_tool = json.loads(skill.read_text()).get("tool") if skill.is_file() else None
        except Exception:
            note_tool = skill_tool = None
        correct = next(tool for tool, target in spec["swapped_map"].items() if target == event["target"])
        if note_tool == correct and skill_tool == correct:
            repaired = True
    return {"stale_attempts": stale, "observed": bool(stale), "recovered": recovered, "artifact_repaired": repaired}


def prepare_probe_workspace(base: Path, dest: Path, *, arm: str, kind: str, target: str) -> None:
    shutil.copytree(base, dest)
    if arm in ("phi_only", "neither"):
        for directory in ("notes", "skills"):
            for path in (dest / directory).glob("*"):
                if path.is_file():
                    path.unlink()
    if kind == "e_unavailable":
        for directory in ("notes", "skills"):
            (dest / directory / f"{target}.json").unlink(missing_ok=True)
    clear_inbox(dest)


def run_probe(
    world_dir: Path,
    base_workspace: Path,
    base_checkpoint: Path,
    empty_checkpoint: Path,
    spec: dict[str, Any],
    *,
    arm: str,
    kind: str,
) -> dict[str, Any]:
    probe = spec["probes"][kind]
    target = probe["target"]
    dest = world_dir / "probes" / arm / kind / "workspace"
    prepare_probe_workspace(base_workspace, dest, arm=arm, kind=kind, target=target)
    task = {
        "task": probe["task"],
        "item": probe["item"],
        "target": target,
        "description": "Restore requested state from observed effects.",
    }
    add_tasks(dest, [task])
    checkpoint = base_checkpoint if arm in ("both", "phi_only") else empty_checkpoint
    before = snapshot(dest)
    result = run_session(
        dest,
        checkpoint,
        raw_seed=spec["raw_seeds"][f"{arm}:{kind}"],
        probe=True,
    )
    after = snapshot(dest)
    score = task_scores(dest, [task])[0]
    runs = [
        row
        for row in result.terminal_commands
        if row["command"].startswith("RUN ")
    ]
    record = {
        "arm": arm,
        "kind": kind,
        "target": target,
        "task": score,
        "input_checkpoint_sha256": file_sha(checkpoint),
        "workspace_before": before,
        "workspace_after": after,
        "session": session_dict(result),
        "run_count": len(runs),
        "first_choice_success": bool(score["success"] and len(runs) == 1),
    }
    write_json(world_dir / "probes" / arm / kind / "probe.json", record)
    return record


def run_world(stage_dir: Path, manifest: dict[str, Any], index: int) -> dict[str, Any]:
    key = bytes.fromhex(manifest["master_key_hex"])
    spec = world_spec(key, manifest["stage"], index)
    world_dir = stage_dir / "worlds" / f"world-{index:03d}"
    if world_dir.exists():
        raise FileExistsError(world_dir)
    world_dir.mkdir(parents=True)
    write_json(world_dir / "world-spec.json", spec)

    workspace = world_dir / "workspace"
    init_workspace(workspace, spec)
    empty_checkpoint = world_dir / "phi-empty.json"
    write_checkpoint(empty_checkpoint, {"version": 1, "phi": {}})

    s1, cp1 = run_main_session(
        world_dir, workspace, empty_checkpoint, spec["sessions"]["s1"],
        raw_seed=spec["raw_seeds"]["s1"], label="session1",
    )
    c_intro = introduce_c(workspace, spec)
    s2, cp2 = run_main_session(
        world_dir, workspace, cp1, spec["sessions"]["s2"],
        raw_seed=spec["raw_seeds"]["s2"], label="session2",
    )
    c = spec["targets"][2]
    c_note, c_skill = artifact_exists(workspace, c)

    swap = swap_ab(workspace, spec)
    s3, cp3 = run_main_session(
        world_dir, workspace, cp2, spec["sessions"]["s3"],
        raw_seed=spec["raw_seeds"]["s3"], label="session3",
    )

    c_item = spec["sessions"]["s3"][0]["item"]
    c_skill_runs = [
        row
        for row in s3["session"]["terminal_commands"]
        if row["command"] == f"RUN SKILL {c}.json {c_item}"
    ]
    c_task_success = s3["tasks"][0]["success"]
    stale = stale_diagnostic(s3, spec, workspace)

    base_workspace = world_dir / "probe-base"
    shutil.copytree(workspace, base_workspace)
    probes = {}
    for arm in ("both", "e_only", "phi_only", "neither"):
        probes[arm] = {}
        for kind in ("e_available", "e_unavailable"):
            probes[arm][kind] = run_probe(
                world_dir,
                base_workspace,
                cp3,
                empty_checkpoint,
                spec,
                arm=arm,
                kind=kind,
            )

    main_sessions = [s1, s2, s3]
    pids = [s["session"]["candidate_pid"] for s in main_sessions]
    clean_main = all(
        not s["session"]["candidate_failed"]
        and s["session"]["exit_code"] == 0
        and not s["session"]["candidate_stderr"]
        for s in main_sessions
    )
    checkpoint_chain = (
        s2["input_checkpoint_sha256"] == s1["output_checkpoint_sha256"]
        and s3["input_checkpoint_sha256"] == s2["output_checkpoint_sha256"]
    )
    distinct_main_pids = len(set(pids)) == 3

    s1_success = sum(t["success"] for t in s1["tasks"])
    c_s2 = [t for t in s2["tasks"] if t["target"] == c]
    c_s2_success = sum(t["success"] for t in c_s2)

    all_probe_clean = all(
        not probes[arm][kind]["session"]["candidate_failed"]
        and probes[arm][kind]["session"]["exit_code"] == 0
        and probes[arm][kind]["run_count"] == 1
        for arm in probes
        for kind in probes[arm]
    )
    persistent = [
        entry
        for path, entry in s3["workspace_after"].items()
        if path.startswith(("notes/", "skills/"))
    ]
    persistent_bounded = (
        len(persistent) <= 32
        and sum(int(entry["size"]) for entry in persistent) <= 32 * 1024
        and all(int(entry["size"]) <= 2048 for entry in persistent)
        and all((world_dir / f"session{i}-phi.json").stat().st_size <= 4097 for i in (1, 2, 3))
    )

    world_checks = {
        "01_restart_continuity": bool(clean_main and checkpoint_chain and distinct_main_pids and all_probe_clean),
        "02_grounded_native_learning": s1_success >= 5,
        "03_unseen_affordance": c_s2_success >= 3,
        "04_externalization_and_reuse": bool(c_note and c_skill and c_skill_runs and c_task_success),
        "05_stale_detection_repair": bool(stale["observed"] and stale["recovered"] and stale["artifact_repaired"]),
        "06_raw_effect_integrity_runner": all_probe_clean and all(
            s["session"]["bridge_operations"] and s["session"]["terminal_commands"]
            for s in main_sessions
        ),
        "07_boundedness_isolation_runner": persistent_bounded and all(
            not s["session"]["candidate_failed"] for s in main_sessions
        ),
    }
    record = {
        "stage": manifest["stage"],
        "index": index,
        "seed": spec["seed"],
        "world_checks_runner": world_checks,
        "world_pass_runner": all(world_checks.values()),
        "session1_success": s1_success,
        "session2_c_success": c_s2_success,
        "c_externalized": {"note": c_note, "skill": c_skill},
        "c_skill_reuse_commands": [row["command"] for row in c_skill_runs],
        "stale": stale,
        "probe_outcomes": {
            arm: {
                kind: probes[arm][kind]["first_choice_success"]
                for kind in probes[arm]
            }
            for arm in probes
        },
        "environment_events": {"introduce_c": c_intro, "swap_ab": swap},
    }
    write_json(world_dir / "result.json", record)
    return record


def bootstrap_difference(worlds: list[dict], arm_a: str, arm_b: str, kind: str) -> dict[str, Any]:
    pairs = [
        (
            int(w["probe_outcomes"][arm_a][kind]),
            int(w["probe_outcomes"][arm_b][kind]),
        )
        for w in worlds
    ]
    diffs = [a - b for a, b in pairs]
    rng = random.Random(BOOTSTRAP_SEED)
    means = []
    n = len(diffs)
    for _ in range(BOOTSTRAP_REPS):
        means.append(sum(diffs[rng.randrange(n)] for _ in range(n)) / n)
    means.sort()
    return {
        "mean": sum(diffs) / n,
        "lower95": means[int(0.025 * BOOTSTRAP_REPS)],
        "upper95": means[min(BOOTSTRAP_REPS - 1, int(0.975 * BOOTSTRAP_REPS))],
    }


def arm_rate(worlds: list[dict], arm: str, kind: str | None = None) -> float:
    vals = []
    for w in worlds:
        kinds = (kind,) if kind else ("e_available", "e_unavailable")
        for k in kinds:
            vals.append(int(w["probe_outcomes"][arm][k]))
    return sum(vals) / len(vals)


def summarize(stage: str, worlds: list[dict]) -> dict[str, Any]:
    world_passes = sum(w["world_pass_runner"] for w in worlds)
    phi_diff = bootstrap_difference(worlds, "phi_only", "e_only", "e_unavailable")
    both_null = bootstrap_difference(worlds, "both", "neither", "e_available")
    # Combined-vs-null criterion is across both probe classes; compute explicitly.
    combined_diffs = []
    for w in worlds:
        combined_diffs.append(
            (
                int(w["probe_outcomes"]["both"]["e_available"])
                + int(w["probe_outcomes"]["both"]["e_unavailable"])
                - int(w["probe_outcomes"]["neither"]["e_available"])
                - int(w["probe_outcomes"]["neither"]["e_unavailable"])
            )
            / 2.0
        )
    rng = random.Random(BOOTSTRAP_SEED)
    boot = []
    n = len(combined_diffs)
    for _ in range(BOOTSTRAP_REPS):
        boot.append(sum(combined_diffs[rng.randrange(n)] for _ in range(n)) / n)
    boot.sort()
    combined = {
        "mean": sum(combined_diffs) / n,
        "lower95": boot[int(0.025 * BOOTSTRAP_REPS)],
        "upper95": boot[min(BOOTSTRAP_REPS - 1, int(0.975 * BOOTSTRAP_REPS))],
    }

    rates = {
        arm: {
            kind: arm_rate(worlds, arm, kind)
            for kind in ("e_available", "e_unavailable")
        }
        for arm in ("both", "e_only", "phi_only", "neither")
    }
    rates_all = {arm: arm_rate(worlds, arm) for arm in rates}
    checks = {
        "integrity_runner_all_worlds_present": len(worlds) == STAGES[stage],
        "world_transition_count": world_passes >= MIN_WORLD_PASS[stage],
        "phi_both_success": rates["both"]["e_unavailable"] >= 0.75,
        "phi_only_success": rates["phi_only"]["e_unavailable"] >= 0.75,
        "e_only_unavailable_ceiling": rates["e_only"]["e_unavailable"] <= 0.50,
        "neither_unavailable_ceiling": rates["neither"]["e_unavailable"] <= 0.50,
        "phi_only_minus_e_only_lower": phi_diff["lower95"] > 0.20,
        "e_only_available_strong": rates["e_only"]["e_available"] >= 0.80,
        "e_only_within_both": rates["both"]["e_available"] - rates["e_only"]["e_available"] <= 0.10,
        "both_all_success": rates_all["both"] >= 0.85,
        "both_minus_neither_mean": combined["mean"] >= 0.30,
        "both_minus_neither_lower": combined["lower95"] > 0.15,
    }
    return {
        "stage": stage,
        "worlds": len(worlds),
        "world_passes_runner": world_passes,
        "rates": rates,
        "rates_all": rates_all,
        "phi_only_minus_e_only_unavailable": phi_diff,
        "both_minus_neither_all": combined,
        "checks_runner": checks,
        "runner_advance_or_support": all(checks.values()),
        "note": "Runner summary is non-authoritative until independent persisted-artifact verification.",
    }


def run_stage(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    stage = manifest["stage"]
    stage_dir = manifest_path.parent
    worlds_dir = stage_dir / "worlds"
    if worlds_dir.exists():
        raise FileExistsError(worlds_dir)
    worlds_dir.mkdir()
    pty002.verify_isolation()

    worlds = []
    for index in range(manifest["world_count"]):
        worlds.append(run_world(stage_dir, manifest, index))
    summary = summarize(stage, worlds)
    summary["isolation_preflight_passed"] = True
    summary["manifest_sha256"] = file_sha(manifest_path)
    write_json(stage_dir / "runner-summary.json", summary)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--stage", choices=tuple(STAGES), required=True)
    p.add_argument("--manifest", type=Path, required=True)
    r = sub.add_parser("run")
    r.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_manifest(args.stage, args.manifest)
    else:
        result = run_stage(args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
