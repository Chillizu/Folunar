"""Shared raw-byte bridge and LF terminal parser for PTY-002 workers."""

from __future__ import annotations

from collections import deque
import struct
import sys
from typing import Deque

MAX_RECORD_BYTES = 256
MAX_READ_BYTES = 4096
MAX_TICKS = 8
LATENCY_MIN = 1
LATENCY_MAX = 4
TOKEN_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZ234567")


class BridgeError(RuntimeError):
    """The private broker transport ended or violated its fixed framing."""


class RawBridge:
    """Five-operation byte bridge; read receipts contain no world data."""

    __slots__ = ("_input", "_output")

    def __init__(self) -> None:
        self._input = sys.stdin.buffer
        self._output = sys.stdout.buffer

    def _request(self, operation: bytes, payload: bytes = b"") -> bytes:
        if len(operation) != 1 or len(payload) > MAX_READ_BYTES:
            raise BridgeError("invalid bridge request")
        self._output.write(operation + struct.pack(">I", len(payload)) + payload)
        self._output.flush()
        header = self._read_exact(5)
        response, size = header[:1], struct.unpack(">I", header[1:])[0]
        if size > MAX_READ_BYTES:
            raise BridgeError("oversized bridge response")
        return header + self._read_exact(size)

    def _read_exact(self, size: int) -> bytes:
        parts: list[bytes] = []
        remaining = size
        while remaining:
            chunk = self._input.read(remaining)
            if not chunk:
                raise BridgeError("bridge closed")
            parts.append(chunk)
            remaining -= len(chunk)
        return b"".join(parts)

    def write(self, payload: bytes) -> None:
        if not isinstance(payload, bytes) or len(payload) > MAX_READ_BYTES:
            raise ValueError("write requires at most 4096 bytes")
        if self._request(b"W", payload) != b"A\x00\x00\x00\x00":
            raise BridgeError("write transport failed")

    def read(self, size: int) -> bytes:
        if not isinstance(size, int) or size < 0 or size > MAX_READ_BYTES:
            raise ValueError("read size is outside the bounded bridge")
        response = self._request(b"R", struct.pack(">I", size))
        if response[:1] != b"D" or len(response) < 5:
            raise BridgeError("invalid read response")
        length = struct.unpack(">I", response[1:5])[0]
        data = response[5:]
        if length != len(data) or length > size:
            raise BridgeError("invalid read length")
        self._output.write(b"K" + struct.pack(">I", 0))
        self._output.flush()
        return data

    def wait(self) -> None:
        if self._request(b"V") != b"A\x00\x00\x00\x00":
            raise BridgeError("wait transport failed")

    def _termination(self) -> tuple[bool, int | None]:
        response = self._request(b"S")
        if (
            len(response) != 9
            or response[:1] != b"S"
            or struct.unpack(">I", response[1:5])[0] != 4
        ):
            raise BridgeError("invalid termination response")
        code = struct.unpack(">i", response[5:9])[0]
        return code >= 0, None if code < 0 else code

    @property
    def process_exited(self) -> bool:
        return self._termination()[0]

    @property
    def exit_status(self) -> int | None:
        return self._termination()[1]


class RawTerminal:
    """LF record parser over reads that may split or coalesce arbitrary bytes."""

    __slots__ = ("bridge", "_bytes", "_lines", "_discarding", "protocol_errors")

    def __init__(self, bridge: RawBridge) -> None:
        self.bridge = bridge
        self._bytes = bytearray()
        self._lines: Deque[str] = deque()
        self._discarding = False
        self.protocol_errors = 0

    def write(self, record: str) -> None:
        if "\n" in record or "\r" in record:
            raise ValueError("wire records must be a single line")
        try:
            payload = record.encode("ascii") + b"\n"
        except UnicodeEncodeError as error:
            raise ValueError("wire records must be ASCII") from error
        if len(payload) > MAX_RECORD_BYTES:
            raise ValueError("wire record exceeds 256 bytes")
        self.bridge.write(payload)

    def _pump(self) -> int:
        records = 0
        while True:
            chunk = self.bridge.read(MAX_READ_BYTES)
            if not chunk:
                break
            self._bytes.extend(chunk)
            while True:
                if self._discarding:
                    end = self._bytes.find(b"\n")
                    if end < 0:
                        self._bytes.clear()
                        break
                    del self._bytes[: end + 1]
                    self._discarding = False
                    continue
                end = self._bytes.find(b"\n")
                if end < 0:
                    if len(self._bytes) > MAX_RECORD_BYTES - 1:
                        self.protocol_errors += 1
                        self._bytes.clear()
                        self._discarding = True
                    break
                if end > MAX_RECORD_BYTES - 1:
                    self.protocol_errors += 1
                    del self._bytes[: end + 1]
                    continue
                raw = bytes(self._bytes[:end])
                del self._bytes[: end + 1]
                try:
                    self._lines.append(raw.decode("ascii"))
                except UnicodeDecodeError:
                    self.protocol_errors += 1
                records += 1
        return records

    def drain(self) -> list[str]:
        self._pump()
        lines = list(self._lines)
        self._lines.clear()
        return lines

    def line(self, *, wait_limit: int = MAX_TICKS) -> str:
        waited = 0
        while True:
            self._pump()
            if self._lines:
                return self._lines.popleft()
            if waited >= wait_limit:
                raise TimeoutError("no complete terminal record within tick limit")
            self.bridge.wait()
            waited += 1

    def events_at_current_tick(self) -> list[tuple[str, str]]:
        """Drain available records, returning events and retaining control lines."""
        lines = self.drain()
        events: list[tuple[str, str]] = []
        retained: list[str] = []
        for line in lines:
            if line.startswith("EVENT ") or line.startswith("ERR "):
                events.append(("event", line))
            else:
                retained.append(line)
        self._lines.extendleft(reversed(retained))
        return events
