"""Frozen EI-008 intrinsic harmonic operator-manifold candidate."""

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
    FEATURE_RADIUS,
    PROMINENCE_THRESHOLD,
    harmonic_lift,
)
from .ei007 import symmetric_matrix, symmetric_vectorize
from .ei_bench001_v2 import ObjectRecord, _stable_hash_int

MANIFOLD_DIMENSION = 49
SYMMETRIC_OPERATOR_DIMENSION = DIMENSION * (DIMENSION + 1) // 2
MANIFOLD_ACCEPTANCE_THRESHOLD = 1e-10
ELIGIBILITY_RESIDUAL_THRESHOLD = 1e-8
REORTHOGONALIZATION_PASSES = 1
RANK_FORMAT = "Q"
RANK_BYTES = 8
STATE_FLOATS = (
    MANIFOLD_DIMENSION
    + MANIFOLD_DIMENSION
    + MANIFOLD_DIMENSION * MANIFOLD_DIMENSION
)
STATE_BYTES = STATE_FLOATS * 8 + RANK_BYTES


def _integer_sphere_features():
    """Yield the frozen label-free integer-direction feature sequence."""

    for radius in (1, 2, 3, 4, 5):
        triples = sorted(
            (a, b, c)
            for a in range(-radius, radius + 1)
            for b in range(-radius, radius + 1)
            for c in range(-radius, radius + 1)
            if (a, b, c) != (0, 0, 0)
            and max(abs(a), abs(b), abs(c)) == radius
        )
        for a, b, c in triples:
            direction = np.asarray((a, b, c), dtype=float)
            direction /= float(np.linalg.norm(direction))
            yield (
                0.5,
                float(FEATURE_RADIUS * direction[0]),
                float(FEATURE_RADIUS * direction[1]),
                float(FEATURE_RADIUS * direction[2]),
            )


def _build_manifold_basis() -> np.ndarray:
    columns: list[np.ndarray] = []

    for features in _integer_sphere_features():
        lifted = harmonic_lift(features)
        residual = symmetric_vectorize(np.outer(lifted, lifted))

        if columns:
            basis = np.stack(columns, axis=1)
            residual -= basis @ (basis.T @ residual)
            # Exactly one deterministic re-orthogonalization pass.
            residual -= basis @ (basis.T @ residual)

        norm = float(np.linalg.norm(residual))
        if norm > MANIFOLD_ACCEPTANCE_THRESHOLD:
            columns.append(residual / norm)
            if len(columns) == MANIFOLD_DIMENSION:
                break

    if len(columns) != MANIFOLD_DIMENSION:
        raise AssertionError("EI-008 static manifold basis did not reach rank 49")

    basis = np.stack(columns, axis=1)
    gram_error = float(
        np.max(
            np.abs(
                basis.T @ basis
                - np.eye(MANIFOLD_DIMENSION, dtype=float)
            )
        )
    )
    if gram_error > 1e-12:
        raise AssertionError("EI-008 static manifold basis is not orthonormal")

    return basis


MANIFOLD_BASIS = _build_manifold_basis()
_IDENTITY_OPERATOR = symmetric_vectorize(np.eye(DIMENSION, dtype=float))
IDENTITY_COORDS = MANIFOLD_BASIS.T @ _IDENTITY_OPERATOR


def static_basis_gram_error() -> float:
    return float(
        np.max(
            np.abs(
                MANIFOLD_BASIS.T @ MANIFOLD_BASIS
                - np.eye(MANIFOLD_DIMENSION, dtype=float)
            )
        )
    )


def identity_projection_residual() -> float:
    reconstructed = MANIFOLD_BASIS @ IDENTITY_COORDS
    return float(np.linalg.norm(_IDENTITY_OPERATOR - reconstructed))


def operator_coordinates(lifted: np.ndarray) -> np.ndarray:
    if lifted.shape != (DIMENSION,):
        raise ValueError("EI-008 lifted feature has wrong dimension")
    operator = symmetric_vectorize(np.outer(lifted, lifted))
    return MANIFOLD_BASIS.T @ operator


def operator_projection_residual(lifted: np.ndarray) -> float:
    operator = symmetric_vectorize(np.outer(lifted, lifted))
    coords = MANIFOLD_BASIS.T @ operator
    residual = operator - MANIFOLD_BASIS @ coords
    return float(np.linalg.norm(residual))


def reconstruct_matrix(coords: np.ndarray) -> np.ndarray:
    if coords.shape != (MANIFOLD_DIMENSION,):
        raise ValueError("EI-008 intrinsic coordinate vector has wrong shape")
    return symmetric_matrix(MANIFOLD_BASIS @ coords)


class IntrinsicOperatorConsolidation:
    """EI-007 dynamics expressed exactly in the intrinsic 49D operator basis."""

    __slots__ = ("f", "s", "Q", "rank")

    def __init__(self) -> None:
        self.f = np.zeros(MANIFOLD_DIMENSION, dtype=float)
        self.s = np.zeros(MANIFOLD_DIMENSION, dtype=float)
        self.Q = np.zeros(
            (MANIFOLD_DIMENSION, MANIFOLD_DIMENSION),
            dtype=float,
        )
        self.rank = 0

    def _clear_operator_basis(self) -> None:
        if self.rank:
            self.Q[:, : self.rank] = 0.0
        self.rank = 0

    def fast_anisotropy(self) -> tuple[np.ndarray, float]:
        trace = float(self.f @ IDENTITY_COORDS)
        directional = self.f - (trace / DIMENSION) * IDENTITY_COORDS
        return directional, float(np.linalg.norm(directional))

    def slow_anisotropy_norm(self) -> float:
        trace = float(self.s @ IDENTITY_COORDS)
        directional = self.s - (trace / DIMENSION) * IDENTITY_COORDS
        return float(np.linalg.norm(directional))

    def reconstructed_fast_matrix(self) -> np.ndarray:
        return reconstruct_matrix(self.f)

    def reconstructed_slow_matrix(self) -> np.ndarray:
        return reconstruct_matrix(self.s)

    def basis_gram_error(self) -> float:
        if self.rank == 0:
            return 0.0
        basis = self.Q[:, : self.rank]
        gram = basis.T @ basis
        return float(
            np.max(
                np.abs(
                    gram - np.eye(self.rank, dtype=float)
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
        coords = operator_coordinates(lifted)

        addressed = float(self.f @ coords)
        factor = float(causal_delta) - (1.0 - DECAY) * addressed
        self.f += factor * coords

        _, anisotropy_norm = self.fast_anisotropy()
        if anisotropy_norm < ANISOTROPY_THRESHOLD:
            self._clear_operator_basis()
            return

        residual = coords.copy()
        if self.rank:
            basis = self.Q[:, : self.rank]
            residual -= basis @ (basis.T @ residual)
            residual -= basis @ (basis.T @ residual)

        residual_norm = float(np.linalg.norm(residual))
        if (
            residual_norm > ELIGIBILITY_RESIDUAL_THRESHOLD
            and self.rank < MANIFOLD_DIMENSION
        ):
            self.Q[:, self.rank] = residual / residual_norm
            self.rank += 1

    def update(
        self,
        features: tuple[float, float, float, float],
        causal_delta: int,
    ) -> None:
        self.update_lifted(harmonic_lift(features), causal_delta)

    def quiet_tick(self) -> bool:
        directional, anisotropy_norm = self.fast_anisotropy()
        if anisotropy_norm < ANISOTROPY_THRESHOLD or self.rank == 0:
            self._clear_operator_basis()
            return False

        basis = self.Q[:, : self.rank]
        residual = directional - self.s
        self.s += basis @ (basis.T @ residual)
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
        coords = operator_coordinates(lifted)
        state = self.s if slow_only else self.f + self.s
        return float(state @ coords)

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
                self.f,
                self.s,
                self.Q.reshape(-1),
            )
        )
        payload = struct.pack(
            f"!{STATE_FLOATS}d{RANK_FORMAT}",
            *values.tolist(),
            self.rank,
        )
        if len(payload) != STATE_BYTES:
            raise AssertionError("EI-008 state serialization changed size")
        return payload

    @classmethod
    def restore(cls, payload: bytes) -> "IntrinsicOperatorConsolidation":
        if len(payload) != STATE_BYTES:
            raise ValueError(
                f"EI-008 requires exactly {STATE_BYTES} state bytes"
            )

        values = struct.unpack(
            f"!{STATE_FLOATS}d{RANK_FORMAT}",
            payload,
        )
        floats = np.asarray(values[:-1], dtype=float)
        rank = int(values[-1])
        if not 0 <= rank <= MANIFOLD_DIMENSION:
            raise ValueError("EI-008 operator rank out of range")

        state = cls()
        offset = 0
        state.f = floats[
            offset : offset + MANIFOLD_DIMENSION
        ].copy()
        offset += MANIFOLD_DIMENSION
        state.s = floats[
            offset : offset + MANIFOLD_DIMENSION
        ].copy()
        offset += MANIFOLD_DIMENSION
        basis_size = MANIFOLD_DIMENSION * MANIFOLD_DIMENSION
        state.Q = floats[
            offset : offset + basis_size
        ].reshape(
            MANIFOLD_DIMENSION,
            MANIFOLD_DIMENSION,
        ).copy()
        state.rank = rank

        if state.serialize() != payload:
            raise AssertionError("EI-008 restore is not byte exact")
        return state
