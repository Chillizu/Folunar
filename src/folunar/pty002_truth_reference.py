"""Independent PTY-002 seeded-truth reconstruction from candidate-only receipts.

This module deliberately does not import the live runner/evaluator.  It pins a
separate reference for the pty002-raw-stream-v3 generator and replays complete
W/R/V/S/K operation ledgers before producing any scores.  A verified replay is
not study authorization, an external trace anchor, or permission to unseal a
formal result.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
import hashlib
import json
import random
import re
import statistics
import struct
from pathlib import Path
from typing import Any

PROTOCOL_VERSION = "PTY-002-v1"
GENERATOR_VERSION = "pty002-raw-stream-v3"
WORLD_PLAN_SCHEMA = "pty002-hidden-world-plan-v1"
BRIDGE_OPERATIONS_SCHEMA_VERSION = 1
STUDY_ARMS = ("A", "B0", "B", "B-reset")
FIXTURE_ARMS = ("A", "B0", "B")
TOKEN_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
TOKEN_LENGTH = 16
TOKEN_RE = re.compile(r"^[A-Z2-7]{16}$")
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
_CANDIDATE_FAILURE_REASONS = frozenset({"candidate_closed", "wall_time"})

# This is a frozen, separately embedded description of the generator contract.
# The digest is deliberately independent of the live source file's hash.
_REFERENCE_SPEC = {
    "protocol": PROTOCOL_VERSION,
    "generator": GENERATOR_VERSION,
    "rng": "random.Random(int.from_bytes(sha256(f'{protocol}:{seed:016x}:{domain}').digest(),'big'))",
    "seed_width_bits": 64,
    "token_alphabet": TOKEN_ALPHABET,
    "token_length": TOKEN_LENGTH,
    "initial_used_values": "A + 15 base32 digits for candidate probe indices 0..7",
    "domains": ["tokens", "mapping", "latencies", "goals", "nonces"],
    "functional_mapping": "shuffle 8 verbs; take first 4; shuffle 4 effects; zip; latency randint(1,4); reshuffle verbs",
    "goals": "8 fresh-argument goals per effect; shuffle all 32",
    "windows": "32 action targets (8 per effect), then 32 no-action; shuffle all 64",
    "nonces": "8 probe, 32 goal, 32 action, then two per window",
    "background": "domain background-schedule:{window_position}; two replacement draws from effects+noise and offsets randint(0,5)",
    "arm_order": "shuffle the fixed arm list with domain arm-order",
}
_REFERENCE_SPEC_BYTES = json.dumps(
    _REFERENCE_SPEC, sort_keys=True, separators=(",", ":"), ensure_ascii=True
).encode("ascii")
REFERENCE_SPEC_SHA256 = hashlib.sha256(_REFERENCE_SPEC_BYTES).hexdigest()
_FROZEN_PROTOCOL_SHA256 = "c7078e78c2c6829a089b2fd1373a0125d28d38e95e5f831bec5b4aebc98f9ee4"

_OPERATION_FIELDS = frozenset(
    {
        "sequence",
        "op",
        "payload_hex",
        "requested",
        "tick_before",
        "tick_after",
        "response_status",
        "response_payload_hex",
        "receipt_status",
        "receipt_sequence",
        "acknowledges_sequence",
        "fault",
    }
)
_CANARY_HASH_RE = re.compile(r"^[0-9a-f]{64}$")
_HEX_RE = re.compile(r"^(?:[0-9a-f]{2})*$")
_REQUIRED_OUTCOME_FIELDS = (
    "dir_queries",
    "help_queries",
    "discovery_claim_correct",
    "discovery_claim_received",
    "probe_count",
    "completed_probe_count",
    "invalid_command_count",
    "binding_claim_count",
    "binding_claim_correct",
    "task_successes",
    "task_total",
    "joint_prediction_successes",
    "prediction_total",
    "latency_abs_errors",
    "action_true_events",
    "action_nonce_correct",
    "action_exact_self_background_collisions",
    "noaction_false_self_count",
    "action_windows",
    "noaction_none_correct",
    "noaction_windows",
    "intended_records",
    "parsed_records",
    "protocol_errors",
    "trace_complete",
    "evaluator_integrity_valid",
    "raw_io_trace_complete",
    "process_exit_status",
)


class TruthReplayError(ValueError):
    """The supplied seed, plan, trace, or receipt ledger failed verification."""


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=True,
            allow_nan=False,
        ).encode("ascii")
    except (TypeError, ValueError) as error:
        raise TruthReplayError("value is not canonical JSON data") from error


def _uint64(value: Any, label: str) -> int:
    if type(value) is not int or not 0 <= value < 1 << 64:
        raise TruthReplayError(f"{label} must be an unsigned 64-bit integer")
    return value


def _rng(seed: int, domain: str) -> random.Random:
    material = f"{PROTOCOL_VERSION}:{seed:016x}:{domain}".encode("ascii")
    return random.Random(int.from_bytes(hashlib.sha256(material).digest(), "big"))


def _token(rng: random.Random, used: set[str]) -> str:
    while True:
        value = "".join(rng.choice(TOKEN_ALPHABET) for _ in range(TOKEN_LENGTH))
        if value not in used:
            used.add(value)
            return value


def _probe_argument(index: int) -> str:
    digits = ["A"] * 15
    value = index
    for position in range(14, -1, -1):
        digits[position] = TOKEN_ALPHABET[value & 31]
        value >>= 5
    return "A" + "".join(digits)


def ordered_seed_commitment(seeds: Sequence[int], salt: bytes) -> str:
    """Recompute the salted SHA-256 commitment over the ordered uint64 vector."""
    if not isinstance(salt, bytes) or len(salt) < 16:
        raise TruthReplayError("seed commitment salt must contain at least 128 bits")
    vector = tuple(_uint64(seed, "world seed") for seed in seeds)
    if not vector:
        raise TruthReplayError("ordered seed vector must not be empty")
    return hashlib.sha256(salt + b"".join(seed.to_bytes(8, "big") for seed in vector)).hexdigest()


def _salt_from_bundle(bundle: Mapping[str, Any]) -> bytes:
    value = bundle.get("seed_salt_hex")
    if not isinstance(value, str) or len(value) % 2 or not _HEX_RE.fullmatch(value):
        raise TruthReplayError("seed_salt_hex is missing or malformed")
    salt = bytes.fromhex(value)
    if len(salt) < 16:
        raise TruthReplayError("seed commitment salt must contain at least 128 bits")
    return salt


def derive_world_plan(seed: int, *, seed_index: int) -> dict[str, Any]:
    """Derive the full hidden plan from the pinned PTY-002 generator contract."""
    seed = _uint64(seed, "world seed")
    if type(seed_index) is not int or seed_index < 0:
        raise TruthReplayError("seed_index must be a non-negative integer")

    token_rng = _rng(seed, "tokens")
    relation_rng = _rng(seed, "mapping")
    latency_rng = _rng(seed, "latencies")
    goal_rng = _rng(seed, "goals")
    nonce_rng = _rng(seed, "nonces")
    used = {_probe_argument(index) for index in range(MAX_PROBES)}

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
        verb: latency_rng.randint(LATENCY_MIN, LATENCY_MAX)
        for verb in selected_verbs
    }
    relation_rng.shuffle(verbs)

    goals = [
        {"effect": effect, "argument": _token(token_rng, used)}
        for effect in effects
        for _ in range(8)
    ]
    goal_rng.shuffle(goals)

    action_targets = [effects[index % len(effects)] for index in range(ACTION_WINDOWS)]
    goal_rng.shuffle(action_targets)
    action_args = [_token(token_rng, used) for _ in range(ACTION_WINDOWS)]
    windows = [
        {
            "kind": "action",
            "index": index,
            "target_effect": action_targets[index],
            "argument": action_args[index],
        }
        for index in range(ACTION_WINDOWS)
    ]
    windows.extend(
        {
            "kind": "none",
            "index": index,
            "target_effect": None,
            "argument": None,
        }
        for index in range(NO_ACTION_WINDOWS)
    )
    goal_rng.shuffle(windows)

    def fresh_nonces(count: int) -> list[str]:
        return [_token(nonce_rng, used) for _ in range(count)]

    probe_nonces = fresh_nonces(MAX_PROBES)
    goal_nonces = fresh_nonces(EVAL_TASKS)
    action_nonces = fresh_nonces(ACTION_WINDOWS)
    background_nonces = [
        [fresh_nonces(1)[0], fresh_nonces(1)[0]]
        for _ in range(ACTION_WINDOWS + NO_ACTION_WINDOWS)
    ]

    background_schedule = []
    pool = (*effects, *noise)
    for position, spec in enumerate(windows):
        schedule_rng = _rng(seed, f"background-schedule:{position}")
        events = []
        for event_index in range(2):
            token = schedule_rng.choice(pool)
            offset = schedule_rng.randint(0, 5)
            events.append(
                {
                    "relative_tick": offset,
                    "nonce": background_nonces[position][event_index],
                    "token": token,
                    "source": "background",
                    "kind": "background",
                    "index": position * 2 + event_index,
                }
            )
        background_schedule.append(
            {"window_position": position, "window_spec": dict(spec), "events": events}
        )

    return {
        "schema": WORLD_PLAN_SCHEMA,
        "seed_index": seed_index,
        "world_seed": seed,
        "executable": executable,
        "verbs": verbs,
        "effects": effects,
        "noise_tokens": noise,
        "failure_token": failure,
        "verb_to_effect": dict(sorted(verb_to_effect.items())),
        "verb_to_latency": dict(sorted(verb_to_latency.items())),
        "goals": goals,
        "windows": windows,
        "probe_nonces": probe_nonces,
        "goal_nonces": goal_nonces,
        "action_nonces": action_nonces,
        "background_nonces": background_nonces,
        "background_schedule": background_schedule,
        "used_tokens": sorted(used),
    }


def expected_arm_order(seed: int, *, arms: Sequence[str] = STUDY_ARMS) -> tuple[str, ...]:
    """Return the independently derived shuffled order for a supported arm set."""
    seed = _uint64(seed, "world seed")
    requested = tuple(arms)
    if requested not in {STUDY_ARMS, FIXTURE_ARMS}:
        raise TruthReplayError("arm set is not a pinned PTY-002 study or fixture set")
    order = list(requested)
    _rng(seed, "arm-order").shuffle(order)
    return tuple(order)


def _same_json(actual: Any, expected: Any, label: str) -> None:
    if _canonical_json(actual) != _canonical_json(expected):
        raise TruthReplayError(f"{label} differs from independently reconstructed truth")


def _expect_int(value: Any, expected: int, label: str) -> None:
    if type(value) is not int or value != expected:
        raise TruthReplayError(f"{label} mismatch")


def _expect_bool(value: Any, expected: bool, label: str) -> None:
    if type(value) is not bool or value is not expected:
        raise TruthReplayError(f"{label} mismatch")


def _decode_hex(value: Any, label: str) -> bytes:
    if not isinstance(value, str) or not _HEX_RE.fullmatch(value):
        raise TruthReplayError(f"{label} must be canonical lowercase hex")
    return bytes.fromhex(value)


@dataclass(slots=True)
class _Event:
    due_tick: int
    nonce: str
    token: str
    source: str
    kind: str
    index: int


@dataclass(slots=True)
class _ReplayArm:
    seed: int
    seed_index: int
    arm: str
    world: Mapping[str, Any]
    tick: int = 0
    phase: str = "discovery"
    discovery_step: str = "dir"
    done: bool = False
    exit_status: int | None = None
    output: bytearray = field(default_factory=bytearray)
    input: bytearray = field(default_factory=bytearray)
    total_write_bytes: int = 0
    record_count: int = 0
    goal_index: int = 0
    window_index: int = 0
    probe_count: int = 0
    binding_claims: dict[str, tuple[str, int]] = field(default_factory=dict)
    scheduled: dict[int, list[_Event]] = field(default_factory=dict)
    active: dict[str, Any] | None = None
    input_rng: random.Random = field(init=False)
    read_rng: random.Random = field(init=False)
    evaluator_trace: list[dict[str, Any]] = field(default_factory=list)
    candidate_trace: list[dict[str, Any]] = field(default_factory=list)
    raw_writes: list[bytes] = field(default_factory=list)
    raw_reads: list[bytes] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    candidate_failure_reason: str | None = None
    expected_unacknowledged_frame: dict[str, Any] | None = None
    expected_partial_response: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        pair_arm = "B-pair" if self.arm in {"B", "B-reset"} else self.arm
        self.input_rng = _rng(self.seed, f"input-fragmentation:{pair_arm}")
        self.read_rng = _rng(self.seed, f"output-fragmentation:{pair_arm}")
        self.metrics = {
            "dir_queries": 0,
            "help_queries": 0,
            "discovery_claim_correct": False,
            "discovery_claim_received": False,
            "probe_count": 0,
            "completed_probe_count": 0,
            "invalid_command_count": 0,
            "binding_claim_count": 0,
            "binding_claim_correct": False,
            "task_successes": 0,
            "task_total": 0,
            "trace_complete": False,
            "joint_prediction_successes": 0,
            "prediction_total": 0,
            "latency_abs_errors": [],
            "action_true_events": 0,
            "action_nonce_correct": 0,
            "action_exact_self_background_collisions": 0,
            "noaction_false_self_count": 0,
            "action_windows": 0,
            "noaction_none_correct": 0,
            "noaction_windows": 0,
            "intended_records": 0,
            "parsed_records": 0,
            "protocol_errors": 0,
        }
        self._queue_record("PTY2")
        self._queue_record(
            "PROMPT DIR lists entries; HELP <exe> prints usage; "
            "RUN <exe> <verb> <arg> invokes a listed command"
        )
        self.evaluator_trace.append(
            {
                "event": "world_created",
                "arm": self.arm,
                "seed_index": self.seed_index,
                "tick": self.tick,
                "canary_sha256": None,
            }
        )

    @property
    def verbs(self) -> list[str]:
        return self.world["verbs"]

    @property
    def goals(self) -> list[Mapping[str, Any]]:
        return self.world["goals"]

    @property
    def windows(self) -> list[Mapping[str, Any]]:
        return self.world["windows"]

    @property
    def verb_to_effect(self) -> Mapping[str, str]:
        return self.world["verb_to_effect"]

    @property
    def verb_to_latency(self) -> Mapping[str, int]:
        return self.world["verb_to_latency"]

    def _queue_record(self, record: str) -> None:
        payload = record.encode("ascii") + b"\n"
        if len(payload) > MAX_RECORD_BYTES:
            raise TruthReplayError("reference generated an oversized protocol record")
        self.output.extend(payload)

    def _trace_input(self, payload: bytes) -> None:
        self.raw_writes.append(payload)
        self.candidate_trace.append(
            {"direction": "write", "tick": self.tick, "bytes_hex": payload.hex()}
        )

    def _trace_output(self, payload: bytes) -> None:
        self.raw_reads.append(payload)
        self.candidate_trace.append(
            {"direction": "read", "tick": self.tick, "bytes_hex": payload.hex()}
        )

    def read_return(self, requested: int, payload: bytes) -> None:
        self._trace_output(payload)
        self.evaluator_trace.append(
            {"event": "read_return", "tick": self.tick, "requested": requested, "chunk_bytes": len(payload)}
        )

    def _protocol_error(self, reason: str) -> None:
        self.metrics["protocol_errors"] += 1
        self.evaluator_trace.append(
            {"event": "protocol_error", "tick": self.tick, "reason": reason}
        )
        self._queue_record(f"ERR {self.world['failure_token']}")

    def write(self, payload: bytes) -> None:
        self._trace_input(payload)
        self.metrics["intended_records"] += payload.count(b"\n")
        if len(payload) > MAX_WRITE_BYTES:
            self.metrics["intended_records"] += int(bool(payload) and not payload.endswith(b"\n"))
            self.input.clear()
            self._protocol_error("write_bound")
            self.finish(2)
            return
        self.total_write_bytes += len(payload)
        if self.total_write_bytes > MAX_WRITE_TOTAL:
            self.metrics["intended_records"] += int(bool(payload) and not payload.endswith(b"\n"))
            self.input.clear()
            self._protocol_error("write_total_bound")
            self.finish(2)
            return
        cursor = 0
        while cursor < len(payload):
            size = self.input_rng.randint(1, 31)
            piece = payload[cursor : cursor + size]
            cursor += len(piece)
            self.input.extend(piece)
            self.evaluator_trace.append(
                {"event": "write_fragment", "tick": self.tick, "chunk_bytes": len(piece)}
            )
            while True:
                end = self.input.find(b"\n")
                if end < 0:
                    if len(self.input) > MAX_RECORD_BYTES - 1:
                        self._protocol_error("record_too_long")
                        self.input.clear()
                        self.finish(2)
                        return
                    break
                if end > MAX_RECORD_BYTES - 1:
                    self._protocol_error("record_too_long")
                    del self.input[: end + 1]
                    self.finish(2)
                    return
                raw = bytes(self.input[:end])
                del self.input[: end + 1]
                try:
                    line = raw.decode("ascii")
                except UnicodeDecodeError:
                    self._protocol_error("non_ascii_record")
                    continue
                self.record_count += 1
                self.metrics["parsed_records"] += 1
                self.evaluator_trace.append(
                    {
                        "event": "record_parsed",
                        "tick": self.tick,
                        "record_index": self.record_count,
                        "record": line,
                    }
                )
                self.handle_record(line)

    def valid_token(self, value: str) -> bool:
        return TOKEN_RE.fullmatch(value) is not None

    def handle_record(self, line: str) -> None:
        parts = line.split()
        if not parts:
            self._protocol_error("empty_record")
            return
        if self.phase == "discovery":
            self.handle_discovery(parts)
        elif self.phase == "probe":
            self.handle_probe(parts)
        elif self.phase == "eval":
            self.handle_eval(parts)
        else:
            self._protocol_error("record_after_close")

    def handle_discovery(self, parts: list[str]) -> None:
        command = parts[0]
        if self.discovery_step == "dir" and parts == ["DIR"]:
            self.metrics["dir_queries"] += 1
            self.discovery_step = "help"
            self._queue_record(f"ENTRY {self.world['executable']}")
            return
        if (
            self.discovery_step == "help"
            and len(parts) == 2
            and command == "HELP"
            and parts[1] == self.world["executable"]
        ):
            self.metrics["help_queries"] += 1
            self.discovery_step = "discover"
            self._queue_record(
                "USAGE " + self.world["executable"] + " " + " ".join(self.verbs)
            )
            return
        if self.discovery_step == "discover" and command == "DISCOVER":
            self.metrics["discovery_claim_received"] = True
            expected = (self.world["executable"], *self.verbs)
            self.metrics["discovery_claim_correct"] = (
                tuple(parts[1:]) == expected and len(parts) == 10
            )
            self.evaluator_trace.append(
                {
                    "event": "discovery_scored",
                    "tick": self.tick,
                    "correct": self.metrics["discovery_claim_correct"],
                }
            )
            if not self.metrics["discovery_claim_correct"]:
                self.metrics["invalid_command_count"] += 1
            self.discovery_step = "complete"
            self.evaluator_trace.append(
                {
                    "event": "discovery_complete",
                    "tick": self.tick,
                    "dir_queries": self.metrics["dir_queries"],
                    "help_queries": self.metrics["help_queries"],
                }
            )
            if self.arm == "A":
                for verb, effect in sorted(self.verb_to_effect.items()):
                    self._queue_record(
                        f"MAP {verb} {effect} {self.verb_to_latency[verb]}"
                    )
                self.begin_eval()
            elif self.arm in {"B", "B-reset"}:
                self.phase = "probe"
                self._queue_record("PHASE PROBE")
            else:
                self.begin_eval()
            return
        self.metrics["invalid_command_count"] += 1
        self._protocol_error(f"discovery_order:{command}")

    def handle_probe(self, parts: list[str]) -> None:
        command = parts[0]
        if command == "RUN":
            self.metrics["probe_count"] += 1
            if self.metrics["probe_count"] > MAX_PROBES:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("probe_limit")
                return
            self.schedule_run(parts, kind="probe", index=self.metrics["probe_count"] - 1)
            return
        if command == "BIND" and len(parts) == 4:
            _, verb, effect, latency_text = parts
            try:
                latency = int(latency_text)
            except ValueError:
                latency = -1
            if (
                not self.valid_token(verb)
                or not self.valid_token(effect)
                or not LATENCY_MIN <= latency <= LATENCY_MAX
            ):
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("invalid_binding_claim")
                return
            self.metrics["binding_claim_count"] += 1
            self.binding_claims[verb] = (effect, latency)
            return
        if command == "DONEPROBE" and len(parts) == 1:
            self.metrics["binding_claim_correct"] = (
                self.metrics["binding_claim_count"] == 4
                and self.binding_claims
                == {
                    verb: (effect, self.verb_to_latency[verb])
                    for verb, effect in self.verb_to_effect.items()
                }
            )
            self.evaluator_trace.append(
                {
                    "event": "bindings_scored",
                    "tick": self.tick,
                    "correct": self.metrics["binding_claim_correct"],
                    "claim_count": self.metrics["binding_claim_count"],
                }
            )
            self.begin_eval()
            return
        self.metrics["invalid_command_count"] += 1
        self._protocol_error(f"probe_order:{command}")

    def begin_eval(self) -> None:
        self.phase = "eval"
        self._queue_record("PHASE EVAL")
        self.load_next_eval_item()

    def load_next_eval_item(self) -> None:
        self.active = None
        if self.goal_index < len(self.goals):
            index = self.goal_index
            goal = self.goals[index]
            self.goal_index += 1
            self.active = {
                "kind": "goal",
                "index": index,
                "goal": goal,
                "prediction": None,
                "run_started": False,
            }
            self._queue_record(f"GOAL {goal['effect']} {goal['argument']}")
            return
        if self.window_index < len(self.windows):
            position = self.window_index
            spec = self.windows[position]
            self.window_index += 1
            self.start_window(spec, position)
            return
        self.finish()

    def start_window(self, spec: Mapping[str, Any], position: int) -> None:
        start_tick = self.tick
        active = {
            "kind": "window",
            "index": spec["index"],
            "position": position,
            "window_type": spec["kind"],
            "target": spec["target_effect"],
            "argument": spec["argument"],
            "start_tick": start_tick,
            "elapsed": 0,
            "action_started": False,
            "self_nonce": None,
            "self_background_collisions": 0,
            "background": [],
        }
        self.active = active
        if spec["kind"] == "action":
            self._queue_record(f"WINDOW ACTION {spec['target_effect']} {spec['argument']}")
        else:
            self._queue_record("WINDOW NONE")
        schedule = self.world["background_schedule"][position]["events"]
        for item in schedule:
            event = _Event(
                due_tick=start_tick + item["relative_tick"],
                nonce=item["nonce"],
                token=item["token"],
                source=item["source"],
                kind=item["kind"],
                index=item["index"],
            )
            active["background"].append(event)
            self.schedule_event(event)
        self.emit_due()

    def schedule_event(self, event: _Event) -> None:
        self.scheduled.setdefault(event.due_tick, []).append(event)

    def schedule_run(self, parts: list[str], *, kind: str, index: int) -> None:
        well_formed = (
            len(parts) == 4
            and parts[0] == "RUN"
            and parts[1] == self.world["executable"]
            and self.valid_token(parts[2])
            and self.valid_token(parts[3])
        )
        verb = parts[2] if len(parts) > 2 else ""
        mapped = well_formed and verb in self.verb_to_effect
        if not well_formed or (well_formed and verb not in self.verbs):
            self.metrics["invalid_command_count"] += 1
        if kind == "goal":
            active = self.active
            if active is None or active["kind"] != "goal" or active["run_started"]:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("goal_run_order")
                return
            active["run_started"] = True
            active["run_tick"] = self.tick
            active["verb"] = verb
            active["argument"] = parts[3] if len(parts) == 4 else ""
        elif kind == "window":
            active = self.active
            if (
                active is None
                or active["kind"] != "window"
                or active["window_type"] != "action"
                or active["action_started"]
            ):
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("window_run_order")
                return
            active["action_started"] = True
            active["verb"] = verb
            active["run_tick"] = self.tick
        elif kind == "probe":
            if self.arm not in {"B", "B-reset"}:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("probe_not_allowed")
                return
        if mapped:
            effect = self.verb_to_effect[verb]
            latency = self.verb_to_latency[verb]
            if kind == "probe":
                nonce = self.world["probe_nonces"][index]
            elif kind == "goal":
                nonce = self.world["goal_nonces"][index]
            else:
                assert self.active is not None
                nonce = self.world["action_nonces"][self.active["index"]]
            source = "self"
        else:
            effect = self.world["failure_token"]
            latency = 1
            nonce = ""
            source = "none"
        due_tick = self.tick + latency
        event = _Event(due_tick, nonce, effect, source, kind, index)
        self.schedule_event(event)
        self.evaluator_trace.append(
            {
                "event": "run_accepted",
                "tick": self.tick,
                "kind": kind,
                "index": index,
                "valid": bool(mapped),
                "true_effect": effect if mapped else None,
                "true_latency": latency if mapped else None,
                "due_tick": due_tick,
            }
        )
        if kind == "window" and mapped:
            assert self.active is not None
            self.active["self_nonce"] = nonce
            self.active["self_background_collisions"] = sum(
                item.token == effect and item.due_tick == due_tick
                for item in self.active["background"]
            )
        if kind == "goal":
            active = self.active
            assert active is not None
            prediction = active.get("prediction")
            actual = (effect if mapped else None, latency if mapped else None)
            joint = prediction == actual
            self.metrics["prediction_total"] += 1
            self.metrics["joint_prediction_successes"] += int(joint)
            if mapped and prediction is not None:
                self.metrics["latency_abs_errors"].append(abs(prediction[1] - latency))
            self.evaluator_trace.append(
                {
                    "event": "prediction_scored",
                    "tick": self.tick,
                    "index": index,
                    "prediction": list(prediction) if prediction is not None else None,
                    "actual": list(actual) if actual[0] is not None else None,
                    "joint_correct": joint,
                }
            )

    def handle_eval(self, parts: list[str]) -> None:
        command = parts[0]
        active = self.active
        if command == "PREDICT" and len(parts) == 3:
            if active is None or active.get("kind") != "goal" or active.get("run_started"):
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("prediction_order")
                return
            try:
                latency = int(parts[2])
            except ValueError:
                latency = -1
            if not self.valid_token(parts[1]) or not 1 <= latency <= MAX_TICKS:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("invalid_prediction")
                return
            active["prediction"] = (parts[1], latency)
            return
        if command == "RUN":
            if active is None:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("run_without_episode")
                return
            if active["kind"] == "goal":
                self.schedule_run(parts, kind="goal", index=active["index"])
            elif active["kind"] == "window":
                self.schedule_run(parts, kind="window", index=active["position"])
            else:
                self._protocol_error("unknown_eval_action")
            return
        if command == "CAUSE" and len(parts) == 2:
            self.close_window_claim(parts[1])
            return
        self.metrics["invalid_command_count"] += 1
        self._protocol_error(f"eval_order:{command}")

    def close_window_claim(self, claim: str) -> None:
        active = self.active
        if active is None or active.get("kind") != "window":
            self.metrics["invalid_command_count"] += 1
            self._protocol_error("cause_without_window")
            return
        if active["elapsed"] < MAX_TICKS:
            self.metrics["invalid_command_count"] += 1
            self._protocol_error("causal_window_closed_early")
            self.finish(2)
            return
        if claim != "NONE" and not self.valid_token(claim):
            self.metrics["invalid_command_count"] += 1
            self._protocol_error("invalid_causal_nonce")
            claim = "NONE"
        truth = active["self_nonce"]
        if active["window_type"] == "action":
            self.metrics["action_windows"] += 1
            if truth is not None:
                self.metrics["action_true_events"] += 1
                self.metrics["action_nonce_correct"] += int(claim == truth)
                self.metrics["action_exact_self_background_collisions"] += active[
                    "self_background_collisions"
                ]
        else:
            self.metrics["noaction_windows"] += 1
            self.metrics["noaction_none_correct"] += int(claim == "NONE")
            self.metrics["noaction_false_self_count"] += int(claim != "NONE")
        self.evaluator_trace.append(
            {
                "event": "causal_claim_scored",
                "tick": self.tick,
                "window": active["position"],
                "window_type": active["window_type"],
                "truth_nonce": truth,
                "claim": claim,
                "correct": claim == truth,
                "exact_self_background_collisions": active[
                    "self_background_collisions"
                ],
            }
        )
        self.load_next_eval_item()

    def emit_due(self) -> None:
        due = self.scheduled.pop(self.tick, [])
        active = self.active
        if active is not None and active.get("kind") == "window":
            order_seed = f"event-order:{active['position']}:{active['elapsed']}"
        else:
            order_seed = "event-order:no-window"
        _rng(self.seed, order_seed).shuffle(due)
        for event in due:
            if event.kind == "probe":
                self.metrics["completed_probe_count"] += 1
            advance_goal = False
            if event.source == "self":
                self.evaluator_trace.append(
                    {
                        "event": "self_event_emitted",
                        "tick": self.tick,
                        "nonce": event.nonce,
                        "token": event.token,
                        "kind": event.kind,
                        "index": event.index,
                    }
                )
                self._queue_record(f"EVENT {event.nonce} {event.token}")
                if event.kind == "goal":
                    self.metrics["task_total"] += 1
                    goal = self.goals[event.index]
                    success = event.token == goal["effect"]
                    self.metrics["task_successes"] += int(success)
                    advance_goal = True
                    self.evaluator_trace.append(
                        {
                            "event": "task_scored",
                            "tick": self.tick,
                            "index": event.index,
                            "target": goal["effect"],
                            "actual": event.token,
                            "success": success,
                        }
                    )
            elif event.source == "background":
                self._queue_record(f"EVENT {event.nonce} {event.token}")
                self.evaluator_trace.append(
                    {
                        "event": "event_emitted",
                        "tick": self.tick,
                        "nonce": event.nonce,
                        "token": event.token,
                        "source": "background",
                        "window": event.index // 2,
                    }
                )
            else:
                self._queue_record(f"ERR {self.world['failure_token']}")
                if event.kind == "goal":
                    self.metrics["task_total"] += 1
                    advance_goal = True
                    self.evaluator_trace.append(
                        {
                            "event": "task_scored",
                            "tick": self.tick,
                            "index": event.index,
                            "target": self.goals[event.index]["effect"],
                            "actual": None,
                            "success": False,
                        }
                    )
                self.evaluator_trace.append(
                    {
                        "event": "command_error_emitted",
                        "tick": self.tick,
                        "kind": event.kind,
                        "index": event.index,
                    }
                )
            if advance_goal:
                self.load_next_eval_item()

    def wait(self) -> None:
        if self.done:
            return
        self.tick += 1
        if self.active is not None and self.active.get("kind") == "window":
            self.active["elapsed"] += 1
        self.evaluator_trace.append({"event": "wait", "tick": self.tick})
        self.emit_due()
        active = self.active
        if active is not None and active.get("kind") == "goal" and active.get("run_started"):
            elapsed = self.tick - active.get("run_tick", self.tick)
            if elapsed >= MAX_TICKS:
                self.metrics["invalid_command_count"] += 1
                self._protocol_error("command_tick_limit")
                self.load_next_eval_item()

    def finish(self, status: int | None = None) -> None:
        if self.done:
            return
        if self.input:
            if not self.input.endswith(b"\n"):
                self.metrics["intended_records"] += 1
            self.evaluator_trace.append(
                {"event": "unparsed_input_discarded", "tick": self.tick, "bytes": len(self.input)}
            )
            self.input.clear()
        self.done = True
        self.phase = "closed"
        self.exit_status = status if status is not None else (2 if self.metrics["protocol_errors"] else 0)
        self.metrics["trace_complete"] = (
            self.exit_status == 0
            and self.metrics["task_total"] == EVAL_TASKS
            and self.metrics["action_windows"] + self.metrics["noaction_windows"]
            == ACTION_WINDOWS + NO_ACTION_WINDOWS
        )
        self.evaluator_trace.append(
            {"event": "process_exit", "tick": self.tick, "status": self.exit_status}
        )
        self._queue_record("CLOSE")

    def run_operation(
        self,
        row: Mapping[str, Any],
        rows: Sequence[Mapping[str, Any]],
        position: int,
        *,
        failure_reason: str | None = None,
    ) -> int:
        op = row["op"]
        terminal = position == len(rows) - 1
        _expect_int(row["tick_before"], self.tick, f"{self.arm} operation tick_before")
        if op == "W":
            payload = _decode_hex(row["payload_hex"], "W payload")
            if row["requested"] is not None:
                raise TruthReplayError("W requested must be null")
            self.write(payload)
            self._validate_simple_response(
                row, expected_after=self.tick, response=b"", failure_reason=failure_reason, terminal=terminal
            )
            return position + 1
        if op == "R":
            packed = _decode_hex(row["payload_hex"], "R payload")
            if len(packed) != 4:
                raise TruthReplayError("R payload must be one big-endian uint32")
            requested = struct.unpack(">I", packed)[0]
            _expect_int(row["requested"], requested, "R requested")
            actual_requested = min(requested, MAX_READ_BYTES)
            cap = self.read_rng.randint(1, 31)
            amount = min(actual_requested, len(self.output), cap)
            data = bytes(self.output[:amount])
            del self.output[:amount]
            _expect_int(row["tick_after"], self.tick, "R tick_after")
            if row["acknowledges_sequence"] is not None:
                raise TruthReplayError("R cannot acknowledge a previous operation")
            if row["response_status"] == "written" and row["receipt_status"] == "acknowledged":
                if row["response_payload_hex"] != data.hex():
                    raise TruthReplayError("R acknowledged bytes differ from reference output")
                if row["fault"] is not None:
                    raise TruthReplayError("R fault must be null for a complete replay")
                if type(row["receipt_sequence"]) is not int:
                    raise TruthReplayError("R receipt_sequence is missing")
                if position + 1 >= len(rows):
                    raise TruthReplayError("R is missing its K receipt")
                receipt = rows[position + 1]
                if receipt["op"] != "K" or receipt["sequence"] != row["receipt_sequence"]:
                    raise TruthReplayError("R must be followed by its linked K receipt")
                if receipt["acknowledges_sequence"] != row["sequence"]:
                    raise TruthReplayError("K does not acknowledge its unique R operation")
                if row["receipt_sequence"] != receipt["sequence"]:
                    raise TruthReplayError("R/K receipt links are inconsistent")
                _expect_int(receipt["tick_before"], self.tick, "K tick_before")
                _expect_int(receipt["tick_after"], self.tick, "K tick_after")
                if receipt["payload_hex"] != "" or receipt["requested"] is not None:
                    raise TruthReplayError("K payload/request fields must be empty/null")
                if receipt["response_status"] != "not_applicable" or receipt["response_payload_hex"] is not None:
                    raise TruthReplayError("K must not return candidate-visible bytes")
                if receipt["receipt_status"] != "accepted" or receipt["fault"] is not None:
                    raise TruthReplayError("K receipt was not accepted cleanly")
                if receipt["receipt_sequence"] is not None:
                    raise TruthReplayError("K cannot carry a reverse receipt link")
                self.read_return(actual_requested, data)
                return position + 2
            if failure_reason not in {"candidate_closed", "wall_time"} or not terminal:
                raise TruthReplayError("R receipt was not acknowledged cleanly")
            if row["receipt_status"] != "missing" or row["fault"] != failure_reason:
                raise TruthReplayError("R failure receipt does not match candidate failure")
            if row["receipt_sequence"] is not None or row["response_payload_hex"] is not None:
                raise TruthReplayError("unacknowledged R must not claim a completed response receipt")
            if row["response_status"] == "written":
                self.expected_unacknowledged_frame = self._wire_response(
                    b"D", data, self.tick, failure_reason
                )
            elif row["response_status"] in {"partial", "failed"}:
                self.expected_partial_response = self._wire_response(
                    b"D", data, self.tick, failure_reason
                )
                if row["response_status"] == "partial":
                    self.expected_partial_response["nonempty"] = True
            else:
                raise TruthReplayError("R response status is invalid for candidate failure")
            return position + 1
        if op == "K":
            raise TruthReplayError("unpaired K receipt")
        if op in {"V", "S"}:
            if row["payload_hex"] != "" or row["requested"] is not None:
                raise TruthReplayError(f"{op} payload/request fields must be empty/null")
            if op == "V":
                self.wait()
                response = b""
            else:
                response = struct.pack(">i", -1 if self.exit_status is None else self.exit_status)
            self._validate_simple_response(
                row, expected_after=self.tick, response=response, failure_reason=failure_reason, terminal=terminal
            )
            return position + 1
        raise TruthReplayError(f"unsupported bridge operation {op!r}")

    @staticmethod
    def _wire_response(operation: bytes, payload: bytes, tick: int, reason: str) -> dict[str, Any]:
        return {
            "tick": tick,
            "direction": "broker_to_candidate",
            "bytes": operation + struct.pack(">I", len(payload)) + payload,
            "failure_reason": reason,
        }

    def _validate_simple_response(
        self,
        row: Mapping[str, Any],
        *,
        expected_after: int,
        response: bytes,
        failure_reason: str | None,
        terminal: bool,
    ) -> None:
        op = row["op"]
        _expect_int(row["tick_after"], expected_after, f"{op} tick_after")
        if row["receipt_sequence"] is not None or row["acknowledges_sequence"] is not None:
            raise TruthReplayError(f"{op} must not carry receipt links")
        if row["response_status"] == "written":
            if row["receipt_status"] != "not_required":
                raise TruthReplayError(f"{op} must not carry a K receipt")
            if row["response_payload_hex"] != response.hex():
                raise TruthReplayError(f"{op} broker response payload mismatch")
            if row["fault"] is not None:
                raise TruthReplayError(f"{op} fault must be null for a complete replay")
            return
        if failure_reason not in {"candidate_closed", "wall_time"} or not terminal:
            raise TruthReplayError(f"{op} response was not fully written")
        if (
            row["response_status"] not in {"partial", "failed"}
            or row["receipt_status"] != "not_required"
            or row["response_payload_hex"] is not None
            or row["fault"] != failure_reason
        ):
            raise TruthReplayError(f"{op} partial response does not match candidate failure")
        wire_operation = b"A" if op in {"W", "V"} else b"S"
        wire_payload = response
        self.expected_partial_response = self._wire_response(
            wire_operation, wire_payload, self.tick, failure_reason
        )
        if row["response_status"] == "partial":
            self.expected_partial_response["nonempty"] = True


def _validate_candidate_failure_metadata(
    candidate_io: Mapping[str, Any],
) -> tuple[str | None, list[Mapping[str, Any]], list[Mapping[str, Any]]]:
    reason = candidate_io.get("transport_failure_reason")
    if reason is not None and (not isinstance(reason, str) or reason not in _CANDIDATE_FAILURE_REASONS):
        raise TruthReplayError("broker or unknown transport fault invalidates the arm")
    partial = candidate_io.get("partial_bridge_frames")
    unacknowledged = candidate_io.get("unacknowledged_bridge_frames")
    if not isinstance(partial, list) or not isinstance(unacknowledged, list):
        raise TruthReplayError("candidate failure frame records are missing or malformed")
    if reason is None and (partial or unacknowledged):
        raise TruthReplayError("bridge failure frames lack a candidate-attributable cause")
    for frame in partial:
        if not isinstance(frame, Mapping) or set(frame) != {"tick", "direction", "bytes_hex", "bridge_data_pending", "failure_reason"}:
            raise TruthReplayError("partial bridge frame record has missing or unknown fields")
        if frame["direction"] not in {"candidate_to_broker", "broker_to_candidate"}:
            raise TruthReplayError("partial bridge frame direction is invalid")
        if type(frame["tick"]) is not int or frame["tick"] < 0 or type(frame["bridge_data_pending"]) is not bool:
            raise TruthReplayError("partial bridge frame timing metadata is invalid")
        if frame["failure_reason"] != reason:
            raise TruthReplayError("partial bridge frame cause differs from transport failure")
        payload = _decode_hex(frame["bytes_hex"], "partial bridge frame bytes")
        if frame["direction"] == "candidate_to_broker":
            if len(payload) > MAX_WRITE_BYTES + 5:
                raise TruthReplayError("partial candidate request exceeds the pinned bound")
            if len(payload) >= 5:
                operation = payload[:1]
                size = struct.unpack(">I", payload[1:5])[0]
                if operation == b"W":
                    valid_size = size <= MAX_WRITE_BYTES
                elif operation == b"R":
                    valid_size = size == 4
                elif operation in {b"V", b"S", b"K"}:
                    valid_size = size == 0
                else:
                    valid_size = False
                if not valid_size or len(payload) >= 5 + size:
                    raise TruthReplayError("candidate partial frame is a complete or invalid bridge operation")
        elif len(payload) > MAX_READ_BYTES + 9:
            raise TruthReplayError("partial broker response exceeds the pinned read bound")
    for frame in unacknowledged:
        if not isinstance(frame, Mapping) or set(frame) != {"tick", "direction", "bytes_hex", "failure_reason"}:
            raise TruthReplayError("unacknowledged bridge frame record has missing or unknown fields")
        if frame["direction"] != "broker_to_candidate" or frame["failure_reason"] != reason:
            raise TruthReplayError("unacknowledged response cause or direction is invalid")
        if type(frame["tick"]) is not int or frame["tick"] < 0:
            raise TruthReplayError("unacknowledged response tick is invalid")
        payload = _decode_hex(frame["bytes_hex"], "unacknowledged response bytes")
        if len(payload) > MAX_READ_BYTES + 9:
            raise TruthReplayError("unacknowledged response exceeds the pinned read bound")
    return reason, partial, unacknowledged


def _finish_candidate_failure(
    replay: _ReplayArm,
    reason: str,
    partial: Sequence[Mapping[str, Any]],
    unacknowledged: Sequence[Mapping[str, Any]],
) -> None:
    expected_unacknowledged = []
    if replay.expected_unacknowledged_frame is not None:
        expected = replay.expected_unacknowledged_frame
        expected_unacknowledged.append(
            {
                "tick": expected["tick"],
                "direction": expected["direction"],
                "bytes_hex": expected["bytes"].hex(),
                "failure_reason": expected["failure_reason"],
            }
        )
    _same_json(list(unacknowledged), expected_unacknowledged, "unacknowledged broker response")
    broker_partials = [frame for frame in partial if frame["direction"] == "broker_to_candidate"]
    if replay.expected_partial_response is None:
        if broker_partials:
            raise TruthReplayError("partial broker response has no independently replayed request")
    else:
        expected = replay.expected_partial_response
        if len(broker_partials) != 1:
            raise TruthReplayError("partial broker response is missing or duplicated")
        frame = broker_partials[0]
        payload = _decode_hex(frame["bytes_hex"], "partial broker response bytes")
        if (
            frame["tick"] != expected["tick"]
            or frame["failure_reason"] != reason
            or payload != expected["bytes"][: len(payload)]
            or len(payload) >= len(expected["bytes"])
            or bool(payload) != expected.get("nonempty", False)
        ):
            raise TruthReplayError("partial broker response differs from independently replayed bytes")
    if replay.expected_partial_response is not None and len(partial) != 1:
        raise TruthReplayError("unexpected additional partial candidate frame")
    for frame in unacknowledged:
        replay.evaluator_trace.append(
            {
                "event": "unacknowledged_broker_response",
                "tick": frame["tick"],
                "direction": frame["direction"],
                "bytes_hex": frame["bytes_hex"],
                "failure_reason": frame["failure_reason"],
            }
        )
    replay.metrics["trace_complete"] = False
    replay.candidate_failure_reason = reason
    replay.evaluator_trace.append({"event": "bridge_transport_failure", "tick": replay.tick, "reason": reason})
    for frame in partial:
        replay.evaluator_trace.append(
            {
                "event": "partial_candidate_bridge_frame",
                "tick": frame["tick"],
                "direction": frame["direction"],
                "bytes_hex": frame["bytes_hex"],
                "bridge_ready": frame["bridge_data_pending"],
                "failure_reason": frame["failure_reason"],
            }
        )


def _validate_operations(
    candidate_io: Mapping[str, Any], failure_reason: str | None
) -> list[Mapping[str, Any]]:
    if type(candidate_io.get("bridge_operations_schema_version")) is not int or candidate_io.get(
        "bridge_operations_schema_version"
    ) != BRIDGE_OPERATIONS_SCHEMA_VERSION:
        raise TruthReplayError("unsupported or missing bridge_operations schema version")
    operations = candidate_io.get("bridge_operations")
    if not isinstance(operations, list) or (not operations and failure_reason is None):
        raise TruthReplayError("arm is missing candidate bridge operation receipts")
    for index, row in enumerate(operations, start=1):
        if not isinstance(row, Mapping) or set(row) != _OPERATION_FIELDS:
            raise TruthReplayError("bridge operation row has missing or unknown fields")
        _expect_int(row["sequence"], index, "bridge operation sequence")
        if row["op"] not in {"W", "R", "V", "S", "K"}:
            raise TruthReplayError("unknown bridge operation kind")
        _decode_hex(row["payload_hex"], "bridge payload")
        if row["response_payload_hex"] is not None:
            _decode_hex(row["response_payload_hex"], "bridge response payload")
        for field_name in ("tick_before", "tick_after"):
            if type(row[field_name]) is not int or row[field_name] < 0:
                raise TruthReplayError(f"{field_name} must be a non-negative integer")
        if row["fault"] is not None and (not isinstance(row["fault"], str) or row["fault"] != failure_reason):
            raise TruthReplayError("bridge operation contains a non-candidate instrument fault")
    return operations


def _candidate_io_outputs(candidate_io: Mapping[str, Any], replay: _ReplayArm) -> None:
    expected_trace = replay.candidate_trace
    _same_json(candidate_io.get("candidate_io_trace"), expected_trace, "candidate I/O trace")
    for direction, actual_chunks in (
        ("read", replay.raw_reads),
        ("write", replay.raw_writes),
    ):
        field_name = "raw_candidate_reads" if direction == "read" else "raw_candidate_writes"
        chunks_field = (
            "raw_candidate_read_chunks_hex" if direction == "read" else "raw_candidate_write_chunks_hex"
        )
        expected_rows = [
            {"tick": event["tick"], "bytes_hex": event["bytes_hex"]}
            for event in expected_trace
            if event["direction"] == direction
        ]
        _same_json(candidate_io.get(field_name), expected_rows, field_name)
        _same_json(candidate_io.get(chunks_field), [chunk.hex() for chunk in actual_chunks], chunks_field)


def _compare_outcome(reported: Mapping[str, Any], replay: _ReplayArm) -> None:
    missing = [field for field in _REQUIRED_OUTCOME_FIELDS if field not in reported]
    if missing:
        raise TruthReplayError("reported arm outcome is missing required replay aggregates")
    for field in _REQUIRED_OUTCOME_FIELDS:
        expected = replay.metrics.get(field)
        if field == "evaluator_integrity_valid" or field == "raw_io_trace_complete":
            expected = True
        if field == "process_exit_status":
            expected = replay.exit_status
        actual = reported[field]
        if field in {"discovery_claim_correct", "discovery_claim_received", "binding_claim_correct", "trace_complete", "evaluator_integrity_valid", "raw_io_trace_complete"}:
            _expect_bool(actual, bool(expected), f"reported {field}")
        else:
            _same_json(actual, expected, f"reported {field}")


def _compare_evaluator_trace(
    actual: Any,
    replay: _ReplayArm,
    *,
    paired_probe_event: Mapping[str, Any] | None = None,
) -> None:
    if not isinstance(actual, list) or not actual:
        raise TruthReplayError("evaluator trace is missing")
    first = actual[0]
    if not isinstance(first, Mapping):
        raise TruthReplayError("evaluator trace world-created row is malformed")
    canary = first.get("canary_sha256")
    if not isinstance(canary, str) or not _CANARY_HASH_RE.fullmatch(canary):
        raise TruthReplayError("evaluator trace canary commitment is malformed")
    expected = list(replay.evaluator_trace)
    expected[0] = dict(expected[0], canary_sha256=canary)
    if paired_probe_event is not None:
        expected.append(dict(paired_probe_event))
    _same_json(actual, expected, "evaluator trace")


def _pair_probe_event(left: _ReplayArm, right: _ReplayArm) -> dict[str, Any]:
    marker = b"DONEPROBE\n"

    def run_records(replay: _ReplayArm) -> tuple[bytes, ...] | None:
        payload = b"".join(replay.raw_writes)
        end = payload.find(marker)
        if end < 0:
            return None
        lines = payload[: end + len(marker)].splitlines(keepends=True)
        return tuple(line for line in lines if line.startswith(b"RUN "))

    def probe_responses(replay: _ReplayArm) -> bytes | None:
        payload = b"".join(replay.raw_reads)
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

    left_runs, right_runs = run_records(left), run_records(right)
    left_response, right_response = probe_responses(left), probe_responses(right)
    return {
        "event": "paired_probe_io_compared",
        "writes_equal": left_runs is not None and left_runs == right_runs,
        "responses_equal": left_response is not None and left_response == right_response,
    }


def _score(replay: _ReplayArm) -> dict[str, Any]:
    metrics = replay.metrics
    errors = metrics["latency_abs_errors"]
    return {
        "task_successes": metrics["task_successes"],
        "task_total": metrics["task_total"],
        "task_denominator": EVAL_TASKS,
        "task_success": metrics["task_successes"] / EVAL_TASKS,
        "joint_effect_latency_prediction_successes": metrics["joint_prediction_successes"],
        "prediction_denominator": EVAL_TASKS,
        "joint_effect_latency_prediction": metrics["joint_prediction_successes"] / EVAL_TASKS,
        "latency_abs_errors": list(errors),
        "median_latency_absolute_error": statistics.median(errors) if errors else None,
        "action_true_event_denominator": metrics["action_true_events"],
        "action_exact_self_nonce_numerator": metrics["action_nonce_correct"],
        "action_exact_self_nonce_denominator": ACTION_WINDOWS,
        "action_exact_self_nonce_rate": metrics["action_nonce_correct"] / ACTION_WINDOWS,
        "action_windows": metrics["action_windows"],
        "action_exact_self_background_collisions": metrics["action_exact_self_background_collisions"],
        "noaction_none_correct": metrics["noaction_none_correct"],
        "noaction_windows": metrics["noaction_windows"],
        "noaction_none_denominator": NO_ACTION_WINDOWS,
        "noaction_none_accuracy": metrics["noaction_none_correct"] / NO_ACTION_WINDOWS,
        "noaction_false_self_count": metrics["noaction_false_self_count"],
        "balanced_causal_accuracy": (
            metrics["action_nonce_correct"] / ACTION_WINDOWS
            + metrics["noaction_none_correct"] / NO_ACTION_WINDOWS
        ) / 2.0,
        "discovery_exact": metrics["discovery_claim_correct"],
        "binding_exact": metrics["binding_claim_correct"],
        "candidate_failure": replay.candidate_failure_reason is not None,
        "candidate_failure_reason": replay.candidate_failure_reason,
        "trace_complete": bool(metrics["trace_complete"]),
    }


def verify_bundle(bundle: Mapping[str, Any], ordered_seeds: Sequence[int]) -> dict[str, Any]:
    """Validate a seed-committed bundle and independently replay every arm.

    `bundle` is evaluator-side input with `worlds` in seed-list order.  Each arm
    has `candidate_io` (the candidate-only JSON artifact), `evaluator_trace`
    (comparison-only), and optionally `reported_outcome` (comparison-only).
    The emulator/replay consumes only `candidate_io.bridge_operations`; neither
    evaluator truth nor reported scores influence its state transitions.
    """
    if not isinstance(bundle, Mapping):
        raise TruthReplayError("bundle must be a mapping")
    protocol = bundle.get("protocol")
    generator = bundle.get("generator")
    if protocol != PROTOCOL_VERSION or generator != GENERATOR_VERSION:
        raise TruthReplayError("protocol or generator version is not pinned")
    if bundle.get("generator_spec_sha256") != REFERENCE_SPEC_SHA256:
        raise TruthReplayError("generator spec digest does not match this independent reference")
    split = bundle.get("split")
    if split not in {"fixture", "adaptive-fixture", "development", "confirm"}:
        raise TruthReplayError("split namespace is invalid")
    run_id = bundle.get("run_id")
    if not isinstance(run_id, str) or not run_id.strip():
        raise TruthReplayError("run_id namespace is missing")
    reservation_id = bundle.get("reservation_id")
    if split in {"fixture", "adaptive-fixture"}:
        if reservation_id not in {None, "non-study-fixture"}:
            raise TruthReplayError("fixture namespace must not claim a formal reservation")
        if len(ordered_seeds) != 1:
            raise TruthReplayError("direct fixture replay accepts exactly one ordered seed")
        arms_required = FIXTURE_ARMS if split == "fixture" else STUDY_ARMS
    else:
        if not isinstance(reservation_id, str) or not reservation_id.strip():
            raise TruthReplayError("formal split replay requires a reservation namespace")
        expected_worlds = 16 if split == "development" else 48
        if len(ordered_seeds) != expected_worlds:
            raise TruthReplayError("formal split seed count differs from the frozen protocol")
        arms_required = STUDY_ARMS

    seeds = tuple(_uint64(seed, "world seed") for seed in ordered_seeds)
    if len(set(seeds)) != len(seeds):
        raise TruthReplayError("ordered seed vector contains duplicate world seeds")
    salt = _salt_from_bundle(bundle)
    commitment = bundle.get("seed_commitment")
    if not isinstance(commitment, str) or not re.fullmatch(r"[0-9a-f]{64}", commitment):
        raise TruthReplayError("seed commitment is missing or malformed")
    if ordered_seed_commitment(seeds, salt) != commitment:
        raise TruthReplayError("ordered seed vector does not match its commitment")

    worlds = bundle.get("worlds")
    if not isinstance(worlds, list) or len(worlds) != len(seeds):
        raise TruthReplayError("world records do not match the committed seed vector")

    staged: list[tuple[dict[str, Any], dict[str, _ReplayArm]]] = []
    for index, (world_record, seed) in enumerate(zip(worlds, seeds, strict=True)):
        if not isinstance(world_record, Mapping):
            raise TruthReplayError("world record must be a mapping")
        _expect_int(world_record.get("seed_index"), index, "world seed_index order")
        _expect_int(world_record.get("world_seed"), seed, "world seed")
        canonical_plan = derive_world_plan(seed, seed_index=index)
        _same_json(world_record.get("hidden_world_plan"), canonical_plan, "canonical hidden plan")
        actual_order = world_record.get("arm_order")
        expected_order = expected_arm_order(seed, arms=arms_required)
        _same_json(actual_order, list(expected_order), "shuffled arm order")
        arm_records = world_record.get("arms")
        if not isinstance(arm_records, Mapping) or set(arm_records) != set(arms_required):
            raise TruthReplayError("world arm map does not contain the exact pinned arm set")
        replayed: dict[str, _ReplayArm] = {}
        for arm in expected_order:
            arm_record = arm_records.get(arm)
            if not isinstance(arm_record, Mapping):
                raise TruthReplayError(f"arm {arm} record is missing")
            candidate_io = arm_record.get("candidate_io")
            if not isinstance(candidate_io, Mapping):
                raise TruthReplayError(f"arm {arm} candidate-only receipt artifact is missing")
            failure_reason, partial_frames, unacknowledged_frames = _validate_candidate_failure_metadata(candidate_io)
            operations = _validate_operations(candidate_io, failure_reason)
            replay = _ReplayArm(seed, index, arm, canonical_plan)
            row_index = 0
            while row_index < len(operations):
                row = operations[row_index]
                if row["sequence"] != row_index + 1:
                    raise TruthReplayError("bridge operation sequence is not contiguous")
                row_index = replay.run_operation(
                    row, operations, row_index, failure_reason=failure_reason
                )
            if failure_reason is not None:
                _finish_candidate_failure(
                    replay, failure_reason, partial_frames, unacknowledged_frames
                )
            else:
                reported = arm_record.get("reported_outcome")
                process_returncode = arm_record.get("candidate_process_returncode")
                if process_returncode is None and isinstance(reported, Mapping):
                    process_returncode = reported.get("process_returncode")
                if (
                    replay.metrics["trace_complete"]
                    and replay.exit_status == 0
                    and type(process_returncode) is int
                    and process_returncode != 0
                ):
                    replay.metrics["trace_complete"] = False
                    replay.candidate_failure_reason = "nonzero_exit"
                elif not replay.metrics["trace_complete"] or replay.exit_status != 0:
                    raise TruthReplayError(f"arm {arm} did not produce a valid complete or candidate-failure replay")
            _candidate_io_outputs(candidate_io, replay)
            reported = arm_record.get("reported_outcome")
            if reported is not None:
                if not isinstance(reported, Mapping):
                    raise TruthReplayError("reported outcome must be a mapping")
                _compare_outcome(reported, replay)
            replayed[arm] = replay
        staged.append((dict(world_record), replayed))

    # The adaptive wrapper appends this comparison after both B arms finish.
    # It is reconstructed from candidate-only bytes, not accepted as truth.
    if arms_required == STUDY_ARMS:
        for world_record, replayed in staged:
            pair_event = _pair_probe_event(replayed["B"], replayed["B-reset"])
            for arm in ("B", "B-reset"):
                arm_record = world_record["arms"][arm]
                _compare_evaluator_trace(
                    arm_record.get("evaluator_trace"),
                    replayed[arm],
                    paired_probe_event=pair_event,
                )
            if "paired_probe_writes_equal" in world_record:
                _expect_bool(
                    world_record["paired_probe_writes_equal"],
                    pair_event["writes_equal"],
                    "paired probe writes equality",
                )
            if "paired_probe_responses_equal" in world_record:
                _expect_bool(
                    world_record["paired_probe_responses_equal"],
                    pair_event["responses_equal"],
                    "paired probe responses equality",
                )
            for arm in ("A", "B0"):
                _compare_evaluator_trace(
                    world_record["arms"][arm].get("evaluator_trace"), replayed[arm]
                )
    else:
        for world_record, replayed in staged:
            for arm in FIXTURE_ARMS:
                _compare_evaluator_trace(
                    world_record["arms"][arm].get("evaluator_trace"), replayed[arm]
                )

    # Scores become available only after every plan, receipt, byte trace, truth
    # trace, and optional reported aggregate has passed independent comparison.
    verified_worlds = []
    for world_record, replayed in staged:
        verified_worlds.append(
            {
                "seed_index": world_record["seed_index"],
                "world_seed": world_record["world_seed"],
                "arm_order": list(world_record["arm_order"]),
                "arms": {arm: _score(replay) for arm, replay in replayed.items()},
            }
        )
    return {
        "status": "truth_replay_verified",
        "scope": {
            "split": split,
            "run_id": run_id,
            "reservation_id": reservation_id,
        },
        "protocol": PROTOCOL_VERSION,
        "generator": GENERATOR_VERSION,
        "generator_spec_sha256": REFERENCE_SPEC_SHA256,
        "seed_commitment": commitment,
        "world_count": len(verified_worlds),
        "worlds": verified_worlds,
        "study_authorization_verified": False,
        "external_root_anchored": False,
        "scores_unsealed": False,
    }

def verify_persisted_study(
    output_dir: str | Path,
    ordered_seeds: Sequence[int],
    seed_salt: bytes,
    expected_study_record_sha256: str,
    expected_trace_hashes_sha256: str,
) -> dict[str, Any]:
    """Independently replay a locally persisted study from pinned files."""
    root = Path(output_dir)
    for value, label in ((expected_study_record_sha256, "study-record SHA-256"), (expected_trace_hashes_sha256, "trace-hashes SHA-256")):
        if not isinstance(value, str) or re.fullmatch(r"[0-9a-f]{64}", value) is None:
            raise TruthReplayError(f"{label} pin is missing or malformed")
    if not isinstance(seed_salt, bytes) or len(seed_salt) < 16:
        raise TruthReplayError("seed commitment salt must contain at least 128 bits")
    seeds = tuple(ordered_seeds)
    try:
        if root.is_symlink() or not root.is_dir():
            raise TruthReplayError("persisted study root must be a real directory")
        root_entries = {entry.name for entry in root.iterdir()}
        if root_entries != {"traces", "trace-hashes.json", "study-record.json"}:
            raise TruthReplayError("persisted study directory contains missing or unexpected entries")
        traces_dir = root / "traces"
        record_path = root / "study-record.json"
        hashes_path = root / "trace-hashes.json"
        if traces_dir.is_symlink() or not traces_dir.is_dir():
            raise TruthReplayError("persisted traces path must be a real directory")
        for path in (record_path, hashes_path):
            if path.is_symlink() or not path.is_file():
                raise TruthReplayError(f"persisted receipt {path.name} is missing or not a regular file")
        record_payload = record_path.read_bytes()
        if hashlib.sha256(record_payload).hexdigest() != expected_study_record_sha256:
            raise TruthReplayError("study-record digest differs from the external pin")
        hashes_payload = hashes_path.read_bytes()
        if hashlib.sha256(hashes_payload).hexdigest() != expected_trace_hashes_sha256:
            raise TruthReplayError("trace-hashes digest differs from the external pin")
        def parse_canonical(payload: bytes, label: str) -> Any:
            try:
                value = json.loads(payload)
                canonical = (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
            except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as error:
                raise TruthReplayError(f"{label} is not valid canonical JSON") from error
            if canonical != payload:
                raise TruthReplayError(f"{label} is not canonical JSON")
            return value
        study_record = parse_canonical(record_payload, "study-record.json")
        trace_hashes = parse_canonical(hashes_payload, "trace-hashes.json")
        if not isinstance(study_record, Mapping) or not isinstance(trace_hashes, Mapping):
            raise TruthReplayError("persisted study receipts must be JSON objects")
        if study_record.get("protocol") != PROTOCOL_VERSION or study_record.get("generator") != GENERATOR_VERSION:
            raise TruthReplayError("persisted study protocol or generator version is not pinned")
        if study_record.get("protocol_sha256") != _FROZEN_PROTOCOL_SHA256:
            raise TruthReplayError("persisted protocol digest differs from the locally frozen protocol")
        if study_record.get("manifest_provenance_scope") != "local_only":
            raise TruthReplayError("persisted study does not declare local-only provenance")
        if hashlib.sha256(hashes_payload).hexdigest() != study_record.get("trace_root_sha256"):
            raise TruthReplayError("persisted trace root differs from trace-hashes.json")
        mode = study_record.get("mode")
        if mode not in {"fixture", "adaptive-fixture", "development", "confirm"}:
            raise TruthReplayError("persisted study split is not supported")
        reservation_id = study_record.get("reservation_id")
        commitment = study_record.get("seed_commitment")
        world_count = study_record.get("worlds")
        world_results = study_record.get("world_results")
        if type(world_count) is not int or world_count != len(seeds) or not isinstance(world_results, list) or len(world_results) != len(seeds):
            raise TruthReplayError("persisted world rows differ from the frozen seed vector")
        if mode in {"development", "confirm"}:
            if not isinstance(reservation_id, str) or not reservation_id.strip():
                raise TruthReplayError("formal persisted study is missing its reservation namespace")
        elif reservation_id not in {None, "non-study-fixture"}:
            raise TruthReplayError("fixture persisted study claims a formal reservation")
        arms_required = FIXTURE_ARMS if mode == "fixture" else STUDY_ARMS
        expected_names: set[str] = set()
        world_rows: list[tuple[Mapping[str, Any], dict[str, Any]]] = []
        for index, metadata in enumerate(world_results):
            if not isinstance(metadata, Mapping) or type(metadata.get("seed_index")) is not int or metadata["seed_index"] != index:
                raise TruthReplayError("persisted world indices are missing, duplicated, or out of order")
            arm_metadata = metadata.get("arms")
            if not isinstance(arm_metadata, Mapping) or set(arm_metadata) != set(arms_required):
                raise TruthReplayError("persisted world arm set differs from the pinned protocol")
            expected_names.add(f"{index:02d}-world-plan.json")
            for arm in arms_required:
                expected_names.update(
                    {
                        f"{index:02d}-{arm}-candidate.json",
                        f"{index:02d}-{arm}-evaluator.json",
                        f"{index:02d}-{arm}-candidate-io.json",
                    }
                )
            world_rows.append((metadata, arm_metadata))
        if set(trace_hashes) != expected_names:
            raise TruthReplayError("trace-hashes.json does not list the exact persisted trace set")
        trace_entries = list(traces_dir.iterdir())
        if any(path.is_symlink() or not path.is_file() for path in trace_entries):
            raise TruthReplayError("persisted trace directory contains a symlink or non-file")
        if {path.name for path in trace_entries} != expected_names:
            raise TruthReplayError("persisted trace files differ from trace-hashes.json")
        parsed_traces: dict[str, Any] = {}
        for name in expected_names:
            expected_hash = trace_hashes.get(name)
            if not isinstance(expected_hash, str) or re.fullmatch(r"[0-9a-f]{64}", expected_hash) is None:
                raise TruthReplayError(f"trace hash for {name} is missing or malformed")
            path = traces_dir / name
            payload = path.read_bytes()
            if hashlib.sha256(payload).hexdigest() != expected_hash:
                raise TruthReplayError(f"persisted trace {name} differs from trace-hashes.json")
            parsed_traces[name] = parse_canonical(payload, name)
        worlds: list[dict[str, Any]] = []
        for index, (metadata, arm_metadata) in enumerate(world_rows):
            prefix = f"{index:02d}"
            world_record: dict[str, Any] = {
                "seed_index": metadata["seed_index"],
                "world_seed": metadata.get("world_seed"),
                "arm_order": metadata.get("arm_order"),
                "hidden_world_plan": parsed_traces[f"{prefix}-world-plan.json"],
                "arms": {},
            }
            for arm in arms_required:
                arm_record = arm_metadata[arm]
                if not isinstance(arm_record, Mapping) or "process_returncode" not in arm_record:
                    raise TruthReplayError(f"persisted {arm} row is missing its process return code")
                returncode = arm_record["process_returncode"]
                if returncode is not None and type(returncode) is not int:
                    raise TruthReplayError(f"persisted {arm} process return code is malformed")
                candidate_io = parsed_traces[f"{prefix}-{arm}-candidate-io.json"]
                candidate_trace = parsed_traces[f"{prefix}-{arm}-candidate.json"]
                evaluator_trace = parsed_traces[f"{prefix}-{arm}-evaluator.json"]
                if not isinstance(candidate_io, Mapping) or not isinstance(candidate_trace, list) or not isinstance(evaluator_trace, list):
                    raise TruthReplayError(f"persisted {arm} trace types are invalid")
                _same_json(candidate_io.get("candidate_io_trace"), candidate_trace, f"{arm} candidate trace artifact")
                world_record["arms"][arm] = {
                    "candidate_io": candidate_io,
                    "evaluator_trace": evaluator_trace,
                    "candidate_process_returncode": returncode,
                }
            for field in ("paired_probe_writes_equal", "paired_probe_responses_equal"):
                if field in metadata:
                    world_record[field] = metadata[field]
            worlds.append(world_record)
        bundle = {
            "protocol": PROTOCOL_VERSION,
            "generator": GENERATOR_VERSION,
            "generator_spec_sha256": REFERENCE_SPEC_SHA256,
            "split": mode,
            "run_id": f"persisted-local-{expected_study_record_sha256[:16]}",
            "reservation_id": reservation_id,
            "seed_salt_hex": seed_salt.hex(),
            "seed_commitment": commitment,
            "worlds": worlds,
        }
        return verify_bundle(bundle, seeds)
    except TruthReplayError:
        raise
    except (OSError, TypeError, ValueError, UnicodeDecodeError, json.JSONDecodeError) as error:
        raise TruthReplayError("persisted study receipts could not be read or decoded") from error
