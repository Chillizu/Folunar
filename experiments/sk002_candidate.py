"""SK-002 local candidate. JSON lines on stdin/stdout; no evaluator imports.

The only world information used here is the primitive-effect bit, opaque task/state
handles, and PASS/FAIL. No order, task index, world seed or change time is supplied.
"""
from __future__ import annotations

import json
import sys

PRIMITIVES = ("P_INSPECT", "P_DETECT", "P_COMPARE", "P_VALIDATE", "P_REPORT")


class Policy:
    def __init__(self) -> None:
        self.memory = False
        self.macro_allowed = False
        self.fixed = False
        self.learned: tuple[str, ...] = ()
        self.history: list[dict] = []
        self.transfer_count = 0
        self.transfer = False
        self.macro_id: str | None = None
        self.macro_sequence: tuple[str, ...] = ()
        self.retired = False
        self.replacement_used = False
        self.pending_replacement = False
        self.accepted: list[str] = []
        self.tried: set[str] = set()
        self.direct_calls = 0
        self.last_action = ""
        self.recovery = False
        self.scan_index = 0
        self.recovery_discovered = False
        self.recovery_tail: list[str] = []
        self.provenance: list[str] = []

    def _response(self, op: str, **fields: object) -> dict:
        return {"op": op, **fields, "hypothesis": list(self.learned),
                "evidence": self.provenance[-8:]}

    def _direct(self, action: str) -> dict:
        self.direct_calls += 1
        self.last_action = action
        return self._response("primitive", action=action)

    def _next(self) -> dict:
        if self.fixed:
            if self.direct_calls < 5:
                return self._direct(PRIMITIVES[self.direct_calls])
            return self._response("submit")
        if self.recovery:
            if self.scan_index < len(self.macro_sequence):
                action = self.macro_sequence[self.scan_index]
                self.scan_index += 1
                return self._direct(action)
            if self.recovery_tail:
                return self._direct(self.recovery_tail.pop(0))
            return self._response("submit")
        if len(self.accepted) == 5:
            return self._response("submit")
        order = self.learned if self.learned else PRIMITIVES
        for action in order:
            if action not in self.accepted and action not in self.tried:
                self.tried.add(action)
                return self._direct(action)
        raise RuntimeError("a stage cannot be completed by any permitted primitive")

    def on(self, event: dict) -> dict:
        kind = event["kind"]
        if kind == "config":
            self.memory = event["memory"]
            self.macro_allowed = event["macro_allowed"]
            self.fixed = event["fixed"]
            return self._response("ready")
        if kind == "begin":
            self.accepted = []
            if not self.memory:
                self.provenance.clear()
            self.tried = set()
            self.direct_calls = 0
            self.recovery = False
            self.recovery_discovered = False
            self.recovery_tail = []
            self.scan_index = 0
            if self.macro_id is not None:
                return self._response("invoke", handle=self.macro_id)
            return self._next()
        if kind == "primitive":
            if event["changed"]:
                if self.recovery and not self.recovery_discovered:
                    q = self.scan_index - 1
                    old = self.macro_sequence
                    # A formerly successful macro can fail only after one public
                    # adjacent swap. The first directly effective old action is q.
                    self.learned = old[:q] + (old[q + 1], old[q]) + old[q + 2:]
                    self.provenance.append("post-macro-effective:" + event["state"])
                    self.recovery_tail = list(old[q + 2:])
                    self.recovery_discovered = True
                    self.scan_index = len(old)
                elif self.recovery:
                    self.provenance.append("recovery-effect:" + event["state"])
                else:
                    self.accepted.append(self.last_action)
                    self.tried.clear()
                    self.provenance.append("direct-effect:" + event["state"])
            return self._next()
        if kind == "macro":
            if event["handle"] != self.macro_id:
                raise RuntimeError("wrong macro handle")
            return self._response("check")
        if kind == "check":
            if event["result"] == "PASS":
                return self._response("submit")
            if event["result"] != "FAIL" or self.macro_id is None:
                raise RuntimeError("unexpected verifier observation")
            self.provenance.append("stale-check:" + event["state"])
            return self._response("retire", handle=self.macro_id)
        if kind == "retired":
            self.retired = True
            self.recovery = True
            self.scan_index = 0
            self.recovery_tail = []
            self.macro_id = None
            return self._next()
        if kind == "complete":
            result = event["result"]
            if not self.fixed:
                trial = {"sequence": tuple(self.accepted), "direct_calls": self.direct_calls,
                         "pass": result == "PASS", "transfer": self.transfer,
                         "recovery": self.recovery}
                if self.memory:
                    self.history = (self.history + [trial])[-8:]
                if self.memory and result == "PASS" and len(self.accepted) == 5:
                    self.learned = tuple(self.accepted)
                    self.provenance.append("terminal-pass:" + event["task"])
                    self.provenance = self.provenance[-8:]
                if self.transfer:
                    self.transfer_count += 1
                if self.retired and self.macro_allowed and not self.replacement_used:
                    if (self.transfer and trial["pass"] and trial["direct_calls"] == 5
                            and trial["sequence"] == self.learned and not trial["recovery"]):
                        remaining = 12 - self.transfer_count
                        if remaining * 4 - 2 > 0:
                            self.pending_replacement = True
                            return self._response("create", sequence=list(self.learned))
            return self._response("ready")
        if kind == "offer":
            self.transfer = True
            if not self.macro_allowed or self.fixed or not self.learned:
                return self._response("decline")
            recent = self.history[-8:]
            successes = sum(t["pass"] and t["direct_calls"] == 5
                            and t["sequence"] == self.learned for t in recent)
            n = sum(t["direct_calls"] == 5 and t["sequence"] == self.learned
                    for t in recent)
            p = successes / n if n else 0.0
            value = 5.5 * p * (5 - 1) - (2 + 1 + 2.5 + 2)
            if n < 4 or value <= 0:
                return self._response("decline", n=n, successes=successes, value=value)
            return self._response("create", sequence=list(self.learned),
                                  n=n, successes=successes, value=value)
        if kind == "created":
            self.macro_id = event["handle"]
            self.macro_sequence = tuple(event["sequence"])
            if self.pending_replacement:
                self.replacement_used = True
                self.pending_replacement = False
                self.retired = False
            return self._response("ready")
        raise RuntimeError(f"unsupported candidate observation {kind!r}")


def main() -> None:
    policy = Policy()
    for line in sys.stdin:
        event = json.loads(line)
        reply = policy.on(event)
        sys.stdout.write(json.dumps(reply, separators=(",", ":"), sort_keys=True) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
