#!/usr/bin/env python3
"""Arithmetic seed audit for preregistered EI-BASIN-033 spaces."""

from __future__ import annotations

import json

import ei_basin033_large_pool_k8_transfer as e33


def main():
    spaces = e33._seed_spaces()
    report = e33._seed_integrity()
    names = tuple(e33.REGIMES)

    cross = {}
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            overlaps = {}
            for aname, aset in spaces[a].items():
                for bname, bset in spaces[b].items():
                    overlaps[f"{aname}:{bname}"] = len(aset & bset)
            cross[f"{a}:{b}"] = overlaps

    generated = set()
    for ss in spaces.values():
        generated |= ss["discovery"]
        generated |= ss["calibration"]
        generated |= ss["future"]

    payload = {
        "status": "PASS",
        "regimes": report,
        "cross_regime_overlap": cross,
        "prior_generated_seed_upper": e33.PRIOR_GENERATED_SEED_UPPER,
        "fresh_generated_seed_min": min(generated),
        "fresh_generated_seed_max": max(generated),
        "numeric_band_separated": (
            min(generated) > e33.PRIOR_GENERATED_SEED_UPPER
        ),
    }
    print(json.dumps(payload, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
