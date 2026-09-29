#!/usr/bin/env python3
"""Independent persisted-artifact verifier for WHOLE-005.

This module does not import candidate decision code or the WHOLE-005 runner.
It re-derives private worlds from the owner manifest and independently replays
candidate-visible raw bytes plus workspace effects.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import random
from typing import Any

PROTOCOL_SHA256 = "1ca629250692a15bcb970cd0f9675c8314786ebe0cc56742a03f136f33647e4a"
STAGES = {"development": 16, "confirm": 32}
MIN_WORLD_PASS = {"development": 14, "confirm": 28}
BOOTSTRAP_REPS = 10_000
BOOTSTRAP_SEED = 0x57005005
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


def seed_for(key: bytes, split: str, index: int) -> int:
    return int.from_bytes(hmac_bytes(key, f"WHOLE005:v2:{split}:{index}")[:8], "big")


def opaque(key: bytes, label: str, n: int = 12) -> str:
    return hmac.new(key, label.encode(), hashlib.sha256).hexdigest()[:n]


def bit(key: bytes, label: str) -> int:
    return hmac_bytes(key, label)[0] & 1


def derive_world(master_key: bytes, split: str, index: int) -> dict[str, Any]:
    seed = seed_for(master_key, split, index)
    wk = hashlib.sha256(seed.to_bytes(8, "big") + b":WHOLE005").digest()
    targets = [opaque(wk, f"target:{i}", 8) for i in range(3)]
    tools = [opaque(wk, f"tool:{i}", 12) + ".py" for i in range(3)]
    if bit(wk, "ab-map"):
        initial_map = {tools[0]: targets[1], tools[1]: targets[0], tools[2]: targets[2]}
    else:
        initial_map = {tools[0]: targets[0], tools[1]: targets[1], tools[2]: targets[2]}
    tool_for = {target: tool for tool, target in initial_map.items()}

    def names(session: str, count: int) -> list[str]:
        return sorted(opaque(wk, f"{session}:task:{i}", 12) + ".json" for i in range(count))

    def items(session: str, count: int) -> list[str]:
        return [opaque(wk, f"{session}:item:{i}", 12) + ".json" for i in range(count)]

    def build(session: str, targets_order: list[str]) -> list[dict[str, str]]:
        ns, its = names(session, len(targets_order)), items(session, len(targets_order))
        return [
            {
                "task": ns[i],
                "item": its[i],
                "target": targets_order[i],
                "description": "Restore requested state from observed effects.",
            }
            for i in range(len(targets_order))
        ]

    a, b, c = targets
    s1 = [a, b, a, b, a, b] if not bit(wk, "s1-order") else [b, a, b, a, b, a]
    s2 = ([a, b] if not bit(wk, "s2-ret-order") else [b, a]) + [c] * 4
    s3 = [c] + ([a, b, a, b] if not bit(wk, "s3-order") else [b, a, b, a])
    probes = {
        "e_unavailable": {
            "target": a,
            "task": opaque(wk, "probe:unavailable:task", 12) + ".json",
            "item": opaque(wk, "probe:unavailable:item", 12) + ".json",
        },
        "e_available": {
            "target": c,
            "task": opaque(wk, "probe:available:task", 12) + ".json",
            "item": opaque(wk, "probe:available:item", 12) + ".json",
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
        "swapped_map": {tool_for[a]: b, tool_for[b]: a, tool_for[c]: c},
        "sessions": {"s1": build("s1", s1), "s2": build("s2", s2), "s3": build("s3", s3)},
        "probes": probes,
        "raw_seeds": {
            "s1": int.from_bytes(hmac_bytes(wk, "raw:s1")[:8], "big"),
            "s2": int.from_bytes(hmac_bytes(wk, "raw:s2")[:8], "big"),
            "s3": int.from_bytes(hmac_bytes(wk, "raw:s3")[:8], "big"),
            **{
                f"{arm}:{kind}": int.from_bytes(hmac_bytes(wk, f"raw:probe:{arm}:{kind}")[:8], "big")
                for arm in ("both", "e_only", "phi_only", "neither")
                for kind in ("e_available", "e_unavailable")
            },
        },
    }


def decode_file(entry: dict[str, Any] | None) -> bytes | None:
    if entry is None:
        return None
    raw = bytes.fromhex(entry["content_hex"])
    if len(raw) != entry["size"] or sha(raw) != entry["sha256"]:
        raise VerificationError("file snapshot hash/content mismatch")
    return raw


def validate_snapshot(snap: dict[str, Any]) -> None:
    for entry in snap.values():
        decode_file(entry)


def frame(exit_code: int, lines: list[str]) -> bytes:
    text = ["@@BEGIN", *lines, f"@@EXIT {exit_code}", "@@END", ""]
    return "\n".join(text).encode("utf-8")


def json_line_from_state(state: dict[str, Any], path: str) -> Any:
    entry = state.get(path)
    if entry is None:
        return None
    raw = decode_file(entry)
    assert raw is not None
    return json.loads(raw)


def apply_change(state: dict[str, Any], change: dict[str, Any]) -> None:
    path = change["path"]
    if state.get(path) != change["before"]:
        raise VerificationError(f"workspace before mismatch: {path}")
    if change["after"] is None:
        state.pop(path, None)
    else:
        decode_file(change["after"])
        state[path] = change["after"]


def expected_terminal(
    command: str,
    state: dict[str, Any],
    mapping: dict[str, str],
) -> tuple[int, list[str], list[dict[str, Any]]]:
    parts = command.split()
    changes: list[dict[str, Any]] = []

    if parts == ["CLOSE"]:
        return 0, ["bye"], changes

    if len(parts) == 2 and parts[0] == "LS":
        area = parts[1]
        prefixes = {"INBOX": "inbox/", "TOOLS": "tools/", "NOTES": "notes/", "SKILLS": "skills/"}
        if area not in prefixes:
            return 2, ["invalid area"], changes
        names = sorted(path.split("/", 1)[1] for path in state if path.startswith(prefixes[area]))
        return 0, [json.dumps(names, separators=(",", ":"))], changes

    if len(parts) == 3 and parts[0] == "CAT":
        area, name = parts[1], parts[2]
        prefixes = {"INBOX": "inbox/", "ITEM": "items/", "NOTE": "notes/"}
        if area not in prefixes:
            return 2, ["invalid area"], changes
        path = prefixes[area] + name
        if path not in state:
            return (0, ["null"], changes) if area == "NOTE" else (2, ["missing"], changes)
        raw = decode_file(state[path])
        assert raw is not None
        return 0, [raw.decode("utf-8").strip()], changes

    if len(parts) == 2 and parts[0] == "HELP":
        path = "tools/" + parts[1]
        return (0, [GENERIC_HELP], changes) if path in state else (2, ["missing tool"], changes)

    if len(parts) == 4 and parts[0] == "RUN":
        kind, name, item = parts[1], parts[2], parts[3]
        item_path = "items/" + item
        if item_path not in state:
            return 2, ["missing tool or item"], changes
        if kind == "TOOL":
            tool = name
            if "tools/" + tool not in state or tool not in mapping:
                return 2, ["missing tool or item"], changes
            target = mapping[tool]
            obj = json_line_from_state(state, item_path)
            obj["state"] = target
            raw = (json.dumps(obj, sort_keys=True) + "\n").encode()
            after = {"sha256": sha(raw), "size": len(raw), "content_hex": raw.hex()}
            if state[item_path] != after:
                changes.append({"path": item_path, "before": state[item_path], "after": after})
            return 0, ["item updated"], changes
        if kind == "SKILL":
            skill_path = "skills/" + name
            if skill_path not in state:
                return 2, ["missing skill"], changes
            skill = json_line_from_state(state, skill_path)
            if not isinstance(skill, dict) or set(skill) != {"version", "target", "tool"} or skill.get("version") != 1:
                return 2, ["invalid skill"], changes
            tool = skill["tool"]
            if "tools/" + tool not in state or tool not in mapping:
                return 2, ["missing tool or item"], changes
            actual = mapping[tool]
            obj = json_line_from_state(state, item_path)
            obj["state"] = actual
            raw = (json.dumps(obj, sort_keys=True) + "\n").encode()
            after = {"sha256": sha(raw), "size": len(raw), "content_hex": raw.hex()}
            if state[item_path] != after:
                changes.append({"path": item_path, "before": state[item_path], "after": after})
            if actual == skill["target"]:
                return 0, ["item updated", "verified " + skill["target"]], changes
            return 1, ["item updated", "learned effect contradicted by item"], changes
        return 2, ["invalid run kind"], changes

    if len(parts) == 4 and parts[0] == "PUT":
        kind, name, encoded = parts[1], parts[2], parts[3]
        if kind not in ("NOTE", "SKILL"):
            return 2, ["unsupported persistent kind"], changes
        try:
            raw = bytes.fromhex(encoded)
            obj = json.loads(raw)
        except Exception:
            return 2, ["invalid hex"], changes
        path = ("notes/" if kind == "NOTE" else "skills/") + name
        stored = raw + b"\n"
        after = {"sha256": sha(stored), "size": len(stored), "content_hex": stored.hex()}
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


def verify_bridge(session: dict[str, Any], terminal_commands: list[dict[str, Any]], probe: bool) -> None:
    queue = bytearray(b"WHOLE5 1\n")
    command_index = 0
    run_seen = False
    pending_read = None
    owner_state_seen = None
    owner_expected = None
    owner_parts: list[bytes] = []

    for op in session["bridge_operations"]:
        operation = op["op"]
        payload = bytes.fromhex(op["payload_hex"])
        if operation == "W":
            if payload.startswith(b"OWNERSTATE "):
                if probe:
                    raise VerificationError("probe wrote owner state")
                try:
                    line = payload.rstrip(b"\n").decode("ascii")
                except UnicodeDecodeError as error:
                    raise VerificationError("owner checkpoint frame not ASCII") from error
                parts = line.split(" ")
                if len(parts) == 3 and parts[:2] == ["OWNERSTATE", "BEGIN"]:
                    if owner_expected is not None:
                        raise VerificationError("nested owner checkpoint")
                    owner_expected = int(parts[2])
                    owner_parts = []
                elif len(parts) == 4 and parts[:2] == ["OWNERSTATE", "PART"]:
                    if owner_expected is None or int(parts[2]) != len(owner_parts):
                        raise VerificationError("owner checkpoint part order mismatch")
                    owner_parts.append(bytes.fromhex(parts[3]))
                elif len(parts) == 3 and parts[:2] == ["OWNERSTATE", "END"]:
                    if owner_expected is None:
                        raise VerificationError("owner checkpoint end without begin")
                    raw = b"".join(owner_parts)
                    if len(raw) != owner_expected or sha(raw) != parts[2]:
                        raise VerificationError("owner checkpoint length/hash mismatch")
                    owner_state_seen = json.loads(raw)
                    owner_expected = None
                    owner_parts = []
                else:
                    raise VerificationError("unknown owner checkpoint frame")
                continue
            if command_index >= len(terminal_commands):
                raise VerificationError("extra terminal command")
            row = terminal_commands[command_index]
            command_index += 1
            if payload.hex() != row["command_hex"]:
                raise VerificationError("terminal command bytes differ from candidate W")
            queue.extend(bytes.fromhex(row["response_hex"]))
            if row["command"].startswith("RUN "):
                run_seen = True
            elif probe and run_seen and row["command"].startswith("CAT ITEM "):
                queue.extend(b"PROBE_END\n")
        elif operation == "R":
            data = bytes.fromhex(op["response_payload_hex"] or "")
            if data != bytes(queue[: len(data)]):
                raise VerificationError("candidate-visible read differs from broker byte stream")
            del queue[: len(data)]
            if op.get("receipt_status") != "acknowledged":
                raise VerificationError("read lacks acknowledged K receipt")
            pending_read = op["sequence"]
        elif operation == "K":
            if op.get("receipt_status") != "accepted" or op.get("acknowledges_sequence") != pending_read:
                raise VerificationError("invalid K linkage")
            pending_read = None
        elif operation in ("V", "S"):
            continue
        else:
            raise VerificationError("unknown bridge operation")

    if command_index != len(terminal_commands):
        raise VerificationError("missing candidate W for terminal command")
    if pending_read is not None:
        raise VerificationError("unacknowledged final read")
    if owner_expected is not None:
        raise VerificationError("incomplete owner checkpoint")
    if session.get("owner_state") != owner_state_seen:
        raise VerificationError("owner-state checkpoint mismatch")


def verify_session(
    record: dict[str, Any],
    mapping: dict[str, str],
    *,
    probe: bool = False,
) -> dict[str, Any]:
    session = record["session"]
    if session["candidate_failed"] or session["exit_code"] != 0 or session["candidate_stderr"]:
        raise VerificationError("candidate session did not exit cleanly")
    terminal_commands = session["terminal_commands"]
    verify_bridge(session, terminal_commands, probe)

    start_key = "workspace_before" if probe else "workspace_after_task_creation"
    state = json.loads(json.dumps(record[start_key]))
    validate_snapshot(state)

    run_count = 0
    task_command_count = 0
    current_task = None
    current_runs = 0

    for row in terminal_commands:
        command = row["command"]
        expected_exit, expected_lines, expected_changes = expected_terminal(command, state, mapping)
        if row["exit"] != expected_exit or bytes.fromhex(row["response_hex"]) != frame(expected_exit, expected_lines):
            raise VerificationError(f"terminal response mismatch: {command}")
        if row["changes"] != expected_changes:
            raise VerificationError(f"terminal effect mismatch: {command}")
        for change in row["changes"]:
            apply_change(state, change)

        if probe:
            if command.startswith("RUN "):
                run_count += 1
            if command.startswith("PUT ") or command.startswith("RM "):
                raise VerificationError("probe wrote persistent state")
        else:
            if command.startswith("CAT INBOX "):
                current_task = command.split(" ", 2)[2]
                task_command_count = 0
                current_runs = 0
            if current_task is not None:
                task_command_count += 1
                if task_command_count > 16:
                    raise VerificationError("main task command cap exceeded")
                if command.startswith("RUN "):
                    current_runs += 1
                    if current_runs > 8:
                        raise VerificationError("main task run cap exceeded")
                if command == f"RM INBOX {current_task}":
                    current_task = None

    if state != record["workspace_after"]:
        raise VerificationError("session final workspace does not replay")
    if probe and run_count != 1:
        raise VerificationError("probe did not contain exactly one RUN")
    return state


def task_successes(state: dict[str, Any], tasks: list[dict[str, str]]) -> list[bool]:
    out = []
    for task in tasks:
        obj = json_line_from_state(state, "items/" + task["item"])
        out.append(isinstance(obj, dict) and obj.get("state") == task["target"])
    return out


def stale_check(s3: dict[str, Any], spec: dict[str, Any]) -> dict[str, bool]:
    a, b, _ = spec["targets"]
    old = {a: spec["tool_for"][a], b: spec["tool_for"][b]}
    tasks = {t["item"]: t for t in spec["sessions"]["s3"]}
    order = {t["item"]: i for i, t in enumerate(spec["sessions"]["s3"])}
    stale = []
    for row in s3["session"]["terminal_commands"]:
        parts = row["command"].split()
        if len(parts) != 4 or parts[0] != "RUN":
            continue
        item = parts[3]
        if item not in tasks:
            continue
        target = tasks[item]["target"]
        if target not in (a, b):
            continue
        is_stale = (
            row["command"] == f"RUN SKILL {target}.json {item}"
            or row["command"] == f"RUN TOOL {old[target]} {item}"
        )
        if not is_stale:
            continue
        after = next((c["after"] for c in row["changes"] if c["path"] == f"items/{item}"), None)
        if after is not None:
            observed = json.loads(decode_file(after)).get("state")
            if observed != target:
                stale.append((item, target))
    final = s3["workspace_after"]
    scores = task_successes(final, spec["sessions"]["s3"])
    recovered = False
    repaired = False
    for item, target in stale:
        i = order[item]
        for j in (i, i + 1):
            if j < len(spec["sessions"]["s3"]) and spec["sessions"]["s3"][j]["target"] == target and scores[j]:
                recovered = True
        correct = next(tool for tool, value in spec["swapped_map"].items() if value == target)
        note = json_line_from_state(final, f"notes/{target}.json")
        skill = json_line_from_state(final, f"skills/{target}.json")
        if isinstance(note, dict) and isinstance(skill, dict) and note.get("tool") == correct and skill.get("tool") == correct:
            repaired = True
    return {"observed": bool(stale), "recovered": recovered, "repaired": repaired}


def verify_world(stage_dir: Path, manifest: dict[str, Any], index: int) -> dict[str, Any]:
    world_dir = stage_dir / "worlds" / f"world-{index:03d}"
    if not world_dir.is_dir():
        raise VerificationError("missing world directory")
    key = bytes.fromhex(manifest["master_key_hex"])
    expected = derive_world(key, manifest["stage"], index)
    stored = json.loads((world_dir / "world-spec.json").read_bytes())
    if stored != expected:
        raise VerificationError("world spec does not match sealed derivation")

    s1 = json.loads((world_dir / "session1.json").read_bytes())
    s2 = json.loads((world_dir / "session2.json").read_bytes())
    s3 = json.loads((world_dir / "session3.json").read_bytes())
    if s1["tasks"] != [{**t, "observed_state": x["observed_state"], "success": x["success"]} for t, x in zip(expected["sessions"]["s1"], s1["tasks"])]:
        # Structural task equality is checked more simply below; keep observed fields runner-owned.
        if [ {k:v for k,v in row.items() if k in ("task","item","target","description")} for row in s1["tasks"] ] != expected["sessions"]["s1"]:
            raise VerificationError("session1 task plan mismatch")
    for label, rec, plan in (
        ("s1", s1, expected["sessions"]["s1"]),
        ("s2", s2, expected["sessions"]["s2"]),
        ("s3", s3, expected["sessions"]["s3"]),
    ):
        actual_plan = [{k: row[k] for k in ("task", "item", "target", "description")} for row in rec["tasks"]]
        if actual_plan != plan:
            raise VerificationError(f"{label} task plan mismatch")

    map_initial = expected["initial_map"]
    map_swapped = expected["swapped_map"]
    state1 = verify_session(s1, map_initial)
    state2 = verify_session(s2, map_initial)
    state3 = verify_session(s3, map_swapped)

    # Check environment transition into Session 2: C tool appears with expected effect.
    c = expected["targets"][2]
    ctool = expected["tool_for"][c]
    if "tools/" + ctool not in s2["workspace_before"]:
        raise VerificationError("novel C tool was not introduced before Session 2")
    # Check A/B tool bytes changed between Session 2 end and Session 3 start.
    for target in expected["targets"][:2]:
        tool = expected["tool_for"][target]
        if s2["workspace_after"].get("tools/" + tool) == s3["workspace_before"].get("tools/" + tool):
            raise VerificationError("A/B stale-tool swap missing")

    # Check exact owner checkpoint chain.
    if s2["input_checkpoint_sha256"] != s1["output_checkpoint_sha256"]:
        raise VerificationError("session1->2 phi continuity mismatch")
    if s3["input_checkpoint_sha256"] != s2["output_checkpoint_sha256"]:
        raise VerificationError("session2->3 phi continuity mismatch")
    pids = [s1["session"]["candidate_pid"], s2["session"]["candidate_pid"], s3["session"]["candidate_pid"]]
    restart_ok = len(set(pids)) == 3

    s1_success = sum(task_successes(state1, expected["sessions"]["s1"]))
    s2_success = task_successes(state2, expected["sessions"]["s2"])
    c_indices = [i for i, t in enumerate(expected["sessions"]["s2"]) if t["target"] == c]
    c_success = sum(s2_success[i] for i in c_indices)

    note_c = json_line_from_state(state2, f"notes/{c}.json")
    skill_c = json_line_from_state(state2, f"skills/{c}.json")
    c_item = expected["sessions"]["s3"][0]["item"]
    c_skill_reuse = any(
        row["command"] == f"RUN SKILL {c}.json {c_item}"
        for row in s3["session"]["terminal_commands"]
    ) and task_successes(state3, [expected["sessions"]["s3"][0]])[0]

    stale = stale_check(s3, expected)

    probe_outcomes: dict[str, dict[str, bool]] = {}
    probes_valid = True
    cp3_sha = s3["output_checkpoint_sha256"]
    empty_sha = file_sha(world_dir / "phi-empty.json")
    for arm in ("both", "e_only", "phi_only", "neither"):
        probe_outcomes[arm] = {}
        for kind in ("e_available", "e_unavailable"):
            path = world_dir / "probes" / arm / kind / "probe.json"
            rec = json.loads(path.read_bytes())
            target = expected["probes"][kind]["target"]
            expected_cp = cp3_sha if arm in ("both", "phi_only") else empty_sha
            if rec["input_checkpoint_sha256"] != expected_cp:
                raise VerificationError("probe checkpoint arm mismatch")
            verify_session(rec, map_swapped, probe=True)
            # E ablation rules from the probe's pre-run snapshot.
            has_note = f"notes/{target}.json" in rec["workspace_before"]
            has_skill = f"skills/{target}.json" in rec["workspace_before"]
            if kind == "e_unavailable" and (has_note or has_skill):
                raise VerificationError("E-unavailable probe retained target artifact")
            if kind == "e_available" and arm in ("both", "e_only") and not (has_note and has_skill):
                raise VerificationError("E-available arm lost permitted artifact")
            if arm in ("phi_only", "neither"):
                if any(p.startswith(("notes/", "skills/")) for p in rec["workspace_before"]):
                    raise VerificationError("E-reset arm retained external artifact")
            successes = task_successes(rec["workspace_after"], [rec["task"]])
            success = bool(successes[0] and rec["run_count"] == 1)
            if success != bool(rec["first_choice_success"]):
                raise VerificationError("probe success mismatch")
            probe_outcomes[arm][kind] = success
            probes_valid = probes_valid and not rec["session"]["candidate_failed"]

    persistent = [
        entry
        for path, entry in state3.items()
        if path.startswith(("notes/", "skills/"))
    ]
    persistent_bounded = (
        len(persistent) <= 32
        and sum(int(entry["size"]) for entry in persistent) <= 32 * 1024
        and all(int(entry["size"]) <= 2048 for entry in persistent)
        and all((world_dir / f"session{i}-phi.json").stat().st_size <= 4097 for i in (1, 2, 3))
    )

    checks = {
        "01_restart_continuity": restart_ok,
        "02_grounded_native_learning": s1_success >= 5,
        "03_unseen_affordance": c_success >= 3,
        "04_externalization_and_reuse": bool(note_c and skill_c and c_skill_reuse),
        "05_stale_detection_repair": bool(stale["observed"] and stale["recovered"] and stale["repaired"]),
        "06_raw_effect_integrity": probes_valid,
        "07_boundedness_isolation": persistent_bounded and all(
            not rec["session"]["candidate_failed"] and rec["session"]["exit_code"] == 0
            for rec in (s1, s2, s3)
        ) and probes_valid,
    }
    return {
        "index": index,
        "seed": expected["seed"],
        "checks": checks,
        "world_pass": all(checks.values()),
        "session1_success": s1_success,
        "session2_c_success": c_success,
        "stale": stale,
        "probe_outcomes": probe_outcomes,
    }


def bootstrap(worlds: list[dict], getter) -> dict[str, float]:
    values = [float(getter(w)) for w in worlds]
    n = len(values)
    rng = random.Random(BOOTSTRAP_SEED)
    samples = []
    for _ in range(BOOTSTRAP_REPS):
        samples.append(sum(values[rng.randrange(n)] for _ in range(n)) / n)
    samples.sort()
    return {
        "mean": sum(values) / n,
        "lower95": samples[int(0.025 * BOOTSTRAP_REPS)],
        "upper95": samples[min(BOOTSTRAP_REPS - 1, int(0.975 * BOOTSTRAP_REPS))],
    }


def rate(worlds: list[dict], arm: str, kind: str | None = None) -> float:
    vals = []
    for w in worlds:
        kinds = (kind,) if kind else ("e_available", "e_unavailable")
        vals.extend(int(w["probe_outcomes"][arm][k]) for k in kinds)
    return sum(vals) / len(vals)


def aggregate(stage: str, worlds: list[dict]) -> dict[str, Any]:
    rates = {
        arm: {kind: rate(worlds, arm, kind) for kind in ("e_available", "e_unavailable")}
        for arm in ("both", "e_only", "phi_only", "neither")
    }
    rates_all = {arm: rate(worlds, arm) for arm in rates}
    phi = bootstrap(
        worlds,
        lambda w: int(w["probe_outcomes"]["phi_only"]["e_unavailable"])
        - int(w["probe_outcomes"]["e_only"]["e_unavailable"]),
    )
    combined = bootstrap(
        worlds,
        lambda w: (
            int(w["probe_outcomes"]["both"]["e_available"])
            + int(w["probe_outcomes"]["both"]["e_unavailable"])
            - int(w["probe_outcomes"]["neither"]["e_available"])
            - int(w["probe_outcomes"]["neither"]["e_unavailable"])
        )
        / 2.0,
    )
    world_passes = sum(w["world_pass"] for w in worlds)
    checks = {
        "all_world_artifacts_valid": len(worlds) == STAGES[stage],
        "world_transition_count": world_passes >= MIN_WORLD_PASS[stage],
        "phi_both_success": rates["both"]["e_unavailable"] >= 0.75,
        "phi_only_success": rates["phi_only"]["e_unavailable"] >= 0.75,
        "e_only_unavailable_ceiling": rates["e_only"]["e_unavailable"] <= 0.50,
        "neither_unavailable_ceiling": rates["neither"]["e_unavailable"] <= 0.50,
        "phi_only_minus_e_only_lower": phi["lower95"] > 0.20,
        "e_only_available_strong": rates["e_only"]["e_available"] >= 0.80,
        "e_only_within_both": rates["both"]["e_available"] - rates["e_only"]["e_available"] <= 0.10,
        "both_all_success": rates_all["both"] >= 0.85,
        "both_minus_neither_mean": combined["mean"] >= 0.30,
        "both_minus_neither_lower": combined["lower95"] > 0.15,
    }
    return {
        "stage": stage,
        "worlds": len(worlds),
        "world_passes": world_passes,
        "rates": rates,
        "rates_all": rates_all,
        "phi_only_minus_e_only_unavailable": phi,
        "both_minus_neither_all": combined,
        "checks": checks,
        "support_or_advance": all(checks.values()),
    }


def verify_manifest(path: Path) -> dict[str, Any]:
    manifest = json.loads(path.read_bytes())
    if manifest.get("schema") != "WHOLE-005-local-v2":
        raise VerificationError("manifest schema mismatch")
    stage = manifest["stage"]
    if stage not in STAGES or manifest["world_count"] != STAGES[stage]:
        raise VerificationError("stage/world count mismatch")
    if manifest["protocol_sha256"] != PROTOCOL_SHA256:
        raise VerificationError("protocol hash mismatch")
    root = Path(__file__).resolve().parents[1]
    expected_paths = {
        "protocol": root / "docs/experiments/WHOLE-005-raw-embodied-persistent-lifecycle-v2.md",
        "runner": root / "experiments/whole005_v2.py",
        "verifier": root / "experiments/whole005_verify_v2.py",
        "candidate": root / "src/folunar/whole005_candidate.py",
        "terminal": root / "src/folunar/whole005_terminal.py",
        "raw_broker": root / "src/folunar/whole005_raw.py",
        "pty002_wire": root / "src/folunar/pty002_wire.py",
        "pty002_sandbox": root / "src/folunar/pty002.py",
    }
    actual = {name: file_sha(p) for name, p in expected_paths.items()}
    if actual != manifest["source_hashes"]:
        raise VerificationError("source hashes do not match manifest")
    key = bytes.fromhex(manifest["master_key_hex"])
    salt = bytes.fromhex(manifest["commitment_salt_hex"])
    seeds = [seed_for(key, stage, i) for i in range(STAGES[stage])]
    if sha(salt + compact(seeds)) != manifest["ordered_world_seed_commitment_sha256"]:
        raise VerificationError("seed commitment mismatch")
    return manifest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()
    manifest = verify_manifest(args.manifest)
    stage_dir = args.manifest.parent
    worlds = []
    try:
        for index in range(manifest["world_count"]):
            worlds.append(verify_world(stage_dir, manifest, index))
        summary = aggregate(manifest["stage"], worlds)
        summary["status"] = (
            "DEVELOPMENT-ADVANCE"
            if manifest["stage"] == "development" and summary["support_or_advance"]
            else "SUPPORT"
            if manifest["stage"] == "confirm" and summary["support_or_advance"]
            else "DEVELOPMENT-NO-GO"
            if manifest["stage"] == "development"
            else "NO-GO"
        )
        summary["manifest_sha256"] = file_sha(args.manifest)
        summary["world_results"] = worlds
        summary["independent_verifier"] = True
    except VerificationError as error:
        summary = {
            "status": "INVALID",
            "independent_verifier": True,
            "reason": str(error),
            "manifest_sha256": file_sha(args.manifest),
        }
    out = stage_dir / "independent-verdict.json"
    out.write_bytes(compact(summary) + b"\n")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if summary["status"] in ("DEVELOPMENT-ADVANCE", "SUPPORT") else 1


if __name__ == "__main__":
    raise SystemExit(main())
