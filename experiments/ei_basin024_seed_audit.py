#!/usr/bin/env python3
"""Arithmetic-only pre-preregistration seed audit for EI-BASIN-024.

This script instantiates no world and opens no outcome. It only enumerates
integer seed spaces implied by the proposed contract.
"""

REGIMES = {
    "n6": {
        "block_bases": (20_100_173_421, 20_110_663_907, 20_120_381_559, 20_130_947_283),
        "discovery_namespace": 40_101_337_019,
        "calibration_namespace": 40_201_889_071,
        "future_namespace": 40_301_445_923,
    },
    "n8": {
        "block_bases": (20_200_271_637, 20_210_859_341, 20_220_493_721, 20_230_117_869),
        "discovery_namespace": 41_101_772_031,
        "calibration_namespace": 41_201_296_883,
        "future_namespace": 41_301_944_737,
    },
    "n10": {
        "block_bases": (20_300_761_291, 20_310_349_817, 20_320_925_463, 20_330_538_109),
        "discovery_namespace": 42_101_158_349,
        "calibration_namespace": 42_201_733_103,
        "future_namespace": 42_301_380_657,
    },
}

WORLDS_PER_BLOCK = 64


def spaces(cfg):
    roots = {
        base + 1000 * i
        for base in cfg["block_bases"]
        for i in range(WORLDS_PER_BLOCK)
    }
    discovery = {
        root + cfg["discovery_namespace"] + pair * 100 + branch * 40 + step
        for root in roots
        for pair in range(4)
        for branch in range(2)
        for step in range(16)
    }
    calibration = {
        root + cfg["calibration_namespace"] + context * 20
        for root in roots
        for context in range(16)
    }
    future = {
        root + cfg["future_namespace"] + env * 20 + step
        for root in roots
        for env in range(16)
        for step in range(4)
    }
    return roots, discovery, calibration, future


def main():
    all_spaces = {name: spaces(cfg) for name, cfg in REGIMES.items()}
    labels = ("roots", "discovery", "calibration", "future")

    for name, ss in all_spaces.items():
        roots, discovery, calibration, future = ss
        assert len(roots) == 256
        assert len(discovery) == 32768
        assert len(calibration) == 4096
        assert len(future) == 16384
        assert not (discovery & calibration)
        assert not (discovery & future)
        assert not (calibration & future)
        print(
            name,
            "counts",
            [len(x) for x in ss],
            "root_range",
            [min(roots), max(roots)],
            "seed_range",
            [min(discovery | calibration | future), max(discovery | calibration | future)],
        )

    names = tuple(REGIMES)
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            overlaps = {
                f"{labels[x]}:{labels[y]}": len(all_spaces[a][x] & all_spaces[b][y])
                for x in range(4)
                for y in range(4)
            }
            assert all(v == 0 for v in overlaps.values())
            print(a, b, "cross_space_overlap", sum(overlaps.values()))

    # Conservative historical separation check.
    # The current tracked EI-BASIN scripts use root + one namespace + bounded
    # small offsets. The largest integer literal in those tracked scripts was
    # measured before preregistration as 5,928,849,798. Even twice that plus
    # 1,000,000 remains below 12 billion.
    conservative_historical_upper = 2 * 5_928_849_798 + 1_000_000
    fresh_seed_min = min(
        min(ss[1] | ss[2] | ss[3])
        for ss in all_spaces.values()
    )
    assert fresh_seed_min > conservative_historical_upper
    print("conservative_historical_upper", conservative_historical_upper)
    print("fresh_seed_min", fresh_seed_min)
    print("numeric_band_separated", True)


if __name__ == "__main__":
    main()
