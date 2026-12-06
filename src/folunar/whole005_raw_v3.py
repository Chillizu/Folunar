"""WHOLE-005 raw candidate↔PTY broker and isolated terminal launcher."""

from __future__ import annotations

from dataclasses import dataclass, field
import errno
import hashlib
import json
import os
from pathlib import Path
import pty
import random
import resource
import select
import signal
import struct
import subprocess
import time
import tty
from typing import Any

from . import pty002

ROOT = Path(__file__).resolve().parents[2]
CANDIDATE = ROOT / "src/folunar/whole005_candidate.py"
TERMINAL = ROOT / "src/folunar/whole005_terminal.py"
WIRE = ROOT / "src/folunar/pty002_wire.py"

MAX_BRIDGE_PAYLOAD = 4096
MAX_PHI_BYTES = 4096
MAX_SNAPSHOT_FILE = 8192
MAX_SNAPSHOT_TOTAL = 256 * 1024
SESSION_WALL_SECONDS = 120.0


def compact(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def snapshot(workspace: Path) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    total = 0
    for path in sorted(workspace.rglob("*")):
        if path.is_symlink():
            raise RuntimeError("workspace symlink is forbidden")
        if path.is_dir():
            continue
        if not path.is_file():
            raise RuntimeError("non-regular workspace object")
        data = path.read_bytes()
        total += len(data)
        if len(data) > MAX_SNAPSHOT_FILE or total > MAX_SNAPSHOT_TOTAL:
            raise RuntimeError("workspace snapshot cap exceeded")
        result[path.relative_to(workspace).as_posix()] = {
            "sha256": sha(data),
            "size": len(data),
            "content_hex": data.hex(),
        }
    return result


def changes(before: dict, after: dict) -> list[dict[str, Any]]:
    out = []
    for name in sorted(before.keys() | after.keys()):
        b = before.get(name)
        a = after.get(name)
        if b != a:
            out.append({"path": name, "before": b, "after": a})
    return out


def _terminal_limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (512 * 1024**2, 512 * 1024**2))
    resource.setrlimit(resource.RLIMIT_CPU, (120, 120))
    resource.setrlimit(resource.RLIMIT_FSIZE, (64 * 1024, 64 * 1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32, 32))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    if hasattr(os, "sched_getaffinity") and hasattr(os, "sched_setaffinity"):
        available = os.sched_getaffinity(0)
        if available:
            os.sched_setaffinity(0, {min(available)})


def spawn_terminal(workspace: Path) -> tuple[subprocess.Popen[bytes], int]:
    runtime = pty002._runtime_profile()
    seccomp_fd = pty002._new_seccomp_fd()
    bwrap = pty002._which_bwrap()
    mounts = (runtime.executable, runtime.stdlib, *runtime.libraries, runtime.interpreter)
    command = [
        bwrap,
        "--die-with-parent",
        "--unshare-all",
        "--unshare-user",
        "--disable-userns",
        "--assert-userns-disabled",
        "--new-session",
        "--as-pid-1",
        "--cap-drop",
        "ALL",
        "--tmpfs",
        "/",
        "--dir",
        "/work",
        "--dir",
        "/terminal",
        "--dev",
        "/dev",
    ]
    for directory in pty002._mount_parents(mounts):
        command.extend(["--dir", directory])
    command.extend([
        "--bind", str(workspace), "/work",
        "--ro-bind", str(TERMINAL), "/terminal/whole005_terminal.py",
        "--ro-bind", str(runtime.stdlib), str(runtime.stdlib),
        "--ro-bind", str(runtime.executable), str(runtime.executable),
    ])
    for library in runtime.libraries:
        if library not in (runtime.stdlib, runtime.executable):
            command.extend(["--ro-bind", str(library), str(library)])
    interpreter_source = runtime.interpreter.resolve()
    if interpreter_source != runtime.interpreter:
        command.extend(["--ro-bind", str(interpreter_source), str(runtime.interpreter)])
    command.extend([
        "--seccomp", str(seccomp_fd),
        "--chdir", "/work",
        "--clearenv",
        "--setenv", "HOME", "/work",
        "--setenv", "LC_ALL", "C",
        "--",
        str(runtime.executable), "-I", "-S", "-B",
        "/terminal/whole005_terminal.py",
    ])

    master, slave = pty.openpty()
    tty.setraw(slave)
    try:
        process = subprocess.Popen(
            command,
            stdin=slave,
            stdout=slave,
            stderr=slave,
            pass_fds=(seccomp_fd,),
            close_fds=True,
            env={},
            preexec_fn=_terminal_limits,
            start_new_session=True,
        )
    finally:
        os.close(slave)
        os.close(seccomp_fd)
    os.set_blocking(master, False)
    return process, master


def _read_exact(fd: int, size: int, deadline: float) -> bytes:
    parts: list[bytes] = []
    remaining = size
    while remaining:
        wait = deadline - time.monotonic()
        if wait <= 0:
            raise TimeoutError("candidate bridge timed out")
        ready, _, _ = select.select([fd], [], [], wait)
        if not ready:
            raise TimeoutError("candidate bridge timed out")
        chunk = os.read(fd, remaining)
        if not chunk:
            raise EOFError("candidate bridge closed")
        parts.append(chunk)
        remaining -= len(chunk)
    return b"".join(parts)


def _resolve_eof_status(process: subprocess.Popen[bytes], pending_read: object | None) -> int | None:
    """Resolve a bridge EOF without weakening pending-read fail-closed semantics."""
    status = process.poll()
    if status is None and pending_read is None:
        try:
            status = process.wait(timeout=1)
        except subprocess.TimeoutExpired:
            status = None
    return None if status is None else int(status)


def _write_all(fd: int, payload: bytes, deadline: float) -> None:
    view = memoryview(payload)
    while view:
        wait = deadline - time.monotonic()
        if wait <= 0:
            raise TimeoutError("candidate bridge write timed out")
        _, ready, _ = select.select([], [fd], [], wait)
        if not ready:
            raise TimeoutError("candidate bridge write timed out")
        count = os.write(fd, view)
        if count <= 0:
            raise OSError("candidate bridge write failed")
        view = view[count:]


def _terminal_read_until(master: int, marker: bytes, deadline: float) -> bytes:
    data = bytearray()
    while marker not in data:
        if len(data) > 64 * 1024:
            raise RuntimeError("terminal response cap exceeded")
        wait = deadline - time.monotonic()
        if wait <= 0:
            raise TimeoutError("workspace terminal timed out")
        ready, _, _ = select.select([master], [], [], wait)
        if not ready:
            raise TimeoutError("workspace terminal timed out")
        try:
            chunk = os.read(master, 4096)
        except OSError as error:
            if error.errno == errno.EIO:
                break
            raise
        if not chunk:
            break
        data.extend(chunk)
    if marker not in data:
        raise RuntimeError("workspace terminal closed before response marker")
    return bytes(data)


def _parse_exit(raw: bytes) -> int:
    for line in raw.decode("utf-8", errors="replace").splitlines():
        if line.startswith("@@EXIT "):
            return int(line.split(" ", 1)[1])
    raise RuntimeError("terminal response missing exit code")


@dataclass
class SessionResult:
    exit_code: int
    owner_state: dict[str, Any] | None
    bridge_operations: list[dict[str, Any]]
    terminal_commands: list[dict[str, Any]]
    candidate_stderr: str
    probe_decision: dict[str, Any] | None
    candidate_pid: int
    terminal_pid: int
    candidate_failed: bool = False
    fault: str | None = None


@dataclass
class RawSessionBroker:
    candidate: subprocess.Popen[bytes]
    terminal: subprocess.Popen[bytes]
    master: int
    workspace: Path
    rng: random.Random
    probe: bool = False
    bridge_operations: list[dict[str, Any]] = field(default_factory=list)
    terminal_commands: list[dict[str, Any]] = field(default_factory=list)
    owner_state: dict[str, Any] | None = None
    probe_decision: dict[str, Any] | None = None
    _out: bytearray = field(default_factory=bytearray)
    _pending_read: dict[str, Any] | None = None
    _sequence: int = 0
    _probe_run_done: bool = False
    _probe_end_sent: bool = False
    _task_name: str | None = None
    _task_commands: int = 0
    _task_runs: int = 0
    _probe_commands: int = 0
    _owner_expected: int | None = None
    _owner_parts: list[bytes] = field(default_factory=list)

    def _op(self, op: str, payload: bytes, **extra: Any) -> dict[str, Any]:
        self._sequence += 1
        row = {
            "sequence": self._sequence,
            "op": op,
            "payload_hex": payload.hex(),
            "response_payload_hex": None,
            "receipt_status": "not_required",
            **extra,
        }
        self.bridge_operations.append(row)
        return row

    def _checkpoint(self, payload: bytes) -> None:
        if not payload.startswith(b"OWNERSTATE ") or not payload.endswith(b"\n"):
            raise ValueError("invalid owner checkpoint frame")
        try:
            line = payload[:-1].decode("ascii")
        except UnicodeDecodeError as error:
            raise ValueError("owner checkpoint is not ASCII") from error
        parts = line.split(" ")
        if len(parts) == 3 and parts[:2] == ["OWNERSTATE", "BEGIN"]:
            if self._owner_expected is not None:
                raise ValueError("nested owner checkpoint")
            expected = int(parts[2])
            if expected < 0 or expected > MAX_PHI_BYTES:
                raise ValueError("owner phi exceeds bound")
            self._owner_expected = expected
            self._owner_parts = []
            return
        if len(parts) == 4 and parts[:2] == ["OWNERSTATE", "PART"]:
            if self._owner_expected is None or int(parts[2]) != len(self._owner_parts):
                raise ValueError("owner checkpoint part out of order")
            try:
                piece = bytes.fromhex(parts[3])
            except ValueError as error:
                raise ValueError("invalid owner checkpoint hex") from error
            self._owner_parts.append(piece)
            if sum(len(x) for x in self._owner_parts) > self._owner_expected:
                raise ValueError("owner checkpoint exceeds declared length")
            return
        if len(parts) == 3 and parts[:2] == ["OWNERSTATE", "END"]:
            if self._owner_expected is None:
                raise ValueError("owner checkpoint end without begin")
            raw = b"".join(self._owner_parts)
            if len(raw) != self._owner_expected or sha(raw) != parts[2]:
                raise ValueError("owner checkpoint length/hash mismatch")
            state = json.loads(raw)
            if set(state) != {"version", "phi"} or state["version"] != 1 or not isinstance(state["phi"], dict):
                raise ValueError("invalid owner phi")
            self.owner_state = state
            self._owner_expected = None
            self._owner_parts = []
            return
        raise ValueError("unknown owner checkpoint frame")

    def _track_budget(self, command: str) -> None:
        if self.probe:
            self._probe_commands += 1
            if self._probe_commands > 12:
                raise RuntimeError("probe command budget exceeded")
            if command.startswith("RUN "):
                if self._probe_run_done:
                    raise RuntimeError("probe attempted second effectful run")
                self._probe_run_done = True
            if command.startswith("PUT ") or command.startswith("RM "):
                raise RuntimeError("probe persistent write forbidden")
            return

        if command.startswith("CAT INBOX "):
            self._task_name = command.split(" ", 2)[2]
            self._task_commands = 0
            self._task_runs = 0
        if self._task_name is not None:
            self._task_commands += 1
            if self._task_commands > 16:
                raise RuntimeError("main task command budget exceeded")
            if command.startswith("RUN "):
                self._task_runs += 1
                if self._task_runs > 8:
                    raise RuntimeError("main task run budget exceeded")
            if command == f"RM INBOX {self._task_name}":
                self._task_name = None

    def _terminal_command(self, payload: bytes) -> None:
        try:
            command = payload.decode("ascii")
        except UnicodeDecodeError as error:
            raise ValueError("terminal command is not ASCII") from error
        if not command.endswith("\n") or "\n" in command[:-1] or "\r" in command:
            raise ValueError("terminal write must contain exactly one LF record")
        command = command[:-1]
        self._track_budget(command)

        before = snapshot(self.workspace)
        deadline = time.monotonic() + 10.0
        os.write(self.master, payload)
        raw_response = _terminal_read_until(self.master, b"@@END\n", deadline)
        after = snapshot(self.workspace)
        exit_code = _parse_exit(raw_response)
        delta = changes(before, after)

        row = {
            "command": command,
            "command_hex": payload.hex(),
            "response_hex": raw_response.hex(),
            "exit": exit_code,
            "changes": delta,
        }
        self.terminal_commands.append(row)
        self._out.extend(raw_response)

        if self.probe and command.startswith("RUN "):
            self.probe_decision = {
                "command": command,
                "exit": exit_code,
                "changes": delta,
                "workspace_after": after,
            }
        elif (
            self.probe
            and self._probe_run_done
            and command.startswith("CAT ITEM ")
            and not self._probe_end_sent
        ):
            self._out.extend(b"PROBE_END\n")
            self._probe_end_sent = True

    def serve(self) -> SessionResult:
        assert self.candidate.stdin is not None and self.candidate.stdout is not None
        in_fd = self.candidate.stdin.fileno()
        out_fd = self.candidate.stdout.fileno()
        deadline = time.monotonic() + SESSION_WALL_SECONDS

        # Capture terminal preamble before candidate reads it.
        self._out.extend(_terminal_read_until(self.master, b"WHOLE5 1\n", time.monotonic() + 10.0))

        fault = None
        failed = False
        try:
            while True:
                if self.candidate.poll() is not None:
                    break
                header = _read_exact(out_fd, 5, deadline)
                op = header[:1]
                size = struct.unpack(">I", header[1:])[0]
                if size > MAX_BRIDGE_PAYLOAD:
                    raise RuntimeError("bridge payload cap exceeded")
                payload = _read_exact(out_fd, size, deadline)

                if self._pending_read is not None and op != b"K":
                    raise RuntimeError("read receipt required")

                if op == b"K":
                    row = self._op("K", payload, receipt_status="accepted")
                    if self._pending_read is None:
                        raise RuntimeError("unexpected read receipt")
                    row["acknowledges_sequence"] = self._pending_read["sequence"]
                    self._pending_read["receipt_status"] = "acknowledged"
                    self._pending_read = None
                    continue

                row = self._op(op.decode("ascii", errors="replace"), payload)
                if op == b"W":
                    if payload.startswith(b"OWNERSTATE "):
                        if self.probe:
                            raise RuntimeError("probe owner-state write forbidden")
                        self._checkpoint(payload)
                    else:
                        self._terminal_command(payload)
                    response = b"A" + struct.pack(">I", 0)
                elif op == b"R":
                    if len(payload) != 4:
                        raise RuntimeError("invalid read request")
                    requested = struct.unpack(">I", payload)[0]
                    if requested > MAX_BRIDGE_PAYLOAD:
                        raise RuntimeError("read request too large")
                    cap = self.rng.randint(1, 31)
                    count = min(requested, cap, len(self._out))
                    data = bytes(self._out[:count])
                    del self._out[:count]
                    response = b"D" + struct.pack(">I", len(data)) + data
                    row["requested"] = requested
                    row["response_payload_hex"] = data.hex()
                    row["receipt_status"] = "pending"
                    self._pending_read = row
                elif op == b"V":
                    if payload:
                        raise RuntimeError("invalid wait")
                    time.sleep(0.001)
                    response = b"A" + struct.pack(">I", 0)
                elif op == b"S":
                    if payload:
                        raise RuntimeError("invalid status")
                    status = self.terminal.poll()
                    code = -1 if status is None else int(status)
                    response = b"S" + struct.pack(">I", 4) + struct.pack(">i", code)
                else:
                    raise RuntimeError("invalid bridge operation")

                row["response_payload_hex"] = response[5:].hex() if op != b"R" else row["response_payload_hex"]
                _write_all(in_fd, response, deadline)

            exit_code = int(self.candidate.wait(timeout=3))
        except EOFError as error:
            # A worker that has already exited 0 after its final acknowledged
            # write is a clean protocol close, not a transport failure. Probe
            # workers also exit immediately after the broker emits PROBE_END.
            status = _resolve_eof_status(self.candidate, self._pending_read)
            if status is not None and self._pending_read is None:
                exit_code = status
                failed = exit_code != 0
                fault = None if exit_code == 0 else f"candidate exited {exit_code}"
            else:
                fault = f"EOFError: {error}"
                failed = True
                try:
                    self.candidate.kill()
                except ProcessLookupError:
                    pass
                try:
                    exit_code = int(self.candidate.wait(timeout=3))
                except Exception:
                    exit_code = -999
        except (OSError, TimeoutError, RuntimeError, ValueError) as error:
            fault = f"{type(error).__name__}: {error}"
            failed = True
            try:
                self.candidate.kill()
            except ProcessLookupError:
                pass
            try:
                exit_code = int(self.candidate.wait(timeout=3))
            except Exception:
                exit_code = -999
        finally:
            try:
                if self.terminal.poll() is None:
                    os.killpg(self.terminal.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            try:
                self.terminal.wait(timeout=3)
            except Exception:
                pass
            try:
                os.close(self.master)
            except OSError:
                pass

        stderr = b""
        if self.candidate.stderr is not None:
            try:
                stderr = self.candidate.stderr.read(64 * 1024)
            except Exception:
                pass
        for stream in (self.candidate.stdin, self.candidate.stdout, self.candidate.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
        return SessionResult(
            exit_code=exit_code,
            owner_state=self.owner_state,
            bridge_operations=self.bridge_operations,
            terminal_commands=self.terminal_commands,
            candidate_stderr=stderr.decode("utf-8", errors="replace"),
            probe_decision=self.probe_decision,
            candidate_pid=int(self.candidate.pid),
            terminal_pid=int(self.terminal.pid),
            candidate_failed=failed or exit_code != 0,
            fault=fault,
        )


def run_session(
    workspace: Path,
    checkpoint_path: Path,
    *,
    raw_seed: int,
    probe: bool = False,
) -> SessionResult:
    candidate, _ = pty002._spawn_sandbox(
        command_args=("/candidate/whole005_candidate.py",),
        candidate_path=CANDIDATE,
        bridge_path=WIRE,
        checkpoint_path=checkpoint_path,
        candidate_mount_path="/candidate/whole005_candidate.py",
    )
    terminal, master = spawn_terminal(workspace)
    broker = RawSessionBroker(
        candidate=candidate,
        terminal=terminal,
        master=master,
        workspace=workspace,
        rng=random.Random(raw_seed),
        probe=probe,
    )
    return broker.serve()
