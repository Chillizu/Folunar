#!/usr/bin/env python3
"""Development-only exogenous memory generator on spent EI-BASIN-006 roots."""

from __future__ import annotations

import collections
import hashlib
import math
import statistics

import numpy as np

import ei_basin006_isotropic_transfer as e6
from folunar.ei_geom002 import _build_cached_lifetime, _cached_chapter, _cached_wash, _cached_wash_vectors

OWNER_LABEL = "EI-BASIN-007-exogenous-memory-dev-v1:owner-pair"
CONDITIONING_NAMESPACE = 2_311_435_579
CONDITIONING_CONTEXTS = 16


def _hash64(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:8], "big")


def _owner_pair(root: int, owners: list[int]) -> tuple[int, int]:
    if len(owners) < 2:
        raise AssertionError("need at least two owners")
    first_index = _hash64(f"{OWNER_LABEL}:{root}:a") % len(owners)
    first = owners[first_index]
    remaining = [owner for owner in owners if owner != first]
    second_index = _hash64(f"{OWNER_LABEL}:{root}:b") % len(remaining)
    return first, remaining[second_index]


def _carrier(payload: bytes, fast: np.ndarray):
    state = e6.IntrinsicOperatorConsolidation.restore(payload)
    state.f = np.asarray(fast, dtype=float).copy()
    return state


def _select_dormant(root, payload, life, old, new):
    fbar = 0.5 * (old.f + new.f)
    owners = e6.observability._decision_pair(fbar, old.s, new.s, life)
    if owners[0] == owners[1]:
        return {
            "fast": fbar.copy(),
            "source": "post_chapter_midpoint",
            "conditioning_index": -1,
            "dormant_owner": owners[0],
        }

    for index in range(CONDITIONING_CONTEXTS):
        carrier = _carrier(payload, fbar)
        before = carrier.s.copy()
        seed = root + CONDITIONING_NAMESPACE + index
        _cached_wash(carrier, _cached_wash_vectors(seed), seed)
        if not np.array_equal(carrier.s, before):
            raise AssertionError("conditioning wash changed slow state")
        owners = e6.observability._decision_pair(carrier.f, old.s, new.s, life)
        if owners[0] == owners[1]:
            return {
                "fast": carrier.f.copy(),
                "source": "conditioning_wash",
                "conditioning_index": index,
                "conditioning_seed": seed,
                "dormant_owner": owners[0],
            }
    return None


def _run(root: int, block: int, seed_index: int):
    life = _build_cached_lifetime(root)
    payload = life["state"].serialize()
    owners = list(range(len(life["worlds"])))
    owner_a, owner_b = _owner_pair(root, owners)

    old = e6.IntrinsicOperatorConsolidation.restore(payload)
    new = e6.IntrinsicOperatorConsolidation.restore(payload)

    before_sep = float(np.linalg.norm(new.s - old.s))
    _cached_chapter(old, life["worlds"][owner_a], life["coords"][owner_a], quiet=True)
    _cached_chapter(new, life["worlds"][owner_b], life["coords"][owner_b], quiet=True)
    after_sep = float(np.linalg.norm(new.s - old.s))

    if after_sep <= 1e-12:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": "slow_difference_collapsed",
            "owner_pair": [owner_a, owner_b],
            "pre_slow_separation": before_sep,
            "post_slow_separation": after_sep,
        }

    if len(old.serialize()) != 20_000 or len(new.serialize()) != 20_000:
        raise AssertionError("serialization guard failed")
    if old.retrieval_count != 0 or new.retrieval_count != 0:
        raise AssertionError("retrieval guard failed")

    dormant = _select_dormant(root, payload, life, old, new)
    if dormant is None:
        return {
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "reason": "no_dormant_context",
            "owner_pair": [owner_a, owner_b],
            "post_slow_separation": after_sep,
        }

    pseudo_pair = {
        "life": life,
        "post_payload": payload,
        "base": {"root": root},
    }
    written = {"old": old, "new": new}
    profile = e6._transfer_observability_profile(pseudo_pair, written, dormant)

    return {
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "reason": "ok",
        "owner_pair": [owner_a, owner_b],
        "post_slow_separation": after_sep,
        "dormant_context_source": dormant["source"],
        "conditioning_index": dormant["conditioning_index"],
        "finite_ray_fraction": profile["profile"]["finite_ray_fraction"],
        "q50": profile["primary_X_q50"],
        "primary_eligible": profile["primary_eligible"],
        "R_ctx_valid": profile["R_ctx_valid"],
    }


def main():
    rows = []
    for block, base in enumerate(e6.BLOCK_BASES):
        for seed_index in range(e6.WORLDS_PER_BLOCK):
            root = base + 1000 * seed_index
            rows.append(_run(root, block, seed_index))

    reasons = collections.Counter(row["reason"] for row in rows)
    ok = [row for row in rows if row["reason"] == "ok"]
    eligible = [row for row in ok if row["primary_eligible"]]

    print("conditioning_namespace", CONDITIONING_NAMESPACE)
    print("reasons", dict(reasons))
    print("ok", len(ok), "blocks", dict(collections.Counter(row["block"] for row in ok)))
    print("primary_eligible", len(eligible), "/", len(ok))
    print("eligible_blocks", dict(collections.Counter(row["block"] for row in eligible)))
    print("source", dict(collections.Counter(row["dormant_context_source"] for row in ok)))
    print("conditioning_index", dict(collections.Counter(row["conditioning_index"] for row in ok)))
    print("owner_pair_unique", len(set(tuple(row["owner_pair"]) for row in rows)))
    print("owner_a", dict(collections.Counter(row["owner_pair"][0] for row in rows)))
    print("owner_b", dict(collections.Counter(row["owner_pair"][1] for row in rows)))

    if ok:
        seps = [row["post_slow_separation"] for row in ok]
        print("slow_sep min/median/max", min(seps), statistics.median(seps), max(seps))
        finite = [row["finite_ray_fraction"] for row in ok]
        print("finite_fraction min/median/max", min(finite), statistics.median(finite), max(finite))
    if eligible:
        q50 = [row["q50"] for row in eligible]
        print("q50 min/median/max", min(q50), statistics.median(q50), max(q50))
        print("R_ctx_valid", sum(row["R_ctx_valid"] for row in eligible), "/", len(eligible))


if __name__ == "__main__":
    main()
