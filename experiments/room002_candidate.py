"""ROOM-002 fixed learner. Only JSON lines on stdin/stdout; no evaluator imports."""
from __future__ import annotations

import json
import sys


class Learner:
    def __init__(self) -> None:
        self.tokens: tuple[str, str] = ()
        self.counts: dict[str, list[int]] = {}
        self.selected: str | None = None
        self.selected_tick: int | None = None

    def reply(self, message: dict) -> dict:
        kind = message["kind"]
        if kind == "config":
            tokens = message["tokens"]
            if len(tokens) != 2 or tokens != sorted(set(tokens)):
                raise ValueError("two lexically ordered tokens required")
            self.tokens = tuple(tokens)
            self.counts = {token: [0, 0] for token in tokens}
            return {"op": "ready"}
        if kind != "event" or not self.tokens:
            raise ValueError("unexpected candidate input")
        previous = message["feedback"]
        if previous is not None:
            token = previous["token"]
            if token not in self.counts:
                raise ValueError("unknown feedback token")
            self.counts[token][0 if previous["useful"] else 1] += 1
        token = message["token"]
        if token not in self.counts:
            raise ValueError("unknown salience token")
        tick = message["tick"]
        if self.selected is None and all(sum(pair) >= 4 for pair in self.counts.values()):
            self.selected = max(
                self.tokens,
                key=lambda t: (self.counts[t][0] + 1) / (sum(self.counts[t]) + 2),
            )
            self.selected_tick = tick
        if self.selected is not None:
            action = message["affordance"] if token == self.selected else "IDLE"
        elif sum(self.counts[token]) < 4:
            action = message["affordance"]
        else:
            action = "IDLE"
        return {"op": "act", "action": action,
                "selected": self.selected, "selected_tick": self.selected_tick}


def main() -> None:
    learner = Learner()
    for raw in sys.stdin:
        try:
            answer = learner.reply(json.loads(raw))
            sys.stdout.write(json.dumps(answer, separators=(",", ":")) + "\n")
            sys.stdout.flush()
        except (KeyError, TypeError, ValueError) as error:
            print(f"candidate protocol error: {error}", file=sys.stderr)
            raise SystemExit(2) from error


if __name__ == "__main__":
    main()
