"""Frozen EI-005 harmonic eligibility-projected consolidation candidate."""

from __future__ import annotations

import math
import struct
import statistics

import numpy as np

from .ei001 import ReactivationDecision
from .ei_bench001_v2 import ObjectRecord, _stable_hash_int

DIMENSION = 16
DECAY = 0.825
ANISOTROPY_THRESHOLD = 0.80
PROMINENCE_THRESHOLD = 0.20
EIGENVALUE_THRESHOLD = 1e-8
STATE_FLOATS = 3 * DIMENSION * DIMENSION
STATE_BYTES = STATE_FLOATS * 8
FEATURE_RADIUS = math.sqrt(0.75)
_DIAGONAL = np.eye(DIMENSION, dtype=float)


def harmonic_lift(
    features: tuple[float, float, float, float],
) -> np.ndarray:
    """Degree <=3 real spherical-harmonic lift of the visible 3D direction.

    The ordering/sign convention is fixed but has no semantic significance.
    The 16-vector is unit-normalized. No object identifier enters this map.
    """

    x = float(features[1]) / FEATURE_RADIUS
    y = float(features[2]) / FEATURE_RADIUS
    z = float(features[3]) / FEATURE_RADIUS

    # Normalize the source direction defensively against tiny roundoff.
    norm = math.sqrt(x * x + y * y + z * z)
    if norm == 0.0:
        raise ValueError("EI-005 harmonic lift requires a non-zero sphere direction")
    x /= norm
    y /= norm
    z /= norm

    pi = math.pi
    values = np.asarray(
        [
            0.5 * math.sqrt(1.0 / pi),
            math.sqrt(3.0 / (4.0 * pi)) * y,
            math.sqrt(3.0 / (4.0 * pi)) * z,
            math.sqrt(3.0 / (4.0 * pi)) * x,
            0.5 * math.sqrt(15.0 / pi) * x * y,
            0.5 * math.sqrt(15.0 / pi) * y * z,
            0.25 * math.sqrt(5.0 / pi) * (3.0 * z * z - 1.0),
            0.5 * math.sqrt(15.0 / pi) * x * z,
            0.25 * math.sqrt(15.0 / pi) * (x * x - y * y),
            0.25
            * math.sqrt(35.0 / (2.0 * pi))
            * y
            * (3.0 * x * x - y * y),
            0.5 * math.sqrt(105.0 / pi) * x * y * z,
            0.25
            * math.sqrt(21.0 / (2.0 * pi))
            * y
            * (5.0 * z * z - 1.0),
            0.25 * math.sqrt(7.0 / pi) * z * (5.0 * z * z - 3.0),
            0.25
            * math.sqrt(21.0 / (2.0 * pi))
            * x
            * (5.0 * z * z - 1.0),
            0.25
            * math.sqrt(105.0 / pi)
            * z
            * (x * x - y * y),
            0.25
            * math.sqrt(35.0 / (2.0 * pi))
            * x
            * (x * x - 3.0 * y * y),
        ],
        dtype=float,
    )
    lifted_norm = float(np.linalg.norm(values))
    if lifted_norm == 0.0:
        raise AssertionError("real spherical-harmonic basis unexpectedly vanished")
    return values / lifted_norm


def _quadratic(matrix: np.ndarray, vector: np.ndarray) -> float:
    return float(vector @ matrix @ vector)


class HarmonicEligibilityConsolidation:
    """Three fixed shared matrices: fast, slow, and generic eligibility."""

    __slots__ = ("fast", "slow", "eligibility")

    def __init__(self) -> None:
        self.fast = np.zeros((DIMENSION, DIMENSION), dtype=float)
        self.slow = np.zeros((DIMENSION, DIMENSION), dtype=float)
        self.eligibility = np.zeros((DIMENSION, DIMENSION), dtype=float)

    def fast_anisotropy(self) -> tuple[np.ndarray, float]:
        trace_mean = float(np.trace(self.fast)) / DIMENSION
        directional = self.fast - trace_mean * _DIAGONAL
        return directional, float(np.linalg.norm(directional))

    def slow_anisotropy_norm(self) -> float:
        trace_mean = float(np.trace(self.slow)) / DIMENSION
        return float(np.linalg.norm(self.slow - trace_mean * _DIAGONAL))

    def eligibility_norm(self) -> float:
        return float(np.linalg.norm(self.eligibility))

    def update_lifted(
        self,
        lifted: np.ndarray,
        causal_delta: int,
    ) -> None:
        if causal_delta not in (-1, 0, 1):
            raise ValueError("causal_delta must be -1, 0, or +1")
        if lifted.shape != (DIMENSION,):
            raise ValueError("EI-005 lifted feature has wrong dimension")

        addressed = _quadratic(self.fast, lifted)
        factor = float(causal_delta) - (1.0 - DECAY) * addressed
        outer = np.outer(lifted, lifted)
        self.fast += factor * outer

        _, anisotropy_norm = self.fast_anisotropy()
        if anisotropy_norm >= ANISOTROPY_THRESHOLD:
            self.eligibility += outer
        else:
            self.eligibility.fill(0.0)

    def update(
        self,
        features: tuple[float, float, float, float],
        causal_delta: int,
    ) -> None:
        self.update_lifted(harmonic_lift(features), causal_delta)

    def quiet_tick(self) -> bool:
        directional, anisotropy_norm = self.fast_anisotropy()
        if (
            anisotropy_norm < ANISOTROPY_THRESHOLD
            or self.eligibility_norm() <= EIGENVALUE_THRESHOLD
        ):
            self.eligibility.fill(0.0)
            return False

        eigenvalues, eigenvectors = np.linalg.eigh(self.eligibility)
        keep = eigenvalues > EIGENVALUE_THRESHOLD
        if not bool(np.any(keep)):
            self.eligibility.fill(0.0)
            return False

        basis = eigenvectors[:, keep]
        projector = basis @ basis.T
        self.slow += projector @ (directional - self.slow) @ projector
        self.eligibility.fill(0.0)
        return True

    def quiet_ticks(self, count: int) -> bool:
        if count < 0:
            raise ValueError("quiet tick count must be non-negative")
        activated = False
        for _ in range(count):
            activated = self.quiet_tick() or activated
        return activated

    def score_lifted(
        self,
        lifted: np.ndarray,
        *,
        slow_only: bool = False,
    ) -> float:
        matrix = self.slow if slow_only else self.fast + self.slow
        return _quadratic(matrix, lifted)

    def decide(
        self,
        objects: tuple[ObjectRecord, ...],
        *,
        slow_only: bool = False,
    ) -> ReactivationDecision:
        scored = [
            (
                record.object_handle,
                self.score_lifted(
                    harmonic_lift(record.features),
                    slow_only=slow_only,
                ),
            )
            for record in objects
        ]
        mean_score = statistics.fmean(score for _, score in scored)
        ranked = tuple(
            sorted(
                scored,
                key=lambda item: (-item[1], _stable_hash_int(item[0])),
            )
        )
        top_handle, top_score = ranked[0]
        prominence = top_score - mean_score
        if prominence > PROMINENCE_THRESHOLD:
            return ReactivationDecision(
                action="REOPEN",
                object_handle=top_handle,
                prominence=prominence,
                max_score=top_score,
                mean_score=mean_score,
                ranked=ranked,
            )
        return ReactivationDecision(
            action="IDLE",
            object_handle=None,
            prominence=prominence,
            max_score=top_score,
            mean_score=mean_score,
            ranked=ranked,
        )

    @property
    def retrieval_count(self) -> int:
        return 0

    def serialize(self) -> bytes:
        values = np.concatenate(
            (
                self.fast.reshape(-1),
                self.slow.reshape(-1),
                self.eligibility.reshape(-1),
            )
        )
        payload = struct.pack(f"!{STATE_FLOATS}d", *values.tolist())
        if len(payload) != STATE_BYTES:
            raise AssertionError("EI-005 state serialization changed size")
        return payload

    @classmethod
    def restore(
        cls,
        payload: bytes,
    ) -> "HarmonicEligibilityConsolidation":
        if len(payload) != STATE_BYTES:
            raise ValueError("EI-005 requires exactly 6144 state bytes")
        values = np.asarray(
            struct.unpack(f"!{STATE_FLOATS}d", payload),
            dtype=float,
        )
        state = cls()
        block = DIMENSION * DIMENSION
        state.fast = values[:block].reshape(DIMENSION, DIMENSION).copy()
        state.slow = values[block : 2 * block].reshape(DIMENSION, DIMENSION).copy()
        state.eligibility = values[2 * block :].reshape(DIMENSION, DIMENSION).copy()
        if state.serialize() != payload:
            raise AssertionError("EI-005 restore is not byte exact")
        return state
