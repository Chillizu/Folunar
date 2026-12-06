"""User-isolated PTY/Room lifetime. This is not a host-level safety monitor.

The candidate cannot mount the workspace or inspect private truth. Its only physical
interface is a bounded request to an independent parent that executes one Python
program on an actual PTY in a disconnected bubblewrap namespace and logs effects.
"""
from __future__ import annotations

import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pty
import re
import resource
import select
import secrets
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone

from . import pty002

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "src/folunar/lifetime_candidate.py"
MAX_STATE = 8192
MAX_OUTPUT = 8192
MAX_ACTIONS = 32
MAX_FILES = 64
MAX_FILE_BYTES = 65536
MAX_WORKSPACE_BYTES = 2 * 1024 * 1024
NAME = re.compile(r"[a-z0-9_-]{1,40}\.(?:json|py)\Z")
DIRECTORIES = frozenset({"inbox", "items", "tools", "notes", "skills"})


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def atomic(path: Path, value: object) -> None:
    data = compact(value) + b"\n"
    temp = path.with_name(path.name + ".pending")
    with temp.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def append(path: Path, value: object) -> None:
    with path.open("ab") as stream:
        stream.write(compact(value) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())


def workspace_snapshot(workspace: Path) -> dict[str, str]:
    result: dict[str, str] = {}
    total = 0
    for path in sorted(workspace.rglob("*")):
        if path.is_symlink():
            raise RuntimeError("candidate-created symlink in workspace: fail closed")
        if path.is_dir():
            continue
        if not path.is_file():
            raise RuntimeError("non-regular workspace object")
        if len(result) >= MAX_FILES:
            raise RuntimeError("workspace file-count cap exceeded")
        descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            stat = os.fstat(stream.fileno())
            if stat.st_size > MAX_FILE_BYTES:
                raise RuntimeError("workspace single-file cap exceeded")
            content = stream.read(MAX_FILE_BYTES + 1)
        total += len(content)
        if total > MAX_WORKSPACE_BYTES:
            raise RuntimeError("workspace byte cap exceeded")
        result[path.relative_to(workspace).as_posix()] = sha(content)
    return result


def limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE_BYTES, MAX_FILE_BYTES))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if hasattr(os, "sched_getaffinity") and hasattr(os, "sched_setaffinity"):
        available = os.sched_getaffinity(0)
        if available:
            os.sched_setaffinity(0, {min(available)})


def tool_command(workspace: Path, python_args: tuple[str, ...]) -> tuple[list[str], int]:
    profile = pty002._runtime_profile()
    mounts = (profile.executable, profile.stdlib, *profile.libraries, profile.interpreter)
    if any(str(path).startswith(("/home/", "/run/")) for path in mounts):
        raise pty002.IsolationUnavailable("sensitive runtime mount in PTY profile")
    fd = pty002._new_seccomp_fd()
    command = [pty002._which_bwrap(), "--die-with-parent", "--unshare-all", "--unshare-user",
               "--disable-userns", "--assert-userns-disabled", "--new-session", "--as-pid-1",
               "--cap-drop", "ALL", "--tmpfs", "/", "--dir", "/work", "--dev", "/dev",
               "--proc", "/proc"]
    for directory in pty002._mount_parents(mounts):
        command += ["--dir", directory]
    command += ["--bind", str(workspace), "/work",
                "--ro-bind", str(profile.stdlib), str(profile.stdlib),
                "--ro-bind", str(profile.executable), str(profile.executable)]
    for library in profile.libraries:
        if library not in (profile.stdlib, profile.executable):
            command += ["--ro-bind", str(library), str(library)]
    interpreter_source = profile.interpreter.resolve()
    if interpreter_source != profile.interpreter:
        command += ["--ro-bind", str(interpreter_source), str(profile.interpreter)]
    command += ["--seccomp", str(fd), "--chdir", "/work", "--clearenv", "--setenv", "HOME", "/work",
                "--setenv", "LC_ALL", "C", "--", str(profile.executable), "-I", "-S", "-B"]
    command += list(python_args)
    return command, fd


def pty_run(workspace: Path, args: tuple[str, ...]) -> dict:
    command, fd = tool_command(workspace, args)
    master, slave = pty.openpty()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    started = time.monotonic()
    try:
        process = subprocess.Popen(command, stdin=slave, stdout=slave, stderr=slave,
                                   pass_fds=(fd,), close_fds=True, env={}, preexec_fn=limits,
                                   start_new_session=True)
    finally:
        os.close(slave)
        os.close(fd)
    output = bytearray()
    try:
        while True:
            if time.monotonic() - started > 12:
                raise TimeoutError("PTY program exceeded wall cap")
            readable, _, _ = select.select([master], [], [], 0.1)
            if readable:
                try:
                    chunk = os.read(master, 4096)
                except OSError as error:
                    if error.errno == errno.EIO:
                        break
                    raise
                if not chunk:
                    break
                output.extend(chunk)
                if len(output) > MAX_OUTPUT:
                    raise RuntimeError("PTY output cap exceeded")
            elif process.poll() is not None:
                break
        exit_code = process.wait(timeout=2)
    except (OSError, RuntimeError, TimeoutError, subprocess.TimeoutExpired):
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait(timeout=3)
        raise
    finally:
        os.close(master)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {"output": output.decode("utf-8", errors="replace"), "exit": exit_code,
            "cpu_seconds": round((after.ru_utime + after.ru_stime) -
                                 (before.ru_utime + before.ru_stime), 6),
            "elapsed_seconds": round(time.monotonic() - started, 6), "pid": process.pid}


def isolated_preflight(workspace: Path) -> dict:
    code = ("import os,socket,errno,json; "
            "fork=False; net=False; "
            "\ntry: os.fork()\nexcept OSError as e: fork=e.errno==errno.EPERM\n"
            "\ntry: socket.socket()\nexcept OSError as e: net=e.errno==errno.EPERM\n"
            "\nprint(json.dumps({'fork_denied':fork,'socket_denied':net,"
            "'home_absent':not os.path.exists('/home'),"
            "'run_absent':not os.path.exists('/run'),"
            "'workspace':os.path.isdir('/work'),"
            "'network_namespace':os.readlink('/proc/self/ns/net')}))")
    result = pty_run(workspace, ("-c", code))
    if result["exit"] != 0:
        raise pty002.IsolationUnavailable("PTY isolation probe exited nonzero")
    checks = json.loads(result["output"])
    if not all(checks[key] for key in ("fork_denied", "socket_denied", "home_absent",
                                   "run_absent", "workspace")):
        raise pty002.IsolationUnavailable("PTY boundary absent; no candidate execution")
    return checks


def action_args(action: dict) -> tuple[str, ...]:
    kind = action["kind"]
    directory = action.get("directory")
    if directory not in DIRECTORIES:
        raise ValueError("unknown PTY area")
    name = action.get("name", "")
    if kind != "scan" and (not isinstance(name, str) or NAME.fullmatch(name) is None):
        raise ValueError("invalid workspace name")
    base = "/work/" + directory
    if kind == "scan" and directory in ("inbox", "tools"):
        return ("-c", "import os,json;print(json.dumps(sorted(os.listdir(" + repr(base) + "))))")
    if kind == "read" and directory == "notes":
        return ("-c", "from pathlib import Path;p=Path(" + repr(base + "/" + name) +
                ");print(p.read_text(encoding='utf-8') if p.is_file() else 'null')")
    if kind == "read" and directory in ("inbox", "items"):
        return ("-c", "from pathlib import Path;print(Path(" + repr(base + "/" + name) +
                ").read_text(encoding='utf-8'))")
    if kind == "run" and directory in ("tools", "skills"):
        if action.get("help") is True and directory == "tools":
            return (base + "/" + name, "--help")
        item = action.get("item")
        if not isinstance(item, str) or NAME.fullmatch(item) is None or not item.endswith(".json"):
            raise ValueError("invalid item for PTY program")
        return (base + "/" + name, "/work/items/" + item)
    if kind == "write" and directory in ("notes", "skills", "tools"):
        content = action.get("content")
        if not isinstance(content, str) or len(content.encode()) > 2048:
            raise ValueError("invalid candidate artifact")
        if directory == "notes" and not name.endswith(".json"):
            raise ValueError("note suffix invalid")
        if directory in ("skills", "tools") and not name.endswith(".py"):
            raise ValueError("executable artifact suffix invalid")
        return ("-c", "from pathlib import Path;Path(" + repr(base + "/" + name) +
                ").write_text(" + repr(content) + ",encoding='utf-8')")
    raise ValueError("invalid primitive PTY action")


def execute(workspace: Path, action: dict) -> dict:
    before = workspace_snapshot(workspace)
    result = pty_run(workspace, action_args(action))
    after = workspace_snapshot(workspace)
    changes = [{"path": name, "before": before.get(name), "after": after.get(name)}
               for name in sorted(before.keys() | after.keys()) if before.get(name) != after.get(name)]
    return {**result, "changes": changes}


class Candidate:
    def __init__(self) -> None:
        pty002.verify_isolation()
        self.process, _ = pty002._spawn_sandbox(
            command_args=("/candidate/lifetime_candidate.py",), candidate_path=CANDIDATE,
            candidate_mount_path="/candidate/lifetime_candidate.py")

    def ask(self, state: dict | None, last: dict | None) -> dict:
        assert self.process.stdin is not None and self.process.stdout is not None
        data = compact({"state": state, "last": last}) + b"\n"
        if len(data) > 16384:
            raise ValueError("active observation exceeds fixed byte budget")
        self.process.stdin.write(data)
        self.process.stdin.flush()
        if not select.select([self.process.stdout], [], [], 10)[0]:
            raise TimeoutError("candidate did not answer within 10s")
        raw = self.process.stdout.readline(16385)
        if not raw.endswith(b"\n") or len(raw) > 16384:
            raise RuntimeError("candidate protocol lost")
        result = json.loads(raw)
        if set(result) != {"state", "action"} or not isinstance(result["action"], dict):
            raise ValueError("candidate response invalid")
        if len(compact(result["state"])) > MAX_STATE:
            raise ValueError("candidate exceeded active-state bound")
        return result

    def close(self) -> None:
        if self.process.stdin is not None:
            self.process.stdin.close()
            self.process.stdin = None
        try:
            _, stderr = self.process.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.communicate()
            raise
        if self.process.returncode != 0:
            raise RuntimeError("isolated candidate failed: " + stderr.decode(errors="replace")[:2048])


def _tool(effect: str) -> str:
    # Effect is a private world fact in an executable, never a candidate field.
    return ("import json,sys\nfrom pathlib import Path\n"
            "if len(sys.argv)==2 and sys.argv[1]=='--help':\n"
            " print('Transforms an item in this workspace; observe the resulting item.')\n"
            " raise SystemExit(0)\n"
            "if len(sys.argv)!=2 or not sys.argv[1].startswith('/work/items/'):\n"
            " raise SystemExit(2)\n"
            "path=Path(sys.argv[1]); obj=json.loads(path.read_text())\n"
            "obj['state']=" + repr(effect) + "\n"
            "path.write_text(json.dumps(obj,sort_keys=True)+'\\n')\n"
            "print('item updated')\n")


def create(root: Path) -> dict:
    if root.exists() or root.is_symlink():
        raise ValueError("lifetime root already exists")
    root.mkdir(parents=True, mode=0o700)
    workspace = root / "workspace"
    for name in DIRECTORIES:
        (workspace / name).mkdir(parents=True, exist_ok=False)
    secret = secrets.token_bytes(32)
    names = [sha(secret + str(i).encode())[:12] + ".py" for i in range(3)]
    for name, effect in zip(names[:2], ("spoiled", "tidy"), strict=True):
        (workspace / "tools" / name).write_text(_tool(effect), encoding="utf-8")
    sources = {"candidate.py": CANDIDATE, "supervisor.py": Path(__file__),
               "pty_sandbox.py": Path(pty002.__file__),
               "verifier.py": ROOT / "experiments/lifetime_verify.py",
               "cli.py": ROOT / "experiments/lifetime.py"}
    source_dir = root / "source"
    source_dir.mkdir()
    fingerprints = {}
    for name, path in sources.items():
        content = path.read_bytes()
        (source_dir / name).write_bytes(content)
        fingerprints[name] = sha(content)
    manifest = {"version": 2, "identity": secrets.token_hex(16), "created_utc": timestamp(),
                "secret": secret.hex(), "tool_names": names, "initial_effects": ["spoiled", "tidy", "sealed"],
                "room_program": {"tasks_per_day": 3, "new_affordance_day": 2,
                                 "native_reversal_day": 3, "external_episode_loss_days": [4, 5]},
                "candidate_sha256": fingerprints["candidate.py"],
                "supervisor_sha256": fingerprints["supervisor.py"],
                "pty_sandbox_sha256": fingerprints["pty_sandbox.py"],
                "verifier_sha256": fingerprints["verifier.py"], "cli_sha256": fingerprints["cli.py"],
                "workspace": "workspace", "events": "events.jsonl", "state": "state.json",
                "elapsed_required_seconds": 604800, "max_gap_seconds": 10800,
                "active_state_max_bytes": MAX_STATE,
                "safety_scope": "user-mode isolated PTY; NOT a host/deployment safety proof"}
    atomic(root / "manifest.json", manifest)
    atomic(root / "state.json", {"identity": manifest["identity"], "seq": 0, "session": 0,
                                  "candidate": None, "last": None, "created_days": [],
                                  "last_event_sha256": None})
    return {"identity": manifest["identity"], "manifest_sha256": sha((root / "manifest.json").read_bytes()),
            "preflight": isolated_preflight(workspace)}


def load(root: Path) -> tuple[dict, dict]:
    manifest = json.loads((root / "manifest.json").read_bytes())
    sources = {"candidate.py": (CANDIDATE, "candidate_sha256"),
               "supervisor.py": (Path(__file__), "supervisor_sha256"),
               "pty_sandbox.py": (Path(pty002.__file__), "pty_sandbox_sha256"),
               "verifier.py": (ROOT / "experiments/lifetime_verify.py", "verifier_sha256"),
               "cli.py": (ROOT / "experiments/lifetime.py", "cli_sha256")}
    if manifest["version"] != 2 or any(
        sha(path.read_bytes()) != manifest[field] or
        sha((root / "source" / name).read_bytes()) != manifest[field]
        for name, (path, field) in sources.items()
    ):
        raise RuntimeError("lifetime source changed; do not rewrite an existing run")
    state = json.loads((root / "state.json").read_bytes())
    if state["identity"] != manifest["identity"] or (root / "effect-pending.json").exists() or \
       (root / "room-pending.json").exists():
        raise RuntimeError("identity mismatch or unresolved pending room/physical effect")
    events = root / "events.jsonl"
    if state["seq"] == 0:
        if events.exists() and events.stat().st_size:
            raise RuntimeError("event exists before first candidate step")
    elif not events.exists():
        raise RuntimeError("missing history for persistent individual")
    else:
        with events.open("rb") as stream:
            size = stream.seek(0, os.SEEK_END)
            stream.seek(max(0, size - 1048576))
            tail = stream.read()
        if not tail.endswith(b"\n"):
            raise RuntimeError("incomplete final event")
        last_line = tail.rstrip(b"\n").split(b"\n")[-1]
        last = json.loads(last_line)
        if last["seq"] != state["seq"] or last["identity"] != state["identity"] or \
           sha(compact(last)) != state["last_event_sha256"]:
            raise RuntimeError("event/state continuity lost; do not resume blindly")
    return manifest, state


def create_room_event(root: Path, manifest: dict, state: dict) -> None:
    workspace = root / "workspace"
    created = datetime.fromisoformat(manifest["created_utc"])
    day = int((datetime.now(timezone.utc) - created).total_seconds() // 86400)
    if day in state["created_days"] or state["seq"] == 0:
        return  # first tick observes the genuine t=0 empty room
    target = "tidy" if day in (0, 1, 3, 4) else "sealed"
    planned = [(slot,
                sha(bytes.fromhex(manifest["secret"]) + f"item:{day}:{slot}".encode())[:12] + ".json",
                f"day-{day:03}-{slot}.json") for slot in range(3)]
    atomic(root / "room-pending.json", {"utc": timestamp(), "day": day,
                                         "items": [item for _, item, _ in planned],
                                         "target": target, "identity": manifest["identity"]})
    if day >= 2 and not (workspace / "tools" / manifest["tool_names"][2]).exists():
        (workspace / "tools" / manifest["tool_names"][2]).write_text(_tool("sealed"), encoding="utf-8")
        append(root / "room-events.jsonl", {"utc": timestamp(), "event": "new_tool",
                                                "day": day, "tool": manifest["tool_names"][2]})
    if day == 3:
        changed = []
        for name, effect in zip(manifest["tool_names"][:2], ("tidy", "spoiled"), strict=True):
            path = workspace / "tools" / name
            before = sha(path.read_bytes())
            path.write_text(_tool(effect), encoding="utf-8")
            changed.append({"tool": name, "before": before, "after": sha(path.read_bytes())})
        append(root / "room-events.jsonl", {"utc": timestamp(), "event": "tool_reversal",
                                                "day": day, "changes": changed})
    if day in (4, 5):
        forgotten = "tidy" if day == 4 else "sealed"
        removed = []
        for directory, name in (("notes", forgotten + ".json"), ("skills", forgotten + ".py")):
            path = workspace / directory / name
            if path.exists():
                removed.append({"path": directory + "/" + name, "sha256": sha(path.read_bytes())})
                path.unlink()
        append(root / "room-events.jsonl", {"utc": timestamp(), "event": "external_memory_removed",
                                                "day": day, "target": forgotten, "removed": removed})
    for slot, item, name in planned:
        (workspace / "items" / item).write_bytes(compact({"state": "damaged", "day": day,
                                                           "slot": slot}) + b"\n")
        (workspace / "inbox" / name).write_bytes(compact({"item": item, "target": target,
              "description": "Restore the item's requested state; inspect actual effects."}) + b"\n")
        append(root / "room-events.jsonl", {"utc": timestamp(), "event": "new_item",
                                                "day": day, "slot": slot, "item": item, "target": target})
    state["created_days"].append(day)
    atomic(root / "state.json", state)
    (root / "room-pending.json").unlink()


def archive_finished(root: Path, manifest: dict, seq: int, action: dict) -> None:
    if action.get("kind") != "run" or action.get("help"):
        return
    workspace = root / "workspace"
    for path in sorted((workspace / "inbox").glob("*.json")):
        goal = json.loads(path.read_bytes())
        item_path = workspace / "items" / goal["item"]
        if item_path.exists() and json.loads(item_path.read_bytes()).get("state") == goal["target"]:
            path.unlink()
            append(root / "room-events.jsonl", {"utc": timestamp(), "event": "physical_success",
                   "item": goal["item"], "action": action, "target": goal["target"],
                   "identity": manifest["identity"], "seq": seq})


def tick(root: Path, max_actions: int = MAX_ACTIONS) -> dict:
    with (root / ".tick-lock").open("a+b") as owner:
        fcntl.flock(owner, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return _tick_locked(root, max_actions)


def _tick_locked(root: Path, max_actions: int) -> dict:
    manifest, state = load(root)
    workspace = root / "workspace"
    isolation = isolated_preflight(workspace)
    create_room_event(root, manifest, state)
    state["session"] += 1
    state["session_utc"] = timestamp()
    atomic(root / "state.json", state)
    candidate = Candidate()
    actions = 0
    try:
        while actions < max_actions:
            reply = candidate.ask(state["candidate"], state["last"])
            snapshot, action = reply["state"], reply["action"]
            seq = state["seq"] + 1
            before = workspace_snapshot(workspace)
            if action.get("kind") == "idle":
                result = {"output": "", "exit": 0, "changes": [], "pid": None,
                          "cpu_seconds": 0.0, "elapsed_seconds": 0.0}
            else:
                atomic(root / "effect-pending.json", {"seq": seq, "action": action,
                         "before": before, "utc": timestamp()})
                result = execute(workspace, action)
                archive_finished(root, manifest, seq, action)
            event = {"identity": manifest["identity"], "seq": seq, "session": state["session"],
                     "utc": timestamp(), "action": action, "effect": result,
                     "state": snapshot, "workspace_before": before,
                     "workspace_after": workspace_snapshot(workspace), "isolation": isolation}
            event_hash = sha(compact(event))
            append(root / "events.jsonl", event)
            state.update({"seq": seq, "candidate": snapshot,
                          "last": None if action.get("kind") == "idle" else result,
                          "last_event_sha256": event_hash})
            atomic(root / "state.json", state)
            if action.get("kind") != "idle":
                (root / "effect-pending.json").unlink()
            actions += 1
            if action.get("kind") == "idle":
                break
    finally:
        candidate.close()
    return {"identity": manifest["identity"], "session": state["session"],
            "seq": state["seq"], "actions": actions, "recent": state["candidate"]["recent"],
            "phi": state["candidate"]["phi"], "isolation": isolation}
