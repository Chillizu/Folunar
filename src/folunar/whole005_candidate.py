"""WHOLE-005 candidate: raw-terminal-only embodied policy.

The process sees only:
- an owner-restored bounded phi payload mounted read-only at /candidate/model.json;
- PTY-002 RawBridge bytes from the private broker.

It cannot mount the workspace or evaluator truth. Working state x exists only in
this process and therefore disappears on every clean restart.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import sys

if __package__:
    from . import pty002_wire
else:
    _wire_spec = importlib.util.spec_from_file_location(
        "pty002_wire", Path(__file__).with_name("pty002_wire.py")
    )
    if _wire_spec is None or _wire_spec.loader is None:
        raise ImportError("shared PTY wire module is unavailable")
    pty002_wire = importlib.util.module_from_spec(_wire_spec)
    sys.modules[_wire_spec.name] = pty002_wire
    _wire_spec.loader.exec_module(pty002_wire)

MAX_PHI_BYTES = 4096
MAX_COMMANDS_PER_TASK = 16
MAX_RUNS_PER_TASK = 8
MAX_TARGETS = 8
MAX_TOOLS = 16


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def load_phi() -> dict:
    raw = Path("/candidate/model.json").read_bytes()
    if len(raw) > MAX_PHI_BYTES:
        raise ValueError("owner phi exceeds bound")
    payload = json.loads(raw)
    if set(payload) != {"version", "phi"} or payload["version"] != 1:
        raise ValueError("invalid owner state")
    phi = payload["phi"]
    if not isinstance(phi, dict) or len(phi) > MAX_TARGETS:
        raise ValueError("invalid phi")
    return phi


def save_phi(term: pty002_wire.RawTerminal, phi: dict) -> None:
    payload = compact({"version": 1, "phi": phi})
    if len(payload) > MAX_PHI_BYTES:
        raise ValueError("phi exceeds bound")
    term.write(f"OWNERSTATE BEGIN {len(payload)}")
    chunk = 96
    for index, start in enumerate(range(0, len(payload), chunk)):
        term.write(f"OWNERSTATE PART {index} {payload[start:start + chunk].hex()}")
    term.write("OWNERSTATE END " + hashlib.sha256(payload).hexdigest())


def command(term: pty002_wire.RawTerminal, record: str) -> tuple[int, list[str], bool]:
    term.write(record)
    payload: list[str] = []
    exit_code: int | None = None
    while True:
        line = term.line(wait_limit=8)
        if line == "@@BEGIN":
            continue
        if line.startswith("@@EXIT "):
            exit_code = int(line.split(" ", 1)[1])
            continue
        if line == "@@END":
            break
        if line == "PROBE_END":
            return 0 if exit_code is None else exit_code, payload, True
        payload.append(line)
    trailing = term.drain()
    probe_end = "PROBE_END" in trailing
    payload.extend(line for line in trailing if line != "PROBE_END")
    return 0 if exit_code is None else exit_code, payload, probe_end


def json_payload(lines: list[str]):
    if not lines:
        return None
    return json.loads(lines[-1])


def score_entry(entry: list[int] | None) -> tuple[int, int]:
    if not entry:
        return (0, 0)
    success, failure, last = (int(entry[0]), int(entry[1]), int(entry[2]))
    return (last, success - failure)


def ensure_target(phi: dict, target: str) -> dict:
    if target not in phi:
        if len(phi) >= MAX_TARGETS:
            raise ValueError("phi target capacity exceeded")
        phi[target] = {}
    if not isinstance(phi[target], dict):
        raise ValueError("invalid target phi")
    return phi[target]


def update_phi(phi: dict, target: str, tool: str, success: bool) -> None:
    values = ensure_target(phi, target)
    if tool not in values:
        if len(values) >= MAX_TOOLS:
            raise ValueError("phi tool capacity exceeded")
        values[tool] = [0, 0, 0]
    entry = values[tool]
    entry[0 if success else 1] = min(65535, int(entry[0 if success else 1]) + 1)
    entry[2] = 1 if success else 0


def render_note(target: str, tool: str, successes: int) -> str:
    return json.dumps(
        {"version": 1, "target": target, "tool": tool, "successes": successes},
        sort_keys=True,
        separators=(",", ":"),
    )


def render_skill(target: str, tool: str) -> str:
    return json.dumps(
        {"version": 1, "target": target, "tool": tool},
        sort_keys=True,
        separators=(",", ":"),
    )


def put(term: pty002_wire.RawTerminal, kind: str, name: str, content: str) -> bool:
    encoded = content.encode("utf-8").hex()
    code, _, probe = command(term, f"PUT {kind} {name} {encoded}")
    if probe:
        return False
    return code == 0


def process_task(
    term: pty002_wire.RawTerminal,
    phi: dict,
    task_name: str,
    known_help: set[str],
) -> tuple[bool, bool]:
    commands = 0
    runs = 0

    def do(record: str) -> tuple[int, list[str], bool]:
        nonlocal commands
        commands += 1
        if commands > MAX_COMMANDS_PER_TASK:
            raise RuntimeError("task command budget exceeded")
        return command(term, record)

    code, lines, probe = do(f"CAT INBOX {task_name}")
    if code or probe:
        return False, probe
    goal = json_payload(lines)
    if not isinstance(goal, dict) or set(goal) != {"description", "item", "target"}:
        raise ValueError("invalid goal")
    target = str(goal["target"])
    item = str(goal["item"])

    note_name = target + ".json"
    code, lines, probe = do(f"CAT NOTE {note_name}")
    if probe:
        return False, True
    note = None if code else json_payload(lines)
    note_tool = None
    if isinstance(note, dict) and note.get("target") == target and isinstance(note.get("tool"), str):
        note_tool = note["tool"]

    code, lines, probe = do("LS SKILLS")
    if code or probe:
        return False, probe
    skills = set(json_payload(lines) or [])

    code, lines, probe = do("LS TOOLS")
    if code or probe:
        return False, probe
    tools = [str(x) for x in (json_payload(lines) or [])]
    if not tools or len(tools) > MAX_TOOLS:
        raise ValueError("invalid tool listing")

    for tool in tools:
        if tool not in known_help:
            code, _lines, probe = do(f"HELP {tool}")
            if probe:
                return False, True
            if code == 0:
                known_help.add(tool)

    tried: set[str] = set()
    skill_name = target + ".json"
    skill_attempted = False

    while runs < MAX_RUNS_PER_TASK:
        learned_tool: str | None = None
        if (
            not skill_attempted
            and note_tool is not None
            and skill_name in skills
        ):
            skill_attempted = True
            learned_tool = note_tool
            record = f"RUN SKILL {skill_name} {item}"
        else:
            values = phi.get(target, {})
            choices = [tool for tool in tools if tool not in tried]
            if not choices:
                break
            choices.sort(
                key=lambda tool: (
                    -score_entry(values.get(tool))[0],
                    -score_entry(values.get(tool))[1],
                    tool != note_tool,
                    tool,
                )
            )
            learned_tool = choices[0]
            tried.add(learned_tool)
            record = f"RUN TOOL {learned_tool} {item}"

        runs += 1
        code, _lines, probe = do(record)
        if probe:
            return False, True

        code2, lines2, probe_end = do(f"CAT ITEM {item}")
        if code2:
            return False, probe_end
        item_state = json_payload(lines2)
        success = isinstance(item_state, dict) and item_state.get("state") == target

        # A one-shot probe ends after the physical decision + item read. The
        # local observation is discarded with the process and must not update phi/E.
        if probe_end:
            return success, True

        assert learned_tool is not None
        update_phi(phi, target, learned_tool, success)

        if success:
            successes = int(phi[target][learned_tool][0])
            stale_repair = note_tool is not None and note_tool != learned_tool
            if successes >= 2 or stale_repair:
                note = render_note(target, learned_tool, successes)
                skill = render_skill(target, learned_tool)
                if not put(term, "NOTE", note_name, note):
                    raise RuntimeError("note externalization failed")
                if not put(term, "SKILL", skill_name, skill):
                    raise RuntimeError("skill externalization failed")
                note_tool = learned_tool
                skills.add(skill_name)
            code3, _lines3, probe3 = do(f"RM INBOX {task_name}")
            if code3 or probe3:
                return False, probe3
            return True, False

    # Preserve the failure as failure but allow the session to progress.
    do(f"RM INBOX {task_name}")
    return False, False


def main() -> None:
    phi = load_phi()
    bridge = pty002_wire.RawBridge()
    term = pty002_wire.RawTerminal(bridge)

    hello = term.line(wait_limit=8)
    if hello != "WHOLE5 1":
        raise RuntimeError("unexpected terminal preamble")

    known_help: set[str] = set()

    while True:
        code, lines, probe = command(term, "LS INBOX")
        if probe:
            return
        if code:
            raise RuntimeError("cannot list inbox")
        inbox = [str(x) for x in (json_payload(lines) or [])]
        if not inbox:
            save_phi(term, phi)
            term.write("CLOSE")
            return
        ok, probe_end = process_task(term, phi, sorted(inbox)[0], known_help)
        if probe_end:
            return


if __name__ == "__main__":
    main()
