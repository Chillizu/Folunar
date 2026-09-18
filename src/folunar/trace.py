"""Append-only research traces for Folunar experiments.

The trace is deliberately boring infrastructure. It exists so claims about
long-term learning can be tied to concrete observations, actions, outcomes,
memory reads, and plastic-state versions instead of post-hoc narratives.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any, Iterable

TRACE_SCHEMA_VERSION = 2
SUPPORTED_TRACE_SCHEMA_VERSIONS = frozenset({1, 2})


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(slots=True)
class TraceEvent:
    run_id: str
    episode_id: str
    step: int
    observation_hash: str
    action: str
    effect: dict[str, Any]
    world_prediction: dict[str, Any]
    actual_outcome: dict[str, Any]
    retrieved_memory_ids: list[str] = field(default_factory=list)
    metamemory_prediction: dict[str, float] = field(default_factory=dict)
    fast_state_checkpoint: str | None = None
    policy_version: str | None = None
    permission_decision: str | None = None
    external_artifact_changes: list[dict[str, Any]] = field(default_factory=list)
    verifier_result: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=utc_now_iso)
    schema_version: int = TRACE_SCHEMA_VERSION

    def validate(self) -> None:
        if not self.run_id:
            raise ValueError("run_id must not be empty")
        if not self.episode_id:
            raise ValueError("episode_id must not be empty")
        if self.step < 0:
            raise ValueError("step must be >= 0")
        if not self.observation_hash:
            raise ValueError("observation_hash must not be empty")
        if self.schema_version not in SUPPORTED_TRACE_SCHEMA_VERSIONS:
            supported = ", ".join(
                str(version) for version in sorted(SUPPORTED_TRACE_SCHEMA_VERSIONS)
            )
            raise ValueError(
                f"unsupported trace schema version: {self.schema_version}; "
                f"supported versions: {supported}"
            )

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        return asdict(self)

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "TraceEvent":
        event = cls(**payload)
        event.validate()
        return event


class TraceLog:
    """Append-only JSONL event log with explicit schema validation."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    def append(self, event: TraceEvent) -> None:
        payload = event.to_dict()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True))
            handle.write("\n")

    def read(self) -> Iterable[TraceEvent]:
        if not self.path.exists():
            return
        with self.path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    payload = json.loads(line)
                    yield TraceEvent.from_dict(payload)
                except (json.JSONDecodeError, TypeError, ValueError) as exc:
                    raise ValueError(
                        f"invalid trace event at {self.path}:{line_number}: {exc}"
                    ) from exc
