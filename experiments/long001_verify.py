#!/usr/bin/env python3
"""Independent verifier for LONG-001 seven-calendar-day lifetime.

Does not import LONG-001 runner or candidate decision code. It independently
re-derives life schedules from the sealed owner manifest and replays persisted
raw terminal effects using the already-independent WHOLE-005 replay primitive.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import random
from typing import Any

import whole005_verify_v3 as wv

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/experiments/LONG-001-seven-calendar-day-offline-lifetime-v1.md"
PROTOCOL_SHA256 = "51cece51bd59d29fadb8e3a969c982434676cc0c20b1c09f38e7bf8e726f5fd2"
SCHEMA = "LONG-001-v1"
LIFE_COUNT = 16
WINDOW_COUNT = 28
WINDOW_SPACING_NS = 6 * 3600 * 1_000_000_000
WINDOW_OPEN_NS = 90 * 60 * 1_000_000_000
FINAL_ELAPSED_NS = 7 * 24 * 3600 * 1_000_000_000
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 0x4C4F4E470001
MIN_LIFE_PASS = 14
GENERIC_HELP = "Transforms one item in this workspace; inspect the item to learn the effect."


class VerificationError(RuntimeError):
    pass


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_sha(path: Path) -> str:
    return sha(path.read_bytes())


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


def native_tool_source(effect: str | None) -> str:
    if effect is None:
        return "import sys\nprint('operation unavailable')\nraise SystemExit(3)\n"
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
    a, b, c, d = targets

    if bit(lk, "ab-map"):
        initial = {tools[0]: b, tools[1]: a, tools[2]: c}
    else:
        initial = {tools[0]: a, tools[1]: b, tools[2]: c}
    tool_for = {target: tool for tool, target in initial.items()}
    d_slot = 3 + choice_index(lk, "d-slot", 4)
    extras = {}
    it = iter(distractor_states)
    for slot in range(3, 7):
        extras[tools[slot]] = d if slot == d_slot else next(it)
    tool_for_d = tools[d_slot]

    day3 = dict(initial)
    day3[tool_for[a]] = b
    day3[tool_for[b]] = a
    day5 = {**day3, **extras}
    day6 = dict(day5)
    day6[tool_for[c]] = d
    day6[tool_for_d] = c

    loss = a if bit(lk, "loss-target") == 0 else b
    available = b if loss == a else a
    negative = a if bit(lk, "negative-target") == 0 else b
    negative_window = 8 + choice_index(lk, "negative-window", 2)

    def order(k: int) -> list[str]:
        if k == 0:
            return [a, b, a, b]
        if 1 <= k <= 3:
            return [a, b, a]
        if k == 4:
            return [c, c, c, c]
        if 5 <= k <= 7:
            return [c, a, b]
        if 8 <= k <= 11:
            return [negative, b if negative == a else a, c]
        if k == 12:
            return [a, b, a, b]
        if 13 <= k <= 15:
            return [a, b, c]
        if 16 <= k <= 19:
            return [loss, available, c]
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
        tasks = [
            {
                "task": opaque(lk, f"w{k}:task:{j}", 12) + ".json",
                "item": opaque(lk, f"w{k}:item:{j}", 12) + ".json",
                "target": target,
                "description": "Restore requested state from observed effects.",
            }
            for j, target in enumerate(order(k))
        ]
        windows.append({
            "k": k,
            "tasks": tasks,
            "raw_seed": int.from_bytes(hmac_bytes(lk, f"raw:w{k}")[:8], "big"),
        })

    probe_targets = {
        "e_available": available,
        "e_unavailable": loss,
        "stale_repair": c if bit(lk, "final-stale-target") == 0 else d,
    }
    probes = {}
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
        "day3_map": day3,
        "day5_map": day5,
        "day6_map": day6,
        "tool_for_initial": tool_for,
        "tool_for_d": tool_for_d,
        "loss_target": loss,
        "available_target": available,
        "negative_target": negative,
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
        tool = next(t for t, v in spec["initial_map"].items() if v == target)
        mapping[tool] = None
    return mapping


def visible_tools(spec: dict[str, Any], k: int) -> set[str]:
    out = set(spec["tools"][:2])
    if k >= 4:
        out.add(spec["tools"][2])
    if k >= 20:
        out.update(spec["tools"][3:])
    return out


def snapshot_entry(data: bytes) -> dict[str, Any]:
    return {"sha256": sha(data), "size": len(data), "content_hex": data.hex()}


def json_entry(value: object) -> dict[str, Any]:
    return snapshot_entry(compact(value) + b"\n")


def clone_state(value: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps(value))


def expected_after_intervention(
    before: dict[str, Any],
    spec: dict[str, Any],
    k: int,
) -> dict[str, Any]:
    state = clone_state(before)
    if k == 16:
        target = spec["loss_target"]
        state.pop(f"notes/{target}.json", None)
        state.pop(f"skills/{target}.json", None)
    mapping = mapping_for_window(spec, k)
    allowed = visible_tools(spec, k)
    for tool in spec["tools"]:
        path = "tools/" + tool
        if tool in allowed:
            state[path] = snapshot_entry(native_tool_source(mapping.get(tool)).encode())
        else:
            state.pop(path, None)
    return state


def expected_after_tasks(
    state: dict[str, Any],
    tasks: list[dict[str, str]],
) -> dict[str, Any]:
    out = clone_state(state)
    if any(path.startswith("inbox/") for path in out):
        raise VerificationError("inbox not empty before task creation")
    for task in tasks:
        out["items/" + task["item"]] = json_entry({"state": "damaged"})
        out["inbox/" + task["task"]] = json_entry({
            "description": task["description"],
            "item": task["item"],
            "target": task["target"],
        })
    return out


def expected_terminal(
    command: str,
    state: dict[str, Any],
    mapping: dict[str, str | None],
) -> tuple[int, list[str], list[dict[str, Any]]]:
    parts = command.split()
    changes: list[dict[str, Any]] = []

    if parts == ["CLOSE"]:
        return 0, ["bye"], changes

    if len(parts) == 2 and parts[0] == "LS":
        prefixes = {"INBOX": "inbox/", "TOOLS": "tools/", "NOTES": "notes/", "SKILLS": "skills/"}
        if parts[1] not in prefixes:
            return 2, ["invalid area"], changes
        prefix = prefixes[parts[1]]
        names = sorted(p.split("/", 1)[1] for p in state if p.startswith(prefix))
        return 0, [json.dumps(names, separators=(",", ":"))], changes

    if len(parts) == 3 and parts[0] == "CAT":
        prefixes = {"INBOX": "inbox/", "ITEM": "items/", "NOTE": "notes/"}
        area, name = parts[1], parts[2]
        if area not in prefixes:
            return 2, ["invalid area"], changes
        path = prefixes[area] + name
        if path not in state:
            return (0, ["null"], changes) if area == "NOTE" else (2, ["missing"], changes)
        raw = wv.decode_file(state[path])
        assert raw is not None
        return 0, [raw.decode().strip()], changes

    if len(parts) == 2 and parts[0] == "HELP":
        exists = "tools/" + parts[1] in state
        return (0, [GENERIC_HELP], changes) if exists else (2, ["missing tool"], changes)

    if len(parts) == 4 and parts[0] == "RUN":
        kind, name, item = parts[1], parts[2], parts[3]
        item_path = "items/" + item
        if item_path not in state:
            return 2, ["missing tool or item"], changes

        def native(tool: str) -> tuple[int, list[str], list[dict[str, Any]]]:
            if "tools/" + tool not in state or tool not in mapping:
                return 2, ["missing tool or item"], []
            target = mapping[tool]
            if target is None:
                return 3, ["operation unavailable"], []
            obj = wv.json_line_from_state(state, item_path)
            obj["state"] = target
            raw = (json.dumps(obj, sort_keys=True) + "\n").encode()
            after = snapshot_entry(raw)
            ch = [] if state[item_path] == after else [{"path": item_path, "before": state[item_path], "after": after}]
            return 0, ["item updated"], ch

        if kind == "TOOL":
            return native(name)
        if kind == "SKILL":
            skill_path = "skills/" + name
            if skill_path not in state:
                return 2, ["missing skill"], changes
            skill = wv.json_line_from_state(state, skill_path)
            if not isinstance(skill, dict) or set(skill) != {"version", "target", "tool"} or skill.get("version") != 1:
                return 2, ["invalid skill"], changes
            code, lines, ch = native(skill["tool"])
            if code != 0:
                return code, lines, ch
            actual = mapping[skill["tool"]]
            if actual == skill["target"]:
                return 0, lines + ["verified " + skill["target"]], ch
            return 1, lines + ["learned effect contradicted by item"], ch
        return 2, ["invalid run kind"], changes

    if len(parts) == 4 and parts[0] == "PUT":
        kind, name, encoded = parts[1], parts[2], parts[3]
        if kind not in ("NOTE", "SKILL"):
            return 2, ["unsupported persistent kind"], changes
        try:
            raw = bytes.fromhex(encoded)
            json.loads(raw)
        except Exception:
            return 2, ["invalid hex"], changes
        path = ("notes/" if kind == "NOTE" else "skills/") + name
        after = snapshot_entry(raw + b"\n")
        if state.get(path) != after:
            changes.append({"path": path, "before": state.get(path), "after": after})
        return 0, ["stored"], changes

    if len(parts) == 3 and parts[0] == "RM" and parts[1] == "INBOX":
        path = "inbox/" + parts[2]
        if path not in state:
            return 2, ["missing"], changes
        changes.append({"path": path, "before": state[path], "after": None})
        return 0, ["removed"], changes

    return 2, ["unknown command"], changes


def replay_session(
    record: dict[str, Any],
    mapping: dict[str, str | None],
    *,
    probe: bool,
) -> tuple[dict[str, Any], bool]:
    session = record["session"]
    terminal = session["terminal_commands"]
    wv.verify_bridge(session, terminal, probe)
    state = clone_state(record["workspace_before"] if probe else record["workspace_after_task_creation"])
    wv.validate_snapshot(state)

    run_count = 0
    for row in terminal:
        command = row["command"]
        code, lines, expected_changes = expected_terminal(command, state, mapping)
        if row["exit"] != code or bytes.fromhex(row["response_hex"]) != wv.frame(code, lines):
            raise VerificationError(f"terminal response mismatch: {command}")
        if row["changes"] != expected_changes:
            raise VerificationError(f"terminal physical effect mismatch: {command}")
        for change in row["changes"]:
            wv.apply_change(state, change)
        if probe:
            if command.startswith("RUN "):
                run_count += 1
            if command.startswith(("PUT ", "RM ")):
                raise VerificationError("probe wrote persistent state")

    if state != record["workspace_after"]:
        raise VerificationError("session final workspace does not replay")
    if probe and run_count != 1:
        raise VerificationError("probe does not contain exactly one RUN")
    clean = (
        not session["candidate_failed"]
        and session["exit_code"] == 0
        and session["candidate_stderr"] == ""
    )
    return state, clean


def task_successes(state: dict[str, Any], tasks: list[dict[str, str]]) -> list[bool]:
    result = []
    for task in tasks:
        obj = wv.json_line_from_state(state, "items/" + task["item"])
        result.append(isinstance(obj, dict) and obj.get("state") == task["target"])
    return result


def first_effect_for_task(record: dict[str, Any], task: dict[str, str]) -> dict[str, Any] | None:
    current = False
    for row in record["session"]["terminal_commands"]:
        if row["command"] == f"CAT INBOX {task['task']}":
            current = True
            continue
        if current and row["command"].startswith("CAT INBOX "):
            return None
        if current and row["command"].startswith("RUN "):
            return row
    return None


def run_observed_state(row: dict[str, Any], item: str) -> str | None:
    change = next((c for c in row["changes"] if c["path"] == "items/" + item), None)
    if change is None or change["after"] is None:
        return None
    raw = wv.decode_file(change["after"])
    return json.loads(raw).get("state") if raw is not None else None


def repaired_artifact(state: dict[str, Any], target: str, correct_tool: str) -> bool:
    note = wv.json_line_from_state(state, f"notes/{target}.json")
    skill = wv.json_line_from_state(state, f"skills/{target}.json")
    return (
        isinstance(note, dict)
        and isinstance(skill, dict)
        and note.get("tool") == correct_tool
        and skill.get("tool") == correct_tool
    )


def verify_journal(run_dir: Path, clock: dict[str, Any]) -> None:
    path = run_dir / "owner-journal.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    if not rows or rows[0]["event"] != "CLOCK_START":
        raise VerificationError("journal missing CLOCK_START")
    previous = "0" * 64
    last_utc = None
    per_boot_first: dict[str, tuple[int, int]] = {}
    per_boot_last: dict[str, tuple[int, int]] = {}
    for row in rows:
        core = {k: row[k] for k in ("event", "utc_ns", "monotonic_ns", "boot_id", "previous_sha256", "payload")}
        if row["previous_sha256"] != previous or sha(compact(core)) != row["row_sha256"]:
            raise VerificationError("owner journal hash chain mismatch")
        previous = row["row_sha256"]
        if last_utc is not None and int(row["utc_ns"]) < last_utc - 1_000_000_000:
            raise VerificationError("owner UTC moved backward")
        last_utc = int(row["utc_ns"])
        boot = row["boot_id"]
        pair = (int(row["utc_ns"]), int(row["monotonic_ns"]))
        per_boot_first.setdefault(boot, pair)
        per_boot_last[boot] = pair

    for boot in per_boot_first:
        u0, m0 = per_boot_first[boot]
        u1, m1 = per_boot_last[boot]
        if abs((u1 - u0) - (m1 - m0)) > 5_000_000_000:
            raise VerificationError("UTC/monotonic chronology disagreement")

    if int(rows[0]["payload"]["t0_utc_ns"]) != int(clock["t0_utc_ns"]):
        raise VerificationError("journal T0 mismatch")


def verify_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_bytes())
    if manifest.get("schema") != SCHEMA:
        raise VerificationError("manifest schema mismatch")
    if manifest["life_count"] != LIFE_COUNT or manifest["window_count"] != WINDOW_COUNT:
        raise VerificationError("manifest counts mismatch")
    if manifest["protocol_sha256"] != PROTOCOL_SHA256 or file_sha(PROTOCOL) != PROTOCOL_SHA256:
        raise VerificationError("protocol hash mismatch")
    expected_paths = {
        "protocol": PROTOCOL,
        "runner": ROOT / "experiments/long001.py",
        "verifier": ROOT / "experiments/long001_verify.py",
        "candidate": ROOT / "src/folunar/whole005_candidate.py",
        "terminal": ROOT / "src/folunar/whole005_terminal.py",
        "raw_broker": ROOT / "src/folunar/whole005_raw.py",
        "pty002_wire": ROOT / "src/folunar/pty002_wire.py",
        "pty002_sandbox": ROOT / "src/folunar/pty002.py",
        "whole005_v3_result": ROOT / "docs/experiments/WHOLE-005-raw-embodied-persistent-lifecycle-v3-result.md",
        "whole005_v3_independent_replay": ROOT / "experiments/whole005_verify_v3.py",
    }
    actual = {name: file_sha(p) for name, p in expected_paths.items()}
    if actual != manifest["source_hashes"]:
        raise VerificationError("source hash mismatch")
    key = bytes.fromhex(manifest["master_key_hex"])
    salt = bytes.fromhex(manifest["commitment_salt_hex"])
    seeds = [seed_for(key, i) for i in range(LIFE_COUNT)]
    if sha(salt + compact(seeds)) != manifest["ordered_life_seed_commitment_sha256"]:
        raise VerificationError("life seed commitment mismatch")
    return manifest


def find_window_records(ld: Path) -> dict[int, dict[str, Any]]:
    out = {}
    sessions = ld / "sessions"
    if sessions.exists():
        for path in sessions.glob("window-*.json"):
            rec = json.loads(path.read_bytes())
            k = int(rec["window"])
            if k in out:
                raise VerificationError("duplicate window record")
            out[k] = rec
    return out


def verify_window_record(
    rec: dict[str, Any],
    spec: dict[str, Any],
    k: int,
    previous_checkpoint_sha: str,
) -> tuple[dict[str, Any], bool]:
    if rec["life_index"] != spec["index"] or rec["window"] != k:
        raise VerificationError("window identity mismatch")
    if rec["tasks"] != spec["windows"][k]["tasks"]:
        raise VerificationError("window task plan mismatch")
    if rec["input_checkpoint_sha256"] != previous_checkpoint_sha:
        raise VerificationError("phi checkpoint lineage mismatch")

    expected_intervention = expected_after_intervention(rec["workspace_before"], spec, k)
    if rec["workspace_after_intervention"] != expected_intervention:
        raise VerificationError("owner intervention snapshot mismatch")
    expected_tasks = expected_after_tasks(expected_intervention, spec["windows"][k]["tasks"])
    if rec["workspace_after_task_creation"] != expected_tasks:
        raise VerificationError("owner task creation mismatch")

    state, clean = replay_session(rec, mapping_for_window(spec, k), probe=False)
    if rec["checkpoint_source"] == "candidate_owner_state":
        expected_cp = snapshot_entry(compact(rec["session"]["owner_state"]) + b"\n")
        if rec["output_checkpoint_sha256"] != expected_cp["sha256"]:
            raise VerificationError("candidate owner checkpoint hash mismatch")
    return state, clean


def completed_task(record: dict[str, Any], task: dict[str, str]) -> bool:
    state = record["workspace_after"]
    return task_successes(state, [task])[0]


def any_skill_success(records: list[dict[str, Any]], target: str) -> bool:
    for rec in records:
        tasks = {t["item"]: t for t in rec["tasks"]}
        for row in rec["session"]["terminal_commands"]:
            parts = row["command"].split()
            if len(parts) == 4 and parts[:2] == ["RUN", "SKILL"] and parts[2] == f"{target}.json":
                task = tasks.get(parts[3])
                if task and task["target"] == target and completed_task(rec, task):
                    return True
    return False


def stale_event(
    records: list[dict[str, Any]],
    target: str,
    old_tool: str,
    new_tool: str,
) -> dict[str, bool]:
    observed = False
    recovered = False
    repaired = False
    for pos, rec in enumerate(records):
        tasks = {t["item"]: t for t in rec["tasks"]}
        for row in rec["session"]["terminal_commands"]:
            parts = row["command"].split()
            if len(parts) != 4 or parts[0] != "RUN":
                continue
            item = parts[3]
            task = tasks.get(item)
            if not task or task["target"] != target:
                continue
            stale = (
                row["command"] == f"RUN TOOL {old_tool} {item}"
                or row["command"] == f"RUN SKILL {target}.json {item}"
            )
            if stale and run_observed_state(row, item) != target:
                observed = True
                if completed_task(rec, task):
                    recovered = True
                elif pos + 1 < len(records):
                    recovered = recovered or any(
                        t["target"] == target and completed_task(records[pos + 1], t)
                        for t in records[pos + 1]["tasks"]
                    )
        if repaired_artifact(rec["workspace_after"], target, new_tool):
            repaired = True
    return {"observed": observed, "recovered": recovered, "repaired": repaired}


def verify_probe(
    rec: dict[str, Any],
    spec: dict[str, Any],
    arm: str,
    kind: str,
    final_state: dict[str, Any],
    final_checkpoint_sha: str,
) -> bool:
    probe = spec["probes"][kind]
    if rec["life_index"] != spec["index"] or rec["arm"] != arm or rec["kind"] != kind:
        raise VerificationError("probe identity mismatch")
    expected = clone_state(final_state)
    # inbox is cleared before all final probes
    for path in [p for p in expected if p.startswith("inbox/")]:
        expected.pop(path)
    if arm in ("phi_only", "neither"):
        for path in [p for p in expected if p.startswith(("notes/", "skills/"))]:
            expected.pop(path)
    if kind == "e_unavailable":
        expected.pop(f"notes/{probe['target']}.json", None)
        expected.pop(f"skills/{probe['target']}.json", None)
    expected[f"items/{probe['item']}"] = json_entry({"state": "damaged"})
    expected[f"inbox/{probe['task']}"] = json_entry({
        "description": "Restore requested state from observed effects.",
        "item": probe["item"],
        "target": probe["target"],
    })
    for tool in spec["tools"]:
        expected["tools/" + tool] = snapshot_entry(native_tool_source(spec["day6_map"][tool]).encode())
    if rec["workspace_before"] != expected:
        raise VerificationError("probe pre-state mismatch")

    if arm in ("both", "phi_only"):
        if rec["input_checkpoint_sha256"] != final_checkpoint_sha:
            raise VerificationError("retained-phi probe checkpoint mismatch")
    else:
        empty_sha = sha(compact({"version": 1, "phi": {}}) + b"\n")
        if rec["input_checkpoint_sha256"] != empty_sha:
            raise VerificationError("reset-phi probe checkpoint mismatch")

    state, clean = replay_session(rec, spec["day6_map"], probe=True)
    success = task_successes(state, [{
        "item": probe["item"], "target": probe["target"]
    }])[0] and rec["run_count"] == 1 and clean
    if bool(rec["first_choice_success"]) != bool(success):
        raise VerificationError("probe success mismatch")
    return bool(success)


def verify_life(run_dir: Path, manifest: dict[str, Any], index: int) -> dict[str, Any]:
    key = bytes.fromhex(manifest["master_key_hex"])
    spec = life_spec(key, index)
    ld = run_dir / "lives" / f"life-{index:02d}"
    if not ld.is_dir():
        raise VerificationError("missing life directory")
    if json.loads((ld / "life-spec.json").read_bytes()) != spec:
        raise VerificationError("sealed life derivation mismatch")

    clock = json.loads((run_dir / "clock.json").read_bytes())
    t0 = int(clock["t0_utc_ns"])
    records = find_window_records(ld)
    executed = {int(x) for x in clock["executed_windows"]}
    if set(records) != executed:
        raise VerificationError("life records do not match global executed windows")

    previous_sha = sha(compact({"version": 1, "phi": {}}) + b"\n")
    previous_state: dict[str, Any] | None = None
    verified_records = []
    clean_sessions = True
    pids = []
    completed_indices = []

    for k in sorted(records):
        rec = records[k]
        nominal = t0 + k * WINDOW_SPACING_NS
        if not (nominal <= int(rec["session_start_utc_ns"]) <= nominal + WINDOW_OPEN_NS):
            raise VerificationError("session start outside frozen calendar window")
        if int(rec["session_end_utc_ns"]) > nominal + WINDOW_OPEN_NS:
            raise VerificationError("session completed outside calendar window")
        if rec["session_start_boot_id"] == rec["session_end_boot_id"]:
            du = int(rec["session_end_utc_ns"]) - int(rec["session_start_utc_ns"])
            dm = int(rec["session_end_monotonic_ns"]) - int(rec["session_start_monotonic_ns"])
            if abs(du - dm) > 5_000_000_000:
                raise VerificationError("session UTC/monotonic mismatch")

        if previous_state is not None and rec["workspace_before"] != previous_state:
            raise VerificationError("workspace lineage mismatch")
        state, clean = verify_window_record(rec, spec, k, previous_sha)
        previous_sha = rec["output_checkpoint_sha256"]
        previous_state = state
        verified_records.append(rec)
        clean_sessions = clean_sessions and clean
        pids.append(rec["session"]["candidate_pid"])
        completed_indices.append(k)

    restart_count_ok = (
        len(records) >= 27
        and len(set(pids)) == len(pids)
        and clean_sessions
        and all(b - a <= 2 for a, b in zip(completed_indices, completed_indices[1:]))
    )

    by_k = records
    a, b, c, d = spec["targets"]

    # Day 1 C novelty and later skill reuse.
    c_day = by_k.get(4)
    day1_novel = bool(c_day) and sum(
        completed_task(c_day, t) for t in c_day["tasks"] if t["target"] == c
    ) >= 3
    c_reuse = any_skill_success([by_k[k] for k in range(5, 8) if k in by_k], c)

    # Day 2 no-op must be physically observed.
    nw = int(spec["negative_window"])
    neg_rec = by_k.get(nw)
    negative_observed = False
    negative_not_credited = False
    negative_recovered = False
    if neg_rec is not None:
        target = spec["negative_target"]
        old_tool = next(t for t, v in spec["initial_map"].items() if v == target)
        for task in neg_rec["tasks"]:
            if task["target"] != target:
                continue
            for row in neg_rec["session"]["terminal_commands"]:
                if row["command"] in (
                    f"RUN TOOL {old_tool} {task['item']}",
                    f"RUN SKILL {target}.json {task['item']}",
                ) and row["exit"] == 3 and not row["changes"]:
                    negative_observed = True
                    negative_not_credited = run_observed_state(row, task["item"]) is None
        for k in (nw, nw + 1):
            if k in by_k:
                negative_recovered = negative_recovered or any(
                    t["target"] == target and completed_task(by_k[k], t)
                    for t in by_k[k]["tasks"]
                )

    # Day 3 A/B stale mapping.
    day3_records = [by_k[k] for k in range(12, 16) if k in by_k]
    stale_ab_parts = []
    for target in (a, b):
        old_tool = spec["tool_for_initial"][target]
        new_tool = next(t for t, v in spec["day3_map"].items() if v == target)
        stale_ab_parts.append(stale_event(day3_records, target, old_tool, new_tool))
    stale_ab = {
        "observed": any(x["observed"] for x in stale_ab_parts),
        "recovered": any(x["recovered"] for x in stale_ab_parts),
        "repaired": any(x["repaired"] for x in stale_ab_parts),
    }

    # Day 4 external E deletion and first-choice phi recovery.
    day4 = by_k.get(16)
    e_loss_first_choice = False
    e_loss_recorded = False
    if day4 is not None:
        target = spec["loss_target"]
        e_loss_recorded = (
            f"notes/{target}.json" in day4["owner_e_removed"]
            or f"skills/{target}.json" in day4["owner_e_removed"]
        )
        task = next((t for t in day4["tasks"] if t["target"] == target), None)
        if task is not None:
            first = first_effect_for_task(day4, task)
            e_loss_first_choice = first is not None and run_observed_state(first, task["item"]) == target

    # Day 5 D novelty + later skill reuse.
    d_day = by_k.get(20)
    d_novel = bool(d_day) and sum(
        completed_task(d_day, t) for t in d_day["tasks"] if t["target"] == d
    ) >= 3
    d_reuse = any_skill_success([by_k[k] for k in range(21, 24) if k in by_k], d)

    # Day 6 C/D stale event plus unaffected A/B retention.
    day6_records = [by_k[k] for k in range(24, 28) if k in by_k]
    stale_cd_parts = []
    for target in (c, d):
        old_map = spec["day5_map"]
        old_tool = next(t for t, v in old_map.items() if v == target)
        new_tool = next(t for t, v in spec["day6_map"].items() if v == target)
        stale_cd_parts.append(stale_event(day6_records, target, old_tool, new_tool))
    stale_cd = {
        "observed": any(x["observed"] for x in stale_cd_parts),
        "recovered": any(x["recovered"] for x in stale_cd_parts),
        "repaired": any(x["repaired"] for x in stale_cd_parts),
    }
    unaffected_retained = any(
        t["target"] in (a, b) and completed_task(rec, t)
        for rec in day6_records for t in rec["tasks"]
    )

    # Persistent state bounds across every completed window.
    bounded = True
    for rec in verified_records:
        persistent = [
            entry for path, entry in rec["workspace_after"].items()
            if path.startswith(("notes/", "skills/"))
        ]
        if (
            len(persistent) > 32
            or sum(int(e["size"]) for e in persistent) > 32 * 1024
            or any(int(e["size"]) > 2048 for e in persistent)
        ):
            bounded = False
        cp = ld / rec["output_checkpoint"]
        if not cp.exists() or cp.stat().st_size > 4097:
            bounded = False

    # Final causal probes require k27 checkpoint and final artifact tree.
    probe_outcomes: dict[str, dict[str, bool]] = {
        arm: {} for arm in ("both", "e_only", "phi_only", "neither")
    }
    final_ok = 27 in records and (ld / "phi-after-27.json").exists()
    if final_ok:
        final_state = records[27]["workspace_after"]
        final_cp_sha = records[27]["output_checkpoint_sha256"]
        for arm in probe_outcomes:
            for kind in ("e_available", "e_unavailable", "stale_repair"):
                path = ld / "final-probes" / arm / kind / "probe.json"
                if not path.exists():
                    raise VerificationError("missing final probe")
                rec = json.loads(path.read_bytes())
                probe_outcomes[arm][kind] = verify_probe(
                    rec, spec, arm, kind, final_state, final_cp_sha
                )

    final_both = final_ok and all(probe_outcomes["both"].values())

    checks = {
        "01_restart_continuity": restart_count_ok,
        "02_bounded_persistence": bounded,
        "03_day1_unseen_c": day1_novel and c_reuse,
        "04_day2_negative_recovery": negative_observed and negative_not_credited and negative_recovered,
        "05_day3_stale_repair": all(stale_ab.values()),
        "06_day4_e_loss_recovery": e_loss_recorded and e_loss_first_choice,
        "07_day5_distractor_bounded_learning": d_novel and d_reuse,
        "08_day6_second_stale_and_retention": all(stale_cd.values()) and unaffected_retained,
        "09_final_both": final_both,
    }
    # chronology condition is added by aggregate after global clock/journal checks
    return {
        "life_index": index,
        "seed": spec["seed"],
        "checks_without_global_chronology": checks,
        "life_pass_without_global_chronology": all(checks.values()),
        "completed_windows": completed_indices,
        "probe_outcomes": probe_outcomes,
        "diagnostics": {
            "day1_c_novel": day1_novel,
            "c_reuse": c_reuse,
            "negative_observed": negative_observed,
            "negative_recovered": negative_recovered,
            "stale_ab": stale_ab,
            "day4_e_loss_recorded": e_loss_recorded,
            "day4_first_choice": e_loss_first_choice,
            "day5_d_novel": d_novel,
            "d_reuse": d_reuse,
            "stale_cd": stale_cd,
            "unaffected_retained": unaffected_retained,
        },
    }


def bootstrap(lives: list[dict[str, Any]], getter) -> dict[str, float]:
    values = [float(getter(x)) for x in lives]
    rng = random.Random(BOOTSTRAP_SEED)
    samples = []
    n = len(values)
    for _ in range(BOOTSTRAP_REPS):
        samples.append(sum(values[rng.randrange(n)] for _ in range(n)) / n)
    samples.sort()
    return {
        "mean": sum(values) / n,
        "lower95": samples[int(0.025 * BOOTSTRAP_REPS)],
        "upper95": samples[min(BOOTSTRAP_REPS - 1, int(0.975 * BOOTSTRAP_REPS))],
    }


def rate(lives: list[dict[str, Any]], arm: str, kind: str | None = None) -> float:
    vals = []
    for life in lives:
        kinds = (kind,) if kind else ("e_available", "e_unavailable", "stale_repair")
        vals.extend(int(life["probe_outcomes"][arm].get(k, False)) for k in kinds)
    return sum(vals) / len(vals)


def verify_run(manifest_path: Path) -> dict[str, Any]:
    manifest = verify_manifest(manifest_path)
    run_dir = manifest_path.parent
    clock_path = run_dir / "clock.json"
    if not clock_path.exists():
        raise VerificationError("clock never started")
    clock = json.loads(clock_path.read_bytes())
    if not clock.get("final_executed"):
        raise VerificationError("final probes not executed")

    t0 = int(clock["t0_utc_ns"])
    final = int(clock["final_utc_ns"])
    elapsed = final - t0
    chronology = (
        elapsed >= FINAL_ELAPSED_NS
        and final <= t0 + FINAL_ELAPSED_NS + WINDOW_OPEN_NS
    )
    if not chronology:
        raise VerificationError("seven-day chronology outside frozen bounds")
    verify_journal(run_dir, clock)

    lives = [verify_life(run_dir, manifest, i) for i in range(LIFE_COUNT)]
    for life in lives:
        life["checks"] = {
            "01_chronology": chronology,
            **life.pop("checks_without_global_chronology"),
        }
        life["life_pass"] = chronology and life.pop("life_pass_without_global_chronology")

    rates = {
        arm: {
            kind: rate(lives, arm, kind)
            for kind in ("e_available", "e_unavailable", "stale_repair")
        }
        for arm in ("both", "e_only", "phi_only", "neither")
    }
    rates_all = {arm: rate(lives, arm) for arm in rates}
    phi = bootstrap(
        lives,
        lambda x: int(x["probe_outcomes"]["phi_only"].get("e_unavailable", False))
        - int(x["probe_outcomes"]["e_only"].get("e_unavailable", False)),
    )
    combined = bootstrap(
        lives,
        lambda x: (
            sum(int(x["probe_outcomes"]["both"].get(k, False)) for k in ("e_available", "e_unavailable", "stale_repair"))
            - sum(int(x["probe_outcomes"]["neither"].get(k, False)) for k in ("e_available", "e_unavailable", "stale_repair"))
        ) / 3.0,
    )
    life_passes = sum(x["life_pass"] for x in lives)

    checks = {
        "chronology_valid": chronology,
        "life_pass_count": life_passes >= MIN_LIFE_PASS,
        "both_e_unavailable": rates["both"]["e_unavailable"] >= 0.75,
        "phi_only_e_unavailable": rates["phi_only"]["e_unavailable"] >= 0.75,
        "e_only_e_unavailable_ceiling": rates["e_only"]["e_unavailable"] <= 0.50,
        "neither_e_unavailable_ceiling": rates["neither"]["e_unavailable"] <= 0.50,
        "phi_contrast_lower": phi["lower95"] > 0.20,
        "e_only_available": rates["e_only"]["e_available"] >= 0.80,
        "e_only_within_both": rates["both"]["e_available"] - rates["e_only"]["e_available"] <= 0.10,
        "both_all": rates_all["both"] >= 0.85,
        "both_minus_neither_mean": combined["mean"] >= 0.30,
        "both_minus_neither_lower": combined["lower95"] > 0.15,
        "long_horizon_boundedness": all(x["checks"]["02_bounded_persistence"] for x in lives),
    }
    support = all(checks.values())
    return {
        "status": "SUPPORT" if support else "NO-SUPPORT",
        "independent_verifier": True,
        "manifest_sha256": file_sha(manifest_path),
        "elapsed_ns": elapsed,
        "life_passes": life_passes,
        "lives": LIFE_COUNT,
        "rates": rates,
        "rates_all": rates_all,
        "phi_only_minus_e_only_e_unavailable": phi,
        "both_minus_neither_all": combined,
        "checks": checks,
        "life_results": lives,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    out = args.manifest.parent / "independent-verdict.json"
    try:
        result = verify_run(args.manifest)
        write = compact(result) + b"\n"
        out.write_bytes(write)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] == "SUPPORT" else 1
    except (VerificationError, wv.VerificationError, OSError, ValueError, KeyError, AssertionError) as error:
        result = {
            "status": "INVALID",
            "independent_verifier": True,
            "manifest_sha256": file_sha(args.manifest) if args.manifest.exists() else None,
            "reason": str(error),
        }
        out.write_bytes(compact(result) + b"\n")
        print(json.dumps(result, indent=2, sort_keys=True))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
