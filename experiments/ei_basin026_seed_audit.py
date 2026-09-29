#!/usr/bin/env python3
"""Arithmetic-only pre-preregistration seed audit for EI-BASIN-026."""

REGIMES = {
    "n6": {
        "block_bases": (30_100_173_421, 30_110_663_907, 30_120_381_559, 30_130_947_283),
        "discovery_namespace": 60_101_337_019,
        "calibration_namespace": 60_201_889_071,
        "future_namespace": 60_301_445_923,
    },
    "n8": {
        "block_bases": (30_200_271_637, 30_210_859_341, 30_220_493_721, 30_230_117_869),
        "discovery_namespace": 61_101_772_031,
        "calibration_namespace": 61_201_296_883,
        "future_namespace": 61_301_944_737,
    },
    "n10": {
        "block_bases": (30_300_761_291, 30_310_349_817, 30_320_925_463, 30_330_538_109),
        "discovery_namespace": 62_101_158_349,
        "calibration_namespace": 62_201_733_103,
        "future_namespace": 62_301_380_657,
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
        print(name, "counts", [len(x) for x in ss],
              "root_range", [min(roots), max(roots)],
              "seed_range", [min(discovery | calibration | future),
                             max(discovery | calibration | future)])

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

    # EI-BASIN-024 generated seeds end below 63 billion.
    prior_upper = 63_000_000_000
    fresh_min = min(min(ss[1] | ss[2] | ss[3]) for ss in all_spaces.values())
    assert fresh_min > prior_upper
    print("prior_upper", prior_upper)
    print("fresh_seed_min", fresh_min)
    print("numeric_band_separated", True)


if __name__ == "__main__":
    main()
