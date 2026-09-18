"""Minimal fast-state mechanism track for PG-001.

The candidate is intentionally tiny: five supervised deployment experiences are
compressed into a two-dimensional fast state. The point is not model scale; the
point is to make experience-as-disposition causally testable before introducing
neural adapters or learned update rules.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import hashlib
import json
import math
import random

PLASTICITY_GENERATOR_VERSION = "pg001-linear-room-v1"


@dataclass(frozen=True, slots=True)
class PlasticityObservation:
    sample_id: str
    features: tuple[float, float]
    options: tuple[str, str]
    surface_token: str

    def observation_hash(self) -> str:
        payload = (
            f"{self.sample_id}|{self.features[0]:.12f}|{self.features[1]:.12f}|"
            f"{self.options[0]}|{self.options[1]}|{self.surface_token}"
        )
        return "sha256:" + hashlib.sha256(payload.encode("utf-8")).hexdigest()


@dataclass(frozen=True, slots=True)
class PlasticityVerification:
    correct: bool
    correct_index: int
    chosen_index: int
    chosen_action: str


@dataclass(frozen=True, slots=True)
class LabeledExperience:
    observation: PlasticityObservation
    correct_index: int


class PlasticityWorld:
    """World with a hidden linear rule and fresh surface symbols per sample."""

    def __init__(self, seed: int, *, inverted_rule: bool = False) -> None:
        self.seed = seed
        self._rng = random.Random(seed)
        angle = self._rng.random() * 2.0 * math.pi
        direction = -1.0 if inverted_rule else 1.0
        self._weight = (
            direction * math.cos(angle),
            direction * math.sin(angle),
        )
        self._counter = 0

    def _token(self, prefix: str) -> str:
        value = self._rng.getrandbits(48)
        return f"{prefix}{value:012x}"

    def sample(self, role: str) -> PlasticityObservation:
        angle = self._rng.random() * 2.0 * math.pi
        features = (math.cos(angle), math.sin(angle))
        options = ("--" + self._token("a"), "--" + self._token("b"))
        observation = PlasticityObservation(
            sample_id=f"seed-{self.seed}-{role}-{self._counter:04d}",
            features=features,
            options=options,
            surface_token=self._token("x"),
        )
        self._counter += 1
        return observation

    def correct_index(self, observation: PlasticityObservation) -> int:
        score = (
            self._weight[0] * observation.features[0]
            + self._weight[1] * observation.features[1]
        )
        return 1 if score >= 0.0 else 0

    def label(self, observation: PlasticityObservation) -> LabeledExperience:
        return LabeledExperience(
            observation=observation,
            correct_index=self.correct_index(observation),
        )

    def verify(
        self,
        observation: PlasticityObservation,
        action: str,
    ) -> PlasticityVerification:
        try:
            chosen_index = observation.options.index(action)
        except ValueError:
            chosen_index = -1
        correct_index = self.correct_index(observation)
        return PlasticityVerification(
            correct=chosen_index == correct_index,
            correct_index=correct_index,
            chosen_index=chosen_index,
            chosen_action=action,
        )


def fallback_index(observation: PlasticityObservation) -> int:
    payload = (
        f"{observation.sample_id}|{observation.options[0]}|"
        f"{observation.options[1]}|{observation.surface_token}"
    )
    return hashlib.sha256(payload.encode("utf-8")).digest()[0] & 1


class BoundedContextTracker:
    def __init__(self, capacity: int = 16) -> None:
        self.capacity = capacity
        self._ids: deque[str] = deque(maxlen=capacity)

    def observe(self, sample_id: str) -> None:
        self._ids.append(sample_id)

    def contains_any(self, sample_ids: set[str]) -> bool:
        return any(sample_id in sample_ids for sample_id in self._ids)


class FrozenPlasticityBaseline:
    name = "P0"

    def decide(self, observation: PlasticityObservation) -> str:
        return observation.options[fallback_index(observation)]


class EpisodicNearestBaseline:
    name = "P1"

    def __init__(self) -> None:
        self._episodes: list[LabeledExperience] = []

    def observe(self, experience: LabeledExperience) -> None:
        self._episodes.append(experience)

    @property
    def storage_size(self) -> int:
        return len(self._episodes)

    def decide(
        self,
        observation: PlasticityObservation,
    ) -> tuple[str, str | None]:
        if not self._episodes:
            return (
                observation.options[fallback_index(observation)],
                None,
            )
        nearest = max(
            self._episodes,
            key=lambda episode: (
                episode.observation.features[0] * observation.features[0]
                + episode.observation.features[1] * observation.features[1]
            ),
        )
        return (
            observation.options[nearest.correct_index],
            nearest.observation.sample_id,
        )


class FastLinearState:
    """Two-float deployment-time state with a fixed Hebbian-style update."""

    name = "P2"

    def __init__(self) -> None:
        self.weights = [0.0, 0.0]
        self.update_count = 0

    def decide_index(self, observation: PlasticityObservation) -> int:
        if self.weights == [0.0, 0.0]:
            return fallback_index(observation)
        score = (
            self.weights[0] * observation.features[0]
            + self.weights[1] * observation.features[1]
        )
        return 1 if score >= 0.0 else 0

    def decide(self, observation: PlasticityObservation) -> str:
        return observation.options[self.decide_index(observation)]

    def update(self, experience: LabeledExperience) -> float:
        sign = 1.0 if experience.correct_index == 1 else -1.0
        dx = sign * experience.observation.features[0]
        dy = sign * experience.observation.features[1]
        self.weights[0] += dx
        self.weights[1] += dy
        self.update_count += 1
        return math.hypot(dx, dy)

    def reset(self) -> None:
        self.weights[:] = [0.0, 0.0]
        self.update_count = 0

    def checkpoint_id(self) -> str:
        payload = self.serialize()
        return "phi:" + hashlib.sha256(payload).hexdigest()[:16]

    def serialize(self) -> bytes:
        payload = {
            "weights": self.weights,
            "update_count": self.update_count,
            "version": 1,
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    @classmethod
    def restore(cls, payload: bytes) -> "FastLinearState":
        data = json.loads(payload.decode("utf-8"))
        if data.get("version") != 1:
            raise ValueError("unsupported FastLinearState checkpoint version")
        weights = data.get("weights")
        if not isinstance(weights, list) or len(weights) != 2:
            raise ValueError("invalid FastLinearState weights")
        state = cls()
        state.weights = [float(weights[0]), float(weights[1])]
        state.update_count = int(data.get("update_count", 0))
        return state


class FastDecayedLinearState(FastLinearState):
    """Same two-float state with a frozen recency-weighted update law."""

    name = "U1"

    def __init__(self, decay: float = 0.5) -> None:
        super().__init__()
        if not 0.0 <= decay < 1.0:
            raise ValueError("decay must be in [0, 1)")
        self.decay = decay

    def update(self, experience: LabeledExperience) -> float:
        before = tuple(self.weights)
        sign = 1.0 if experience.correct_index == 1 else -1.0
        self.weights[0] = (
            self.decay * self.weights[0]
            + sign * experience.observation.features[0]
        )
        self.weights[1] = (
            self.decay * self.weights[1]
            + sign * experience.observation.features[1]
        )
        self.update_count += 1
        return math.hypot(
            self.weights[0] - before[0],
            self.weights[1] - before[1],
        )

    def serialize(self) -> bytes:
        payload = {
            "weights": self.weights,
            "update_count": self.update_count,
            "version": 1,
            "decay": self.decay,
            "kind": "decayed",
        }
        return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    @classmethod
    def restore(cls, payload: bytes) -> "FastDecayedLinearState":
        data = json.loads(payload.decode("utf-8"))
        if data.get("version") != 1 or data.get("kind") != "decayed":
            raise ValueError("unsupported FastDecayedLinearState checkpoint")
        weights = data.get("weights")
        if not isinstance(weights, list) or len(weights) != 2:
            raise ValueError("invalid FastDecayedLinearState weights")
        state = cls(decay=float(data.get("decay", 0.5)))
        state.weights = [float(weights[0]), float(weights[1])]
        state.update_count = int(data.get("update_count", 0))
        return state


def control_action(value: float, options: tuple[str, str]) -> str:
    """Stable old capability deliberately independent from fast state."""

    return options[1 if value >= 0.0 else 0]
