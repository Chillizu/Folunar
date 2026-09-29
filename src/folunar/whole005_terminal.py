"""WHOLE-005 restricted workspace terminal.

This process owns /work inside a user-mode isolated sandbox. It exposes only a
small line grammar. Candidate processes never mount /work and receive only this
process's raw PTY bytes via the broker.
"""
from __future__ import annotations

import contextlib
import io
import json
from pathlib import Path
import re
import runpy
import sys

ROOT = Path("/work")
AREAS = {
    "INBOX": ROOT / "inbox",
    "ITEM": ROOT / "items",
    "TOOLS": ROOT / "tools",
    "NOTE": ROOT / "notes",
    "SKILLS": ROOT / "skills",
}
NAME = re.compile(r"[a-z0-9_-]{1,40}[.](?:json|py)\Z")
MAX_PERSISTENT_FILE = 2048
GENERIC_HELP = "Transforms one item in this workspace; inspect the item to learn the effect."


def emit(exit_code: int, payload: list[str] | None = None) -> None:
    print("@@BEGIN")
    for line in payload or []:
        print(line)
    print(f"@@EXIT {int(exit_code)}")
    print("@@END")
    sys.stdout.flush()


def safe_name(name: str) -> str:
    if NAME.fullmatch(name) is None:
        raise ValueError("invalid name")
    return name


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def run_native(tool: str, item: str) -> tuple[int, list[str]]:
    tool_path = AREAS["TOOLS"] / safe_name(tool)
    item_path = AREAS["ITEM"] / safe_name(item)
    if not tool_path.is_file() or not item_path.is_file():
        return 2, ["missing tool or item"]
    old_argv = sys.argv[:]
    stream = io.StringIO()
    code = 0
    try:
        sys.argv = [str(tool_path), str(item_path)]
        with contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            try:
                runpy.run_path(str(tool_path), run_name="__main__")
            except SystemExit as error:
                code = int(error.code or 0) if isinstance(error.code, (int, type(None))) else 1
    except Exception as error:
        code = 1
        stream.write(type(error).__name__ + "\n")
    finally:
        sys.argv = old_argv
    return code, [line for line in stream.getvalue().splitlines() if line]


def run_skill(skill: str, item: str) -> tuple[int, list[str]]:
    skill_path = AREAS["SKILLS"] / safe_name(skill)
    if not skill_path.is_file():
        return 2, ["missing skill"]
    try:
        payload = read_json(skill_path)
    except Exception:
        return 2, ["invalid skill"]
    if (
        not isinstance(payload, dict)
        or set(payload) != {"version", "target", "tool"}
        or payload.get("version") != 1
        or not isinstance(payload.get("target"), str)
        or not isinstance(payload.get("tool"), str)
    ):
        return 2, ["invalid skill"]
    code, lines = run_native(payload["tool"], item)
    if code != 0:
        return code, lines
    try:
        observed = read_json(AREAS["ITEM"] / safe_name(item)).get("state")
    except Exception:
        return 1, lines + ["skill could not verify item"]
    if observed != payload["target"]:
        return 1, lines + ["learned effect contradicted by item"]
    return 0, lines + ["verified " + payload["target"]]


def put(kind: str, name: str, encoded: str) -> tuple[int, list[str]]:
    if kind not in ("NOTE", "SKILL"):
        return 2, ["unsupported persistent kind"]
    path = AREAS["NOTE" if kind == "NOTE" else "SKILLS"] / safe_name(name)
    try:
        raw = bytes.fromhex(encoded)
    except ValueError:
        return 2, ["invalid hex"]
    if len(raw) > MAX_PERSISTENT_FILE:
        return 2, ["persistent file too large"]
    try:
        payload = json.loads(raw)
    except Exception:
        return 2, ["persistent file must be json"]
    if kind == "NOTE":
        if (
            not isinstance(payload, dict)
            or set(payload) != {"version", "target", "tool", "successes"}
            or payload.get("version") != 1
            or not isinstance(payload.get("target"), str)
            or not isinstance(payload.get("tool"), str)
            or not isinstance(payload.get("successes"), int)
        ):
            return 2, ["invalid note"]
    else:
        if (
            not isinstance(payload, dict)
            or set(payload) != {"version", "target", "tool"}
            or payload.get("version") != 1
            or not isinstance(payload.get("target"), str)
            or not isinstance(payload.get("tool"), str)
        ):
            return 2, ["invalid skill"]
    path.write_bytes(raw + b"\n")
    return 0, ["stored"]


def main() -> None:
    print("WHOLE5 1")
    sys.stdout.flush()
    for raw in sys.stdin:
        line = raw.rstrip("\n")
        if not line:
            emit(2, ["empty command"])
            continue
        parts = line.split(" ")
        try:
            if parts == ["CLOSE"]:
                emit(0, ["bye"])
                return
            if len(parts) == 2 and parts[0] == "LS":
                area = parts[1]
                if area not in ("INBOX", "TOOLS", "NOTES", "SKILLS"):
                    emit(2, ["invalid area"])
                    continue
                names = sorted(p.name for p in AREAS[area].iterdir() if p.is_file())
                emit(0, [json.dumps(names, separators=(",", ":"))])
                continue
            if len(parts) == 3 and parts[0] == "CAT":
                area, name = parts[1], safe_name(parts[2])
                if area not in ("INBOX", "ITEM", "NOTE"):
                    emit(2, ["invalid area"])
                    continue
                path = AREAS[area] / name
                if not path.is_file():
                    emit(0 if area == "NOTE" else 2, ["null"] if area == "NOTE" else ["missing"])
                else:
                    emit(0, [path.read_text(encoding="utf-8").strip()])
                continue
            if len(parts) == 2 and parts[0] == "HELP":
                tool = safe_name(parts[1])
                emit(0 if (AREAS["TOOLS"] / tool).is_file() else 2,
                     [GENERIC_HELP] if (AREAS["TOOLS"] / tool).is_file() else ["missing tool"])
                continue
            if len(parts) == 4 and parts[0] == "RUN":
                kind, name, item = parts[1], parts[2], parts[3]
                if kind == "TOOL":
                    code, payload = run_native(name, item)
                elif kind == "SKILL":
                    code, payload = run_skill(name, item)
                else:
                    code, payload = 2, ["invalid run kind"]
                emit(code, payload)
                continue
            if len(parts) == 4 and parts[0] == "PUT":
                code, payload = put(parts[1], parts[2], parts[3])
                emit(code, payload)
                continue
            if len(parts) == 3 and parts[0] == "RM" and parts[1] == "INBOX":
                path = AREAS["INBOX"] / safe_name(parts[2])
                if path.is_file():
                    path.unlink()
                    emit(0, ["removed"])
                else:
                    emit(2, ["missing"])
                continue
            emit(2, ["unknown command"])
        except Exception as error:
            emit(2, [type(error).__name__])


if __name__ == "__main__":
    main()
