"""ROOM-003 sandbox policy: learn opaque cue→actuator effects, not per-event oracles."""
from __future__ import annotations

import json
import sys


class Learner:
    def __init__(self) -> None:
        self.tokens: tuple[str, ...] = ()
        self.handles: tuple[str, ...] = ()
        self.counts: dict[str, int] = {}
        self.tried: dict[str, set[str]] = {}
        self.learned: dict[str, str] = {}
        self.selected: str | None = None
        self.tick = 0

    def reply(self, message: dict) -> dict:
        if message.get("kind") == "config":
            if self.tokens or set(message) != {"kind", "tokens", "actions"}:
                raise ValueError("duplicate/invalid config")
            tokens, handles = message["tokens"], message["actions"]
            if (len(tokens) != 2 or tokens != sorted(set(tokens)) or
                    len(handles) != 6 or handles != sorted(set(handles))):
                raise ValueError("invalid token/action vocabulary")
            self.tokens, self.handles = tuple(tokens), tuple(handles)
            self.counts = {token: 0 for token in tokens}
            return {"op": "ready"}
        if (not self.tokens or set(message) != {"kind", "tick", "token", "cue", "feedback"}
                or message["kind"] != "event" or message["tick"] != self.tick
                or message["token"] not in self.counts):
            raise ValueError("invalid event")
        feedback = message["feedback"]
        if feedback is not None:
            if (set(feedback) != {"cue", "action", "useful"}
                    or feedback["action"] not in self.handles
                    or type(feedback["useful"]) is not bool):
                raise ValueError("invalid delayed feedback")
            cue, handle = feedback["cue"], feedback["action"]
            if feedback["useful"]:
                self.learned[cue] = handle
        if self.tick == 64:
            self.selected = min(self.tokens, key=lambda token: self.counts[token])
        cue, token = message["cue"], message["token"]
        action = "IDLE"
        if self.selected is not None and token == self.selected:
            if cue in self.learned:
                action = self.learned[cue]
            else:
                used = self.tried.setdefault(cue, set())
                action = next((handle for handle in self.handles if handle not in used), "IDLE")
                if action != "IDLE":
                    used.add(action)
        self.counts[token] += 1
        self.tick += 1
        return {"op": "act", "action": action, "selected": self.selected}


def main() -> None:
    learner = Learner()
    for raw in sys.stdin:
        try:
            result = learner.reply(json.loads(raw))
            print(json.dumps(result, separators=(",", ":")), flush=True)
        except (KeyError, TypeError, ValueError) as error:
            print(f"candidate protocol error: {error}", file=sys.stderr)
            raise SystemExit(2) from error


if __name__ == "__main__":
    main()
