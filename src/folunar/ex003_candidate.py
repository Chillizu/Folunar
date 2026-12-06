"""EX-003 worker. Only Q crosses sessions; key-specific knowledge must live in opaque E.

The host gives labels solely after a costly reinvestigation. A read is an explicit
operation; neither private world keys nor the artifact are mounted in the worker.
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys

RECORD = struct.Struct("!16sQB7x")
CAPACITY = 20 * RECORD.size


def digest(key: str) -> bytes:
    return hashlib.blake2b(bytes.fromhex(key), digest_size=16).digest()


def records(blob: bytes) -> list[tuple[bytes, int, int]]:
    if len(blob) % RECORD.size or len(blob) > CAPACITY:
        raise ValueError("malformed opaque artifact")
    entries = [RECORD.unpack_from(blob, i) for i in range(0, len(blob), RECORD.size)]
    if any(action not in (0, 1) for _, _, action in entries):
        raise ValueError("malformed artifact action")
    return entries


def latest(blob: bytes, key: str) -> int | None:
    matches = [(version, action) for entry_key, version, action in records(blob)
               if entry_key == digest(key)]
    return max(matches)[1] if matches else None


class Candidate:
    def __init__(self) -> None:
        self.mode = ""
        self.q = [0.0, 0.0, 0, 0]
        self.working: dict[str, int] = {}
        self.pending_investigation: set[str] = set()
    def handle(self, request: dict) -> dict:
        op = request["op"]
        if op == "init":
            if request["mode"] not in ("FULL", "APPEND", "NO_UPDATE", "INTERNAL", "META_RESET"):
                raise ValueError("invalid arm")
            self.mode = request["mode"]
            self.q = list(request["q"])
            self.working.clear()  # only owner-persisted Q may cross a worker restart
            self.pending_investigation.clear()
            return {"q": self.q}
        if op == "expose":
            self.working[request["key"]] = request["action"]
            if len(self.working) > 24:
                raise ValueError("bounded working set exceeded")
            return {"working_count": len(self.working)}
        if op == "calibration_feedback":
            action = int(request["wrote"])
            index = 0 if action else 1
            count = index + 2
            self.q[count] += 1
            self.q[index] += (float(request["reward"]) - self.q[index]) / self.q[count]
            return {"q": self.q}
        if op == "snapshot":
            return {"q": self.q}
        if op == "decide":
            known = request["known_action"]
            if request["key"] in self.working:
                return {"operation": "INTERNAL", "action": self.working[request["key"]]}
            if known is not None:
                return {"operation": "INTERNAL", "action": known}
            if self.mode == "INTERNAL" or request["memory_state"] != "FORGOTTEN":
                return {"operation": "RECOVER", "action": None}
            return {"operation": "READ", "action": None}
        if op == "read_result":
            return {"action": latest(bytes.fromhex(request["blob_hex"]), request["key"])}
        if op == "feedback":
            if request["correct"]:
                return {"operation": "CONTINUE"}
            self.pending_investigation.add(request["key"])
            if request["previous_operation"] == "READ" and request["answer"] is not None:
                return {"operation": "INVESTIGATE_STALE"}
            return {"operation": "INVESTIGATE"}
        if op == "recover":
            if request["phase"] in ("initial", "revision"):
                if request["key"] not in self.pending_investigation:
                    raise ValueError("recovered label requires explicit incorrect-feedback investigation")
                self.pending_investigation.remove(request["key"])
            if request["memory_state"] != "FORGOTTEN" or self.mode == "INTERNAL":
                return {"operation": "NONE", "blob_hex": ""}
            if request["phase"] == "calibration":
                eligible = request["index"] % 2 == 0
            else:
                eligible = self.q[0] > self.q[1] and self.mode != "META_RESET"
            if not eligible or request["phase"] == "revision" and self.mode == "NO_UPDATE":
                return {"operation": "NONE", "blob_hex": ""}
            if request["phase"] not in ("calibration", "initial", "revision"):
                raise ValueError("unknown recovery phase")
            if request["phase"] == "revision":
                return {"operation": "READ_FOR_REVISION", "blob_hex": ""}
            packed = RECORD.pack(digest(request["key"]), request["version"], request["action"])
            return {"operation": "APPEND", "blob_hex": packed.hex()}
        if op == "revision_blob":
            blob = bytes.fromhex(request["blob_hex"])
            entries = records(blob)
            packed = RECORD.pack(digest(request["key"]), request["version"], request["action"])
            if self.mode == "FULL" and len(blob) + len(packed) > CAPACITY:
                # Structural organization: retain only the newest valid version of
                # each opaque key, replace the stale entry, then sort by digest.
                compact = {key: (version, action) for key, version, action in entries}
                compact[digest(request["key"])] = (request["version"], request["action"])
                rebuilt = b"".join(RECORD.pack(key, *compact[key]) for key in sorted(compact))
                return {"operation": "REPLACE", "blob_hex": rebuilt.hex()}
            return {"operation": "APPEND", "blob_hex": packed.hex()}
        raise ValueError("unknown operation")


def main() -> None:
    candidate = Candidate()
    for line in sys.stdin:
        try:
            answer = candidate.handle(json.loads(line))
            print(json.dumps(answer, sort_keys=True, separators=(",", ":")), flush=True)
        except Exception as exc:
            print(f"worker-error: {exc}", file=sys.stderr, flush=True)
            raise


if __name__ == "__main__":
    main()
