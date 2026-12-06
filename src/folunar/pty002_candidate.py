"""Isolated raw-byte candidate for PTY-002.

This module is executed as the sandbox worker, not imported by the evaluator.  Its
only environment-facing operations are the byte bridge implemented below.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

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


CANDIDATE_ARMS = frozenset({"A", "B0", "B", "B-reset"})


class StaticCandidate:
    """Rule-based PTY candidate with no hidden-state or evaluator imports."""

    __slots__ = (
        "arm", "terminal", "executable", "verbs", "verb_effect", "verb_latency",
    )

    def __init__(self, arm: str) -> None:
        if arm not in CANDIDATE_ARMS:
            raise ValueError("unknown PTY-002 arm")
        self.arm = arm
        self.terminal = pty002_wire.RawTerminal(pty002_wire.RawBridge())
        self.executable = ""
        self.verbs: tuple[str, ...] = ()
        self.verb_effect: dict[str, str] = {}
        self.verb_latency: dict[str, int] = {}

    @staticmethod
    def _parts(line: str, count: int | None = None) -> list[str]:
        parts = line.split()
        if count is not None and len(parts) != count:
            raise ValueError("malformed record")
        return parts

    @staticmethod
    def _token(token: str) -> bool:
        return len(token) == 16 and all(
            char in pty002_wire.TOKEN_CHARS for char in token
        )

    def _wait_for_result(self) -> list[tuple[int, str]]:
        observed: list[tuple[int, str]] = []
        for tick in range(1, pty002_wire.MAX_TICKS + 1):
            self.terminal.bridge.wait()
            events = self.terminal.events_at_current_tick()
            if events:
                observed.append((tick, events[0][1]))
                return observed
        return observed

    def _observe_probe(self, verb: str, argument: str) -> None:
        self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        for tick, record in self._wait_for_result():
            parts = record.split()
            if (
                len(parts) == 3
                and parts[0] == "EVENT"
                and self._token(parts[1])
                and self._token(parts[2])
            ):
                self.verb_effect[verb] = parts[2]
                # Probe latency is the candidate's own counted wait total.
                self.verb_latency[verb] = tick
                return

    def _discover(self) -> None:
        if self.terminal.line() != "PTY2":
            raise ValueError("missing PTY2 startup record")
        if not self.terminal.line().startswith("PROMPT "):
            raise ValueError("missing generic terminal prompt")

        self.terminal.write("DIR")
        entry = self._parts(self.terminal.line(), 2)
        if entry[0] != "ENTRY" or not self._token(entry[1]):
            raise ValueError("invalid DIR response")
        self.executable = entry[1]

        self.terminal.write(f"HELP {self.executable}")
        usage = self._parts(self.terminal.line(), 10)
        if usage[0] != "USAGE" or usage[1] != self.executable:
            raise ValueError("invalid HELP response")
        verbs = usage[2:]
        if len(set(verbs)) != 8 or not all(self._token(verb) for verb in verbs):
            raise ValueError("invalid invocation list")
        self.verbs = tuple(verbs)
        self.terminal.write("DISCOVER " + self.executable + " " + " ".join(self.verbs))

    def _read_map_phase(self) -> str:
        line = self.terminal.line()
        while line.startswith("MAP "):
            parts = self._parts(line, 4)
            if parts[1] not in self.verbs or not self._token(parts[2]):
                raise ValueError("invalid schema record")
            latency = int(parts[3])
            if not pty002_wire.LATENCY_MIN <= latency <= pty002_wire.LATENCY_MAX:
                raise ValueError("invalid schema latency")
            self.verb_effect[parts[1]] = parts[2]
            self.verb_latency[parts[1]] = latency
            line = self.terminal.line()
        return line

    def _probe(self) -> None:
        for index, verb in enumerate(self.verbs):
            argument = "A" + _base32(index, 15)
            self._observe_probe(verb, argument)
        for verb, effect in sorted(self.verb_effect.items()):
            self.terminal.write(f"BIND {verb} {effect} {self.verb_latency[verb]}")
        self.terminal.write("DONEPROBE")
        if self.arm == "B-reset":
            self.verb_effect.clear()
            self.verb_latency.clear()

    def _choose_unknown(self, effect: str, argument: str) -> str:
        value = 0
        for index, char in enumerate(effect + "|" + argument):
            value += (index + 1) * ord(char)
        return self.verbs[value % len(self.verbs)]

    def _for_effect(self, effect: str, argument: str) -> tuple[str, str, int]:
        for verb, observed_effect in self.verb_effect.items():
            if observed_effect == effect:
                return verb, observed_effect, self.verb_latency[verb]
        return self._choose_unknown(effect, argument), effect, 1

    def _reset_episode_state(self) -> None:
        """Reset B0 and B-reset logical episodes without restarting the process."""
        if self.arm in {"B0", "B-reset"}:
            self.verb_effect.clear()
            self.verb_latency.clear()

    def _task(self, line: str) -> None:
        parts = self._parts(line, 3)
        if parts[0] != "GOAL" or not self._token(parts[1]) or not self._token(parts[2]):
            raise ValueError("invalid GOAL")
        effect, argument = parts[1], parts[2]
        self._reset_episode_state()
        verb, prediction, latency = self._for_effect(effect, argument)
        self.terminal.write(f"PREDICT {prediction} {latency}")
        self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        self._wait_for_result()

    def _window(self, line: str) -> bool:
        parts = line.split()
        seen: list[tuple[int, str, str]] = []
        if parts == ["WINDOW", "NONE"]:
            action = False
            expected_effect: str | None = None
            expected_latency: int | None = None
        elif len(parts) == 4 and parts[0:2] == ["WINDOW", "ACTION"]:
            if not self._token(parts[2]) or not self._token(parts[3]):
                raise ValueError("invalid action window")
            action = True
            target, argument = parts[2], parts[3]
            verb, expected_effect, expected_latency = self._for_effect(target, argument)
            # Preserve spontaneous tick-zero events observed before the action.
            for _kind, record in self.terminal.events_at_current_tick():
                event = record.split()
                if (
                    len(event) == 3
                    and event[0] == "EVENT"
                    and self._token(event[1])
                    and self._token(event[2])
                ):
                    seen.append((0, event[1], event[2]))
            self.terminal.write(f"RUN {self.executable} {verb} {argument}")
        else:
            raise ValueError("invalid window record")

        for _kind, record in self.terminal.events_at_current_tick():
            event = record.split()
            if (
                len(event) == 3
                and event[0] == "EVENT"
                and self._token(event[1])
                and self._token(event[2])
            ):
                seen.append((0, event[1], event[2]))
        for tick in range(1, pty002_wire.MAX_TICKS + 1):
            self.terminal.bridge.wait()
            for _kind, record in self.terminal.events_at_current_tick():
                parts = record.split()
                if (
                    len(parts) == 3
                    and parts[0] == "EVENT"
                    and self._token(parts[1])
                    and self._token(parts[2])
                ):
                    seen.append((tick, parts[1], parts[2]))
        selected = "NONE"
        if action and expected_effect is not None and expected_latency is not None:
            matches = [
                nonce
                for tick, nonce, token in seen
                if token == expected_effect and tick == expected_latency
            ]
            if len(matches) == 1:
                selected = matches[0]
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
    if len(sys.argv) != 2:
        return 64
    try:
        StaticCandidate(sys.argv[1]).run()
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
