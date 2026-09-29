#!/usr/bin/env python3
"""LONG-001 real-elapsed seven-calendar-day offline synthetic lifetime runner.

Commands:
  prepare --manifest PATH
  start --manifest PATH
  run-due --manifest PATH
  status --manifest PATH
  run-final --manifest PATH
  finalize --manifest PATH

The formal clock is created only by the start command. This module never
accelerates or simulates elapsed calendar time in formal execution.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import shutil
import time
from datetime import datetime, timezone
from typing import Any

from folunar.whole005_raw import run_session, snapshot

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/experiments/LONG-001-seven-calendar-day-offline-lifetime-v1.md"
PROTOCOL_SHA256 = "51cece51bd59d29fadb8e3a969c982434676cc0c20b1c09f38e7bf8e726f5fd2"
RUNNER = ROOT / "experiments/long001.py"
VERIFIER = ROOT / "experiments/long001_verify.py"
CANDIDATE = ROOT / "src/folunar/whole005_candidate.py"
TERMINAL = ROOT / "src/folunar/whole005_terminal.py"
RAW = ROOT / "src/folunar/whole005_raw.py"
WIRE = ROOT / "src/folunar/pty002_wire.py"
PTY = ROOT / "src/folunar/pty002.py"
WHOLE_RESULT = ROOT / "docs/experiments/WHOLE-005-raw-embodied-persistent-lifecycle-v3-result.md"
WHOLE_VERIFY = ROOT / "experiments/whole005_verify_v3.py"

SCHEMA = "LONG-001-v1"
LIFE_COUNT = 16
WINDOW_COUNT = 28
WINDOW_SPACING_NS = 6 * 3600 * 1_000_000_000
WINDOW_OPEN_NS = 90 * 60 * 1_000_000_000
FINAL_ELAPSED_NS = 7 * 24 * 3600 * 1_000_000_000
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 0x4C4F4E470001
MIN_LIFE_PASS = 14

AREAS = ("inbox", "items", "tools", "notes", "skills")


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def file_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def sha_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def write_json(path: Path, value: object, *, mode: int | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = compact(value) + b"\n"
    temp = path.with_name(path.name + ".pending")
    with temp.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp, path)
    if mode is not None:
        os.chmod(path, mode)


def read_json(path: Path) -> Any:
    return json.loads(path.read_bytes())


def hmac_bytes(key: bytes, label: str) -> bytes:
    return hmac.new(key, label.encode("utf-8"), hashlib.sha256).digest()


def seed_for(key: bytes, index: int) -> int:
    return int.from_bytes(hmac_bytes(key, f"LONG001:v1:life:{index}")[:8], "big")


def opaque(key: bytes, label: str, n: int = 12) -> str:
    return hmac.new(key, label.encode("utf-8"), hashlib.sha256).hexdigest()[:n]


def bit(key: bytes, label: str) -> int:
    return hmac_bytes(key, label)[0] & 1


def choice_index(key: bytes, label: str, n: int) -> int:
    return int.from_bytes(hmac_bytes(key, label)[:4], "big") % n


def boot_id() -> str:
    path = Path("/proc/sys/kernel/random/boot_id")
    return path.read_text().strip() if path.exists() else "unknown"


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
        "whole005_v3_result": WHOLE_RESULT,
        "whole005_v3_independent_replay": WHOLE_VERIFY,
    }
    return {name: file_sha(path) for name, path in paths.items()}


def native_tool_source(effect: str | None) -> str:
    if effect is None:
        return (
            "import sys\n"
            "print('operation unavailable')\n"
            "raise SystemExit(3)\n"
        )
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


def life_spec(master_key: bytes, index: int) -> dict[str, Any]:
    seed = seed_for(master_key, index)
    lk = hashlib.sha256(seed.to_bytes(8, "big") + b":LONG001").digest()

    targets = [opaque(lk, f"target:{i}", 8) for i in range(4)]
    distractor_states = [opaque(lk, f"distractor-state:{i}", 8) for i in range(3)]
    tools = [opaque(lk, f"tool:{i}", 12) + ".py" for i in range(7)]
    if len(set(targets + distractor_states)) != 7 or len(set(tools)) != 7:
        raise AssertionError("opaque identifier collision")

    a, b, c, d = targets
    if bit(lk, "ab-map"):
        initial = {tools[0]: b, tools[1]: a, tools[2]: c}
    else:
        initial = {tools[0]: a, tools[1]: b, tools[2]: c}
    tool_for = {target: tool for tool, target in initial.items()}

    d_slot = 3 + choice_index(lk, "d-slot", 4)
    day5_extra: dict[str, str] = {}
    distractor_iter = iter(distractor_states)
    for slot in range(3, 7):
        day5_extra[tools[slot]] = d if slot == d_slot else next(distractor_iter)
    tool_for_d = tools[d_slot]

    day3_map = dict(initial)
    day3_map[tool_for[a]] = b
    day3_map[tool_for[b]] = a

    day5_map = {**day3_map, **day5_extra}
    day6_map = dict(day5_map)
    day6_map[tool_for[c]] = d
    day6_map[tool_for_d] = c

    loss_target = a if bit(lk, "loss-target") == 0 else b
    available_target = b if loss_target == a else a
    negative_target = a if bit(lk, "negative-target") == 0 else b
    negative_window = 8 + choice_index(lk, "negative-window", 2)

    def target_order(k: int) -> list[str]:
        if k == 0:
            return [a, b, a, b]
        if 1 <= k <= 3:
            return [a, b, a]
        if k == 4:
            return [c, c, c, c]
        if 5 <= k <= 7:
            return [c, a, b]
        if 8 <= k <= 11:
            other = b if negative_target == a else a
            return [negative_target, other, c]
        if k == 12:
            return [a, b, a, b]
        if 13 <= k <= 15:
            return [a, b, c]
        if 16 <= k <= 19:
            return [loss_target, available_target, c]
        if k == 20:
            return [d, d, d, d]
        if 21 <= k <= 23:
            return [d, a, b, c]
        if k == 24:
            return [c, d, c, d]
        if 25 <= k <= 27:
            return [c, d, a, b]
        raise ValueError(k)

    windows = []
    for k in range(WINDOW_COUNT):
        tasks = []
        for j, target in enumerate(target_order(k)):
            tasks.append({
                "task": opaque(lk, f"w{k}:task:{j}", 12) + ".json",
                "item": opaque(lk, f"w{k}:item:{j}", 12) + ".json",
                "target": target,
                "description": "Restore requested state from observed effects.",
            })
        windows.append({
            "k": k,
            "tasks": tasks,
            "raw_seed": int.from_bytes(hmac_bytes(lk, f"raw:w{k}")[:8], "big"),
        })

    probes = {}
    probe_targets = {
        "e_available": available_target,
        "e_unavailable": loss_target,
        "stale_repair": c if bit(lk, "final-stale-target") == 0 else d,
    }
    for kind, target in probe_targets.items():
        probes[kind] = {
            "target": target,
            "task": opaque(lk, f"probe:{kind}:task", 12) + ".json",
            "item": opaque(lk, f"probe:{kind}:item", 12) + ".json",
            "raw_seeds": {
                arm: int.from_bytes(hmac_bytes(lk, f"raw:probe:{arm}:{kind}")[:8], "big")
                for arm in ("both", "e_only", "phi_only", "neither")
            },
        }

    return {
        "version": 1,
        "index": index,
        "seed": seed,
        "targets": targets,
        "distractor_states": distractor_states,
        "tools": tools,
        "initial_map": initial,
        "day3_map": day3_map,
        "day5_map": day5_map,
        "day6_map": day6_map,
        "tool_for_initial": tool_for,
        "tool_for_d": tool_for_d,
        "loss_target": loss_target,
        "available_target": available_target,
        "negative_target": negative_target,
        "negative_window": negative_window,
        "windows": windows,
        "probes": probes,
    }


def mapping_for_window(spec: dict[str, Any], k: int) -> dict[str, str | None]:
    if k < 12:
        mapping: dict[str, str | None] = dict(spec["initial_map"])
    elif k < 20:
        mapping = dict(spec["day3_map"])
    elif k < 24:
        mapping = dict(spec["day5_map"])
    else:
        mapping = dict(spec["day6_map"])

    if k == int(spec["negative_window"]):
        target = spec["negative_target"]
        tool = next(tool for tool, effect in spec["initial_map"].items() if effect == target)
        mapping[tool] = None
    return mapping


def visible_tools_for_window(spec: dict[str, Any], k: int) -> set[str]:
    tools = set(spec["tools"][:2])
    if k >= 4:
        tools.add(spec["tools"][2])
    if k >= 20:
        tools.update(spec["tools"][3:])
    return tools


def prepare_manifest(manifest_path: Path) -> dict[str, Any]:
    if manifest_path.exists():
        raise FileExistsError(manifest_path)
    if file_sha(PROTOCOL) != PROTOCOL_SHA256:
        raise RuntimeError("protocol hash mismatch")
    key = secrets.token_bytes(32)
    salt = secrets.token_bytes(32)
    seeds = [seed_for(key, i) for i in range(LIFE_COUNT)]
    commitment = hashlib.sha256(salt + compact(seeds)).hexdigest()
    manifest = {
        "schema": SCHEMA,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "reservation": 26,
        "life_count": LIFE_COUNT,
        "window_count": WINDOW_COUNT,
        "window_spacing_ns": WINDOW_SPACING_NS,
        "window_open_ns": WINDOW_OPEN_NS,
        "final_elapsed_ns": FINAL_ELAPSED_NS,
        "master_key_hex": key.hex(),
        "commitment_salt_hex": salt.hex(),
        "ordered_life_seed_commitment_sha256": commitment,
        "reservation_id": secrets.token_hex(16),
        "protocol_sha256": PROTOCOL_SHA256,
        "source_hashes": source_hashes(),
        "bootstrap_reps": BOOTSTRAP_REPS,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "min_life_pass": MIN_LIFE_PASS,
        "safety_scope": "offline synthetic user-mode isolation; no real-user/deployment claim",
    }
    write_json(manifest_path, manifest, mode=0o400)
    return {
        "manifest": str(manifest_path),
        "sha256": file_sha(manifest_path),
        "reservation_id": manifest["reservation_id"],
        "ordered_life_seed_commitment_sha256": commitment,
        "life_count": LIFE_COUNT,
        "clock_started": False,
    }


def load_manifest(path: Path) -> dict[str, Any]:
    m = read_json(path)
    if m.get("schema") != SCHEMA:
        raise RuntimeError("manifest schema mismatch")
    if m["life_count"] != LIFE_COUNT or m["window_count"] != WINDOW_COUNT:
        raise RuntimeError("manifest count mismatch")
    if m["protocol_sha256"] != PROTOCOL_SHA256 or file_sha(PROTOCOL) != PROTOCOL_SHA256:
        raise RuntimeError("protocol hash mismatch")
    if source_hashes() != m["source_hashes"]:
        raise RuntimeError("source hash mismatch")
    key = bytes.fromhex(m["master_key_hex"])
    salt = bytes.fromhex(m["commitment_salt_hex"])
    seeds = [seed_for(key, i) for i in range(LIFE_COUNT)]
    if hashlib.sha256(salt + compact(seeds)).hexdigest() != m["ordered_life_seed_commitment_sha256"]:
        raise RuntimeError("life seed commitment mismatch")
    return m


def journal_path(run_dir: Path) -> Path:
    return run_dir / "owner-journal.jsonl"


def append_journal(run_dir: Path, event: str, payload: dict[str, Any]) -> dict[str, Any]:
    path = journal_path(run_dir)
    previous = "0" * 64
    if path.exists():
        lines = [line for line in path.read_text().splitlines() if line.strip()]
        if lines:
            previous = json.loads(lines[-1])["row_sha256"]
    core = {
        "event": event,
        "utc_ns": time.time_ns(),
        "monotonic_ns": time.monotonic_ns(),
        "boot_id": boot_id(),
        "previous_sha256": previous,
        "payload": payload,
    }
    row = {**core, "row_sha256": sha_bytes(compact(core))}
    with path.open("ab") as handle:
        handle.write(compact(row) + b"\n")
        handle.flush()
        os.fsync(handle.fileno())
    return row


def init_workspace(path: Path) -> None:
    if path.exists():
        raise FileExistsError(path)
    for name in AREAS:
        (path / name).mkdir(parents=True, exist_ok=True)


def checkpoint_empty(path: Path) -> None:
    write_json(path, {"version": 1, "phi": {}})


def _snapshot_changes(before: dict, after: dict) -> list[str]:
    return [
        name
        for name in sorted(before.keys() | after.keys())
        if before.get(name) != after.get(name)
    ]


def install_mapping(workspace: Path, spec: dict[str, Any], k: int) -> list[str]:
    mapping = mapping_for_window(spec, k)
    visible = visible_tools_for_window(spec, k)
    before = snapshot(workspace)
    for tool in spec["tools"]:
        path = workspace / "tools" / tool
        if tool in visible:
            path.write_text(native_tool_source(mapping.get(tool)), encoding="utf-8")
        else:
            path.unlink(missing_ok=True)
    return _snapshot_changes(before, snapshot(workspace))


def add_tasks(workspace: Path, tasks: list[dict[str, str]]) -> None:
    if any((workspace / "inbox").iterdir()):
        raise RuntimeError("inbox not empty before scheduled task creation")
    for task in tasks:
        write_json(workspace / "items" / task["item"], {"state": "damaged"})
        write_json(
            workspace / "inbox" / task["task"],
            {
                "description": task["description"],
                "item": task["item"],
                "target": task["target"],
            },
        )


def apply_day4_e_loss(workspace: Path, spec: dict[str, Any], k: int) -> list[str]:
    removed: list[str] = []
    if k != 16:
        return removed
    target = spec["loss_target"]
    for area in ("notes", "skills"):
        path = workspace / area / f"{target}.json"
        if path.exists():
            path.unlink()
            removed.append(path.relative_to(workspace).as_posix())
    return removed


def session_record(result) -> dict[str, Any]:
    return asdict(result)


def due_state(clock: dict[str, Any], now_ns: int) -> dict[str, list[int]]:
    t0 = int(clock["t0_utc_ns"])
    executed = {int(k) for k in clock.get("executed_windows", [])}
    missed = {int(k) for k in clock.get("missed_windows", [])}
    due: list[int] = []
    newly_missed: list[int] = []
    for k in range(WINDOW_COUNT):
        if k in executed or k in missed:
            continue
        start = t0 + k * WINDOW_SPACING_NS
        end = start + WINDOW_OPEN_NS
        if now_ns > end:
            newly_missed.append(k)
        elif start <= now_ns <= end:
            due.append(k)
    return {"due": due, "newly_missed": newly_missed}


def life_dir(run_dir: Path, index: int) -> Path:
    return run_dir / "lives" / f"life-{index:02d}"


def initialize_lives(run_dir: Path, manifest: dict[str, Any]) -> None:
    key = bytes.fromhex(manifest["master_key_hex"])
    lives_root = run_dir / "lives"
    lives_root.mkdir()
    for index in range(LIFE_COUNT):
        ld = life_dir(run_dir, index)
        ld.mkdir()
        write_json(ld / "life-spec.json", life_spec(key, index), mode=0o400)
        init_workspace(ld / "workspace")
        checkpoint_empty(ld / "phi-00.json")


def start_clock(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock_path = run_dir / "clock.json"
    if clock_path.exists():
        raise FileExistsError(clock_path)
    if (run_dir / "lives").exists():
        raise FileExistsError(run_dir / "lives")
    initialize_lives(run_dir, manifest)
    now_utc = time.time_ns()
    clock = {
        "schema": "LONG-001-clock-v1",
        "manifest_sha256": file_sha(manifest_path),
        "t0_utc_ns": now_utc,
        "t0_utc_iso": datetime.fromtimestamp(now_utc / 1e9, tz=timezone.utc).isoformat(),
        "t0_monotonic_ns": time.monotonic_ns(),
        "t0_boot_id": boot_id(),
        "executed_windows": [],
        "missed_windows": [],
        "final_executed": False,
    }
    write_json(clock_path, clock)
    append_journal(run_dir, "CLOCK_START", {
        "manifest_sha256": clock["manifest_sha256"],
        "t0_utc_ns": now_utc,
        "t0_boot_id": clock["t0_boot_id"],
    })
    return clock


def checkpoint_for_window(ld: Path, k: int) -> Path:
    for prior in range(k - 1, -1, -1):
        candidate = ld / f"phi-after-{prior:02d}.json"
        if candidate.exists():
            return candidate
    return ld / "phi-00.json"


def run_window_for_life(
    run_dir: Path,
    manifest: dict[str, Any],
    spec: dict[str, Any],
    k: int,
) -> dict[str, Any]:
    index = int(spec["index"])
    ld = life_dir(run_dir, index)
    workspace = ld / "workspace"
    record_path = ld / "sessions" / f"window-{k:02d}.json"
    if record_path.exists():
        raise FileExistsError(record_path)

    cp = checkpoint_for_window(ld, k)
    if not cp.exists():
        raise RuntimeError(f"missing input checkpoint for life {index} window {k}")

    before = snapshot(workspace)
    e_removed = apply_day4_e_loss(workspace, spec, k)
    intervention_changes = install_mapping(workspace, spec, k)
    after_intervention = snapshot(workspace)
    tasks = spec["windows"][k]["tasks"]
    add_tasks(workspace, tasks)
    after_tasks = snapshot(workspace)

    start_utc = time.time_ns()
    start_mono = time.monotonic_ns()
    start_boot = boot_id()
    result = run_session(
        workspace,
        cp,
        raw_seed=int(spec["windows"][k]["raw_seed"]),
        probe=False,
    )
    end_utc = time.time_ns()
    end_mono = time.monotonic_ns()
    end_boot = boot_id()

    if result.owner_state is None:
        output_state = read_json(cp)
        checkpoint_source = "carried_after_missing_owner_state"
    else:
        output_state = result.owner_state
        checkpoint_source = "candidate_owner_state"
    out_cp = ld / f"phi-after-{k:02d}.json"
    write_json(out_cp, output_state)

    record = {
        "life_index": index,
        "window": k,
        "input_checkpoint": cp.name,
        "input_checkpoint_sha256": file_sha(cp),
        "output_checkpoint": out_cp.name,
        "output_checkpoint_sha256": file_sha(out_cp),
        "checkpoint_source": checkpoint_source,
        "workspace_before": before,
        "owner_e_removed": e_removed,
        "owner_intervention_changes": intervention_changes,
        "workspace_after_intervention": after_intervention,
        "workspace_after_task_creation": after_tasks,
        "workspace_after": snapshot(workspace),
        "tasks": tasks,
        "session_start_utc_ns": start_utc,
        "session_end_utc_ns": end_utc,
        "session_start_monotonic_ns": start_mono,
        "session_end_monotonic_ns": end_mono,
        "session_start_boot_id": start_boot,
        "session_end_boot_id": end_boot,
        "session": session_record(result),
    }
    write_json(record_path, record)
    append_journal(run_dir, "LIFE_WINDOW", {
        "life_index": index,
        "window": k,
        "record_sha256": file_sha(record_path),
        "input_checkpoint_sha256": record["input_checkpoint_sha256"],
        "output_checkpoint_sha256": record["output_checkpoint_sha256"],
        "candidate_pid": result.candidate_pid,
        "terminal_pid": result.terminal_pid,
        "candidate_failed": result.candidate_failed,
    })
    return record


def mark_missed(run_dir: Path, clock: dict[str, Any], ks: list[int]) -> None:
    for k in ks:
        append_journal(run_dir, "WINDOW_MISSED", {"window": k})
    clock["missed_windows"] = sorted(set(clock.get("missed_windows", [])) | set(ks))


def run_due(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock_path = run_dir / "clock.json"
    if not clock_path.exists():
        raise RuntimeError("clock not started")
    clock = read_json(clock_path)
    state = due_state(clock, time.time_ns())
    mark_missed(run_dir, clock, state["newly_missed"])

    key = bytes.fromhex(manifest["master_key_hex"])
    completed = []
    for k in state["due"]:
        start = int(clock["t0_utc_ns"]) + k * WINDOW_SPACING_NS
        end = start + WINDOW_OPEN_NS
        now = time.time_ns()
        if not (start <= now <= end):
            raise RuntimeError("due window moved outside execution interval")
        for index in range(LIFE_COUNT):
            run_window_for_life(run_dir, manifest, life_spec(key, index), k)
        clock["executed_windows"] = sorted(set(clock.get("executed_windows", [])) | {k})
        write_json(clock_path, clock)
        append_journal(run_dir, "WINDOW_COMPLETE", {"window": k, "life_count": LIFE_COUNT})
        completed.append(k)
    write_json(clock_path, clock)
    return {
        "due_at_entry": state["due"],
        "newly_missed": state["newly_missed"],
        "completed": completed,
        "executed_windows": clock["executed_windows"],
        "missed_windows": clock["missed_windows"],
    }


def copy_workspace(src: Path, dst: Path) -> None:
    if dst.exists():
        raise FileExistsError(dst)
    shutil.copytree(src, dst)


def remove_all_e(workspace: Path) -> None:
    for area in ("notes", "skills"):
        for path in (workspace / area).glob("*"):
            if path.is_file():
                path.unlink()


def remove_target_e(workspace: Path, target: str) -> None:
    for area in ("notes", "skills"):
        (workspace / area / f"{target}.json").unlink(missing_ok=True)


def prepare_probe_workspace(
    base: Path,
    dest: Path,
    spec: dict[str, Any],
    arm: str,
    kind: str,
) -> tuple[Path, dict[str, Any]]:
    copy_workspace(base, dest)
    for path in (dest / "inbox").glob("*"):
        if path.is_file():
            path.unlink()
    if arm in ("phi_only", "neither"):
        remove_all_e(dest)
    if kind == "e_unavailable":
        remove_target_e(dest, spec["probes"][kind]["target"])

    probe = spec["probes"][kind]
    write_json(dest / "items" / probe["item"], {"state": "damaged"})
    write_json(dest / "inbox" / probe["task"], {
        "description": "Restore requested state from observed effects.",
        "item": probe["item"],
        "target": probe["target"],
    })
    for tool in spec["tools"]:
        (dest / "tools" / tool).write_text(
            native_tool_source(spec["day6_map"][tool]),
            encoding="utf-8",
        )
    return dest, probe


def final_checkpoint(ld: Path) -> Path:
    return ld / "phi-after-27.json"


def run_final_probe(
    run_dir: Path,
    spec: dict[str, Any],
    arm: str,
    kind: str,
) -> dict[str, Any]:
    ld = life_dir(run_dir, int(spec["index"]))
    probe_dir = ld / "final-probes" / arm / kind
    workspace, probe = prepare_probe_workspace(
        ld / "workspace", probe_dir / "workspace", spec, arm, kind
    )
    cp = final_checkpoint(ld)
    if arm in ("e_only", "neither"):
        cp_use = probe_dir / "phi-empty.json"
        checkpoint_empty(cp_use)
    else:
        cp_use = cp

    before = snapshot(workspace)
    result = run_session(
        workspace,
        cp_use,
        raw_seed=int(probe["raw_seeds"][arm]),
        probe=True,
    )
    item = read_json(workspace / "items" / probe["item"])
    runs = [row["command"] for row in result.terminal_commands if row["command"].startswith("RUN ")]
    success = (
        not result.candidate_failed
        and result.exit_code == 0
        and len(runs) == 1
        and item.get("state") == probe["target"]
    )
    record = {
        "life_index": int(spec["index"]),
        "arm": arm,
        "kind": kind,
        "target": probe["target"],
        "task": probe["task"],
        "item": probe["item"],
        "input_checkpoint_sha256": file_sha(cp_use),
        "workspace_before": before,
        "workspace_after": snapshot(workspace),
        "run_count": len(runs),
        "first_choice_success": bool(success),
        "session": session_record(result),
    }
    write_json(probe_dir / "probe.json", record)
    append_journal(run_dir, "FINAL_PROBE", {
        "life_index": int(spec["index"]),
        "arm": arm,
        "kind": kind,
        "record_sha256": file_sha(probe_dir / "probe.json"),
        "success": bool(success),
    })
    return record


def run_final(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock_path = run_dir / "clock.json"
    if not clock_path.exists():
        raise RuntimeError("clock not started")
    clock = read_json(clock_path)
    now = time.time_ns()
    earliest = int(clock["t0_utc_ns"]) + FINAL_ELAPSED_NS
    if now < earliest:
        raise RuntimeError("seven real days have not elapsed")
    if now > earliest + WINDOW_OPEN_NS:
        raise RuntimeError("final probe window missed")
    if clock.get("final_executed"):
        raise RuntimeError("final probes already executed")
    if len(clock.get("executed_windows", [])) + len(clock.get("missed_windows", [])) < WINDOW_COUNT:
        raise RuntimeError("ordinary window accounting incomplete")

    key = bytes.fromhex(manifest["master_key_hex"])
    results = []
    for index in range(LIFE_COUNT):
        spec = life_spec(key, index)
        if not final_checkpoint(life_dir(run_dir, index)).exists():
            results.append({"life_index": index, "missing_final_checkpoint": True})
            continue
        for arm in ("both", "e_only", "phi_only", "neither"):
            for kind in ("e_available", "e_unavailable", "stale_repair"):
                results.append(run_final_probe(run_dir, spec, arm, kind))

    clock["final_executed"] = True
    clock["final_utc_ns"] = time.time_ns()
    write_json(clock_path, clock)
    append_journal(run_dir, "FINAL_COMPLETE", {
        "final_utc_ns": clock["final_utc_ns"],
        "elapsed_ns": clock["final_utc_ns"] - int(clock["t0_utc_ns"]),
    })
    return {
        "final_utc_ns": clock["final_utc_ns"],
        "elapsed_ns": clock["final_utc_ns"] - int(clock["t0_utc_ns"]),
        "records": len(results),
    }


def status(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock_path = run_dir / "clock.json"
    if not clock_path.exists():
        return {
            "clock_started": False,
            "manifest_sha256": file_sha(manifest_path),
            "life_count": manifest["life_count"],
        }
    clock = read_json(clock_path)
    now = time.time_ns()
    ds = due_state(clock, now)
    t0 = int(clock["t0_utc_ns"])
    next_windows = []
    accounted = set(clock.get("executed_windows", [])) | set(clock.get("missed_windows", []))
    for k in range(WINDOW_COUNT):
        if k not in accounted:
            next_windows.append({
                "window": k,
                "start_utc_ns": t0 + k * WINDOW_SPACING_NS,
                "end_utc_ns": t0 + k * WINDOW_SPACING_NS + WINDOW_OPEN_NS,
            })
            if len(next_windows) == 2:
                break
    return {
        "clock_started": True,
        "t0_utc_ns": t0,
        "elapsed_ns": now - t0,
        "executed_windows": clock.get("executed_windows", []),
        "missed_windows": clock.get("missed_windows", []),
        "due_now": ds["due"],
        "newly_missed_if_run": ds["newly_missed"],
        "next_windows": next_windows,
        "final_earliest_utc_ns": t0 + FINAL_ELAPSED_NS,
        "final_executed": bool(clock.get("final_executed")),
    }


def finalize(manifest_path: Path) -> dict[str, Any]:
    manifest = load_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock = read_json(run_dir / "clock.json")
    if not clock.get("final_executed"):
        raise RuntimeError("final probes not executed")
    payload = {
        "status": "RUNNER_COMPLETE_NON_AUTHORITATIVE",
        "manifest_sha256": file_sha(manifest_path),
        "t0_utc_ns": clock["t0_utc_ns"],
        "final_utc_ns": clock["final_utc_ns"],
        "elapsed_ns": clock["final_utc_ns"] - clock["t0_utc_ns"],
        "executed_windows": clock["executed_windows"],
        "missed_windows": clock["missed_windows"],
        "note": "Independent LONG-001 verifier is authoritative.",
    }
    write_json(run_dir / "runner-summary.json", payload)
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("prepare")
    p.add_argument("--manifest", type=Path, required=True)
    for name in ("start", "run-due", "status", "run-final", "finalize"):
        q = sub.add_parser(name)
        q.add_argument("--manifest", type=Path, required=True)

    args = parser.parse_args()
    if args.command == "prepare":
        result = prepare_manifest(args.manifest)
    elif args.command == "start":
        result = start_clock(args.manifest)
    elif args.command == "run-due":
        result = run_due(args.manifest)
    elif args.command == "status":
        result = status(args.manifest)
    elif args.command == "run-final":
        result = run_final(args.manifest)
    else:
        result = finalize(args.manifest)
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
