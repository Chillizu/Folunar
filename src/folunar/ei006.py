"""Frozen EI-006 coverage-weighted local consolidation candidate."""

from __future__ import annotations

import numpy as np

from .ei005 import (
    ANISOTROPY_THRESHOLD,
    DECAY,
    DIMENSION,
    EIGENVALUE_THRESHOLD,
    FEATURE_RADIUS,
    PROMINENCE_THRESHOLD,
    STATE_BYTES,
    STATE_FLOATS,
    HarmonicEligibilityConsolidation,
    harmonic_lift,
)


class CoverageWeightedConsolidation(HarmonicEligibilityConsolidation):
    """EI-005 state and representation with coverage-weighted local erasure."""

    __slots__ = ()

    def coverage_fraction(self) -> float:
        """Return rho for the current eligibility range without mutating state."""

        if self.eligibility_norm() <= EIGENVALUE_THRESHOLD:
            return 0.0

        eigenvalues, eigenvectors = np.linalg.eigh(self.eligibility)
        keep = eigenvalues > EIGENVALUE_THRESHOLD
        if not bool(np.any(keep)):
            return 0.0

        basis = eigenvectors[:, keep]
        projector = basis @ basis.T
        slow_norm = float(np.linalg.norm(self.slow))
        if slow_norm == 0.0:
            return 0.0

        local_slow = projector @ self.slow @ projector
        rho = float(np.linalg.norm(local_slow)) / slow_norm
        return min(1.0, max(0.0, rho))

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
        local_target = projector @ directional @ projector
        local_slow = projector @ self.slow @ projector

        slow_norm = float(np.linalg.norm(self.slow))
        if slow_norm == 0.0:
            rho = 0.0
        else:
            rho = float(np.linalg.norm(local_slow)) / slow_norm
            rho = min(1.0, max(0.0, rho))

        self.slow += local_target - rho * local_slow
        self.eligibility.fill(0.0)
        return True
