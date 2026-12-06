"""Raw-byte mechanism-track PTY candidate with bounded online phi and frozen theta."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys
from typing import Sequence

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

THETA_FORMAT = "folunar-pty002-adaptive-theta"
THETA_VERSION = 1
TRAINING_NAMESPACE = "PTY002-ADAPTIVE-THETA-TRAIN-V1"
SMOKE_NAMESPACE = "PTY002-ADAPTIVE-THETA-SMOKE-V1"
GENERATOR_VERSION = "pty002-raw-stream-v3"
PROTOCOL_VERSION = "PTY-002-v1"
TRAIN_WORLD_COUNT = 256
SMOKE_WORLD_COUNT = 2
ROWS_PER_WORLD = 64
MAX_ASSOCIATION_DIMENSION = 8
MAX_ASSOCIATION_COUNT = 255
FEATURE_NAMES = (
    "action_present",
    "target_available",
    "profile_available",
    "event_matches_target",
    "event_matches_profile",
    "tick_matches_profile",
    "profile_match_joint",
    "event_tick_zero",
    "event_tick_1_to_4",
    "event_tick_scaled",
    "profile_latency_scaled",
)
OPTIMIZER_PROVENANCE = {
    "name": "torch.optim.LBFGS",
    "iterations": 200,
    "max_eval": 201,
    "lr": 0.25,
    "history_size": 50,
    "line_search_fn": None,
    "tolerance_grad": 0.0,
    "tolerance_change": 0.0,
    "l2": 0.001,
    "device": "cpu",
    "dtype": "float64",
    "seed": 0x50545932,
    "deterministic_algorithms": True,
    "threads": 1,
    "bias_regularized": False,
}
PROVENANCE_FIELDS = frozenset(
    {
        "protocol_version",
        "generator_version",
        "evaluator_generator_version",
        "evaluator_protocol_version",
        "training_namespace",
        "seed_list_sha256",
        "world_count",
        "example_count",
        "rows_per_world",
        "optimizer",
        "optimizer_iterations_completed",
        "torch_version",
        "dataset",
        "candidate_visible_features",
    }
)
CHECKPOINT_FIELDS = frozenset({"format", "version", "scorer", "provenance"})
SCORER_FIELDS = frozenset(
    {"kind", "feature_names", "weights", "bias", "threshold"}
)


def _unique_json_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("theta checkpoint contains a duplicate JSON key")
        value[key] = item
    return value


def _expected_seed_list_sha256(namespace: str, world_count: int) -> str:
    seeds = []
    for index in range(world_count):
        material = f"{namespace}:{index:06d}".encode("ascii")
        seeds.append(int.from_bytes(hashlib.sha256(material).digest()[:8], "big"))
    payload = json.dumps(seeds, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def event_features(
    *,
    action_present: bool,
    target_effect: str | None,
    profile: tuple[str, int] | None,
    event_token: str,
    event_tick: int,
) -> tuple[float, ...]:
    """Encode only candidate-visible action/event bytes and locally counted waits."""
    if not 0 <= event_tick <= pty002_wire.MAX_TICKS:
        raise ValueError("event tick is outside the candidate window")
    target_available = action_present and target_effect is not None
    profile_available = action_present and profile is not None
    profile_effect = profile[0] if profile_available and profile is not None else None
    profile_latency = profile[1] if profile_available and profile is not None else None
    matches_target = target_available and event_token == target_effect
    matches_profile = profile_available and event_token == profile_effect
    matches_tick = profile_available and event_tick == profile_latency
    return (
        float(action_present),
        float(target_available),
        float(profile_available),
        float(matches_target),
        float(matches_profile),
        float(matches_tick),
        float(matches_profile and matches_tick),
        float(event_tick == 0),
        float(1 <= event_tick <= pty002_wire.LATENCY_MAX),
        event_tick / pty002_wire.MAX_TICKS,
        (profile_latency / pty002_wire.MAX_TICKS)
        if profile_latency is not None
        else 0.0,
    )


class ThetaModel:
    """Validated, allocation-light inference for the frozen logistic event scorer."""

    __slots__ = ("weights", "bias", "threshold")

    def __init__(
        self,
        weights: tuple[float, ...],
        bias: float,
        threshold: float,
    ) -> None:
        self.weights = weights
        self.bias = bias
        self.threshold = threshold

    @classmethod
    def load(cls, path: str | Path, *, allow_smoke: bool = False) -> ThetaModel:
        payload = json.loads(
            Path(path).read_text(encoding="utf-8"),
            object_pairs_hook=_unique_json_object,
        )
        return cls.from_payload(payload, allow_smoke=allow_smoke)

    @classmethod
    def from_payload(
        cls, payload: object, *, allow_smoke: bool = False
    ) -> ThetaModel:
        if not isinstance(payload, dict) or set(payload) != CHECKPOINT_FIELDS:
            raise ValueError("theta checkpoint must contain the versioned JSON contract")
        if (
            payload.get("format") != THETA_FORMAT
            or type(payload.get("version")) is not int
            or payload.get("version") != THETA_VERSION
        ):
            raise ValueError("unsupported theta checkpoint format")
        scorer = payload.get("scorer")
        provenance = payload.get("provenance")
        if (
            not isinstance(scorer, dict)
            or set(scorer) != SCORER_FIELDS
            or not isinstance(provenance, dict)
            or set(provenance) != PROVENANCE_FIELDS
        ):
            raise ValueError("theta checkpoint is missing scorer provenance")
        if scorer.get("kind") != "binary_logistic":
            raise ValueError("unsupported theta scorer")
        if scorer.get("feature_names") != list(FEATURE_NAMES):
            raise ValueError("theta feature contract does not match this worker")
        weights_data = scorer.get("weights")
        if not isinstance(weights_data, list) or len(weights_data) != len(FEATURE_NAMES):
            raise ValueError("theta weight vector has the wrong dimension")
        weights = tuple(_finite_number(value, "theta weight") for value in weights_data)
        bias = _finite_number(scorer.get("bias"), "theta bias")
        threshold = _finite_number(scorer.get("threshold"), "theta threshold")
        if threshold != 0.5:
            raise ValueError("theta threshold is fixed at 0.5")

        namespace = provenance.get("training_namespace")
        if namespace == TRAINING_NAMESPACE:
            expected_world_count = TRAIN_WORLD_COUNT
        elif allow_smoke and namespace == SMOKE_NAMESPACE:
            expected_world_count = SMOKE_WORLD_COUNT
        else:
            raise ValueError("theta checkpoint is not from an accepted training namespace")
        if provenance.get("protocol_version") != PROTOCOL_VERSION:
            raise ValueError("theta checkpoint protocol provenance is incompatible")
        if (
            provenance.get("generator_version") != GENERATOR_VERSION
            or provenance.get("evaluator_generator_version") != GENERATOR_VERSION
        ):
            raise ValueError("theta checkpoint generator provenance is incompatible")
        if provenance.get("evaluator_protocol_version") != PROTOCOL_VERSION:
            raise ValueError("theta checkpoint evaluator protocol is incompatible")
        seed_digest = provenance.get("seed_list_sha256")
        if not isinstance(seed_digest, str) or len(seed_digest) != 64 or any(
            char not in "0123456789abcdef" for char in seed_digest
        ):
            raise ValueError("theta checkpoint seed commitment is invalid")
        world_count = provenance.get("world_count")
        example_count = provenance.get("example_count")
        rows_per_world = provenance.get("rows_per_world")
        if (
            type(world_count) is not int
            or world_count != expected_world_count
            or type(example_count) is not int
            or example_count != expected_world_count * ROWS_PER_WORLD
            or type(rows_per_world) is not int
            or rows_per_world != ROWS_PER_WORLD
        ):
            raise ValueError("theta checkpoint training counts are invalid")
        if seed_digest != _expected_seed_list_sha256(namespace, world_count):
            raise ValueError("theta checkpoint seed-list commitment is incompatible")
        optimizer = provenance.get("optimizer")
        if (
            not isinstance(optimizer, dict)
            or set(optimizer) != set(OPTIMIZER_PROVENANCE)
            or any(
                type(optimizer[key]) is not type(expected)
                or optimizer[key] != expected
                for key, expected in OPTIMIZER_PROVENANCE.items()
            )
        ):
            raise ValueError("theta checkpoint optimizer provenance is incompatible")
        completed_iterations = provenance.get("optimizer_iterations_completed")
        if (
            type(completed_iterations) is not int
            or completed_iterations != OPTIMIZER_PROVENANCE["iterations"]
        ):
            raise ValueError(
                "theta checkpoint completed optimizer iterations are invalid"
            )
        if (
            not isinstance(provenance.get("torch_version"), str)
            or not provenance["torch_version"]
            or provenance.get("dataset")
            != "offline make_world and evaluator _background_events truth"
            or provenance.get("candidate_visible_features") != list(FEATURE_NAMES)
        ):
            raise ValueError("theta checkpoint dataset provenance is incomplete")
        return cls(weights, bias, threshold)

    def probability(self, features: Sequence[float]) -> float:
        if len(features) != len(self.weights):
            raise ValueError("theta feature vector has the wrong dimension")
        logit = self.bias + sum(
            weight * value for weight, value in zip(self.weights, features, strict=True)
        )
        if logit >= 0.0:
            return 1.0 / (1.0 + math.exp(-logit))
        exp_logit = math.exp(logit)
        return exp_logit / (1.0 + exp_logit)


def _finite_number(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be numeric")
    try:
        result = float(value)
    except (OverflowError, ValueError) as error:
        raise ValueError(f"{label} must be finite") from error
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite")
    return result


class FastAssociation:
    """Fixed 8×8 verb/token association cells with bounded count/wait summaries."""

    __slots__ = ("verbs", "effect_tokens", "counts", "wait_sums")

    def __init__(self, verbs: Sequence[str] = ()) -> None:
        if len(verbs) > MAX_ASSOCIATION_DIMENSION:
            raise ValueError("phi accepts at most eight invocation tokens")
        self.verbs = tuple(verbs)
        self.effect_tokens: list[str] = []
        self.counts = [
            [0] * MAX_ASSOCIATION_DIMENSION
            for _ in range(MAX_ASSOCIATION_DIMENSION)
        ]
        self.wait_sums = [
            [0] * MAX_ASSOCIATION_DIMENSION
            for _ in range(MAX_ASSOCIATION_DIMENSION)
        ]

    def clear(self) -> None:
        self.effect_tokens.clear()
        for row in self.counts:
            row[:] = [0] * MAX_ASSOCIATION_DIMENSION
        for row in self.wait_sums:
            row[:] = [0] * MAX_ASSOCIATION_DIMENSION

    def _store(self, verb: str, effect: str, waits: int) -> None:
        if verb not in self.verbs:
            raise ValueError("phi observation names an undiscovered invocation token")
        if not _token(effect) or not pty002_wire.LATENCY_MIN <= waits <= pty002_wire.LATENCY_MAX:
            raise ValueError("phi observation is outside the raw wire bounds")
        verb_index = self.verbs.index(verb)
        try:
            effect_index = self.effect_tokens.index(effect)
        except ValueError:
            if len(self.effect_tokens) == MAX_ASSOCIATION_DIMENSION:
                return
            self.effect_tokens.append(effect)
            effect_index = len(self.effect_tokens) - 1
        count = self.counts[verb_index][effect_index]
        if count < MAX_ASSOCIATION_COUNT:
            self.counts[verb_index][effect_index] = count + 1
            self.wait_sums[verb_index][effect_index] += waits

    def observe_probe_event(self, verb: str, effect: str, waits: int) -> None:
        """Store an EVENT token and the waits counted after this worker's RUN."""
        self._store(verb, effect, waits)

    def initialize_schema(self, verb: str, effect: str, latency: int) -> None:
        """Initialize the explicit-schema ceiling from its received MAP bytes."""
        self._store(verb, effect, latency)

    def lookup(self, verb: str) -> tuple[str, int] | None:
        try:
            row_index = self.verbs.index(verb)
        except ValueError:
            return None
        best_index = -1
        best_count = 0
        for effect_index, effect in enumerate(self.effect_tokens):
            count = self.counts[row_index][effect_index]
            if count > best_count:
                best_count = count
                best_index = effect_index
        if best_index < 0:
            return None
        count = self.counts[row_index][best_index]
        waits = self.wait_sums[row_index][best_index]
        latency = (waits + count // 2) // count
        return self.effect_tokens[best_index], latency

    def bindings(self) -> list[tuple[str, str, int]]:
        result = []
        for verb in self.verbs:
            association = self.lookup(verb)
            if association is not None:
                result.append((verb, association[0], association[1]))
        return result


def _token(token: str) -> bool:
    return len(token) == 16 and all(
        char in pty002_wire.TOKEN_CHARS for char in token
    )


def choose_unknown_verb(verbs: Sequence[str], effect: str, argument: str) -> str:
    if not verbs:
        raise ValueError("invocation list is empty")
    value = sum(
        (index + 1) * ord(char)
        for index, char in enumerate(effect + "|" + argument)
    )
    return verbs[value % len(verbs)]


def _event_record(record: str) -> tuple[str, str] | None:
    parts = record.split()
    if (
        len(parts) == 3
        and parts[0] == "EVENT"
        and _token(parts[1])
        and _token(parts[2])
    ):
        return parts[1], parts[2]
    return None


class AdaptiveCandidate:
    """Raw-byte mechanism candidate with probe-derived phi and frozen theta."""

    __slots__ = ("arm", "terminal", "theta", "executable", "verbs", "phi")

    def __init__(
        self,
        arm: str,
        checkpoint_path: str | Path,
        *,
        terminal: pty002_wire.RawTerminal | None = None,
        allow_smoke: bool = False,
    ) -> None:
        if arm not in {"A", "B0", "B", "B-reset"}:
            raise ValueError("unknown PTY-002 arm")
        self.arm = arm
        self.theta = ThetaModel.load(checkpoint_path, allow_smoke=allow_smoke)
        self.terminal = terminal or pty002_wire.RawTerminal(pty002_wire.RawBridge())
        self.executable = ""
        self.verbs: tuple[str, ...] = ()
        self.phi = FastAssociation()

    @staticmethod
    def _parts(line: str, count: int | None = None) -> list[str]:
        parts = line.split()
        if count is not None and len(parts) != count:
            raise ValueError("malformed record")
        return parts

    def _discover(self) -> None:
        if self.terminal.line() != "PTY2":
            raise ValueError("missing PTY2 startup record")
        if not self.terminal.line().startswith("PROMPT "):
            raise ValueError("missing generic terminal prompt")

        self.terminal.write("DIR")
        entry = self._parts(self.terminal.line(), 2)
        if entry[0] != "ENTRY" or not _token(entry[1]):
            raise ValueError("invalid DIR response")
        self.executable = entry[1]

        self.terminal.write(f"HELP {self.executable}")
        usage = self._parts(self.terminal.line(), 10)
        if usage[0] != "USAGE" or usage[1] != self.executable:
            raise ValueError("invalid HELP response")
        verbs = usage[2:]
        if len(set(verbs)) != 8 or not all(_token(verb) for verb in verbs):
            raise ValueError("invalid invocation list")
        self.verbs = tuple(verbs)
        self.phi = FastAssociation(self.verbs)
        self.terminal.write("DISCOVER " + self.executable + " " + " ".join(self.verbs))

    def _read_map_phase(self) -> str:
        line = self.terminal.line()
        while line.startswith("MAP "):
            if self.arm != "A":
                raise ValueError("schema bytes are only accepted by the A ceiling arm")
            parts = self._parts(line, 4)
            if parts[1] not in self.verbs or not _token(parts[2]):
                raise ValueError("invalid schema record")
            latency = int(parts[3])
            if not pty002_wire.LATENCY_MIN <= latency <= pty002_wire.LATENCY_MAX:
                raise ValueError("invalid schema latency")
            self.phi.initialize_schema(parts[1], parts[2], latency)
            line = self.terminal.line()
        return line

    def _probe_one(self, verb: str, argument: str) -> None:
        self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        for waits in range(1, pty002_wire.MAX_TICKS + 1):
            self.terminal.bridge.wait()
            for _kind, record in self.terminal.events_at_current_tick():
                event = _event_record(record)
                if event is not None:
                    self.phi.observe_probe_event(verb, event[1], waits)

    def _probe(self) -> None:
        for index, verb in enumerate(self.verbs):
            self._probe_one(verb, "A" + _base32(index, 15))
        for verb, effect, latency in self.phi.bindings():
            self.terminal.write(f"BIND {verb} {effect} {latency}")
        self.terminal.write("DONEPROBE")
        if self.arm == "B-reset":
            self.phi.clear()

    def _for_effect(self, effect: str, argument: str) -> tuple[str, tuple[str, int] | None]:
        for verb in self.verbs:
            association = self.phi.lookup(verb)
            if association is not None and association[0] == effect:
                return verb, association
        return choose_unknown_verb(self.verbs, effect, argument), None

    def _reset_episode_state(self) -> None:
        if self.arm in {"B0", "B-reset"}:
            self.phi.clear()

    def _wait_for_goal_event(self) -> None:
        for _waits in range(1, pty002_wire.MAX_TICKS + 1):
            self.terminal.bridge.wait()
            events = self.terminal.events_at_current_tick()
            if any(_event_record(record) is not None for _kind, record in events):
                return

    def _task(self, line: str) -> None:
        parts = self._parts(line, 3)
        if parts[0] != "GOAL" or not _token(parts[1]) or not _token(parts[2]):
            raise ValueError("invalid GOAL")
        effect, argument = parts[1], parts[2]
        self._reset_episode_state()
        verb, association = self._for_effect(effect, argument)
        latency = association[1] if association is not None else 1
        self.terminal.write(f"PREDICT {effect} {latency}")
        self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        self._wait_for_goal_event()

    def _collect_events(self, tick: int, seen: list[tuple[int, str, str]]) -> None:
        for _kind, record in self.terminal.events_at_current_tick():
            event = _event_record(record)
            if event is not None:
                seen.append((tick, event[0], event[1]))

    def _select_nonce(
        self,
        events: list[tuple[int, str, str]],
        *,
        action_present: bool,
        target_effect: str | None,
        profile: tuple[str, int] | None,
    ) -> str:
        best_probability = -1.0
        best_nonce = "NONE"
        tied_best = False
        for tick, nonce, token in events:
            features = event_features(
                action_present=action_present,
                target_effect=target_effect,
                profile=profile,
                event_token=token,
                event_tick=tick,
            )
            probability = self.theta.probability(features)
            if probability > best_probability:
                best_probability = probability
                best_nonce = nonce
                tied_best = False
            elif probability == best_probability and nonce != best_nonce:
                tied_best = True
        if best_probability < self.theta.threshold or tied_best:
            return "NONE"
        return best_nonce

    def _window(self, line: str) -> bool:
        parts = line.split()
        seen: list[tuple[int, str, str]] = []
        if parts == ["WINDOW", "NONE"]:
            action = False
            target_effect: str | None = None
            profile: tuple[str, int] | None = None
            self._collect_events(0, seen)
        elif len(parts) == 4 and parts[0:2] == ["WINDOW", "ACTION"]:
            if not _token(parts[2]) or not _token(parts[3]):
                raise ValueError("invalid action window")
            action = True
            target_effect, argument = parts[2], parts[3]
            verb, _association = self._for_effect(target_effect, argument)
            profile = self.phi.lookup(verb)
            self._collect_events(0, seen)
            self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        else:
            raise ValueError("invalid window record")

        self._collect_events(0, seen)
        for tick in range(1, pty002_wire.MAX_TICKS + 1):
            self.terminal.bridge.wait()
            self._collect_events(tick, seen)
        selected = self._select_nonce(
            seen,
            action_present=action,
            target_effect=target_effect,
            profile=profile,
        )
        self.terminal.write(f"CAUSE {selected}")
        return action

    def run(self) -> None:
        self._discover()
        phase = self._read_map_phase()
        if self.arm in {"B", "B-reset"}:
            if phase != "PHASE PROBE":
                raise ValueError("probe arm requires a raw probe phase")
            self._probe()
            phase = self.terminal.line()
        if phase != "PHASE EVAL":
            raise ValueError("missing evaluation phase")

        while True:
            line = self.terminal.line()
            if line == "CLOSE":
                if not self.terminal.bridge.process_exited or self.terminal.bridge.exit_status != 0:
                    raise ValueError("unexpected terminal exit")
                return
            if line.startswith("GOAL "):
                self._task(line)
            elif line.startswith("WINDOW "):
                self._window(line)
            else:
                raise ValueError("unexpected evaluation record")


def _base32(value: int, width: int) -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
    chars = ["A"] * width
    for index in range(width - 1, -1, -1):
        chars[index] = alphabet[value & 31]
        value >>= 5
    return "".join(chars)


def main() -> int:
    if len(sys.argv) != 3:
        return 64
    try:
        AdaptiveCandidate(sys.argv[1], sys.argv[2]).run()
    except (
        pty002_wire.BridgeError,
        OSError,
        TimeoutError,
        UnicodeError,
        ValueError,
        IndexError,
    ):
        return 70
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
