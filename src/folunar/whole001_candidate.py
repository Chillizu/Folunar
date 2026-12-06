"""WHOLE-001 isolated worker: current observation -> recurrent action -> S3 update.

The parent owns hidden truth, external episodes and checkpoint files. This process can
only see a read-only source bundle and the bounded JSON lines explicitly delivered.
"""
from __future__ import annotations

from collections import deque
import json
import math
import struct
import sys

sys.path.insert(0, "/candidate/model.json")  # read-only, source-pinned zip bundle
from folunar.pg003 import SharedExperience, SharedObservation  # noqa: E402
from folunar.pg005 import ErrorGatedProjectedFastMatrix  # noqa: E402


def checkpoint(state: ErrorGatedProjectedFastMatrix) -> str:
    return state.serialize().hex()


def main() -> None:
    state = ErrorGatedProjectedFastMatrix()
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    pending: SharedObservation | None = None
    action_index = -1
    initialized = False
    for line in sys.stdin.buffer:
        if len(line) > 8192 or not line.endswith(b"\n"):
            raise ValueError("oversized or partial command")
        message = json.loads(line)
        operation = message["op"]
        if operation == "init" and not initialized:
            raw = bytes.fromhex(message["phi"])
            if len(raw) != 40:
                raise ValueError("invalid phi checkpoint length")
            *weights, count = struct.unpack("!4dQ", raw)
            if not all(math.isfinite(weight) for weight in weights) or count > 128:
                raise ValueError("invalid phi checkpoint values")
            state.weights[:] = weights
            state.update_count = count
            initialized = True
            result = {"phi": checkpoint(state), "working_state": 0}
        elif operation == "decide" and initialized and pending is None:
            data = message["observation"]
            observation = SharedObservation(
                sample_id=data["sample_id"], context_name=data["context_name"],
                context_token=data["context_token"], context_cue=tuple(data["context_cue"]),
                features=tuple(data["features"]), options=tuple(data["options"]),
                surface_token=data["surface_token"],
            )
            if len(observation.context_cue) != 2 or len(observation.features) != 2 or len(observation.options) != 2:
                raise ValueError("invalid observation dimensions")
            retrieved = message["retrieved"]
            if len(retrieved) > 3:
                raise ValueError("retrieval exceeds capacity")
            if any(r["correct_index"] not in (0, 1) or not 0 <= r["similarity"] <= 1 for r in retrieved):
                raise ValueError("invalid retrieved episode")
            evidence = sum((2 * r["correct_index"] - 1) * r["similarity"] for r in retrieved)
            divisor = sum(r["similarity"] for r in retrieved)
            episodic = 0.35 * evidence / divisor if divisor else 0.0
            working = 0.05 * sum(error for token, error in recent if token == observation.context_token)
            plastic = state._score(observation)
            drive = plastic + episodic + working
            h = z = 0.0
            for step in range(1, 33):
                next_h = math.tanh(0.75 * h + 0.25 * drive)
                next_z = math.tanh(0.5 * z + 0.5 * drive + 0.1 * h)
                converged = step >= 2 and max(abs(next_h - h), abs(next_z - z)) < 0.005
                h, z = next_h, next_z
                if converged:
                    break
            action_index = int(z >= 0) if z else state.decide_index(observation)
            pending = observation
            result = {"action": observation.options[action_index], "action_index": action_index,
                      "steps": step, "plastic_score": plastic, "episodic_score": episodic,
                      "working_score": working, "retrieved_ids": [r["id"] for r in retrieved],
                      "phi": checkpoint(state), "working_state": len(recent)}
        elif operation == "feedback" and initialized and pending is not None:
            correct = message["correct_index"]
            if correct not in (0, 1):
                raise ValueError("invalid feedback")
            before = checkpoint(state)
            magnitude = state.update(SharedExperience(pending, correct))
            recent.append((pending.context_token, float(correct - action_index)))
            result = {"phi_before": before, "phi": checkpoint(state),
                      "update_magnitude": magnitude, "working_state": len(recent)}
            pending = None
        elif operation == "clear" and initialized and pending is not None:
            pending = None  # read-only evaluation: no label, no update
            result = {"phi": checkpoint(state), "working_state": len(recent)}
        elif operation == "snapshot" and initialized and pending is None:
            result = {"phi": checkpoint(state), "working_state": len(recent)}
        else:
            raise ValueError("illegal worker state transition")
        sys.stdout.write(json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
