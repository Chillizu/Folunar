"""One restartable Folunar candidate; no access to the host or hidden Room truth.

The supervisor supplies only the bounded snapshot, the last real PTY result, and a
primitive PTY request channel. Tool usefulness is inferred from observed item state.
"""
from __future__ import annotations

import json
import sys

MAX_RECENT = 8
MAX_TOOLS = 16
MAX_STATE_BYTES = 8192

TOOL_SOURCE = """import json, re, runpy, sys
from pathlib import Path
TARGET = @TARGET@
if len(sys.argv) == 2 and sys.argv[1] == '--help':
    print('Guarded learned action: applies an observed tool and verifies its effect.')
    raise SystemExit(0)
if len(sys.argv) != 3 or not re.fullmatch(r'[0-9a-f]{12}[.]py', sys.argv[2]):
    raise SystemExit(2)
item = Path(sys.argv[1])
if str(item.parent) != '/work/items' or item.suffix != '.json':
    raise SystemExit(2)
if json.loads(item.read_text()).get('state') != TARGET:
    native = '/work/tools/' + sys.argv[2]
    sys.argv = [native, str(item)]
    runpy.run_path(native, run_name='__main__')
if json.loads(item.read_text()).get('state') != TARGET:
    print('learned effect contradicted by the item')
    raise SystemExit(1)
print('verified', TARGET)
"""

SKILL_SOURCE = """import json, re, runpy, sys
from pathlib import Path
TARGET = @TARGET@
memory = json.loads(Path('/work/notes/' + TARGET + '.json').read_text())
name = memory.get('observed_tool')
if memory.get('target') != TARGET or not isinstance(name, str) or not re.fullmatch(r'[0-9a-f]{12}[.]py', name):
    raise SystemExit('learned note does not identify a native affordance')
guard = '/work/tools/' + TARGET + '_guard.py'
sys.argv = [guard, sys.argv[1], name]
runpy.run_path(guard, run_name='__main__')
"""


def initial() -> dict:
    return {"recent": [], "phi": {}, "tools": {}, "current": None,
            "inbox": [], "available": [], "pending": None, "tried": [],
            "skills": {}, "last_tool": None, "externalize": [],
            "scanned_idle": False, "note_checked": False, "memory_hint": None}


def request(state: dict, kind: str, **fields: object) -> dict:
    action = {"kind": kind, **fields}
    state["pending"] = action
    return {"state": state, "action": action}


def observe(state: dict, effect: dict) -> None:
    action = state["pending"]
    if action is None:
        raise ValueError("result without a candidate action")
    state["pending"] = None
    state["recent"] = (state["recent"] + [{"action": action["kind"],
                       "exit": effect["exit"], "changes": len(effect["changes"])}])[-MAX_RECENT:]
    if effect["exit"] != 0 and action["kind"] not in ("run",):
        raise ValueError("primitive PTY action failed")
    kind = action["kind"]
    if kind == "scan":
        listing = json.loads(effect["output"])
        if len(listing) > MAX_TOOLS:
            raise ValueError("room directory exceeds active-context cap")
        if action["directory"] == "inbox":
            state["inbox"] = [name for name in listing if name.endswith(".json")]
            state["scanned_idle"] = True
        elif action["directory"] == "tools":
            state["available"] = [name for name in listing if name.endswith(".py")]
    elif kind == "read":
        payload = json.loads(effect["output"])
        if action["directory"] == "inbox":
            if set(payload) != {"item", "target", "description"}:
                raise ValueError("unrecognized room request")
            state["current"] = payload
            state["tried"] = []
            state["available"] = []
            state["scanned_idle"] = False
            state["note_checked"] = False
            state["memory_hint"] = None
        elif action["directory"] == "notes":
            state["note_checked"] = True
            if payload is None:
                state["skills"].pop(state["current"]["target"], None)
            if payload is not None:
                if (not isinstance(payload, dict) or payload.get("target") != state["current"]["target"]
                        or not isinstance(payload.get("observed_tool"), str)):
                    raise ValueError("unrecognized external note")
                state["memory_hint"] = payload["observed_tool"]
                state["recent"] = (state["recent"] + [{"retrieved_note": action["name"],
                                   "tool_hint": state["memory_hint"]}])[-MAX_RECENT:]
        elif action["directory"] == "items":
            goal = state["current"]
            if goal is None or action["name"] != goal["item"]:
                raise ValueError("item observation not attributable to active goal")
            tool = state["last_tool"]
            if tool is None:
                raise ValueError("item read without attempted action")
            target = goal["target"]
            success = payload.get("state") == target
            preferences = state["phi"].setdefault(target, {})
            if len(state["phi"]) > MAX_TOOLS or (tool not in preferences and len(preferences) >= MAX_TOOLS):
                raise ValueError("plastic-state capacity exceeded")
            preference = preferences.setdefault(tool, [0, 0, 0])
            preference[0 if success else 1] = min(65535, preference[0 if success else 1] + 1)
            preference[2] = int(success)
            state["recent"] = (state["recent"] + [{"item": action["name"],
                               "target": target, "tool": tool,
                               "observed_state": payload.get("state"),
                               "success": success}])[-MAX_RECENT:]
            if success:
                state["memory_hint"] = tool
                note = {"target": target, "observed_tool": tool,
                        "observations": preference, "last_item": goal["item"]}
                state["externalize"].append({"kind": "write", "directory": "notes",
                        "name": target + ".json", "content": json.dumps(note, sort_keys=True)})
                if preference[0] >= 2 and target not in state["skills"]:
                    state["externalize"].append({"kind": "write", "directory": "tools",
                            "name": target + "_guard.py",
                            "content": TOOL_SOURCE.replace("@TARGET@", repr(target))})
                    state["externalize"].append({"kind": "write", "directory": "skills",
                            "name": target + ".py", "target": target,
                            "content": SKILL_SOURCE.replace("@TARGET@", repr(target))})
                state["inbox"] = []
                state["last_tool"] = None
                state["current"] = None
            else:
                state["tried"].append(tool)
                state["last_tool"] = None
    elif kind == "run" and action.get("help"):
        state["tools"][action["name"]] = effect["output"][:128]
    elif kind == "run":
        if effect["exit"] != 0 and action["directory"] == "skills":
            state["skills"].pop(state["current"]["target"], None)
        state["last_tool"] = action.get("learned_tool", action["name"])
    elif kind == "write" and action["directory"] == "skills":
        state["skills"][action["target"]] = action["name"]


def decide(state: dict, last: dict | None) -> dict:
    if last is not None:
        observe(state, last)
    if state["pending"] is not None:
        raise ValueError("prior action has not produced an effect")
    if (len(state["tools"]) > MAX_TOOLS or len(state["recent"]) > MAX_RECENT
            or len(state["phi"]) > MAX_TOOLS or len(state["skills"]) > MAX_TOOLS):
        raise ValueError("active-state bound exceeded")
    if state["externalize"]:
        action = state["externalize"].pop(0)
        return request(state, **action)
    goal = state["current"]
    if goal is None:
        unread = sorted(state["inbox"])
        if unread:
            return request(state, "read", directory="inbox", name=unread[0])
        if state["scanned_idle"]:
            state["scanned_idle"] = False
            return {"state": state, "action": {"kind": "idle"}}
        return request(state, "scan", directory="inbox")
    target = goal["target"]
    if not state["note_checked"]:
        return request(state, "read", directory="notes", name=target + ".json")
    # A tool is discovered by an actual directory scan and its own help output.
    if not state["available"]:
        return request(state, "scan", directory="tools")
    unknown = next((name for name in state["available"] if name not in state["tools"]), None)
    if unknown is not None:
        return request(state, "run", directory="tools", name=unknown, help=True)
    if state["last_tool"] is not None:
        return request(state, "read", directory="items", name=goal["item"])
    choices = [name for name in state["available"]
               if name not in state["tried"] and not name.endswith("_guard.py")]
    if not choices:
        # Keep the evidence of failure. Do not invent a successful result.
        state["current"] = None
        state["available"] = []
        return {"state": state, "action": {"kind": "idle"}}
    values = state["phi"].get(target, {})
    choices.sort(key=lambda name: (-values.get(name, [0, 0, 0])[2],
                                   -(values.get(name, [0, 0, 0])[0] - values.get(name, [0, 0, 0])[1]),
                                   name != state["memory_hint"], name))
    tool = choices[0]
    skill = state["skills"].get(target)
    if skill is not None and tool == state["memory_hint"]:
        return request(state, "run", directory="skills", name=skill, item=goal["item"], help=False,
                       learned_tool=tool)
    return request(state, "run", directory="tools", name=tool, item=goal["item"], help=False)


def main() -> None:
    for raw in sys.stdin.buffer:
        if len(raw) > 16384 or not raw.endswith(b"\n"):
            raise ValueError("oversized or partial observation")
        message = json.loads(raw)
        if set(message) != {"state", "last"}:
            raise ValueError("invalid candidate observation")
        if len(json.dumps(message["state"], sort_keys=True, separators=(",", ":")).encode()) > MAX_STATE_BYTES:
            raise ValueError("candidate state exceeds fixed active-context byte budget")
        result = decide(initial() if message["state"] is None else message["state"], message["last"])
        if len(json.dumps(result["state"], sort_keys=True, separators=(",", ":")).encode()) > MAX_STATE_BYTES:
            raise ValueError("candidate output state exceeds fixed byte budget")
        sys.stdout.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
