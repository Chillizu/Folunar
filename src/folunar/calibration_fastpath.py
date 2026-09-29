"""Calibration-only fast-vector wash optimization.

This module intentionally does not return an EI-008 state. It reproduces only
the final fast vector observed by calibration proposal generation while
skipping Q/rank bookkeeping that cannot feed back into f on that code path.
"""

from __future__ import annotations

import random

import numpy as np

from .ei005 import DECAY

_WASH_SAMPLES = 4_096 // 2
_SEED_XOR = 0xE104_0004


def calibration_wash_fast_vector(
    initial_f: np.ndarray,
    vectors,
    seed: int,
) -> np.ndarray:
    """Return the calibration wash's final f with baseline float op ordering."""
    f = np.asarray(initial_f, dtype=float).copy()
    rng = random.Random(seed ^ _SEED_XOR)
    decay_term = 1.0 - DECAY

    for _ in range(_WASH_SAMPLES):
        _, coords = vectors[rng.randrange(len(vectors))]

        addressed = float(f @ coords)
        factor = 1.0 - decay_term * addressed
        f += factor * coords

        addressed = float(f @ coords)
        factor = -1.0 - decay_term * addressed
        f += factor * coords

    return f
