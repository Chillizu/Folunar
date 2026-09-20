"""Frozen EI-007 operator-write eligibility consolidation candidate."""

from __future__ import annotations

import math
import statistics
import struct

import numpy as np

from .ei001 import ReactivationDecision
from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    PROMINENCE_THRESHOLD,
    harmonic_lift,
)
from .ei_bench001_v2 import ObjectRecord, _stable_hash_int

OPERATOR_DIMENSION = DIMENSION * (DIMENSION + 1) // 2
GRAM_SCHMIDT_THRESHOLD = 1e-8
REORTHOGONALIZATION_PASSES = 1
RANK_BYTES = 8
RANK_FORMAT = "Q"
STATE_FLOATS = (
    DIMENSION * DIMENSION
    + DIMENSION * DIMENSION
    + OPERATOR_DIMENSION * OPERATOR_DIMENSION
)
STATE_BYTES = STATE_FLOATS * 8 + RANK_BYTES
_SQRT_TWO = math.sqrt(2.0)
_IDENTITY = np.eye(DIMENSION, dtype=float)


def symmetric_vectorize(matrix: np.ndarray) -> np.ndarray:
    """Frobenius-isometric vectorization of a symmetric 16x16 matrix."""

    if matrix.shape != (DIMENSION, DIMENSION):
        raise ValueError("EI-007 symmetric matrix has wrong shape")
    output = np.empty(OPERATOR_DIMENSION, dtype=float)
    index = 0
    for row in range(DIMENSION):
        output[index] = matrix[row, row]
        index += 1
        for col in range(row + 1, DIMENSION):
            output[index] = _SQRT_TWO * matrix[row, col]
            index += 1
    return output


def symmetric_matrix(vector: np.ndarray) -> np.ndarray:
    """Inverse of symmetric_vectorize."""

    if vector.shape != (OPERATOR_DIMENSION,):
        raise ValueError("EI-007 operator vector has wrong dimension")
    matrix = np.zeros((DIMENSION, DIMENSION), dtype=float)
    index = 0
    for row in range(DIMENSION):
        matrix[row, row] = vector[index]
        index += 1
        for col in range(row + 1, DIMENSION):
            value = vector[index] / _SQRT_TWO
            index += 1
            matrix[row, col] = value
            matrix[col, row] = value
    return matrix


def _quadratic(matrix: np.ndarray, vector: np.ndarray) -> float:
    return float(vector @ matrix @ vector)


class OperatorWriteEligibilityConsolidation:
    """Shared fast/slow state plus a fixed operator-write eligibility basis."""

    __slots__ = ("fast", "slow", "operator_basis", "operator_rank")

    def __init__(self) -> None:
        self.fast = np.zeros((DIMENSION, DIMENSION), dtype=float)
        self.slow = np.zeros((DIMENSION, DIMENSION), dtype=float)
        self.operator_basis = np.zeros(
            (OPERATOR_DIMENSION, OPERATOR_DIMENSION),
            dtype=float,
        )
        self.operator_rank = 0

    def fast_anisotropy(self) -> tuple[np.ndarray, float]:
        trace_mean = float(np.trace(self.fast)) / DIMENSION
        directional = self.fast - trace_mean * _IDENTITY
        return directional, float(np.linalg.norm(directional))

    def slow_anisotropy_norm(self) -> float:
        trace_mean = float(np.trace(self.slow)) / DIMENSION
        return float(np.linalg.norm(self.slow - trace_mean * _IDENTITY))

    def _clear_operator_basis(self) -> None:
        if self.operator_rank:
            self.operator_basis[:, : self.operator_rank] = 0.0
        self.operator_rank = 0

    def _accumulate_operator_direction(self, lifted: np.ndarray) -> None:
        operator = symmetric_vectorize(np.outer(lifted, lifted))

        if self.operator_rank:
            basis = self.operator_basis[:, : self.operator_rank]
            operator -= basis @ (basis.T @ operator)
            # Exactly one re-orthogonalization pass.
            operator -= basis @ (basis.T @ operator)

        residual_norm = float(np.linalg.norm(operator))
        if (
            residual_norm > GRAM_SCHMIDT_THRESHOLD
            and self.operator_rank < OPERATOR_DIMENSION
        ):
            self.operator_basis[:, self.operator_rank] = (
                operator / residual_norm
            )
            self.operator_rank += 1

    def basis_gram_error(self) -> float:
        if self.operator_rank == 0:
            return 0.0
        basis = self.operator_basis[:, : self.operator_rank]
        gram = basis.T @ basis
        return float(
            np.max(
                np.abs(
                    gram - np.eye(self.operator_rank, dtype=float)
                )
            )
        )

    def update_lifted(
        self,
        lifted: np.ndarray,
        causal_delta: int,
    ) -> None:
        if causal_delta not in (-1, 0, 1):
            raise ValueError("causal_delta must be -1, 0, or +1")
        if lifted.shape != (DIMENSION,):
            raise ValueError("EI-007 lifted feature has wrong dimension")

        addressed = _quadratic(self.fast, lifted)
        factor = float(causal_delta) - (1.0 - DECAY) * addressed
        self.fast += factor * np.outer(lifted, lifted)

        _, anisotropy_norm = self.fast_anisotropy()
        if anisotropy_norm >= ANISOTROPY_THRESHOLD:
            self._accumulate_operator_direction(lifted)
        else:
            self._clear_operator_basis()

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
            or self.operator_rank == 0
        ):
            self._clear_operator_basis()
            return False

        basis = self.operator_basis[:, : self.operator_rank]
        residual = symmetric_vectorize(directional - self.slow)
        correction = basis @ (basis.T @ residual)
        self.slow += symmetric_matrix(correction)
        self._clear_operator_basis()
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
                self.operator_basis.reshape(-1),
            )
        )
        payload = struct.pack(
            f"!{STATE_FLOATS}d{RANK_FORMAT}",
            *values.tolist(),
            self.operator_rank,
        )
        if len(payload) != STATE_BYTES:
            raise AssertionError("EI-007 state serialization changed size")
        return payload

    @classmethod
    def restore(
        cls,
        payload: bytes,
    ) -> "OperatorWriteEligibilityConsolidation":
        if len(payload) != STATE_BYTES:
            raise ValueError(
                f"EI-007 requires exactly {STATE_BYTES} state bytes"
            )
        values = struct.unpack(
            f"!{STATE_FLOATS}d{RANK_FORMAT}",
            payload,
        )
        floats = np.asarray(values[:-1], dtype=float)
        rank = int(values[-1])
        if not 0 <= rank <= OPERATOR_DIMENSION:
            raise ValueError("EI-007 operator rank out of range")

        state = cls()
        block = DIMENSION * DIMENSION
        basis_block = OPERATOR_DIMENSION * OPERATOR_DIMENSION
        state.fast = floats[:block].reshape(
            DIMENSION, DIMENSION
        ).copy()
        state.slow = floats[block : 2 * block].reshape(
            DIMENSION, DIMENSION
        ).copy()
        state.operator_basis = floats[
            2 * block : 2 * block + basis_block
        ].reshape(
            OPERATOR_DIMENSION,
            OPERATOR_DIMENSION,
        ).copy()
        state.operator_rank = rank

        if state.serialize() != payload:
            raise AssertionError("EI-007 restore is not byte exact")
        return state
