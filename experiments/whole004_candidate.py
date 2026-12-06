"""WHOLE-004 isolated candidate: one shared online contextual readout, not a task lookup."""
from __future__ import annotations

from collections import deque
import json
import math
import struct
import sys

sys.path.insert(0, "/candidate/model.json")  # read-only, manifest-pinned model bundle
from folunar.pg003 import SharedObservation, _fallback_index  # noqa: E402

RIDGE = 0.1
EMPTY_PHI = struct.pack("!7dQ", *([0.] * 7), 0).hex()


class SharedReadout:
    """Context Gram (00,01,11), label-feature cross-sum (00,01,10,11)."""

    def __init__(self, phi: str) -> None:
        data = bytes.fromhex(phi)
        if len(data) != 64:
            raise ValueError("invalid fast-state size")
        *self.values, self.count = struct.unpack("!7dQ", data)
        if not all(math.isfinite(value) for value in self.values) or self.count > 128:
            raise ValueError("invalid fast state")

    def checkpoint(self) -> str:
        return struct.pack("!7dQ", *self.values, self.count).hex()

    def score(self, observation: SharedObservation) -> float:
        c0, c1 = observation.context_cue
        x0, x1 = observation.features
        g00, g01, g11, s00, s01, s10, s11 = self.values
        a, d = RIDGE + g00, RIDGE + g11
        determinant = a * d - g01 * g01
        if determinant <= 0:
            raise ValueError("non-positive context Gram")
        u0 = (d * c0 - g01 * c1) / determinant
        u1 = (a * c1 - g01 * c0) / determinant
        return (u0 * s00 + u1 * s10) * x0 + (u0 * s01 + u1 * s11) * x1

    def update(self, observation: SharedObservation, correct: int) -> float:
        c0, c1 = observation.context_cue
        x0, x1 = observation.features
        sign = 2 * correct - 1
        delta = (c0 * c0, c0 * c1, c1 * c1,
                 sign * c0 * x0, sign * c0 * x1, sign * c1 * x0, sign * c1 * x1)
        for i, value in enumerate(delta):
            self.values[i] += value
        self.count += 1
        return math.sqrt(sum(value * value for value in delta))


def main() -> None:
    state: SharedReadout | None = None
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    pending: SharedObservation | None = None
    action_index = -1
    for line in sys.stdin.buffer:
        if len(line) > 8192 or not line.endswith(b"\n"):
            raise ValueError("oversized or partial command")
        message = json.loads(line)
        operation = message["op"]
        if operation == "init" and state is None:
            state = SharedReadout(message["phi"])
            result = {"phi": state.checkpoint(), "working_state": 0}
        elif operation == "decide" and state is not None and pending is None:
            data = message["observation"]
            observation = SharedObservation(
                sample_id=data["sample_id"], context_name=data["context_name"],
                context_token=data["context_token"], context_cue=tuple(data["context_cue"]),
                features=tuple(data["features"]), options=tuple(data["options"]),
                surface_token=data["surface_token"],
            )
            if (len(observation.context_cue) != 2 or len(observation.features) != 2
                or len(observation.options) != 2):
                raise ValueError("invalid observation dimensions")
            retrieved = message["retrieved"]
            if (len(retrieved) > 3 or any(item["correct_index"] not in (0, 1)
                                         or not 0 <= item["similarity"] <= 1 for item in retrieved)):
                raise ValueError("invalid episodic retrieval")
            numerator = sum((2 * r["correct_index"] - 1) * r["similarity"] for r in retrieved)
            denominator = sum(r["similarity"] for r in retrieved)
            episodic = .35 * numerator / denominator if denominator else 0.
            working = .05 * sum(error for token, error in recent if token == observation.context_token)
            plastic = state.score(observation)
            drive = plastic + episodic + working
            h = z = 0.
            for step in range(1, 33):
                next_h = math.tanh(.75 * h + .25 * drive)
                next_z = math.tanh(.5 * z + .5 * drive + .1 * h)
                converged = step >= 2 and max(abs(next_h - h), abs(next_z - z)) < .005
                h, z = next_h, next_z
                if converged:
                    break
            action_index = int(z >= 0) if z else _fallback_index(observation)
            pending = observation
            result = {"action": observation.options[action_index], "action_index": action_index,
                      "steps": step, "plastic_score": plastic, "episodic_score": episodic,
                      "working_score": working, "retrieved_ids": [r["id"] for r in retrieved],
                      "phi": state.checkpoint(), "working_state": len(recent)}
        elif operation == "feedback" and state is not None and pending is not None:
            correct = message["correct_index"]
            if correct not in (0, 1):
                raise ValueError("invalid feedback")
            before = state.checkpoint()
            magnitude = state.update(pending, correct)
            recent.append((pending.context_token, float(correct - action_index)))
            result = {"phi_before": before, "phi": state.checkpoint(),
                      "update_magnitude": magnitude, "working_state": len(recent)}
            pending = None
        elif operation == "clear" and state is not None and pending is not None:
            pending = None
            result = {"phi": state.checkpoint(), "working_state": len(recent)}
        elif operation == "snapshot" and state is not None and pending is None:
            result = {"phi": state.checkpoint(), "working_state": len(recent)}
        else:
            raise ValueError("illegal worker state transition")
        sys.stdout.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
