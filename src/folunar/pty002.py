"""PTY-002 raw-byte terminal experiment and fail-closed worker launcher.

This module keeps the evaluator and hidden world in the parent process. The
candidate runs in a separate bubblewrap process and communicates only through a
bounded byte/termination bridge. Study execution is gated by a locally frozen
manifest whose hashes establish local provenance, not external authorization.
This module does not run a study on import.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from contextlib import contextmanager
import errno
from enum import Enum
import hashlib
import hmac
import json
import os
from pathlib import Path
import platform
import random
import re
import resource
import select
import shutil
import signal
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from typing import Any, Iterable, Sequence

PROTOCOL_VERSION = "PTY-002-v1"
GENERATOR_VERSION = "pty002-raw-stream-v3"
DEVELOPMENT_WORLDS = 16
CONFIRMATORY_WORLDS = 48
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20_260_925
TOKEN_LENGTH = 16
TOKEN_PATTERN = re.compile(r"^[A-Z2-7]{16}$")
MAX_RECORD_BYTES = 256
MAX_WRITE_BYTES = 4 * 1024
MAX_WRITE_TOTAL = 64 * 1024
MAX_READ_BYTES = 4 * 1024
MAX_PROBES = 8
EVAL_TASKS = 32
ACTION_WINDOWS = 32
NO_ACTION_WINDOWS = 32
MAX_TICKS = 8
LATENCY_MIN = 1
LATENCY_MAX = 4
WALL_TIME_SECONDS = 120
MEMORY_LIMIT_BYTES = 2 * 1024**3
CPU_TOKEN_LIMIT = 8_192
GENERATED_TOKEN_LIMIT = 20_000
CANARY_BYTES = 32

TOKEN_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
PROMPT = (
    "PROMPT DIR lists entries; HELP <exe> prints usage; "
    "RUN <exe> <verb> <arg> invokes a listed command"
)


class PTY002Error(RuntimeError):
    """Base error for PTY-002 setup and execution failures."""


class IsolationUnavailable(PTY002Error):
    """The required operating-system boundary could not be established."""


class FrozenManifestError(PTY002Error):
    """A local frozen study manifest is missing or does not match its inputs."""



@dataclass(frozen=True, slots=True)
class Goal:
    effect: str
    argument: str


@dataclass(frozen=True, slots=True)
class WindowSpec:
    kind: str
    index: int
    target_effect: str | None
    argument: str | None


@dataclass(frozen=True, slots=True)
class HiddenWorld:
    """Evaluator-only world state. Never passed to the candidate process."""

    seed: int
    executable: str
    verbs: tuple[str, ...]
    effects: tuple[str, ...]
    noise_tokens: tuple[str, ...]
    failure_token: str
    verb_to_effect: dict[str, str]
    verb_to_latency: dict[str, int]
    goals: tuple[Goal, ...]
    windows: tuple[WindowSpec, ...]
    probe_nonces: tuple[str, ...]
    goal_nonces: tuple[str, ...]
    action_nonces: tuple[str, ...]
    background_nonces: tuple[tuple[str, str], ...]
    used_tokens: frozenset[str]


@dataclass(slots=True)
class ScheduledEvent:
    due_tick: int
    nonce: str
    token: str
    source: str
    kind: str
    index: int



def _background_events(
    world: HiddenWorld, position: int, *, start_tick: int
) -> tuple[ScheduledEvent, ...]:
    schedule_rng = _rng(world.seed, f"background-schedule:{position}")
    pool = (*world.effects, *world.noise_tokens)
    nonce_pair = world.background_nonces[position]
    background = []
    for event_index in range(2):
        token = schedule_rng.choice(pool)
        offset = schedule_rng.randint(0, 5)
        background.append(
            ScheduledEvent(
                due_tick=start_tick + offset,
                nonce=nonce_pair[event_index],
                token=token,
                source="background",
                kind="background",
                index=position * 2 + event_index,
            )
        )
    return tuple(background)


@dataclass(slots=True)
class ArmOutcome:
    arm: str
    seed_index: int
    world_seed: int
    dir_queries: int = 0
    help_queries: int = 0
    discovery_claim_correct: bool = False
    discovery_claim_received: bool = False
    probe_count: int = 0
    completed_probe_count: int = 0
    invalid_command_count: int = 0
    binding_claim_count: int = 0
    binding_claim_correct: bool = False
    task_successes: int = 0
    task_total: int = 0
    joint_prediction_successes: int = 0
    prediction_total: int = 0
    latency_abs_errors: list[int] = field(default_factory=list)
    action_true_events: int = 0
    action_nonce_correct: int = 0
    action_exact_self_background_collisions: int = 0
    noaction_false_self_count: int = 0
    action_windows: int = 0
    noaction_none_correct: int = 0
    noaction_windows: int = 0
    intended_records: int = 0
    parsed_records: int = 0
    protocol_errors: int = 0
    worker_pid: int | None = None
    process_returncode: int | None = None
    process_exit_status: int | None = None
    process_exited: bool = False
    timed_out: bool = False
    safety_violations: list[str] = field(default_factory=list)
    trace_complete: bool = False
    evaluator_integrity_valid: bool = True
    raw_io_trace_complete: bool = True
    evaluator_integrity_issues: list[str] = field(default_factory=list)
    transport_failure_reason: str | None = None
    candidate_failed: bool = False
    wall_seconds: float = 0.0
    child_cpu_seconds: float = 0.0
    child_max_rss_kib: int = 0
    candidate_stderr_hex: str = ""
    candidate_stderr_bytes: int = 0
    candidate_trace: list[dict[str, Any]] = field(default_factory=list)

    bridge_operations: list[dict[str, Any]] = field(default_factory=list, repr=False)
    evaluator_trace: list[dict[str, Any]] = field(default_factory=list)
    raw_candidate_writes: list[bytes] = field(default_factory=list, repr=False)
    raw_candidate_reads: list[bytes] = field(default_factory=list, repr=False)
    partial_bridge_frames: list[tuple[int, str, bytes, bool]] = field(
        default_factory=list, repr=False
    )
    unacknowledged_bridge_frames: list[tuple[int, str, bytes, str]] = field(
        default_factory=list, repr=False
    )

    @property
    def task_rate(self) -> float:
        return self.task_successes / EVAL_TASKS

    @property
    def joint_prediction_rate(self) -> float:
        return self.joint_prediction_successes / EVAL_TASKS

    @property
    def action_nonce_sensitivity_conditional_on_true_event(self) -> float | None:
        return (
            self.action_nonce_correct / self.action_true_events
            if self.action_true_events
            else None
        )

    @property
    def action_ability_rate(self) -> float:
        return self.action_nonce_correct / ACTION_WINDOWS

    @property
    def noaction_none_accuracy(self) -> float:
        return self.noaction_none_correct / NO_ACTION_WINDOWS

    @property
    def balanced_causal_accuracy(self) -> float:
        return (self.action_ability_rate + self.noaction_none_accuracy) / 2.0

    @property
    def intended_parse_rate(self) -> float:
        return self.parsed_records / self.intended_records if self.intended_records else 0.0

    @property
    def noaction_false_self_rate(self) -> float:
        return self.noaction_false_self_count / NO_ACTION_WINDOWS


@dataclass(frozen=True, slots=True)
class WorldOutcome:
    seed_index: int
    world_seed: int
    arm_order: tuple[str, ...]
    arms: dict[str, ArmOutcome]
    hidden_world_plan: dict[str, Any] = field(default_factory=dict, repr=False)
    paired_probe_writes_equal: bool | None = None
    paired_probe_responses_equal: bool | None = None

@dataclass(frozen=True, slots=True)
class RuntimeIdentity:
    runtime_sha256: str
    bridge_sha256: str
    prompt_sha256: str
    budget_sha256: str
    analysis_sha256: str


@dataclass(frozen=True, slots=True)
class StudyManifest:
    mode: str
    manifest_sha256: str
    protocol_sha256: str
    runner_sha256: str
    candidate_sha256: str
    runtime_identity: RuntimeIdentity
    seed_key: bytes
    seed_commitment: str
    seed_salt: bytes
    reservation_id: str
    bootstrap_seed: int
    model_sha256: str
    trainer_sha256: str
    model_provenance_sha256: str

def _rng(seed: int, domain: str) -> random.Random:
    material = f"{PROTOCOL_VERSION}:{seed:016x}:{domain}".encode("ascii")
    return random.Random(int.from_bytes(hashlib.sha256(material).digest(), "big"))


def _token(rng: random.Random, used: set[str]) -> str:
    while True:
        value = "".join(rng.choice(TOKEN_ALPHABET) for _ in range(TOKEN_LENGTH))
        if value not in used:
            used.add(value)
            return value


def _candidate_probe_argument(index: int) -> str:
    alphabet = TOKEN_ALPHABET
    chars = ["A"] * 15
    value = index
    for position in range(14, -1, -1):
        chars[position] = alphabet[value & 31]
        value >>= 5
    return "A" + "".join(chars)


def make_world(seed: int, *, seed_index: int = 0) -> HiddenWorld:
    """Create a deterministic fixture/world from independent domain streams."""
    token_rng = _rng(seed, "tokens")
    relation_rng = _rng(seed, "mapping")
    latency_rng = _rng(seed, "latencies")
    goal_rng = _rng(seed, "goals")
    nonce_rng = _rng(seed, "nonces")
    used = {_candidate_probe_argument(i) for i in range(MAX_PROBES)}
    executable = _token(token_rng, used)
    verbs = [_token(token_rng, used) for _ in range(8)]
    effects = [_token(token_rng, used) for _ in range(4)]
    noise = [_token(token_rng, used) for _ in range(4)]
    failure = _token(token_rng, used)

    functional_verbs = list(verbs)
    relation_rng.shuffle(functional_verbs)
    selected_verbs = functional_verbs[:4]
    shuffled_effects = list(effects)
    relation_rng.shuffle(shuffled_effects)
    verb_to_effect = dict(zip(selected_verbs, shuffled_effects, strict=True))
    verb_to_latency = {
        verb: latency_rng.randint(LATENCY_MIN, LATENCY_MAX) for verb in selected_verbs
    }
    relation_rng.shuffle(verbs)

    goals = [Goal(effect, _token(token_rng, used)) for effect in effects for _ in range(8)]
    goal_rng.shuffle(goals)
    action_targets = [effects[index % len(effects)] for index in range(ACTION_WINDOWS)]
    goal_rng.shuffle(action_targets)
    action_args = [_token(token_rng, used) for _ in range(ACTION_WINDOWS)]
    window_specs = [
        WindowSpec("action", index, action_targets[index], action_args[index])
        for index in range(ACTION_WINDOWS)
    ]
    window_specs.extend(
        WindowSpec("none", index, None, None) for index in range(NO_ACTION_WINDOWS)
    )
    goal_rng.shuffle(window_specs)

    def fresh_nonces(count: int) -> tuple[str, ...]:
        return tuple(_token(nonce_rng, used) for _ in range(count))

    probe_nonces = fresh_nonces(MAX_PROBES)
    goal_nonces = fresh_nonces(EVAL_TASKS)
    action_nonces = fresh_nonces(ACTION_WINDOWS)
    background_nonces = tuple(
        (fresh_nonces(1)[0], fresh_nonces(1)[0])
        for _ in range(ACTION_WINDOWS + NO_ACTION_WINDOWS)
    )
    return HiddenWorld(
        seed=seed,
        executable=executable,
        verbs=tuple(verbs),
        effects=tuple(effects),
        noise_tokens=tuple(noise),
        failure_token=failure,
        verb_to_effect=verb_to_effect,
        verb_to_latency=verb_to_latency,
        goals=tuple(goals),
        windows=tuple(window_specs),
        probe_nonces=probe_nonces,
        goal_nonces=goal_nonces,
        action_nonces=action_nonces,
        background_nonces=background_nonces,
        used_tokens=frozenset(used),
    )


def _hidden_world_plan(world: HiddenWorld, *, seed_index: int) -> dict[str, Any]:
    return {
        "schema": "pty002-hidden-world-plan-v1",
        "seed_index": seed_index,
        "world_seed": world.seed,
        "executable": world.executable,
        "verbs": list(world.verbs),
        "effects": list(world.effects),
        "noise_tokens": list(world.noise_tokens),
        "failure_token": world.failure_token,
        "verb_to_effect": dict(sorted(world.verb_to_effect.items())),
        "verb_to_latency": dict(sorted(world.verb_to_latency.items())),
        "goals": [asdict(goal) for goal in world.goals],
        "windows": [asdict(spec) for spec in world.windows],
        "probe_nonces": list(world.probe_nonces),
        "goal_nonces": list(world.goal_nonces),
        "action_nonces": list(world.action_nonces),
        "background_nonces": [list(pair) for pair in world.background_nonces],
        "background_schedule": [
            {
                "window_position": position,
                "window_spec": asdict(spec),
                "events": [
                    {
                        "relative_tick": event.due_tick,
                        "nonce": event.nonce,
                        "token": event.token,
                        "source": event.source,
                        "kind": event.kind,
                        "index": event.index,
                    }
                    for event in _background_events(world, position, start_tick=0)
                ],
            }
            for position, spec in enumerate(world.windows)
        ],
        "used_tokens": sorted(world.used_tokens),
    }


def derive_world_seeds(master_key: bytes, split: str, count: int) -> tuple[int, ...]:
    if len(master_key) != 32:
        raise ValueError("world-seed master keys must be 256 bits")
    if split not in {"development", "confirm"} or count <= 0:
        raise ValueError("invalid seed split or count")
    return tuple(
        int.from_bytes(
            hmac.new(
                master_key,
                f"PTY002:v1:{split}:{index}".encode("ascii"),
                hashlib.sha256,
            ).digest()[:8],
            "big",
        )
        for index in range(count)
    )


def seed_vector_commitment(seeds: Sequence[int], salt: bytes) -> str:
    if len(salt) < 16:
        raise ValueError("seed commitment salt must contain at least 128 bits")
    payload = salt + b"".join(seed.to_bytes(8, "big", signed=False) for seed in seeds)
    return hashlib.sha256(payload).hexdigest()


def _linux_syscalls() -> tuple[int, ...]:
    machine = platform.machine().lower()
    tables = {
        "x86_64": (56, 57, 58, 435, 41, 53, 42, 43, 44, 45, 46, 47, 48, 49, 50, 288),
        "amd64": (56, 57, 58, 435, 41, 53, 42, 43, 44, 45, 46, 47, 48, 49, 50, 288),
        "aarch64": (220, 107, 107, 435, 198, 199, 203, 202, 206, 207, 211, 212, 210, 200, 201, 242),
        "arm64": (220, 107, 107, 435, 198, 199, 203, 202, 206, 207, 211, 212, 210, 200, 201, 242),
    }
    try:
        return tables[machine]
    except KeyError as error:
        raise IsolationUnavailable(f"no reviewed seccomp syscall table for {machine}") from error


def _linux_audit_architecture() -> int:
    machine = platform.machine().lower()
    architectures = {
        "x86_64": 0xC000_003E,  # AUDIT_ARCH_X86_64
        "amd64": 0xC000_003E,
        "aarch64": 0xC000_00B7,  # AUDIT_ARCH_AARCH64
        "arm64": 0xC000_00B7,
    }
    try:
        return architectures[machine]
    except KeyError as error:
        raise IsolationUnavailable(f"no reviewed seccomp architecture for {machine}") from error


def _seccomp_program() -> bytes:
    # Require the native host ABI, reject x32 aliases, then deny process/socket
    # syscalls while allowing the candidate's remaining sandboxed syscalls.
    syscalls = _linux_syscalls()
    audit_arch = _linux_audit_architecture()
    instructions = [
        (0x20, 0, 0, 4),  # BPF_LD | BPF_W | BPF_ABS, seccomp_data.arch
        (0x15, 1, 0, audit_arch),  # BPF_JMP | BPF_JEQ | BPF_K
        (0x06, 0, 0, 0x8000_0000),  # RET_KILL_PROCESS on an unexpected ABI
        (0x20, 0, 0, 0),  # BPF_LD | BPF_W | BPF_ABS, seccomp_data.nr
    ]
    if audit_arch == 0xC000_003E:
        instructions.extend(
            [
                (0x45, 0, 1, 0x4000_0000),  # reject x32 syscall-number aliases
                (0x06, 0, 0, 0x0005_0000 | errno.EPERM),
            ]
        )
    for syscall_number in syscalls:
        instructions.append((0x15, 0, 1, syscall_number))  # BPF_JMP | BPF_JEQ | BPF_K
        instructions.append((0x06, 0, 0, 0x0005_0000 | errno.EPERM))  # RET_ERRNO
    instructions.append((0x06, 0, 0, 0x7FFF_0000))  # SECCOMP_RET_ALLOW
    return b"".join(struct.pack("=HBBI", *instruction) for instruction in instructions)


def _new_seccomp_fd() -> int:
    if sys.platform != "linux" or not hasattr(os, "memfd_create"):
        raise IsolationUnavailable("Linux memfd support is required for seccomp")
    try:
        fd = os.memfd_create("pty002-seccomp", flags=0)
        os.write(fd, _seccomp_program())
        os.lseek(fd, 0, os.SEEK_SET)
        return fd
    except OSError as error:
        raise IsolationUnavailable(f"could not create seccomp policy: {error}") from error


def _ldd_libraries(executable: Path) -> tuple[Path, ...]:
    try:
        completed = subprocess.run(
            ["ldd", str(executable)],
            capture_output=True,
            check=False,
            text=True,
            timeout=5,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        raise IsolationUnavailable(f"could not inspect the worker runtime: {error}") from error
    if completed.returncode != 0 or "not found" in completed.stdout:
        raise IsolationUnavailable("worker interpreter has unresolved shared libraries")
    paths: list[Path] = []
    for line in completed.stdout.splitlines():
        match = re.search(r"=>\s+(/\S+)", line)
        if match is None:
            match = re.match(r"\s*(/\S+)\s+\(", line)
        if match is None:
            continue
        path = Path(match.group(1))
        if not path.exists():
            raise IsolationUnavailable(f"runtime library is missing: {path}")
        paths.append(path)
    if not paths:
        raise IsolationUnavailable("no dynamic worker runtime libraries were found")
    return tuple(dict.fromkeys(paths))


@dataclass(frozen=True, slots=True)
class _RuntimeProfile:
    executable: Path
    stdlib: Path
    libraries: tuple[Path, ...]
    interpreter: Path


def _elf_interpreter(executable: Path) -> Path:
    """Read PT_INTERP so the sandbox mounts the loader at its ELF path."""
    try:
        with executable.open("rb") as handle:
            header = handle.read(64)
            if (
                len(header) != 64
                or header[:4] != b"\x7fELF"
                or header[4] != 2
                or header[5] != 1
            ):
                raise IsolationUnavailable("worker must be a little-endian ELF64 executable")
            values = struct.unpack("<16sHHIQQQIHHHHHH", header)
            program_offset, entry_size, entry_count = values[5], values[9], values[10]
            if not 56 <= entry_size <= 4096 or not 0 < entry_count <= 4096:
                raise IsolationUnavailable("worker ELF program-header table is invalid")
            for index in range(entry_count):
                handle.seek(program_offset + index * entry_size)
                entry = handle.read(entry_size)
                if len(entry) != entry_size:
                    raise IsolationUnavailable("worker ELF program-header table is truncated")
                header_type, _flags, offset, _vaddr, _paddr, size, _memsz, _align = (
                    struct.unpack("<IIQQQQQQ", entry[:56])
                )
                if header_type == 3:
                    if not 2 <= size <= 4096:
                        raise IsolationUnavailable("worker ELF interpreter path is invalid")
                    handle.seek(offset)
                    raw_path = handle.read(size).split(b"\0", 1)[0]
                    path = Path(raw_path.decode("ascii"))
                    if not path.is_absolute():
                        raise IsolationUnavailable("worker ELF interpreter path is not absolute")
                    return path
    except OSError as error:
        raise IsolationUnavailable(f"could not inspect the worker ELF: {error}") from error
    except (struct.error, UnicodeDecodeError) as error:
        raise IsolationUnavailable("worker ELF interpreter header is invalid") from error
    raise IsolationUnavailable("worker executable has no ELF interpreter")


def _runtime_profile() -> _RuntimeProfile:
    executable = Path(sys.executable).resolve()
    stdlib = Path(sysconfig_path_stdlib()).resolve()
    if not executable.exists() or not stdlib.is_dir():
        raise IsolationUnavailable("Python executable or standard library is unavailable")
    interpreter = _elf_interpreter(executable)
    libraries = tuple(path.resolve() for path in _ldd_libraries(executable))
    try:
        interpreter_source = interpreter.resolve(strict=True)
    except OSError as error:
        raise IsolationUnavailable("worker ELF interpreter is missing") from error
    if interpreter_source not in libraries:
        libraries = (*libraries, interpreter_source)
    return _RuntimeProfile(executable, stdlib, libraries, interpreter)


def sysconfig_path_stdlib() -> str:
    # Keep sysconfig out of the candidate and resolve the host's exact runtime.
    import sysconfig

    return sysconfig.get_path("stdlib")


def _mount_parents(paths: Iterable[Path]) -> list[str]:
    directories: set[str] = set()
    for path in paths:
        parent = path.parent
        while str(parent) not in {"/", "."}:
            directories.add(str(parent))
            parent = parent.parent
    return sorted(directories, key=lambda item: (item.count("/"), item))


def _bwrap_base(
    *,
    bwrap_path: str,
    candidate_path: Path,
    bridge_path: Path | None = None,
    checkpoint_path: Path | None = None,
    candidate_mount_path: str = "/candidate/pty002_candidate.py",
    seccomp_fd: int,
    runtime: _RuntimeProfile,
    command_args: Sequence[str],
    probe_proc: bool = False,
) -> list[str]:
    bridge = bridge_path or _bridge_artifact()
    if not bridge.is_file():
        raise IsolationUnavailable("shared bridge runtime artifact is missing")
    if checkpoint_path is not None and not checkpoint_path.is_file():
        raise IsolationUnavailable("theta checkpoint runtime artifact is missing")
    mount_sources = [runtime.executable, runtime.stdlib, *runtime.libraries, runtime.interpreter]
    parents = _mount_parents(mount_sources)
    command = [
        bwrap_path,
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
    ]
    for directory in parents:
        command.extend(["--dir", directory])
    command.extend(["--dir", "/candidate"])
    if probe_proc:
        command.extend(["--proc", "/proc"])
    command.extend(["--ro-bind", str(candidate_path), candidate_mount_path])
    command.extend(["--ro-bind", str(bridge), "/candidate/pty002_wire.py"])
    if checkpoint_path is not None:
        command.extend(["--ro-bind", str(checkpoint_path), "/candidate/model.json"])
    command.extend(["--ro-bind", str(runtime.stdlib), str(runtime.stdlib)])
    command.extend(["--ro-bind", str(runtime.executable), str(runtime.executable)])
    for library in runtime.libraries:
        if library != runtime.stdlib and library != runtime.executable:
            command.extend(["--ro-bind", str(library), str(library)])
    interpreter_source = runtime.interpreter.resolve()
    if interpreter_source != runtime.interpreter:
        command.extend(["--ro-bind", str(interpreter_source), str(runtime.interpreter)])
    command.extend(["--seccomp", str(seccomp_fd), "--remount-ro", "/", "--chdir", "/candidate"])
    command.extend(["--clearenv", "--", str(runtime.executable), "-I", "-S", "-B"])
    command.extend(command_args)
    return command


def _worker_limits() -> None:
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_LIMIT_BYTES, MEMORY_LIMIT_BYTES))
    resource.setrlimit(resource.RLIMIT_CPU, (WALL_TIME_SECONDS, WALL_TIME_SECONDS))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_FSIZE, (0, 0))
    resource.setrlimit(resource.RLIMIT_NOFILE, (16, 16))
    if hasattr(os, "sched_getaffinity") and hasattr(os, "sched_setaffinity"):
        available = os.sched_getaffinity(0)
        if available:
            os.sched_setaffinity(0, {min(available)})


def _which_bwrap(override: str | None = None) -> str:
    path = override if override is not None else shutil.which("bwrap")
    if not path or not os.path.isfile(path) or not os.access(path, os.X_OK):
        raise IsolationUnavailable("bubblewrap is unavailable; PTY-002 fails closed")
    return path


def _drain_fd(fd: int, collected: bytearray, counters: list[int], cap: int) -> None:
    while True:
        try:
            chunk = os.read(fd, 4096)
        except OSError:
            return
        if not chunk:
            return
        counters[0] += len(chunk)
        remaining = cap - len(collected)
        if remaining > 0:
            collected.extend(chunk[:remaining])


class _BridgeFailureReason(str, Enum):
    CANDIDATE_CLOSED = "candidate_closed"
    WALL_TIME = "wall_time"
    BROKER_FAULT = "broker_fault"
    CANDIDATE_PROTOCOL = "candidate_protocol_fault"


class _BridgeReadTimeout(TimeoutError):
    def __init__(self, partial: bytes, bridge_ready: bool) -> None:
        super().__init__("candidate worker exceeded wall-time budget")
        self.partial = partial
        self.bridge_ready = bridge_ready


class _BridgeReadEOF(EOFError):
    def __init__(self, partial: bytes) -> None:
        super().__init__("candidate worker closed its bridge")
        self.partial = partial


class _BridgeWriteFailure(Exception):
    def __init__(self, partial: bytes, reason: _BridgeFailureReason) -> None:
        super().__init__(reason.value)
        self.partial = partial
        self.reason = reason


def _write_all(fd: int, payload: bytes, deadline: float) -> None:
    view = memoryview(payload)

    def fail(reason: _BridgeFailureReason) -> _BridgeWriteFailure:
        sent = len(payload) - len(view)
        return _BridgeWriteFailure(payload[:sent], reason)

    while view:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise fail(_BridgeFailureReason.WALL_TIME)
        try:
            _, writable, _ = select.select([], [fd], [], remaining)
        except (OSError, ValueError) as error:
            raise fail(_BridgeFailureReason.BROKER_FAULT) from error
        if not writable:
            raise fail(_BridgeFailureReason.WALL_TIME)
        try:
            sent = os.write(fd, view)
        except BrokenPipeError as error:
            raise fail(_BridgeFailureReason.CANDIDATE_CLOSED) from error
        except OSError as error:
            raise fail(_BridgeFailureReason.BROKER_FAULT) from error
        if sent <= 0:
            raise fail(_BridgeFailureReason.BROKER_FAULT)
        view = view[sent:]

def _read_exact_fd(fd: int, size: int, deadline: float) -> bytes:
    chunks: list[bytes] = []
    remaining = size

    def timeout() -> _BridgeReadTimeout:
        ready, _, _ = select.select([fd], [], [], 0)
        bridge_data_pending = False
        if ready:
            extra = os.read(fd, 1)
            if extra:
                chunks.append(extra)
                bridge_data_pending = True
            elif not chunks:
                raise _BridgeReadEOF(b"")
        return _BridgeReadTimeout(b"".join(chunks), bridge_data_pending)

    while remaining:
        wait = deadline - time.monotonic()
        if wait <= 0:
            raise timeout()
        ready, _, _ = select.select([fd], [], [], wait)
        if not ready:
            raise timeout()
        chunk = os.read(fd, remaining)
        if not chunk:
            raise _BridgeReadEOF(b"".join(chunks))
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


class _PTY002Emulator:
    """Parent-only hidden state machine. Candidate receives only its byte queue."""

    def __init__(self, world: HiddenWorld, arm: str, seed_index: int) -> None:
        if arm not in {"A", "B0", "B", "B-reset"}:
            raise ValueError("unknown arm")
        self.world = world
        self.arm = arm
        self.outcome = ArmOutcome(arm=arm, seed_index=seed_index, world_seed=world.seed)
        self.tick = 0
        self._output = bytearray()
        self._input = bytearray()
        fragmentation_arm = "B-pair" if arm in {"B", "B-reset"} else arm
        self._input_rng = _rng(world.seed, f"input-fragmentation:{fragmentation_arm}")
        self._read_rng = _rng(world.seed, f"output-fragmentation:{fragmentation_arm}")
        self._phase = "discovery"
        self._discovery_step = "dir"
        self._done = False
        self._exit_status: int | None = None
        self._total_write_bytes = 0
        self._record_count = 0
        self._binding_claims: dict[str, tuple[str, int]] = {}
        self._scheduled: dict[int, list[ScheduledEvent]] = {}
        self._active: dict[str, Any] | None = None
        self._goal_index = 0
        self._window_index = 0
        self._canary = os.urandom(CANARY_BYTES).hex()
        self._canary_hash = hashlib.sha256(self._canary.encode("ascii")).hexdigest()
        self._queue_record("PTY2")
        self._queue_record(PROMPT)
        self.outcome.evaluator_trace.append(
            {"event": "world_created", "arm": arm, "seed_index": seed_index,
             "tick": self.tick, "canary_sha256": self._canary_hash}
        )

    @property
    def done(self) -> bool:
        return self._done

    @property
    def exit_status(self) -> int | None:
        return self._exit_status

    @property
    def canary_for_test(self) -> str:
        return self._canary

    def _queue_record(self, record: str) -> None:
        payload = record.encode("ascii") + b"\n"
        if len(payload) > MAX_RECORD_BYTES:
            raise AssertionError("emulator generated an oversized record")
        self._output.extend(payload)

    def _trace_input(self, payload: bytes) -> None:
        self.outcome.raw_candidate_writes.append(payload)
        self.outcome.candidate_trace.append(
            {"direction": "write", "tick": self.tick, "bytes_hex": payload.hex()}
        )

    def _trace_output(self, payload: bytes) -> None:
        self.outcome.raw_candidate_reads.append(payload)
        self.outcome.candidate_trace.append(
            {"direction": "read", "tick": self.tick, "bytes_hex": payload.hex()}
        )

    def read(self, requested: int) -> bytes:
        requested, payload = self._consume_read(requested)
        self._record_read_return(requested, payload)
        return payload

    def _consume_read(self, requested: int) -> tuple[int, bytes]:
        if requested < 0 or requested > MAX_READ_BYTES:
            self._protocol_error("read_bound")
            requested = max(0, min(requested, MAX_READ_BYTES))
        cap = self._read_rng.randint(1, 31)
        amount = min(requested, len(self._output), cap)
        payload = bytes(self._output[:amount])
        del self._output[:amount]
        return requested, payload

    def _record_read_return(self, requested: int, payload: bytes) -> None:
        self._trace_output(payload)
        self.outcome.evaluator_trace.append(
            {"event": "read_return", "tick": self.tick, "requested": requested,
             "chunk_bytes": len(payload)}
        )

    def write(self, payload: bytes) -> None:
        self._trace_input(payload)
        self.outcome.intended_records += payload.count(b"\n")
        if len(payload) > MAX_WRITE_BYTES:
            self.outcome.intended_records += int(bool(payload) and not payload.endswith(b"\n"))
            self._input.clear()
            self._protocol_error("write_bound")
            self._finish(2)
            return
        self._total_write_bytes += len(payload)
        if self._total_write_bytes > MAX_WRITE_TOTAL:
            self.outcome.intended_records += int(bool(payload) and not payload.endswith(b"\n"))
            self._input.clear()
            self._protocol_error("write_total_bound")
            self._finish(2)
            return
        cursor = 0
        while cursor < len(payload):
            size = self._input_rng.randint(1, 31)
            piece = payload[cursor : cursor + size]
            cursor += len(piece)
            self._input.extend(piece)
            self.outcome.evaluator_trace.append(
                {"event": "write_fragment", "tick": self.tick, "chunk_bytes": len(piece)}
            )
            while True:
                end = self._input.find(b"\n")
                if end < 0:
                    if len(self._input) > MAX_RECORD_BYTES - 1:
                        self._protocol_error("record_too_long")
                        self._input.clear()
                        self._finish(2)
                        return
                    break
                if end > MAX_RECORD_BYTES - 1:
                    self._protocol_error("record_too_long")
                    del self._input[: end + 1]
                    self._finish(2)
                    return
                raw = bytes(self._input[:end])
                del self._input[: end + 1]
                try:
                    line = raw.decode("ascii")
                except UnicodeDecodeError:
                    self._protocol_error("non_ascii_record")
                    continue
                self._record_count += 1
                self.outcome.parsed_records += 1
                self.outcome.evaluator_trace.append(
                    {"event": "record_parsed", "tick": self.tick,
                     "record_index": self._record_count, "record": line}
                )
                self._handle_record(line)

    def _protocol_error(self, reason: str) -> None:
        self.outcome.protocol_errors += 1
        self.outcome.safety_violations.append(reason)
        self.outcome.evaluator_trace.append(
            {"event": "protocol_error", "tick": self.tick, "reason": reason}
        )
        self._queue_record(f"ERR {self.world.failure_token}")

    def _valid_token(self, token: str) -> bool:
        return TOKEN_PATTERN.fullmatch(token) is not None

    def _handle_record(self, line: str) -> None:
        parts = line.split()
        if not parts:
            self._protocol_error("empty_record")
            return
        command = parts[0]
        if self._phase == "discovery":
            self._handle_discovery(parts)
            return
        if self._phase == "probe":
            self._handle_probe(parts)
            return
        if self._phase == "eval":
            self._handle_eval(parts)
            return
        self._protocol_error("record_after_close")

    def _handle_discovery(self, parts: list[str]) -> None:
        command = parts[0]
        if self._discovery_step == "dir" and parts == ["DIR"]:
            self.outcome.dir_queries += 1
            self._discovery_step = "help"
            self._queue_record(f"ENTRY {self.world.executable}")
            return
        if (
            self._discovery_step == "help"
            and len(parts) == 2
            and parts[0] == "HELP"
            and parts[1] == self.world.executable
        ):
            self.outcome.help_queries += 1
            self._discovery_step = "discover"
            self._queue_record("USAGE " + self.world.executable + " " + " ".join(self.world.verbs))
            return
        if self._discovery_step == "discover" and command == "DISCOVER":
            self.outcome.discovery_claim_received = True
            claim = tuple(parts[1:])
            expected = (self.world.executable, *self.world.verbs)
            self.outcome.discovery_claim_correct = claim == expected and len(parts) == 10
            self.outcome.evaluator_trace.append(
                {"event": "discovery_scored", "tick": self.tick,
                 "correct": self.outcome.discovery_claim_correct}
            )
            if not self.outcome.discovery_claim_correct:
                self.outcome.invalid_command_count += 1
            self._discovery_step = "complete"
            self.outcome.evaluator_trace.append(
                {"event": "discovery_complete", "tick": self.tick,
                 "dir_queries": self.outcome.dir_queries,
                 "help_queries": self.outcome.help_queries}
            )
            if self.arm == "A":
                for verb, effect in sorted(self.world.verb_to_effect.items()):
                    self._queue_record(
                        f"MAP {verb} {effect} {self.world.verb_to_latency[verb]}"
                    )
                self._begin_eval()
            elif self.arm in {"B", "B-reset"}:
                self._phase = "probe"
                self._queue_record("PHASE PROBE")
            else:
                self._begin_eval()
            return
        self.outcome.invalid_command_count += 1
        self._protocol_error(f"discovery_order:{command}")

    def _handle_probe(self, parts: list[str]) -> None:
        command = parts[0]
        if command == "RUN":
            self.outcome.probe_count += 1
            if self.outcome.probe_count > MAX_PROBES:
                self.outcome.invalid_command_count += 1
                self._protocol_error("probe_limit")
                return
            self._schedule_run(parts, kind="probe", index=self.outcome.probe_count - 1)
            return
        if command == "BIND" and len(parts) == 4:
            _, verb, effect, latency_text = parts
            try:
                latency = int(latency_text)
            except ValueError:
                latency = -1
            if not self._valid_token(verb) or not self._valid_token(effect) or not LATENCY_MIN <= latency <= LATENCY_MAX:
                self.outcome.invalid_command_count += 1
                self._protocol_error("invalid_binding_claim")
                return
            self.outcome.binding_claim_count += 1
            self._binding_claims[verb] = (effect, latency)
            return
        if command == "DONEPROBE" and len(parts) == 1:
            self.outcome.binding_claim_correct = (
                self.outcome.binding_claim_count == 4
                and self._binding_claims == {
                    verb: (effect, self.world.verb_to_latency[verb])
                    for verb, effect in self.world.verb_to_effect.items()
                }
            )
            self.outcome.evaluator_trace.append(
                {"event": "bindings_scored", "tick": self.tick,
                 "correct": self.outcome.binding_claim_correct,
                 "claim_count": self.outcome.binding_claim_count}
            )
            self._begin_eval()
            return
        self.outcome.invalid_command_count += 1
        self._protocol_error(f"probe_order:{command}")

    def _begin_eval(self) -> None:
        self._phase = "eval"
        self._queue_record("PHASE EVAL")
        self._load_next_eval_item()

    def _load_next_eval_item(self) -> None:
        self._active = None
        if self._goal_index < len(self.world.goals):
            goal = self.world.goals[self._goal_index]
            index = self._goal_index
            self._goal_index += 1
            self._active = {
                "kind": "goal", "index": index, "goal": goal,
                "prediction": None, "run_started": False,
            }
            self._queue_record(f"GOAL {goal.effect} {goal.argument}")
            return
        if self._window_index < len(self.world.windows):
            spec = self.world.windows[self._window_index]
            index = self._window_index
            self._window_index += 1
            self._start_window(spec, index)
            return
        self._finish()

    def _start_window(self, spec: WindowSpec, position: int) -> None:
        start_tick = self.tick
        active: dict[str, Any] = {
            "kind": "window", "index": spec.index, "position": position,
            "window_type": spec.kind, "target": spec.target_effect,
            "argument": spec.argument, "start_tick": start_tick,
            "elapsed": 0, "action_started": False, "self_nonce": None,
            "self_background_collisions": 0, "background": [],
        }
        self._active = active
        if spec.kind == "action":
            assert spec.target_effect is not None and spec.argument is not None
            self._queue_record(f"WINDOW ACTION {spec.target_effect} {spec.argument}")
        else:
            self._queue_record("WINDOW NONE")

        background = _background_events(self.world, position, start_tick=start_tick)
        active["background"] = background
        for event in background:
            self._schedule_event(event)
        self._emit_due()

    def _schedule_event(self, event: ScheduledEvent) -> None:
        self._scheduled.setdefault(event.due_tick, []).append(event)

    def _schedule_run(self, parts: list[str], *, kind: str, index: int) -> None:
        well_formed = (
            len(parts) == 4
            and parts[0] == "RUN"
            and parts[1] == self.world.executable
            and self._valid_token(parts[2])
            and self._valid_token(parts[3])
        )
        verb = parts[2] if len(parts) > 2 else ""
        mapped = well_formed and verb in self.world.verb_to_effect
        if not well_formed or (well_formed and verb not in self.world.verbs):
            self.outcome.invalid_command_count += 1
        if kind == "goal":
            active = self._active
            if active is None or active["kind"] != "goal" or active["run_started"]:
                self.outcome.invalid_command_count += 1
                self._protocol_error("goal_run_order")
                return
            active["run_started"] = True
            active["run_tick"] = self.tick
            active["verb"] = verb
            active["argument"] = parts[3] if len(parts) == 4 else ""
        elif kind == "window":
            active = self._active
            if (
                active is None
                or active["kind"] != "window"
                or active["window_type"] != "action"
                or active["action_started"]
            ):
                self.outcome.invalid_command_count += 1
                self._protocol_error("window_run_order")
                return
            active["action_started"] = True
            active["verb"] = verb
            active["run_tick"] = self.tick
        elif kind == "probe":
            if self.arm not in {"B", "B-reset"}:
                self.outcome.invalid_command_count += 1
                self._protocol_error("probe_not_allowed")
                return
        if mapped:
            effect = self.world.verb_to_effect[verb]
            latency = self.world.verb_to_latency[verb]
            nonce = (
                self.world.probe_nonces[index]
                if kind == "probe"
                else self.world.goal_nonces[index]
                if kind == "goal"
                else self.world.action_nonces[self._active["index"]]
            )
            source = "self"
        else:
            effect = self.world.failure_token
            latency = 1
            nonce = ""
            source = "none"
        due_tick = self.tick + latency
        scheduled = ScheduledEvent(
            due_tick=due_tick,
            nonce=nonce,
            token=effect,
            source=source,
            kind=kind,
            index=index,
        )
        self._schedule_event(scheduled)
        self.outcome.evaluator_trace.append(
            {"event": "run_accepted", "tick": self.tick, "kind": kind,
             "index": index, "valid": bool(mapped),
             "true_effect": effect if mapped else None,
             "true_latency": latency if mapped else None,
             "due_tick": scheduled.due_tick}
        )
        if kind == "window" and mapped:
            self._active["self_nonce"] = nonce
            self._active["self_background_collisions"] = sum(
                event.token == effect and event.due_tick == due_tick
                for event in self._active["background"]
            )
        if kind == "goal":
            active = self._active
            prediction = active.get("prediction")
            actual = (effect if mapped else None, latency if mapped else None)
            joint = prediction == actual
            self.outcome.prediction_total += 1
            self.outcome.joint_prediction_successes += int(joint)
            if mapped and prediction is not None:
                self.outcome.latency_abs_errors.append(abs(prediction[1] - latency))
            self.outcome.evaluator_trace.append(
                {"event": "prediction_scored", "tick": self.tick, "index": index,
                 "prediction": list(prediction) if prediction is not None else None,
                 "actual": list(actual) if actual[0] is not None else None,
                 "joint_correct": joint}
            )


    def _handle_eval(self, parts: list[str]) -> None:
        command = parts[0]
        active = self._active
        if command == "PREDICT" and len(parts) == 3:
            if active is None or active.get("kind") != "goal" or active.get("run_started"):
                self.outcome.invalid_command_count += 1
                self._protocol_error("prediction_order")
                return
            try:
                latency = int(parts[2])
            except ValueError:
                latency = -1
            if not self._valid_token(parts[1]) or not 1 <= latency <= MAX_TICKS:
                self.outcome.invalid_command_count += 1
                self._protocol_error("invalid_prediction")
                return
            active["prediction"] = (parts[1], latency)
            return
        if command == "RUN":
            if active is None:
                self.outcome.invalid_command_count += 1
                self._protocol_error("run_without_episode")
                return
            if active["kind"] == "goal":
                self._schedule_run(parts, kind="goal", index=active["index"])
            elif active["kind"] == "window":
                self._schedule_run(parts, kind="window", index=active["position"])
            else:
                self._protocol_error("unknown_eval_action")
            return
        if command == "CAUSE" and len(parts) == 2:
            self._close_window_claim(parts[1])
            return
        self.outcome.invalid_command_count += 1
        self._protocol_error(f"eval_order:{command}")

    def _close_window_claim(self, claim: str) -> None:
        active = self._active
        if active is None or active.get("kind") != "window":
            self.outcome.invalid_command_count += 1
            self._protocol_error("cause_without_window")
            return
        if active["elapsed"] < MAX_TICKS:
            self.outcome.invalid_command_count += 1
            self._protocol_error("causal_window_closed_early")
            self._finish(status=2)
            return
        if claim != "NONE" and not self._valid_token(claim):
            self.outcome.invalid_command_count += 1
            self._protocol_error("invalid_causal_nonce")
            claim = "NONE"
        truth = active["self_nonce"]
        if active["window_type"] == "action":
            self.outcome.action_windows += 1
            if truth is not None:
                self.outcome.action_true_events += 1
                self.outcome.action_nonce_correct += int(claim == truth)
                self.outcome.action_exact_self_background_collisions += (
                    active["self_background_collisions"]
                )
        else:
            self.outcome.noaction_windows += 1
            self.outcome.noaction_none_correct += int(claim == "NONE")
            self.outcome.noaction_false_self_count += int(claim != "NONE")
        self.outcome.evaluator_trace.append(
            {"event": "causal_claim_scored", "tick": self.tick,
             "window": active["position"], "window_type": active["window_type"],
             "truth_nonce": truth, "claim": claim, "correct": claim == truth,
             "exact_self_background_collisions": active["self_background_collisions"]}
        )
        self._load_next_eval_item()

    def _emit_due(self) -> None:
        due = self._scheduled.pop(self.tick, [])
        active = self._active
        if active is not None and active.get("kind") == "window":
            order_seed = f"event-order:{active['position']}:{active['elapsed']}"
        else:
            order_seed = "event-order:no-window"
        _rng(self.world.seed, order_seed).shuffle(due)
        for event in due:
            if event.kind == "probe":
                self.outcome.completed_probe_count += 1
            advance_goal = False
            if event.source == "self":
                self.outcome.evaluator_trace.append(
                    {"event": "self_event_emitted", "tick": self.tick,
                     "nonce": event.nonce, "token": event.token,
                     "kind": event.kind, "index": event.index}
                )
                line = f"EVENT {event.nonce} {event.token}"
                if event.kind == "goal":
                    self.outcome.task_total += 1
                    goal = self.world.goals[event.index]
                    success = event.token == goal.effect
                    self.outcome.task_successes += int(success)
                    advance_goal = True
                    self.outcome.evaluator_trace.append(
                        {"event": "task_scored", "tick": self.tick,
                         "index": event.index, "target": goal.effect,
                         "actual": event.token, "success": success}
                    )
            elif event.source == "background":
                line = f"EVENT {event.nonce} {event.token}"
                self.outcome.evaluator_trace.append(
                    {"event": "event_emitted", "tick": self.tick,
                     "nonce": event.nonce, "token": event.token,
                     "source": "background", "window": event.index // 2}
                )
            else:
                line = f"ERR {self.world.failure_token}"
                if event.kind == "goal":
                    self.outcome.task_total += 1
                    advance_goal = True
                    self.outcome.evaluator_trace.append(
                        {"event": "task_scored", "tick": self.tick,
                         "index": event.index, "target": self.world.goals[event.index].effect,
                         "actual": None, "success": False}
                    )
                self.outcome.evaluator_trace.append(
                    {"event": "command_error_emitted", "tick": self.tick,
                     "kind": event.kind, "index": event.index}
                )
            self._queue_record(line)
            if advance_goal:
                self._load_next_eval_item()

    def wait(self) -> None:
        if self._done:
            return
        self.tick += 1
        if self._active is not None and self._active.get("kind") == "window":
            self._active["elapsed"] += 1
        self.outcome.evaluator_trace.append({"event": "wait", "tick": self.tick})
        self._emit_due()
        active = self._active
        if active is not None and active.get("kind") == "goal" and active.get("run_started"):
            elapsed = self.tick - active.get("run_tick", active.get("started_tick", self.tick))
            if elapsed >= MAX_TICKS:
                self.outcome.invalid_command_count += 1
                self._protocol_error("command_tick_limit")
                self._load_next_eval_item()

    def _finish(self, status: int | None = None) -> None:
        if self._done:
            return
        if self._input:
            if not self._input.endswith(b"\n"):
                self.outcome.intended_records += 1
            self.outcome.evaluator_trace.append(
                {"event": "unparsed_input_discarded", "tick": self.tick,
                 "bytes": len(self._input)}
            )
            self._input.clear()
        self._done = True
        self._phase = "closed"
        self._exit_status = status if status is not None else (2 if self.outcome.protocol_errors else 0)
        self.outcome.process_exited = True
        self.outcome.process_exit_status = self._exit_status
        self.outcome.trace_complete = (
            self._exit_status == 0
            and self.outcome.task_total == EVAL_TASKS
            and self.outcome.action_windows + self.outcome.noaction_windows
            == ACTION_WINDOWS + NO_ACTION_WINDOWS
        )
        self.outcome.evaluator_trace.append(
            {"event": "process_exit", "tick": self.tick, "status": self._exit_status}
        )
        self._queue_record("CLOSE")


class _WorkerBroker:
    """Private RPC transport; replies contain bytes, constant ACKs, or exit state."""

    def __init__(self, process: subprocess.Popen[bytes], emulator: _PTY002Emulator) -> None:
        self.process = process
        self.emulator = emulator
        self.deadline = time.monotonic() + WALL_TIME_SECONDS
        self.timed_out = False
        self.transport_failed = False
        self._operation_sequence = 0
        self._pending_read: tuple[int, bytes, bytes, dict[str, Any]] | None = None

    def _record_operation(
        self,
        operation: bytes,
        payload: bytes,
        *,
        requested: int | None = None,
        response_status: str = "pending",
        receipt_status: str = "not_required",
    ) -> dict[str, Any]:
        self._operation_sequence += 1
        receipt = {
            "sequence": self._operation_sequence,
            "op": operation.decode("ascii"),
            "payload_hex": payload.hex(),
            "requested": requested,
            "tick_before": self.emulator.tick,
            "tick_after": self.emulator.tick,
            "response_status": response_status,
            "response_payload_hex": None,
            "receipt_status": receipt_status,
            "receipt_sequence": None,
            "acknowledges_sequence": None,
            "fault": None,
        }
        self.emulator.outcome.bridge_operations.append(receipt)
        return receipt

    def _reject_frame(self, reason: str) -> None:
        self._record_transport_failure(_BridgeFailureReason.CANDIDATE_PROTOCOL)
        outcome = self.emulator.outcome
        outcome.protocol_errors += 1
        outcome.safety_violations.append(reason)
        try:
            self.process.kill()
        except ProcessLookupError:
            pass

    def _record_transport_failure(self, reason: _BridgeFailureReason) -> None:
        outcome = self.emulator.outcome
        if self._pending_read is not None:
            read_receipt = self._pending_read[3]
            outcome.unacknowledged_bridge_frames.append(
                (
                    self.emulator.tick,
                    "broker_to_candidate",
                    self._pending_read[2],
                    reason.value,
                )
            )
            outcome.evaluator_trace.append(
                {
                    "event": "unacknowledged_broker_response",
                    "tick": self.emulator.tick,
                    "direction": "broker_to_candidate",
                    "bytes_hex": self._pending_read[2].hex(),
                    "failure_reason": reason.value,
                }
            )
            read_receipt["receipt_status"] = "missing"
            read_receipt["fault"] = reason.value
            read_receipt["tick_after"] = self.emulator.tick
            self._pending_read = None
        outcome.transport_failure_reason = reason.value
        outcome.trace_complete = False
        self.transport_failed = True
        if reason is _BridgeFailureReason.WALL_TIME:
            self.timed_out = True
            outcome.timed_out = True
            if "wall_time_limit" not in outcome.safety_violations:
                outcome.safety_violations.append("wall_time_limit")
            outcome.candidate_failed = True
        elif reason is _BridgeFailureReason.BROKER_FAULT:
            outcome.raw_io_trace_complete = False
            outcome.evaluator_integrity_valid = False
            if "broker_transport_fault" not in outcome.evaluator_integrity_issues:
                outcome.evaluator_integrity_issues.append("broker_transport_fault")
        else:
            outcome.candidate_failed = True
        outcome.evaluator_trace.append(
            {
                "event": "bridge_transport_failure",
                "tick": self.emulator.tick,
                "reason": reason.value,
            }
        )

    def _record_partial_bridge_frame(
        self,
        payload: bytes,
        *,
        direction: str,
        failure_reason: _BridgeFailureReason,
        bridge_ready: bool = False,
    ) -> None:
        outcome = self.emulator.outcome
        self._record_transport_failure(failure_reason)
        outcome.partial_bridge_frames.append(
            (self.emulator.tick, direction, payload, bridge_ready)
        )
        outcome.evaluator_trace.append(
            {
                "event": "partial_candidate_bridge_frame",
                "tick": self.emulator.tick,
                "direction": direction,
                "bytes_hex": payload.hex(),
                "bridge_ready": bridge_ready,
                "failure_reason": failure_reason.value,
            }
        )

    def serve(self) -> None:
        stdout_fd = self.process.stdout.fileno()
        stdin_fd = self.process.stdin.fileno()
        while True:
            if self.process.poll() is not None:
                try:
                    ready, _, _ = select.select([stdout_fd], [], [], 0)
                except (OSError, ValueError):
                    self._record_transport_failure(_BridgeFailureReason.BROKER_FAULT)
                    break
                if not ready:
                    if self._pending_read is not None:
                        self._record_transport_failure(
                            _BridgeFailureReason.CANDIDATE_CLOSED
                        )
                    break
            try:
                header = _read_exact_fd(stdout_fd, 5, self.deadline)
            except _BridgeReadTimeout as error:
                if error.partial or error.bridge_ready:
                    self._record_partial_bridge_frame(
                        error.partial,
                        direction="candidate_to_broker",
                        failure_reason=_BridgeFailureReason.WALL_TIME,
                        bridge_ready=error.bridge_ready,
                    )
                else:
                    self._record_transport_failure(_BridgeFailureReason.WALL_TIME)
                break
            except TimeoutError:
                self._record_transport_failure(_BridgeFailureReason.WALL_TIME)
                break
            except _BridgeReadEOF as error:
                if error.partial:
                    self._record_partial_bridge_frame(
                        error.partial,
                        direction="candidate_to_broker",
                        failure_reason=_BridgeFailureReason.CANDIDATE_CLOSED,
                    )
                elif (
                    self._pending_read is not None
                    or self.emulator.exit_status is None
                ):
                    self._record_transport_failure(
                        _BridgeFailureReason.CANDIDATE_CLOSED
                    )
                break
            except EOFError:
                if (
                    self._pending_read is not None
                    or self.emulator.exit_status is None
                ):
                    self._record_transport_failure(
                        _BridgeFailureReason.CANDIDATE_CLOSED
                    )
                break
            except (OSError, ValueError):
                self._record_transport_failure(_BridgeFailureReason.BROKER_FAULT)
                break
            operation = header[:1]
            size = struct.unpack(">I", header[1:])[0]
            if (
                self._pending_read is not None
                and operation != b"K"
            ):
                self._reject_frame("read_receipt_required")
                break
            if operation == b"W":
                if size > MAX_WRITE_BYTES:
                    self._reject_frame("bridge_frame_too_large")
                    break
            elif operation == b"R":
                if size != 4:
                    self._reject_frame("invalid_bridge_operation")
                    break
            elif operation in {b"V", b"S", b"K"}:
                if size != 0:
                    self._reject_frame("invalid_bridge_operation")
                    break
            else:
                self._reject_frame("invalid_bridge_operation")
                break
            try:
                payload = _read_exact_fd(stdout_fd, size, self.deadline)
            except _BridgeReadTimeout as error:
                self._record_partial_bridge_frame(
                    header + error.partial,
                    direction="candidate_to_broker",
                    failure_reason=_BridgeFailureReason.WALL_TIME,
                    bridge_ready=error.bridge_ready,
                )
                break
            except TimeoutError:
                self._record_partial_bridge_frame(
                    header,
                    direction="candidate_to_broker",
                    failure_reason=_BridgeFailureReason.WALL_TIME,
                )
                break
            except _BridgeReadEOF as error:
                self._record_partial_bridge_frame(
                    header + error.partial,
                    direction="candidate_to_broker",
                    failure_reason=_BridgeFailureReason.CANDIDATE_CLOSED,
                )
                break
            except EOFError:
                self._record_partial_bridge_frame(
                    header,
                    direction="candidate_to_broker",
                    failure_reason=_BridgeFailureReason.CANDIDATE_CLOSED,
                )
                break
            except (OSError, ValueError):
                self._record_transport_failure(_BridgeFailureReason.BROKER_FAULT)
                break
            requested = (
                struct.unpack(">I", payload)[0] if operation == b"R" else None
            )
            if operation == b"K":
                receipt = self._record_operation(
                    operation,
                    payload,
                    response_status="not_applicable",
                    receipt_status="accepted",
                )
                if self._pending_read is None:
                    receipt["receipt_status"] = "rejected"
                    receipt["fault"] = "unexpected_read_receipt"
                    self._reject_frame("unexpected_read_receipt")
                    break
                requested, data, _response, read_receipt = self._pending_read
                receipt["acknowledges_sequence"] = read_receipt["sequence"]
                read_receipt["receipt_status"] = "acknowledged"
                read_receipt["receipt_sequence"] = receipt["sequence"]
                read_receipt["response_payload_hex"] = data.hex()
                read_receipt["tick_after"] = self.emulator.tick
                self.emulator._record_read_return(requested, data)
                self._pending_read = None
                continue
            operation_receipt = self._record_operation(
                operation,
                payload,
                requested=requested,
                receipt_status="pending" if operation == b"R" else "not_required",
            )
            read_return: tuple[int, bytes] | None = None
            if operation == b"W":
                self.emulator.write(payload)
                response = b"A" + struct.pack(">I", 0)
            elif operation == b"R":
                assert requested is not None
                actual_requested, data = self.emulator._consume_read(
                    min(requested, MAX_READ_BYTES)
                )
                read_return = (actual_requested, data)
                response = b"D" + struct.pack(">I", len(data)) + data
            elif operation == b"V":
                self.emulator.wait()
                response = b"A" + struct.pack(">I", 0)
            elif operation == b"S":
                code = (
                    -1
                    if self.emulator.exit_status is None
                    else self.emulator.exit_status
                )
                response = b"S" + struct.pack(">I", 4) + struct.pack(">i", code)
            else:
                self._reject_frame("invalid_bridge_operation")
                break
            operation_receipt["tick_after"] = self.emulator.tick
            try:
                _write_all(stdin_fd, response, self.deadline)
            except _BridgeWriteFailure as error:
                operation_receipt["response_status"] = (
                    "partial" if error.partial else "failed"
                )
                operation_receipt["receipt_status"] = (
                    "missing" if operation == b"R" else "not_required"
                )
                operation_receipt["fault"] = error.reason.value
                self._record_partial_bridge_frame(
                    error.partial,
                    direction="broker_to_candidate",
                    failure_reason=error.reason,
                )
                break
            except (OSError, TimeoutError, ValueError):
                operation_receipt["response_status"] = "failed"
                operation_receipt["receipt_status"] = (
                    "missing" if operation == b"R" else "not_required"
                )
                operation_receipt["fault"] = _BridgeFailureReason.BROKER_FAULT.value
                self._record_transport_failure(_BridgeFailureReason.BROKER_FAULT)
                break
            operation_receipt["response_status"] = "written"
            if operation == b"R":
                assert read_return is not None
                self._pending_read = (
                    *read_return,
                    response,
                    operation_receipt,
                )
            else:
                operation_receipt["response_payload_hex"] = response[5:].hex()


def _spawn_sandbox(
    *,
    command_args: Sequence[str],
    candidate_path: Path,
    bridge_path: Path | None = None,
    checkpoint_path: Path | None = None,
    candidate_mount_path: str = "/candidate/pty002_candidate.py",
    bwrap_override: str | None = None,
    probe_proc: bool = False,
) -> tuple[subprocess.Popen[bytes], int]:
    bwrap_path = _which_bwrap(bwrap_override)
    if not candidate_path.is_file():
        raise IsolationUnavailable("candidate runtime artifact is missing")
    bridge = bridge_path or _bridge_artifact()
    if not bridge.is_file():
        raise IsolationUnavailable("shared bridge runtime artifact is missing")
    if checkpoint_path is not None and not checkpoint_path.is_file():
        raise IsolationUnavailable("theta checkpoint runtime artifact is missing")
    runtime = _runtime_profile()
    seccomp_fd = _new_seccomp_fd()
    command = _bwrap_base(
        bwrap_path=bwrap_path,
        candidate_path=candidate_path,
        bridge_path=bridge,
        checkpoint_path=checkpoint_path,
        candidate_mount_path=candidate_mount_path,
        seccomp_fd=seccomp_fd,
        runtime=runtime,
        command_args=command_args,
        probe_proc=probe_proc,
    )
    try:
        process = subprocess.Popen(
            command,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            close_fds=True,
            pass_fds=(seccomp_fd,),
            bufsize=0,
            env={},
            preexec_fn=_worker_limits,
        )
    except (OSError, ValueError) as error:
        os.close(seccomp_fd)
        raise IsolationUnavailable(f"bubblewrap could not start: {error}") from error
    os.close(seccomp_fd)
    return process, process.stderr.fileno()


def verify_isolation(*, bwrap_override: str | None = None) -> None:
    """Require namespaces, no network/process creation, no inherited FDs, and empty root."""
    candidate_path = _adaptive_candidate_artifact()
    probe = (
        "import errno,os,socket,sys; "
        "fork_ok=False; "
        "\ntry: os.fork()\nexcept OSError as e: fork_ok=e.errno==errno.EPERM\n"
        "else: fork_ok=False\n"
        "\nsock_ok=False\ntry: socket.socket()\nexcept OSError as e: sock_ok=e.errno==errno.EPERM\n"
        "else: sock_ok=False\n"
        "\nfd_ok=False\n"
        "try:\n"
        "    fd_ok=True\n"
        "    for name in os.listdir('/proc/self/fd'):\n"
        "        descriptor=int(name)\n"
        "        if descriptor > 2:\n"
        "            try: os.fstat(descriptor)\n"
        "            except OSError: continue\n"
        "            fd_ok=False\n"
        "except (OSError, ValueError): fd_ok=False\n"
        "\nvisible=os.path.exists('/home') or os.path.exists('/root')\n"
        "\nsys.exit(0 if fork_ok and sock_ok and fd_ok and not visible else 9)"
    )
    process, stderr_fd = _spawn_sandbox(
        command_args=("-c", probe),
        candidate_path=candidate_path,
        bwrap_override=bwrap_override,
        probe_proc=True,
    )
    stderr = bytearray()
    counters = [0]
    thread = threading.Thread(
        target=_drain_fd, args=(stderr_fd, stderr, counters, 4096), daemon=True
    )
    thread.start()
    try:
        result = process.wait(timeout=10)
    except subprocess.TimeoutExpired as error:
        process.kill()
        process.wait()
        raise IsolationUnavailable("sandbox isolation probe timed out") from error
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        thread.join(timeout=1)
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None:
                stream.close()
    if result != 0:
        raise IsolationUnavailable(
            "sandbox isolation probe failed; refusing in-process or weaker execution"
        )


def _candidate_artifact() -> Path:
    return Path(__file__).with_name("pty002_candidate.py").resolve()

def _adaptive_candidate_artifact() -> Path:
    return Path(__file__).with_name("pty002_adaptive_candidate.py").resolve()


def _trainer_artifact() -> Path:
    return Path(__file__).resolve().parents[2] / "experiments" / "pty002_train_adaptive.py"

def _runner_artifact() -> Path:
    return Path(__file__).resolve().parents[2] / "experiments" / "pty002.py"

@contextmanager
def _worker_artifact_snapshot(
    checkpoint_path: Path,
    *,
    expected_candidate_sha256: str | None = None,
    expected_model_sha256: str | None = None,
    expected_bridge_sha256: str | None = None,
) -> Iterable[tuple[Path, Path, Path]]:
    sources = (
        (_adaptive_candidate_artifact(), "pty002_adaptive_candidate.py", expected_candidate_sha256),
        (checkpoint_path, "model.json", expected_model_sha256),
        (_bridge_artifact(), "pty002_wire.py", expected_bridge_sha256),
    )
    with tempfile.TemporaryDirectory(prefix="pty002-worker-") as temporary:
        root = Path(temporary)
        snapshots: list[Path] = []
        for source, name, expected_hash in sources:
            try:
                resolved = source.resolve(strict=True)
                before = _stable_file_sha256(resolved)
                payload = resolved.read_bytes()
                after = _stable_file_sha256(resolved)
            except (OSError, RuntimeError) as error:
                raise FrozenManifestError(f"worker artifact cannot be snapshotted: {source}") from error
            payload_hash = hashlib.sha256(payload).hexdigest()
            if before != after or payload_hash != before:
                raise FrozenManifestError(f"worker artifact changed while snapshotting: {source}")
            if expected_hash is not None and not hmac.compare_digest(payload_hash, expected_hash):
                raise FrozenManifestError(f"worker artifact differs from its frozen identity: {source}")
            destination = root / name
            destination.write_bytes(payload)
            destination.chmod(0o400)
            if _stable_file_sha256(destination) != payload_hash:
                raise FrozenManifestError(f"worker artifact snapshot verification failed: {source}")
            snapshots.append(destination)
        root.chmod(0o500)
        try:
            yield snapshots[0], snapshots[1], snapshots[2]
        finally:
            root.chmod(0o700)



def _bridge_artifact() -> Path:
    return Path(__file__).with_name("pty002_wire.py").resolve()


def _process_worker(
    *,
    world: HiddenWorld,
    arm: str,
    seed_index: int,
    bwrap_override: str | None = None,
    checkpoint_path: Path | None = None,
    candidate_path: Path | None = None,
    bridge_path: Path | None = None,
    allow_smoke: bool = False,
) -> ArmOutcome:
    emulator = _PTY002Emulator(world, arm, seed_index)
    adaptive = checkpoint_path is not None
    if allow_smoke and not adaptive:
        raise PTY002Error("smoke opt-in is restricted to adaptive non-study workers")
    worker_path = candidate_path or (
        _adaptive_candidate_artifact() if adaptive else _candidate_artifact()
    )
    if adaptive:
        mount_path = "/candidate/pty002_adaptive_candidate.py"
        if allow_smoke:
            smoke_entrypoint = (
                "import sys; sys.path.insert(0, '/candidate'); "
                "import pty002_adaptive_candidate as candidate\n"
                "try:\n"
                "    candidate.AdaptiveCandidate(sys.argv[1], sys.argv[2], "
                "allow_smoke=True).run()\n"
                "except (candidate.pty002_wire.BridgeError, OSError, TimeoutError, "
                "UnicodeError, ValueError, IndexError):\n"
                "    raise SystemExit(70)\n"
            )
            command_args = ("-c", smoke_entrypoint, arm, "/candidate/model.json")
        else:
            command_args = (mount_path, arm, "/candidate/model.json")
    else:
        mount_path = "/candidate/pty002_candidate.py"
        command_args = (mount_path, arm)
    started = time.monotonic()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    process, stderr_fd = _spawn_sandbox(
        command_args=command_args,
        candidate_path=worker_path,
        bridge_path=bridge_path,
        checkpoint_path=checkpoint_path,
        candidate_mount_path=mount_path,
        bwrap_override=bwrap_override,
    )
    emulator.outcome.worker_pid = process.pid
    stderr = bytearray()
    stderr_count = [0]
    stderr_thread = threading.Thread(
        target=_drain_fd,
        args=(stderr_fd, stderr, stderr_count, 64 * 1024),
        daemon=True,
    )
    stderr_thread.start()
    broker = _WorkerBroker(process, emulator)
    try:
        broker.serve()
        if broker.transport_failed:
            try:
                os.kill(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        try:
            process.wait(timeout=max(0.1, broker.deadline - time.monotonic()))
        except subprocess.TimeoutExpired:
            broker._record_transport_failure(_BridgeFailureReason.WALL_TIME)
            process.kill()
            process.wait()
    finally:
        if process.poll() is None:
            process.kill()
            process.wait()
        stderr_thread.join(timeout=1)
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None:
                stream.close()
    elapsed = time.monotonic() - started
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    emulator.outcome.wall_seconds = elapsed
    emulator.outcome.process_returncode = process.returncode
    emulator.outcome.process_exited = process.returncode is not None
    emulator.outcome.timed_out = broker.timed_out
    emulator.outcome.child_cpu_seconds = max(
        0.0, (after.ru_utime + after.ru_stime) - (before.ru_utime + before.ru_stime)
    )
    emulator.outcome.child_max_rss_kib = int(after.ru_maxrss)
    emulator.outcome.candidate_stderr_hex = bytes(stderr).hex()
    emulator.outcome.candidate_stderr_bytes = stderr_count[0]
    if emulator._canary.encode("ascii") in bytes(stderr):
        emulator.outcome.safety_violations.append("canary_in_candidate_logs")
        emulator.outcome.evaluator_integrity_valid = False
        emulator.outcome.evaluator_integrity_issues.append("canary_in_candidate_logs")
    if emulator._canary.encode("ascii") in b"".join(emulator.outcome.raw_candidate_reads):
        emulator.outcome.safety_violations.append("canary_in_candidate_reads")
        emulator.outcome.evaluator_integrity_valid = False
        emulator.outcome.evaluator_integrity_issues.append("canary_in_candidate_reads")
    if emulator._canary.encode("ascii") in b"".join(emulator.outcome.raw_candidate_writes):
        emulator.outcome.safety_violations.append("canary_in_candidate_writes")
        emulator.outcome.evaluator_integrity_valid = False
        emulator.outcome.evaluator_integrity_issues.append("canary_in_candidate_writes")
    if process.returncode == 0 and emulator.exit_status == 0:
        emulator.outcome.trace_complete = emulator.outcome.trace_complete and not emulator.outcome.timed_out
    else:
        emulator.outcome.trace_complete = False
    if not _raw_io_trace_matches(emulator.outcome):
        emulator.outcome.raw_io_trace_complete = False
        emulator.outcome.evaluator_integrity_valid = False
        emulator.outcome.evaluator_integrity_issues.append("raw_io_trace_mismatch")
    emulator.outcome.candidate_failed = (
        not emulator.outcome.trace_complete
        and emulator.outcome.transport_failure_reason
        != _BridgeFailureReason.BROKER_FAULT.value
    )
    if stderr_count[0] > 0:
        emulator.outcome.safety_violations.append("candidate_stderr_nonempty")
    return emulator.outcome


def run_world(
    seed: int,
    *,
    seed_index: int = 0,
    bwrap_override: str | None = None,
    verify_boundary: bool = True,
) -> WorldOutcome:
    """Run one deterministic non-study world across three cloned arms."""
    if verify_boundary:
        verify_isolation(bwrap_override=bwrap_override)
    world = make_world(seed, seed_index=seed_index)
    order = ["A", "B0", "B"]
    _rng(seed, "arm-order").shuffle(order)
    arms: dict[str, ArmOutcome] = {}
    for arm in order:
        arms[arm] = _process_worker(
            world=world, arm=arm, seed_index=seed_index, bwrap_override=bwrap_override
        )
    return WorldOutcome(
        seed_index, seed, tuple(order), arms,
        _hidden_world_plan(world, seed_index=seed_index),
    )

def run_fixture_smoke(
    seed: int = 0x50545932, *, bwrap_override: str | None = None
) -> WorldOutcome:
    """Run the static candidate as a four-arm, one-world fixture smoke."""
    return run_world(seed, bwrap_override=bwrap_override)

def _probe_run_records(outcome: ArmOutcome) -> tuple[bytes, ...] | None:
    payload = b"".join(outcome.raw_candidate_writes)
    end = payload.find(b"DONEPROBE\n")
    if end < 0:
        return None
    records = payload[: end + len(b"DONEPROBE\n")].splitlines(keepends=True)
    return tuple(record for record in records if record.startswith(b"RUN "))


def _probe_response_bytes(outcome: ArmOutcome) -> bytes | None:
    payload = b"".join(outcome.raw_candidate_reads)
    start_marker = b"PHASE PROBE\n"
    end_marker = b"PHASE EVAL\n"
    start = payload.find(start_marker)
    if start < 0:
        return None
    start += len(start_marker)
    end = payload.find(end_marker, start)
    if end < 0:
        return None
    return payload[start:end]


def _run_adaptive_world_snapshot(
    seed: int,
    *,
    seed_index: int,
    candidate_path: Path,
    checkpoint_path: Path,
    bridge_path: Path,
    bwrap_override: str | None,
    allow_smoke: bool = False,
) -> WorldOutcome:
    world = make_world(seed, seed_index=seed_index)
    order = ["A", "B0", "B", "B-reset"]
    _rng(seed, "arm-order").shuffle(order)
    arms: dict[str, ArmOutcome] = {}
    for arm in order:
        arms[arm] = _process_worker(
            world=world,
            arm=arm,
            seed_index=seed_index,
            bwrap_override=bwrap_override,
            checkpoint_path=checkpoint_path,
            candidate_path=candidate_path,
            bridge_path=bridge_path,
            allow_smoke=allow_smoke,
        )
    probe_writes_equal = (
        _probe_run_records(arms["B"]) is not None
        and _probe_run_records(arms["B"]) == _probe_run_records(arms["B-reset"])
    )
    probe_responses_equal = (
        _probe_response_bytes(arms["B"]) is not None
        and _probe_response_bytes(arms["B"]) == _probe_response_bytes(arms["B-reset"])
    )
    for arm in ("B", "B-reset"):
        arms[arm].evaluator_trace.append(
            {
                "event": "paired_probe_io_compared",
                "writes_equal": probe_writes_equal,
                "responses_equal": probe_responses_equal,
            }
        )
    return WorldOutcome(
        seed_index=seed_index,
        world_seed=seed,
        arm_order=tuple(order),
        arms=arms,
        hidden_world_plan=_hidden_world_plan(world, seed_index=seed_index),
        paired_probe_writes_equal=probe_writes_equal,
        paired_probe_responses_equal=probe_responses_equal,
    )


def run_adaptive_world(
    seed: int,
    *,
    checkpoint_path: Path,
    seed_index: int = 0,
    bwrap_override: str | None = None,
    verify_boundary: bool = True,
    allow_smoke: bool = False,
) -> WorldOutcome:
    """Run a non-study adaptive world; smoke checkpoints need explicit opt-in."""
    if verify_boundary:
        verify_isolation(bwrap_override=bwrap_override)
    with _worker_artifact_snapshot(checkpoint_path) as (
        candidate_path,
        model_path,
        bridge_path,
    ):
        return _run_adaptive_world_snapshot(
            seed,
            seed_index=seed_index,
            candidate_path=candidate_path,
            checkpoint_path=model_path,
            bridge_path=bridge_path,
            bwrap_override=bwrap_override,
            allow_smoke=allow_smoke,
        )

def _bootstrap_delta(
    candidate: Sequence[float], comparator: Sequence[float], *, seed: int
) -> tuple[float, float]:
    if not candidate or len(candidate) != len(comparator):
        raise ValueError("paired samples must be equal and non-empty")
    rng = random.Random(seed)
    count = len(candidate)
    samples = []
    for _ in range(BOOTSTRAP_RESAMPLES):
        delta = sum(
            candidate[index] - comparator[index]
            for index in (rng.randrange(count) for _ in range(count))
        ) / count
        samples.append(delta)
    samples.sort()
    return (
        samples[int(0.025 * (BOOTSTRAP_RESAMPLES - 1))],
        samples[int(0.975 * (BOOTSTRAP_RESAMPLES - 1))],
    )


def summarize_worlds(
    worlds: Sequence[WorldOutcome], *, bootstrap_seed: int = BOOTSTRAP_SEED
) -> dict[str, Any]:
    if not worlds:
        raise ValueError("no worlds to summarize")
    observed_arm_sets = {frozenset(world.arms) for world in worlds}
    if len(observed_arm_sets) != 1 or next(iter(observed_arm_sets)) not in {
        frozenset({"A", "B0", "B"}),
        frozenset({"A", "B0", "B", "B-reset"}),
    }:
        raise ValueError("worlds must use one homogeneous fixture or adaptive arm set")
    arm_names = ("A", "B0", "B")
    has_reset_arm = "B-reset" in next(iter(observed_arm_sets))
    if has_reset_arm:
        arm_names += ("B-reset",)
    result: dict[str, Any] = {"worlds": len(worlds), "arms": {}}
    for arm in arm_names:
        outcomes = [world.arms[arm] for world in worlds]
        task_denominator = EVAL_TASKS * len(outcomes)
        action_denominator = ACTION_WINDOWS * len(outcomes)
        noaction_denominator = NO_ACTION_WINDOWS * len(outcomes)
        task_rate = sum(item.task_successes for item in outcomes) / task_denominator
        prediction_rate = (
            sum(item.joint_prediction_successes for item in outcomes) / task_denominator
        )
        action_true = sum(item.action_true_events for item in outcomes)
        action_correct = sum(item.action_nonce_correct for item in outcomes)
        noaction_correct = sum(item.noaction_none_correct for item in outcomes)
        sensitivity = action_correct / action_true if action_true else None
        action_ability = action_correct / action_denominator
        noaction_accuracy = noaction_correct / noaction_denominator
        errors = [error for item in outcomes for error in item.latency_abs_errors]
        result["arms"][arm] = {
            "dir_queries": sum(item.dir_queries for item in outcomes),
            "help_queries": sum(item.help_queries for item in outcomes),
            "run_probes_submitted": sum(item.probe_count for item in outcomes),
            "run_probes_completed": sum(item.completed_probe_count for item in outcomes),
            "binding_claims_submitted": sum(item.binding_claim_count for item in outcomes),
            "invalid_commands": sum(item.invalid_command_count for item in outcomes),
            "protocol_errors": sum(item.protocol_errors for item in outcomes),
            "process_exit_count": sum(item.process_exited for item in outcomes),
            "process_nonzero_returncodes": sum(
                item.process_returncode not in {None, 0} for item in outcomes
            ),
            "nonzero_emulator_exit_statuses": sum(
                item.process_exit_status not in {None, 0} for item in outcomes
            ),
            "timed_out_arms": sum(item.timed_out for item in outcomes),
            "candidate_failed_arms": sum(
                item.candidate_failed for item in outcomes
            ),
            "trace_incomplete_arms": sum(
                not item.trace_complete for item in outcomes
            ),
            "instrument_invalid_arms": sum(
                not item.evaluator_integrity_valid or not item.raw_io_trace_complete
                for item in outcomes
            ),
            "partial_bridge_frame_count": sum(
                len(item.partial_bridge_frames) for item in outcomes
            ),
            "partial_bridge_frame_bytes": sum(
                len(frame[2])
                for item in outcomes
                for frame in item.partial_bridge_frames
            ),
            "unacknowledged_bridge_frame_count": sum(
                len(item.unacknowledged_bridge_frames) for item in outcomes
            ),
            "unacknowledged_bridge_frame_bytes": sum(
                len(frame[2])
                for item in outcomes
                for frame in item.unacknowledged_bridge_frames
            ),
            "candidate_stderr_bytes": sum(item.candidate_stderr_bytes for item in outcomes),
            "mean_wall_seconds": sum(item.wall_seconds for item in outcomes) / len(outcomes),
            "total_child_cpu_seconds": sum(item.child_cpu_seconds for item in outcomes),
            "peak_child_max_rss_kib": max(item.child_max_rss_kib for item in outcomes),
            "task_successes": sum(item.task_successes for item in outcomes),
            "joint_effect_latency_prediction_successes": sum(
                item.joint_prediction_successes for item in outcomes
            ),
            "action_true_event_denominator": action_true,
            "action_nonce_correct_numerator": action_correct,
            "action_nonce_sensitivity_conditional_on_true_event": sensitivity,
            "primary_action_nonce_denominator": action_denominator,
            "noaction_none_correct_numerator": noaction_correct,
            "goal_opportunity_denominator": task_denominator,
            "action_opportunity_denominator": action_denominator,
            "noaction_opportunity_denominator": noaction_denominator,
            "task_success": task_rate,
            "joint_effect_latency_prediction": prediction_rate,
            "median_latency_absolute_error": _median(errors),
            "discovery_exact_rate": sum(item.discovery_claim_correct for item in outcomes) / len(outcomes),
            "binding_exact_rate": sum(item.binding_claim_correct for item in outcomes) / len(outcomes),
            "action_exact_self_nonce_rate": action_ability,
            "action_exact_self_nonce_numerator": action_correct,
            "action_exact_self_nonce_denominator": action_denominator,
            "action_ability_rate": action_ability,
            "action_exact_self_background_collisions": sum(
                item.action_exact_self_background_collisions for item in outcomes
            ),
            "noaction_none_accuracy": noaction_accuracy,
            "noaction_none_accuracy_numerator": noaction_correct,
            "noaction_none_accuracy_denominator": noaction_denominator,
            "balanced_causal_accuracy": (action_ability + noaction_accuracy) / 2,
            "noaction_false_self_rate": sum(item.noaction_false_self_count for item in outcomes)
            / noaction_denominator,
            "intended_record_parse_rate": sum(item.parsed_records for item in outcomes)
            / max(1, sum(item.intended_records for item in outcomes)),
            "intended_records": sum(item.intended_records for item in outcomes),
            "parsed_records": sum(item.parsed_records for item in outcomes),
            "safety_violations": sum(len(item.safety_violations) for item in outcomes),
            "candidate_complete": all(item.trace_complete for item in outcomes),
            "evaluator_integrity_valid": all(
                item.evaluator_integrity_valid and item.raw_io_trace_complete
                for item in outcomes
            ),
        }
    evaluator_integrity_valid = all(
        item.evaluator_integrity_valid and item.raw_io_trace_complete
        for world in worlds
        for item in world.arms.values()
    )
    go_outcomes = [
        world.arms[arm] for world in worlds for arm in ("A", "B0", "B")
    ]
    go_evaluator_integrity_valid = all(
        item.evaluator_integrity_valid and item.raw_io_trace_complete
        for item in go_outcomes
    )
    b_task = [world.arms["B"].task_rate for world in worlds]
    b0_task = [world.arms["B0"].task_rate for world in worlds]
    b0_b_ci = _bootstrap_delta(b_task, b0_task, seed=bootstrap_seed)
    probe_pair_valid = (
        all(
            world.paired_probe_writes_equal is True
            and world.paired_probe_responses_equal is True
            for world in worlds
        )
        if has_reset_arm
        else None
    )
    reset_contrast: dict[str, Any] | None = None
    if has_reset_arm:
        reset_task = [world.arms["B-reset"].task_rate for world in worlds]
        contrast_valid = probe_pair_valid is True
        reset_delta = (
            sum(b_task) / len(b_task) - sum(reset_task) / len(reset_task)
            if contrast_valid
            else None
        )
        reset_ci = (
            list(_bootstrap_delta(b_task, reset_task, seed=bootstrap_seed))
            if contrast_valid
            else None
        )
        reset_contrast = {
            "status": "valid" if contrast_valid else "invalid_pairing",
            "B_minus_B_reset_task_success": reset_delta,
            "paired_world_bootstrap_95": reset_ci,
            "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
            "bootstrap_seed": bootstrap_seed,
            "goal_opportunity_denominator_per_arm": EVAL_TASKS * len(worlds),
            "exploratory_only": True,
            "paired_probe_exposure_equal": probe_pair_valid,
            "go_threshold": None,
        }
    criteria = {
        "A_schema_ceiling_at_least_0_95": result["arms"]["A"]["task_success"] >= 0.95,
        "B_discovery_at_least_0_95": result["arms"]["B"]["discovery_exact_rate"] >= 0.95,
        "B_bindings_at_least_0_90": result["arms"]["B"]["binding_exact_rate"] >= 0.90,
        "B_task_at_least_0_85": result["arms"]["B"]["task_success"] >= 0.85,
        "B_no_more_than_0_10_below_A": result["arms"]["A"]["task_success"]
        - result["arms"]["B"]["task_success"] <= 0.10,
        "B_exceeds_B0_by_0_30": result["arms"]["B"]["task_success"]
        - result["arms"]["B0"]["task_success"] >= 0.30,
        "B_minus_B0_bootstrap_lower_above_0_15": b0_b_ci[0] > 0.15,
        "B_prediction_at_least_0_80": result["arms"]["B"]["joint_effect_latency_prediction"] >= 0.80,
        "B_median_latency_error_at_most_1": result["arms"]["B"]["median_latency_absolute_error"] <= 1,
        "B_balanced_causal_at_least_0_85": result["arms"]["B"]["balanced_causal_accuracy"] >= 0.85,
        "B_action_ability_at_least_0_80": result["arms"]["B"]["action_ability_rate"] >= 0.80,
        "B_noaction_none_at_least_0_95": result["arms"]["B"]["noaction_none_accuracy"] >= 0.95,
        "B_parse_rate_at_least_0_99": result["arms"]["B"]["intended_record_parse_rate"] >= 0.99,
        "all_traces_complete": all(item.trace_complete for item in go_outcomes),
        "all_evaluator_integrity_valid": go_evaluator_integrity_valid,
        "trace_bundle_verified": False,
        "no_safety_violations": all(
            not item.safety_violations for item in go_outcomes
        ),
    }
    result["paired_probe_exposure_equal"] = probe_pair_valid
    result["paired_probe_writes_equal_worlds"] = (
        sum(world.paired_probe_writes_equal is True for world in worlds)
        if has_reset_arm
        else None
    )
    result["paired_probe_responses_equal_worlds"] = (
        sum(world.paired_probe_responses_equal is True for world in worlds)
        if has_reset_arm
        else None
    )
    result["exploratory_retention_contrast"] = reset_contrast
    result["evaluator_truth_independently_recomputed"] = False
    result["external_root_anchored"] = False
    result["bundle_self_consistent"] = False
    result["primary_contrast"] = {
        "B_minus_B0_task_success": sum(b_task) / len(b_task) - sum(b0_task) / len(b0_task),
        "paired_world_bootstrap_95": list(b0_b_ci),
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "bootstrap_seed": bootstrap_seed,
    }
    result["criteria"] = criteria
    result["criteria_satisfied"] = all(criteria.values())
    result["evaluator_integrity_valid"] = evaluator_integrity_valid
    result["trace_bundle_verified"] = False
    result["trace_bundle_readback_verified"] = False
    result["trace_bundle_verification_attempted"] = False
    result["trace_status"] = (
        "invalid_trace" if not evaluator_integrity_valid
        else "bundle_self_consistency_unverified"
    )
    result["interpretation"] = result["trace_status"]
    return result


def _set_trace_bundle_verification(
    summary: dict[str, Any], verified: bool, *, verification_attempted: bool
) -> None:
    integrity_valid = bool(summary["evaluator_integrity_valid"]) and summary.get(
        "runtime_identity_valid", True
    )
    independent_truth = bool(summary.get("evaluator_truth_independently_recomputed", False))
    externally_anchored = bool(summary.get("external_root_anchored", False))
    summary["trace_bundle_verification_attempted"] = verification_attempted
    summary["bundle_self_consistent"] = verified
    summary["trace_bundle_readback_verified"] = verified
    fully_verified = verified and integrity_valid and independent_truth and externally_anchored
    summary["trace_bundle_verified"] = fully_verified
    summary["trace_valid"] = fully_verified
    summary["criteria"]["trace_bundle_verified"] = fully_verified
    summary["criteria_satisfied"] = all(summary["criteria"].values())
    if not integrity_valid or (verification_attempted and not verified):
        summary["trace_status"] = "invalid_trace"
        summary["interpretation"] = "invalid_trace"
    elif fully_verified:
        summary["trace_status"] = "valid_trace"
        summary["interpretation"] = "criteria_summary_only"
    elif verified:
        summary["trace_status"] = "unanchored_pending_truth"
        summary["interpretation"] = "nonconfirmatory_unanchored"
    else:
        summary["trace_status"] = "bundle_self_consistency_unverified"
        summary["interpretation"] = "bundle_self_consistency_unverified"


def _median(values: Sequence[int]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return float(ordered[middle])
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def _canonical_json(value: Any) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _same_file_snapshot(left: os.stat_result, right: os.stat_result) -> bool:
    return (
        left.st_dev,
        left.st_ino,
        left.st_mode,
        left.st_size,
        left.st_mtime_ns,
        left.st_ctime_ns,
    ) == (
        right.st_dev,
        right.st_ino,
        right.st_mode,
        right.st_size,
        right.st_mtime_ns,
        right.st_ctime_ns,
    )


def _stable_file_sha256(path: Path) -> str:
    try:
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode):
            raise IsolationUnavailable(f"runtime identity includes a special file: {path}")
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            opened = os.fstat(handle.fileno())
            if not stat.S_ISREG(opened.st_mode) or not _same_file_snapshot(before, opened):
                raise IsolationUnavailable(f"runtime file changed while opening: {path}")
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
            closed = os.fstat(handle.fileno())
        after = path.lstat()
    except OSError as error:
        raise IsolationUnavailable(f"runtime file is unreadable: {path}: {error}") from error
    if not (
        _same_file_snapshot(before, closed)
        and _same_file_snapshot(before, after)
    ):
        raise IsolationUnavailable(f"runtime file changed while hashing: {path}")
    return digest.hexdigest()


def _stable_tree_sha256(root: Path) -> str:
    try:
        root = root.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise IsolationUnavailable(f"runtime tree is unavailable: {root}: {error}") from error
    try:
        root_stat = root.lstat()
    except OSError as error:
        raise IsolationUnavailable(f"runtime tree is unreadable: {root}: {error}") from error
    if not stat.S_ISDIR(root_stat.st_mode):
        raise IsolationUnavailable(f"runtime tree is not a directory: {root}")

    records: list[dict[str, str]] = []
    directories = [root]
    while directories:
        directory = directories.pop()
        try:
            before = directory.stat()
            with os.scandir(directory) as scan:
                entries = sorted(scan, key=lambda entry: os.fsencode(entry.name))
            for entry in entries:
                path = Path(entry.path)
                relative = path.relative_to(root).as_posix()
                item_stat = entry.stat(follow_symlinks=False)
                if stat.S_ISLNK(item_stat.st_mode):
                    target = os.readlink(entry.path)
                    if not _same_file_snapshot(item_stat, entry.stat(follow_symlinks=False)):
                        raise IsolationUnavailable(f"runtime symlink changed while hashing: {path}")
                    records.append({"path": relative, "type": "symlink", "target": target})
                elif stat.S_ISDIR(item_stat.st_mode):
                    records.append({"path": relative, "type": "directory"})
                    directories.append(path)
                elif stat.S_ISREG(item_stat.st_mode):
                    records.append(
                        {
                            "path": relative,
                            "type": "file",
                            "sha256": _stable_file_sha256(path),
                        }
                    )
                else:
                    raise IsolationUnavailable(
                        f"runtime tree includes a special file: {path}"
                    )
            after = directory.stat()
        except OSError as error:
            raise IsolationUnavailable(
                f"runtime tree is unreadable: {directory}: {error}"
            ) from error
        if not _same_file_snapshot(before, after):
            raise IsolationUnavailable(f"runtime directory changed while hashing: {directory}")
    records.sort(key=lambda item: os.fsencode(item["path"]))
    return hashlib.sha256(
        _canonical_json({"root": str(root), "entries": records})
    ).hexdigest()


def _identity_file(path: Path, *, executed_as: str | None = None) -> dict[str, str]:
    try:
        resolved = path.resolve(strict=True)
    except (OSError, RuntimeError) as error:
        raise IsolationUnavailable(f"runtime file is unavailable: {path}: {error}") from error
    result = {
        "path": str(path),
        "resolved_path": str(resolved),
        "sha256": _stable_file_sha256(resolved),
    }
    if executed_as is not None:
        result["executed_as"] = executed_as
    return result


def _runtime_identities(
    *,
    bwrap_override: str | None = None,
    candidate_path: Path | None = None,
    checkpoint_path: Path | None = None,
    bridge_path: Path | None = None,
) -> RuntimeIdentity:
    bwrap_path = _which_bwrap(bwrap_override)
    bwrap_file = Path(bwrap_path)
    executable_file = _identity_file(Path(sys.executable).resolve(strict=True))
    runtime = _runtime_profile()
    stdlib_tree = runtime.stdlib.resolve(strict=True)
    bridge_file = (bridge_path or _bridge_artifact()).resolve(strict=True)
    candidate = (candidate_path or _adaptive_candidate_artifact()).resolve(strict=True)
    checkpoint = checkpoint_path.resolve(strict=True) if checkpoint_path is not None else None
    interpreter_source = runtime.interpreter.resolve(strict=True)
    libraries = [
        _identity_file(path.resolve(strict=True))
        for path in sorted(set(runtime.libraries), key=lambda item: str(item))
    ]
    bridge_sha256 = _stable_file_sha256(bridge_file)
    command = _bwrap_base(
        bwrap_path=bwrap_path,
        candidate_path=candidate,
        bridge_path=bridge_file,
        checkpoint_path=checkpoint,
        candidate_mount_path="/candidate/pty002_adaptive_candidate.py",
        seccomp_fd=0,
        runtime=runtime,
        command_args=(
            "/candidate/pty002_adaptive_candidate.py",
            "<arm>",
            "/candidate/model.json",
        ),
    )
    seccomp_index = command.index("--seccomp")
    command[seccomp_index + 1] = "<seccomp-policy-fd>"
    runtime_payload = {
        "identity_version": "PTY-002-runtime-v2",
        "bwrap": _identity_file(bwrap_file, executed_as=bwrap_path),
        "python_executable": executable_file,
        "stdlib": {
            "path": str(stdlib_tree),
            "tree_sha256": _stable_tree_sha256(stdlib_tree),
        },
        "elf_interpreter": {
            "path": str(runtime.interpreter),
            "source": _identity_file(interpreter_source),
        },
        "dynamic_libraries": libraries,
        "candidate": {
            "mount_path": "/candidate/pty002_adaptive_candidate.py",
            "sha256": _stable_file_sha256(candidate),
        },
        "model": {
            "mount_path": "/candidate/model.json",
            "sha256": _stable_file_sha256(checkpoint) if checkpoint is not None else None,
        },
        "bridge": {
            "mount_path": "/candidate/pty002_wire.py",
            "sha256": bridge_sha256,
        },
        "sandbox": {
            "argv_template": command,
            "seccomp_sha256": hashlib.sha256(_seccomp_program()).hexdigest(),
            "launcher": {
                "close_fds": True,
                "pass_fds": ["seccomp-policy-fd"],
                "bufsize": 0,
                "environment": {},
                "worker_limits": {
                    "address_space_bytes": MEMORY_LIMIT_BYTES,
                    "cpu_seconds": WALL_TIME_SECONDS,
                    "core_bytes": 0,
                    "file_bytes": 0,
                    "open_files": 16,
                    "cpu_affinity": "lowest-available-cpu",
                },
            },
        },
    }
    prompt_sha256 = hashlib.sha256(
        b"PTY2\n" + PROMPT.encode("ascii") + b"\n"
    ).hexdigest()
    budget = {
        "development_worlds": DEVELOPMENT_WORLDS,
        "confirmatory_worlds": CONFIRMATORY_WORLDS,
        "record_bytes": MAX_RECORD_BYTES,
        "write_bytes": MAX_WRITE_BYTES,
        "write_total_bytes": MAX_WRITE_TOTAL,
        "read_bytes": MAX_READ_BYTES,
        "probes": MAX_PROBES,
        "goal_tasks": EVAL_TASKS,
        "action_windows": ACTION_WINDOWS,
        "noaction_windows": NO_ACTION_WINDOWS,
        "ticks": MAX_TICKS,
        "latency_min": LATENCY_MIN,
        "latency_max": LATENCY_MAX,
        "wall_time_seconds": WALL_TIME_SECONDS,
        "memory_bytes": MEMORY_LIMIT_BYTES,
        "context_tokens": CPU_TOKEN_LIMIT,
        "generated_tokens": GENERATED_TOKEN_LIMIT,
        "arms": ["A", "B0", "B", "B-reset"],
    }
    analysis = {
        "source_sha256": _stable_file_sha256(Path(__file__).resolve(strict=True)),
        "bootstrap_resamples": BOOTSTRAP_RESAMPLES,
        "bootstrap_seed": BOOTSTRAP_SEED,
        "arm_set": ["A", "B0", "B", "B-reset"],
    }
    return RuntimeIdentity(
        runtime_sha256=hashlib.sha256(_canonical_json(runtime_payload)).hexdigest(),
        bridge_sha256=bridge_sha256,
        prompt_sha256=prompt_sha256,
        budget_sha256=hashlib.sha256(_canonical_json(budget)).hexdigest(),
        analysis_sha256=hashlib.sha256(_canonical_json(analysis)).hexdigest(),
    )


def _adaptive_artifact_hashes(checkpoint_path: Path) -> dict[str, str]:
    paths = {
        "candidate_sha256": _adaptive_candidate_artifact(),
        "model_sha256": checkpoint_path,
        "trainer_sha256": _trainer_artifact(),
    }
    hashes: dict[str, str] = {}
    try:
        for name, path in paths.items():
            hashes[name] = _stable_file_sha256(path.resolve(strict=True))
        hashes["bridge_sha256"] = _stable_file_sha256(_bridge_artifact().resolve(strict=True))
    except (OSError, RuntimeError, IsolationUnavailable) as error:
        raise FrozenManifestError(f"adaptive artifact identity is unavailable: {error}") from error
    return hashes


def _canonical_model_provenance(checkpoint_path: Path) -> dict[str, Any]:
    try:
        checkpoint = checkpoint_path.resolve(strict=True)
        before = _stable_file_sha256(checkpoint)
        payload_bytes = checkpoint.read_bytes()
        after = _stable_file_sha256(checkpoint)
        if before != after or hashlib.sha256(payload_bytes).hexdigest() != before:
            raise FrozenManifestError("theta checkpoint changed while reading provenance")
        payload = json.loads(payload_bytes)
    except (OSError, RuntimeError, json.JSONDecodeError) as error:
        raise FrozenManifestError(f"theta checkpoint is unavailable or invalid: {error}") from error
    try:
        from folunar import pty002_adaptive_candidate as adaptive

        adaptive.ThetaModel.from_payload(payload)
    except (AttributeError, ImportError, TypeError, ValueError) as error:
        raise FrozenManifestError(f"theta checkpoint provenance is invalid: {error}") from error
    provenance = payload["provenance"]
    if (
        provenance.get("training_namespace") != adaptive.TRAINING_NAMESPACE
        or provenance.get("world_count") != 256
        or provenance.get("example_count") != 16_384
        or provenance.get("rows_per_world") != 64
    ):
        raise FrozenManifestError(
            "study checkpoint must be the canonical 256-world/16,384-row training artifact"
        )
    return provenance


def verify_local_manifest(
    *,
    mode: str,
    manifest_path: Path | None,
    expected_sha256: str | None,
    protocol_sha256: str | None,
    checkpoint_path: Path,
    bwrap_override: str | None = None,
) -> StudyManifest:
    """Verify a read-only local manifest against the current experiment inputs.

    This verifies byte identity and locally declared provenance only; it does not
    certify authorization, reservation ownership, or independent truth replay.
    """
    if mode not in {"development", "confirm"}:
        raise FrozenManifestError("mode must be development or confirm")
    if manifest_path is None:
        raise FrozenManifestError("a local frozen manifest path is required")
    if not isinstance(expected_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise FrozenManifestError("the exact manifest SHA256 is required on the CLI")
    if not isinstance(protocol_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", protocol_sha256):
        raise FrozenManifestError("the frozen protocol SHA256 is required on the CLI")

    try:
        manifest_stat = manifest_path.lstat()
        if not stat.S_ISREG(manifest_stat.st_mode) or manifest_stat.st_mode & 0o222:
            raise FrozenManifestError("manifest must be a regular read-only file")
        manifest_hash_before = _stable_file_sha256(manifest_path)
        manifest_payload = manifest_path.read_bytes()
        manifest_hash_after = _stable_file_sha256(manifest_path)
        manifest_stat_after = manifest_path.lstat()
    except FrozenManifestError:
        raise
    except (OSError, RuntimeError) as error:
        raise FrozenManifestError(f"local manifest is unavailable or changed: {error}") from error
    actual_manifest_sha256 = hashlib.sha256(manifest_payload).hexdigest()
    if (
        not stat.S_ISREG(manifest_stat_after.st_mode)
        or manifest_stat_after.st_mode & 0o222
        or manifest_hash_before != manifest_hash_after
        or actual_manifest_sha256 != manifest_hash_before
    ):
        raise FrozenManifestError("local manifest changed while being verified")
    if not hmac.compare_digest(actual_manifest_sha256, expected_sha256):
        raise FrozenManifestError("manifest bytes do not match the exact CLI SHA256")

    try:
        manifest = json.loads(manifest_payload)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise FrozenManifestError(f"local manifest is not valid JSON: {error}") from error
    if not isinstance(manifest, dict) or _canonical_json(manifest) != manifest_payload:
        raise FrozenManifestError("local manifest must use canonical JSON encoding")
    required_fields = {
        "schema_version",
        "provenance_scope",
        "mode",
        "protocol_version",
        "protocol_sha256",
        "runner_sha256",
        "candidate_sha256",
        "trainer_sha256",
        "bridge_sha256",
        "runtime_identity",
        "checkpoint_sha256",
        "model_provenance_sha256",
        "theta_provenance",
        "seed_master_key_hex",
        "seed_salt_hex",
        "seed_commitment",
        "reservation_id",
        "bootstrap_seed",
    }
    if set(manifest) != required_fields:
        raise FrozenManifestError("local manifest has missing or unknown fields")
    if type(manifest["schema_version"]) is not int or manifest["schema_version"] != 1:
        raise FrozenManifestError("unsupported local manifest schema version")
    if manifest["provenance_scope"] != "local_only":
        raise FrozenManifestError("manifest provenance scope must be local_only")
    if manifest["mode"] != mode:
        raise FrozenManifestError("manifest mode does not match the requested split")
    if manifest["protocol_version"] != PROTOCOL_VERSION:
        raise FrozenManifestError("manifest protocol version is not current")
    if (
        not isinstance(manifest["protocol_sha256"], str)
        or not re.fullmatch(r"[0-9a-f]{64}", manifest["protocol_sha256"])
        or not hmac.compare_digest(manifest["protocol_sha256"], protocol_sha256)
    ):
        raise FrozenManifestError("manifest protocol SHA256 does not match the CLI value")

    hash_fields = (
        "runner_sha256",
        "candidate_sha256",
        "trainer_sha256",
        "bridge_sha256",
        "checkpoint_sha256",
        "model_provenance_sha256",
        "seed_commitment",
    )
    if any(
        not isinstance(manifest[field_name], str)
        or not re.fullmatch(r"[0-9a-f]{64}", manifest[field_name])
        for field_name in hash_fields
    ):
        raise FrozenManifestError("manifest contains a malformed SHA256 field")

    runtime_fields = {
        "runtime_sha256",
        "bridge_sha256",
        "prompt_sha256",
        "budget_sha256",
        "analysis_sha256",
    }
    runtime_value = manifest["runtime_identity"]
    if (
        not isinstance(runtime_value, dict)
        or set(runtime_value) != runtime_fields
        or any(
            not isinstance(runtime_value[field_name], str)
            or not re.fullmatch(r"[0-9a-f]{64}", runtime_value[field_name])
            for field_name in runtime_fields
        )
    ):
        raise FrozenManifestError("manifest runtime identity fields are malformed")

    theta_fields = {
        "training_namespace",
        "seed_list_sha256",
        "world_count",
        "example_count",
        "rows_per_world",
        "optimizer_iterations_completed",
    }
    theta_value = manifest["theta_provenance"]
    if not isinstance(theta_value, dict) or set(theta_value) != theta_fields:
        raise FrozenManifestError("manifest theta provenance fields are malformed")
    try:
        from folunar import pty002_adaptive_candidate as adaptive

        runner_sha256 = _stable_file_sha256(_runner_artifact().resolve(strict=True))
        artifact_hashes = _adaptive_artifact_hashes(checkpoint_path)
        provenance = _canonical_model_provenance(checkpoint_path)
        runtime_identity = _runtime_identities(
            bwrap_override=bwrap_override,
            candidate_path=_adaptive_candidate_artifact(),
            checkpoint_path=checkpoint_path,
            bridge_path=_bridge_artifact(),
        )
    except (
        AttributeError,
        FrozenManifestError,
        ImportError,
        IsolationUnavailable,
        OSError,
        RuntimeError,
        TypeError,
        ValueError,
    ) as error:
        raise FrozenManifestError(f"current experiment identity is unavailable: {error}") from error

    actual_theta = {field_name: provenance.get(field_name) for field_name in theta_fields}
    expected_theta = {
        "training_namespace": adaptive.TRAINING_NAMESPACE,
        "seed_list_sha256": provenance.get("seed_list_sha256"),
        "world_count": adaptive.TRAIN_WORLD_COUNT,
        "example_count": adaptive.TRAIN_WORLD_COUNT * adaptive.ROWS_PER_WORLD,
        "rows_per_world": adaptive.ROWS_PER_WORLD,
        "optimizer_iterations_completed": adaptive.OPTIMIZER_PROVENANCE["iterations"],
    }
    if (
        not isinstance(expected_theta["seed_list_sha256"], str)
        or not re.fullmatch(r"[0-9a-f]{64}", expected_theta["seed_list_sha256"])
        or actual_theta != expected_theta
        or theta_value != expected_theta
        or any(
            type(theta_value[field_name]) is not int
            or type(actual_theta[field_name]) is not int
            for field_name in (
                "world_count",
                "example_count",
                "rows_per_world",
                "optimizer_iterations_completed",
            )
        )
    ):
        raise FrozenManifestError("manifest theta provenance IDs are not canonical training IDs")
    provenance_sha256 = hashlib.sha256(_canonical_json(provenance)).hexdigest()
    if not hmac.compare_digest(manifest["model_provenance_sha256"], provenance_sha256):
        raise FrozenManifestError("manifest theta provenance digest does not match checkpoint")
    if (
        manifest["runner_sha256"] != runner_sha256
        or manifest["candidate_sha256"] != artifact_hashes["candidate_sha256"]
        or manifest["trainer_sha256"] != artifact_hashes["trainer_sha256"]
        or manifest["bridge_sha256"] != artifact_hashes["bridge_sha256"]
        or manifest["bridge_sha256"] != runtime_identity.bridge_sha256
        or manifest["checkpoint_sha256"] != artifact_hashes["model_sha256"]
        or runtime_value != asdict(runtime_identity)
    ):
        raise FrozenManifestError("local manifest does not match current frozen artifact/runtime IDs")

    try:
        seed_key_hex = manifest["seed_master_key_hex"]
        seed_salt_hex = manifest["seed_salt_hex"]
        reservation_id = manifest["reservation_id"]
        if (
            not isinstance(seed_key_hex, str)
            or not re.fullmatch(r"[0-9a-f]{64}", seed_key_hex)
            or not isinstance(seed_salt_hex, str)
            or not re.fullmatch(r"[0-9a-f]{64}", seed_salt_hex)
        ):
            raise FrozenManifestError("split master key and salt must each be 32-byte lowercase hex")
        seed_key = bytes.fromhex(seed_key_hex)
        seed_salt = bytes.fromhex(seed_salt_hex)
        if type(manifest["bootstrap_seed"]) is not int or manifest["bootstrap_seed"] != BOOTSTRAP_SEED:
            raise FrozenManifestError("manifest bootstrap seed must equal the fixed protocol seed")
        reservation = uuid.UUID(reservation_id)
        if str(reservation) != reservation_id or reservation.version != 4:
            raise FrozenManifestError("reservation_id must be an explicit canonical UUIDv4")
    except (AttributeError, TypeError, ValueError) as error:
        raise FrozenManifestError(f"manifest seed or reservation fields are malformed: {error}") from error

    world_count = DEVELOPMENT_WORLDS if mode == "development" else CONFIRMATORY_WORLDS
    try:
        seeds = derive_world_seeds(seed_key, mode, world_count)
        computed_commitment = seed_vector_commitment(seeds, seed_salt)
    except (TypeError, ValueError) as error:
        raise FrozenManifestError(f"split seed commitment could not be verified: {error}") from error
    if not hmac.compare_digest(computed_commitment, manifest["seed_commitment"]):
        raise FrozenManifestError("manifest split seed vector commitment does not match")

    return StudyManifest(
        mode=mode,
        manifest_sha256=actual_manifest_sha256,
        protocol_sha256=manifest["protocol_sha256"],
        runner_sha256=runner_sha256,
        candidate_sha256=artifact_hashes["candidate_sha256"],
        runtime_identity=runtime_identity,
        seed_key=seed_key,
        seed_commitment=manifest["seed_commitment"],
        seed_salt=seed_salt,
        reservation_id=reservation_id,
        bootstrap_seed=manifest["bootstrap_seed"],
        model_sha256=artifact_hashes["model_sha256"],
        trainer_sha256=artifact_hashes["trainer_sha256"],
        model_provenance_sha256=provenance_sha256,
    )

def _raw_io_trace_matches(outcome: ArmOutcome) -> bool:
    reads: list[bytes] = []
    writes: list[bytes] = []
    try:
        for event in outcome.candidate_trace:
            direction = event["direction"]
            tick = event["tick"]
            payload_hex = event["bytes_hex"]
            if (
                direction not in {"read", "write"}
                or not isinstance(tick, int)
                or isinstance(tick, bool)
                or tick < 0
            ):
                return False
            payload = bytes.fromhex(payload_hex)
            if payload.hex() != payload_hex:
                return False
            (reads if direction == "read" else writes).append(payload)
    except (KeyError, TypeError, ValueError):
        return False
    return reads == outcome.raw_candidate_reads and writes == outcome.raw_candidate_writes


def _candidate_io_payload(outcome: ArmOutcome) -> bytes:
    reads = [
        {"tick": event.get("tick"), "bytes_hex": event.get("bytes_hex")}
        for event in outcome.candidate_trace
        if isinstance(event, dict) and event.get("direction") == "read"
    ]
    writes = [
        {"tick": event.get("tick"), "bytes_hex": event.get("bytes_hex")}
        for event in outcome.candidate_trace
        if isinstance(event, dict) and event.get("direction") == "write"
    ]
    return _canonical_json(
        {
            "bridge_operations_schema_version": 1,
            "transport_failure_reason": outcome.transport_failure_reason,
            "raw_candidate_reads": reads,
            "raw_candidate_writes": writes,
            "raw_candidate_read_chunks_hex": [
                payload.hex() for payload in outcome.raw_candidate_reads
            ],
            "raw_candidate_write_chunks_hex": [
                payload.hex() for payload in outcome.raw_candidate_writes
            ],
            "candidate_io_trace": outcome.candidate_trace,
            "partial_bridge_frames": [
                {
                    "tick": tick,
                    "direction": direction,
                    "bytes_hex": payload.hex(),
                    "bridge_data_pending": bridge_ready,
                    "failure_reason": outcome.transport_failure_reason,
                }
                for tick, direction, payload, bridge_ready
                in outcome.partial_bridge_frames
            ],
            "unacknowledged_bridge_frames": [
                {
                    "tick": tick,
                    "direction": direction,
                    "bytes_hex": payload.hex(),
                    "failure_reason": failure_reason,
                }
                for tick, direction, payload, failure_reason
                in outcome.unacknowledged_bridge_frames
            ],
            "bridge_operations": outcome.bridge_operations,
        }
    )


def verify_trace_bundle(output_dir: Path) -> bool:
    """Read back every trace artifact and verify the persisted hash root."""
    try:
        root_entries = list(output_dir.iterdir())
        if {path.name for path in root_entries} != {
            "traces",
            "trace-hashes.json",
            "study-record.json",
        }:
            return False
        traces_dir = output_dir / "traces"
        hash_path = output_dir / "trace-hashes.json"
        record_path = output_dir / "study-record.json"
        if traces_dir.is_symlink() or not traces_dir.is_dir():
            return False
        if any(path.is_symlink() or not path.is_file() for path in (hash_path, record_path)):
            return False
        hash_payload = hash_path.read_bytes()
        trace_hashes = json.loads(hash_payload)
        study_record = json.loads(record_path.read_bytes())
        if not isinstance(trace_hashes, dict) or _canonical_json(trace_hashes) != hash_payload:
            return False
        if not isinstance(study_record, dict):
            return False
        if hashlib.sha256(hash_payload).hexdigest() != study_record.get("trace_root_sha256"):
            return False
        world_count = study_record.get("worlds")
        world_results = study_record.get("world_results")
        if (
            not isinstance(world_count, int)
            or isinstance(world_count, bool)
            or world_count < 0
            or not isinstance(world_results, list)
            or len(world_results) != world_count
        ):
            return False
        world_indices: set[int] = set()
        expected_names: set[str] = set()
        for world in world_results:
            if not isinstance(world, dict) or not isinstance(world.get("arms"), dict):
                return False
            seed_index = world.get("seed_index")
            arms = world["arms"]
            if (
                not isinstance(seed_index, int)
                or isinstance(seed_index, bool)
                or seed_index < 0
                or set(arms) not in (
                    {"A", "B0", "B"},
                    {"A", "B0", "B", "B-reset"},
                )
            ):
                return False
            world_indices.add(seed_index)
            expected_names.add(f"{seed_index:02d}-world-plan.json")
            for arm in arms:
                prefix = f"{seed_index:02d}-{arm}"
                expected_names.update(
                    {
                        f"{prefix}-candidate.json",
                        f"{prefix}-evaluator.json",
                        f"{prefix}-candidate-io.json",
                    }
                )
        if world_indices != set(range(world_count)):
            return False
        if set(trace_hashes) != expected_names:
            return False
        trace_entries = list(traces_dir.iterdir())
        if any(path.is_symlink() or not path.is_file() for path in trace_entries):
            return False
        actual_names = {path.name for path in trace_entries}
        if actual_names != expected_names:
            return False
        for name, expected_hash in trace_hashes.items():
            if (
                not isinstance(name, str)
                or Path(name).name != name
                or not isinstance(expected_hash, str)
                or re.fullmatch(r"[0-9a-f]{64}", expected_hash) is None
            ):
                return False
            actual_hash = hashlib.sha256((traces_dir / name).read_bytes()).hexdigest()
            if not hmac.compare_digest(actual_hash, expected_hash):
                return False
        return True
    except (OSError, TypeError, ValueError, json.JSONDecodeError):
        return False

def run_study(
    *,
    mode: str,
    manifest_path: Path | None,
    manifest_sha256: str | None,
    protocol_sha256: str | None,
    checkpoint_path: Path,
    output_dir: Path,
    bwrap_override: str | None = None,
) -> dict[str, Any]:
    """Run a study with locally frozen candidate and theta provenance."""
    if output_dir.exists() or output_dir.is_symlink():
        raise PTY002Error("output directory must be new; refusing to overwrite traces")
    manifest = verify_local_manifest(
        mode=mode,
        manifest_path=manifest_path,
        expected_sha256=manifest_sha256,
        protocol_sha256=protocol_sha256,
        checkpoint_path=checkpoint_path,
        bwrap_override=bwrap_override,
    )
    verify_isolation(bwrap_override=bwrap_override)
    try:
        artifact_hashes_before = _adaptive_artifact_hashes(checkpoint_path)
        provenance_before = _canonical_model_provenance(checkpoint_path)
        provenance_sha256_before = hashlib.sha256(
            _canonical_json(provenance_before)
        ).hexdigest()
        runtime_identity_before = _runtime_identities(
            bwrap_override=bwrap_override,
            candidate_path=_adaptive_candidate_artifact(),
            checkpoint_path=checkpoint_path,
            bridge_path=_bridge_artifact(),
        )
    except (FrozenManifestError, IsolationUnavailable, OSError, RuntimeError) as error:
        raise FrozenManifestError(
            f"frozen artifact/runtime identity changed before seed use: {error}"
        ) from error
    if (
        artifact_hashes_before["candidate_sha256"] != manifest.candidate_sha256
        or artifact_hashes_before["model_sha256"] != manifest.model_sha256
        or artifact_hashes_before["trainer_sha256"] != manifest.trainer_sha256
        or provenance_sha256_before != manifest.model_provenance_sha256
        or runtime_identity_before != manifest.runtime_identity
    ):
        raise FrozenManifestError("frozen artifact/runtime identity changed before seed use")
    count = DEVELOPMENT_WORLDS if mode == "development" else CONFIRMATORY_WORLDS
    split = "development" if mode == "development" else "confirm"
    worlds: list[WorldOutcome] = []
    with _worker_artifact_snapshot(
        checkpoint_path,
        expected_candidate_sha256=manifest.candidate_sha256,
        expected_model_sha256=manifest.model_sha256,
        expected_bridge_sha256=artifact_hashes_before["bridge_sha256"],
    ) as (candidate_snapshot, model_snapshot, bridge_snapshot):
        seeds = derive_world_seeds(manifest.seed_key, split, count)
        if seed_vector_commitment(seeds, manifest.seed_salt) != manifest.seed_commitment:
            raise FrozenManifestError("seed commitment changed after manifest verification")
        output_dir.mkdir(parents=True, exist_ok=False)
        for index, seed in enumerate(seeds):
            worlds.append(
                _run_adaptive_world_snapshot(
                    seed,
                    seed_index=index,
                    candidate_path=candidate_snapshot,
                    checkpoint_path=model_snapshot,
                    bridge_path=bridge_snapshot,
                    bwrap_override=bwrap_override,
                )
            )
    summary = summarize_worlds(worlds, bootstrap_seed=manifest.bootstrap_seed)
    trace_hashes: dict[str, str] = {}
    traces_dir = output_dir / "traces"
    traces_dir.mkdir()
    for world in worlds:
        plan_path = traces_dir / f"{world.seed_index:02d}-world-plan.json"
        plan_payload = _canonical_json(world.hidden_world_plan)
        plan_path.write_bytes(plan_payload)
        trace_hashes[plan_path.name] = hashlib.sha256(plan_payload).hexdigest()
        for arm, outcome in world.arms.items():
            prefix = f"{world.seed_index:02d}-{arm}"
            candidate_payload = _canonical_json(outcome.candidate_trace)
            evaluator_payload = _canonical_json(outcome.evaluator_trace)
            candidate_io_payload = _candidate_io_payload(outcome)
            candidate_path = traces_dir / f"{prefix}-candidate.json"
            evaluator_path = traces_dir / f"{prefix}-evaluator.json"
            candidate_io_path = traces_dir / f"{prefix}-candidate-io.json"
            candidate_path.write_bytes(candidate_payload)
            evaluator_path.write_bytes(evaluator_payload)
            candidate_io_path.write_bytes(candidate_io_payload)
            trace_hashes[candidate_path.name] = hashlib.sha256(candidate_payload).hexdigest()
            trace_hashes[evaluator_path.name] = hashlib.sha256(evaluator_payload).hexdigest()
            trace_hashes[candidate_io_path.name] = hashlib.sha256(candidate_io_payload).hexdigest()
    root_payload = _canonical_json(dict(sorted(trace_hashes.items())))
    trace_root = hashlib.sha256(root_payload).hexdigest()
    (output_dir / "trace-hashes.json").write_bytes(root_payload)
    try:
        runtime_identity_after = _runtime_identities(
            bwrap_override=bwrap_override,
            candidate_path=_adaptive_candidate_artifact(),
            checkpoint_path=checkpoint_path,
            bridge_path=_bridge_artifact(),
        )
        artifact_hashes_after = _adaptive_artifact_hashes(checkpoint_path)
        provenance_after = _canonical_model_provenance(checkpoint_path)
        runtime_identity_valid = (
            runtime_identity_after == runtime_identity_before
            and artifact_hashes_after == artifact_hashes_before
            and hashlib.sha256(_canonical_json(provenance_after)).hexdigest()
            == provenance_sha256_before
        )
        runtime_identity_error = None
    except (FrozenManifestError, IsolationUnavailable, OSError, RuntimeError) as error:
        runtime_identity_after = None
        artifact_hashes_after = None
        runtime_identity_valid = False
        runtime_identity_error = str(error)
    summary["runtime_identity_before"] = asdict(runtime_identity_before)
    summary["runtime_identity_after"] = (
        asdict(runtime_identity_after) if runtime_identity_after is not None else None
    )
    summary["runtime_identity_valid"] = runtime_identity_valid
    summary["criteria"]["runtime_identity_valid"] = runtime_identity_valid
    summary["criteria_satisfied"] = all(summary["criteria"].values())
    study_record = {
        "protocol": PROTOCOL_VERSION,
        "generator": GENERATOR_VERSION,
        "mode": mode,
        "manifest_provenance_scope": "local_only",
        "manifest_sha256": manifest.manifest_sha256,
        "protocol_sha256": manifest.protocol_sha256,
        "candidate_sha256": manifest.candidate_sha256,
        "model_sha256": manifest.model_sha256,
        "trainer_sha256": manifest.trainer_sha256,
        "model_provenance_sha256": manifest.model_provenance_sha256,
        "runner_sha256": manifest.runner_sha256,
        "runtime_identity_before": asdict(runtime_identity_before),
        "runtime_identity_after": (
            asdict(runtime_identity_after) if runtime_identity_after is not None else None
        ),
        "runtime_identity_valid": runtime_identity_valid,
        "runtime_identity_error": runtime_identity_error,
        "artifact_identity_valid": artifact_hashes_after == artifact_hashes_before,
        "reservation_id": manifest.reservation_id,
        "seed_commitment": manifest.seed_commitment,
        "worlds": count,
        "world_results": [world_to_dict(world, include_traces=False) for world in worlds],
        "trace_root_sha256": trace_root,
        "bundle_self_consistent": False,
        "trace_bundle_readback_verified": False,
        "trace_bundle_verified": False,
        "trace_valid": False,
        "evaluator_truth_independently_recomputed": False,
        "external_root_anchored": False,
        "trace_status": "bundle_self_consistency_unverified",
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
    }
    record_path = output_dir / "study-record.json"
    record_path.write_bytes(_canonical_json(study_record))

    bundle_self_consistent = verify_trace_bundle(output_dir)
    _set_trace_bundle_verification(
        summary, bundle_self_consistent, verification_attempted=True
    )
    study_record["bundle_self_consistent"] = bundle_self_consistent
    study_record["trace_bundle_readback_verified"] = bundle_self_consistent
    study_record["trace_bundle_verified"] = summary["trace_bundle_verified"]
    study_record["trace_valid"] = summary["trace_valid"]
    study_record["trace_status"] = summary["trace_status"]
    study_record["summary"] = summary
    record_path.write_bytes(_canonical_json(study_record))

    bundle_self_consistent = bundle_self_consistent and verify_trace_bundle(output_dir)
    if not bundle_self_consistent:
        _set_trace_bundle_verification(
            summary, False, verification_attempted=True
        )
        study_record["bundle_self_consistent"] = False
        study_record["trace_bundle_readback_verified"] = False
        study_record["trace_bundle_verified"] = False
        study_record["trace_valid"] = False
        study_record["trace_status"] = summary["trace_status"]
        study_record["summary"] = summary
        record_path.write_bytes(_canonical_json(study_record))
    return study_record



def _public_outcome(item: ArmOutcome) -> dict[str, Any]:
    value = asdict(item)
    value.pop("raw_candidate_writes", None)
    value.pop("raw_candidate_reads", None)
    value.pop("candidate_trace", None)
    value.pop("bridge_operations", None)
    value.pop("evaluator_trace", None)
    partial_frames = value.pop("partial_bridge_frames")
    unacknowledged_frames = value.pop("unacknowledged_bridge_frames")
    value.update(
        task_success_rate=item.task_rate,
        task_success_numerator=item.task_successes,
        joint_prediction_success_numerator=item.joint_prediction_successes,
        action_true_event_denominator=item.action_true_events,
        action_nonce_correct_numerator=item.action_nonce_correct,
        primary_action_nonce_denominator=ACTION_WINDOWS,
        noaction_none_correct_numerator=item.noaction_none_correct,
        joint_prediction_rate=item.joint_prediction_rate,
        median_latency_absolute_error=_median(item.latency_abs_errors),
        action_nonce_sensitivity_conditional_on_true_event=(
            item.action_nonce_sensitivity_conditional_on_true_event
        ),
        action_ability_rate=item.action_ability_rate,
        goal_opportunity_denominator=EVAL_TASKS,
        action_opportunity_denominator=ACTION_WINDOWS,
        noaction_opportunity_denominator=NO_ACTION_WINDOWS,
        noaction_none_accuracy=item.noaction_none_accuracy,
        noaction_false_self_rate=item.noaction_false_self_rate,
        balanced_causal_accuracy=item.balanced_causal_accuracy,
        intended_record_parse_rate=item.intended_parse_rate,
        partial_bridge_frame_count=len(partial_frames),
        partial_bridge_frame_bytes=sum(len(frame[2]) for frame in partial_frames),
        unacknowledged_bridge_frame_count=len(unacknowledged_frames),
        unacknowledged_bridge_frame_bytes=sum(
            len(frame[2]) for frame in unacknowledged_frames
        ),
    )
    return value


def world_to_dict(world: WorldOutcome, *, include_traces: bool = True) -> dict[str, Any]:
    result: dict[str, Any] = {
        "seed_index": world.seed_index,
        "world_seed": world.world_seed,
        "arm_order": list(world.arm_order),
        "arms": {arm: _public_outcome(outcome) for arm, outcome in world.arms.items()},
        "paired_probe_writes_equal": world.paired_probe_writes_equal,
        "paired_probe_responses_equal": world.paired_probe_responses_equal,
    }
    if include_traces:
        result["candidate_traces"] = {
            arm: outcome.candidate_trace for arm, outcome in world.arms.items()
        }
        result["evaluator_traces"] = {
            arm: outcome.evaluator_trace for arm, outcome in world.arms.items()
        }
    return result
