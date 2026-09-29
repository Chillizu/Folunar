#!/usr/bin/env python3
"""EI-BASIN-033 fresh large-pool adaptive weighted k=8 transfer validator.

Formal confirmatory test of the frozen EI-BASIN-024 adaptive weighted B8
compressor in fresh N12/N16 owner-pool regimes. Execution is batched by regime
and split into eligibility/outcome phases. EI-BASIN-031 calibration fastpath is
used only as a bitwise-equivalent implementation layer.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from multiprocessing import get_context
from pathlib import Path
import time

import numpy as np
from scipy.stats import spearmanr

import ei_basin019_poolsize_transfer as e19
import ei_basin018_eight_context_validation as e18
import ei_basin016_observational_validation as e16
import ei_basin009_incremental_validity as e9
import ei_basin022_adaptive_fast_quadrature_dev as e22
import ei_basin023_weighted_adaptive_quadrature_dev as e23
from folunar.calibration_fastpath import calibration_wash_fast_vector
from folunar.ei_geom002 import _cached_wash_vectors

MODEL_PATH = Path("docs/experiments/EI-BASIN-016-fixed-observational-models-v1.json")
PREREG_PATH = Path("docs/experiments/EI-BASIN-033-large-pool-k8-transfer-preregister-v1.md")
E22_PATH = Path("experiments/ei_basin022_adaptive_fast_quadrature_dev.py")
E23_PATH = Path("experiments/ei_basin023_weighted_adaptive_quadrature_dev.py")
FASTPATH_PATH = Path("src/folunar/calibration_fastpath.py")
FASTPATH_RESULT_PATH = Path(
    "docs/experiments/EI-BASIN-031-calibration-fastpath-equivalence-result-v1.md"
)

MODEL_SHA256 = "eb475c77f6bc0acd5c7cb93e84c43a4ba4d12014914c4c507fa46ae70ca69d20"
PREREG_SHA256 = "a6acc95b7826940e847745533c4faf7051fb7a61b2853ec2cf0dea274246cfc1"
E22_SHA256 = "72956eabd321225f3d42cb797a9d5c6db323dafab508241cb70376872fbedacc"
E23_SHA256 = "90635e12994a8a46b6accb7ca79684b9763b9d355ce02df2bca5a29e24af5885"
FASTPATH_SHA256 = "06395d67f4f6e783933ac15ac76900af58269d6330c29ca102345ca4d5ae70f4"
FASTPATH_RESULT_SHA256 = "ef2d56d2a40664d0481310c20f39984e851528d5a075ee25b93610fc64d21006"

WORLDS_PER_BLOCK = 64
PRIMARY_MIN_STATES = 128
PRIMARY_MIN_PER_BLOCK = 24
FUTURE_ENVIRONMENTS = 16
FUTURE_HORIZON = 4
BOOTSTRAP_REPS = 100_000
NONINFERIORITY_MARGIN = 0.01
EPS = 1e-12
PRIOR_GENERATED_SEED_UPPER = 100_000_000_000

REGIMES = {
    "n12": {
        "owner_count": 12,
        "block_bases": (
            40_100_173_421,
            40_110_663_907,
            40_120_381_559,
            40_130_947_283,
        ),
        "discovery_namespace": 71_101_337_019,
        "calibration_namespace": 71_201_889_071,
        "future_namespace": 71_301_445_923,
        "superiority_seed": 3_033_012_001,
        "noninferiority_seed": 3_033_012_002,
    },
    "n16": {
        "owner_count": 16,
        "block_bases": (
            40_200_271_637,
            40_210_859_341,
            40_220_493_721,
            40_230_117_869,
        ),
        "discovery_namespace": 72_101_772_031,
        "calibration_namespace": 72_201_296_883,
        "future_namespace": 72_301_944_737,
        "superiority_seed": 3_033_016_001,
        "noninferiority_seed": 3_033_016_002,
    },
}


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _hash_guards():
    expected = {
        str(MODEL_PATH): MODEL_SHA256,
        str(PREREG_PATH): PREREG_SHA256,
        str(E22_PATH): E22_SHA256,
        str(E23_PATH): E23_SHA256,
        str(FASTPATH_PATH): FASTPATH_SHA256,
        str(FASTPATH_RESULT_PATH): FASTPATH_RESULT_SHA256,
    }
    actual = {path: _sha(Path(path)) for path in expected}
    for path, digest in actual.items():
        if digest != expected[path]:
            raise AssertionError(f"frozen artifact changed: {path}: {digest}")
    return actual


def _cfg(regime: str):
    return REGIMES[regime]


def _selected_candidate(root: int, cfg):
    return e19._selected_candidate(root, cfg)


def _calibration_fasts(root: int, state, cfg):
    initial_f = np.asarray(state["selected"]["fast_mid"], dtype=float)
    out = []
    for index in range(16):
        seed = e19._calibration_seed(root, index, cfg)
        out.append(
            calibration_wash_fast_vector(
                initial_f,
                _cached_wash_vectors(seed),
                seed,
            )
        )
    return np.asarray(out, dtype=float)


def _boundary_value(fast, state, owner0):
    return float(
        e18.bdev._pair_boundary_distance(
            fast,
            state["old"].s,
            state["new"].s,
            state["life"],
            owner0,
        )
    )


def _candidate_geometry(root: int, state, cfg):
    fast0 = state["selected"]["fast_mid"].copy()
    owners = e9.e6.observability._decision_pair(
        fast0,
        state["old"].s,
        state["new"].s,
        state["life"],
    )
    if owners[0] != owners[1]:
        raise AssertionError("natural state not dormant")
    owner0 = owners[0]

    t0 = time.perf_counter()
    fasts = _calibration_fasts(root, state, cfg)
    proposal_seconds = time.perf_counter() - t0
    if fasts.shape != (16, 49):
        raise AssertionError(fasts.shape)

    t1 = time.perf_counter()
    subset, uniform_fast_error = e22._adaptive_subset(fasts)
    selected = fasts[list(subset)]
    target = np.mean(fasts, axis=0)
    weights, weighted_fast_error = e23._convex_weights(selected, target)
    selection_weight_seconds = time.perf_counter() - t1

    selected_set = set(subset)
    values = np.empty(16, dtype=float)

    t2 = time.perf_counter()
    for index in subset:
        values[index] = _boundary_value(fasts[index], state, owner0)
    candidate_boundary_seconds = time.perf_counter() - t2

    t3 = time.perf_counter()
    for index in range(16):
        if index not in selected_set:
            values[index] = _boundary_value(fasts[index], state, owner0)
    oracle_extra_boundary_seconds = time.perf_counter() - t3

    if not np.all(np.isfinite(values)):
        return None

    b8w = float(weights @ values[list(subset)])
    b16 = float(np.mean(values))
    return {
        "subset": list(subset),
        "weights": weights.tolist(),
        "b8w": b8w,
        "b16": b16,
        "b8w_b16_abs_diff": abs(b8w - b16),
        "uniform_fast_error": uniform_fast_error,
        "weighted_fast_error": weighted_fast_error,
        "effective_sample_size": float(1.0 / np.sum(weights * weights)),
        "max_weight": float(np.max(weights)),
        "timing": {
            "proposal_seconds": proposal_seconds,
            "selection_weight_seconds": selection_weight_seconds,
            "candidate_boundary_seconds": candidate_boundary_seconds,
            "oracle_extra_boundary_seconds": oracle_extra_boundary_seconds,
        },
    }


def _eligibility_world(job):
    regime, block, seed_index = job
    cfg = _cfg(regime)
    root = cfg["block_bases"][block] + 1000 * seed_index
    t_start = time.perf_counter()

    state, failure = _selected_candidate(root, cfg)
    if state is None:
        return {
            "regime": regime,
            "owner_count": cfg["owner_count"],
            "root": root,
            "block": block,
            "seed_index": seed_index,
            "natural_state_found": False,
            "primary_eligible": False,
            "exclusion_reason": failure["reason"],
            "elapsed_seconds": time.perf_counter() - t_start,
        }

    selected = state["selected"]
    obs = e9._observability(root, state)
    q50 = float(obs["primary_X_q50"])
    q50_ok = bool(obs["primary_eligible"] and math.isfinite(q50) and q50 > EPS)

    geometry = _candidate_geometry(root, state, cfg)
    geometry_ok = geometry is not None

    row = {
        "regime": regime,
        "owner_count": cfg["owner_count"],
        "handle_count": cfg["owner_count"] * 8,
        "root": root,
        "block": block,
        "seed_index": seed_index,
        "natural_state_found": True,
        "primary_eligible": bool(q50_ok and geometry_ok),
        "exclusion_reason": None,
        "pair_index": int(selected["pair_index"]),
        "discovery_step": int(selected["step"]),
        "owner_divergent_steps_before_selection": int(
            selected["owner_divergent_steps"]
        ),
        "slow_separation": float(selected["slow_separation"]),
        "shared_owner": selected["shared_owner"],
        "q50": q50 if q50_ok else None,
        "elapsed_seconds": time.perf_counter() - t_start,
    }

    if not q50_ok:
        row["exclusion_reason"] = "q50_ineligible"
        return row
    if not geometry_ok:
        row["exclusion_reason"] = "nonfinite_boundary"
        return row

    row.update(geometry)
    row["predictions"] = {
        "q50": e16._predict(row, "q50"),
        "b8w": e18._predict_boundary(row, row["b8w"]),
        "b16": e18._predict_boundary(row, row["b16"]),
    }
    return row


def _population_gate(rows, regime):
    rr = [
        r
        for r in rows
        if r["regime"] == regime and r["primary_eligible"]
    ]
    blocks = {b: sum(r["block"] == b for r in rr) for b in range(4)}
    return {
        "primary_total": len(rr),
        "primary_by_block": blocks,
        "passed": (
            len(rr) >= PRIMARY_MIN_STATES
            and all(blocks[b] >= PRIMARY_MIN_PER_BLOCK for b in range(4))
        ),
    }


def _natural_outcome(root: int, state, cfg):
    old_ns = e9.FUTURE_NAMESPACE
    old_n = e9.FUTURE_ENVIRONMENTS
    old_h = e9.FUTURE_HORIZON
    e9.FUTURE_NAMESPACE = cfg["future_namespace"]
    e9.FUTURE_ENVIRONMENTS = FUTURE_ENVIRONMENTS
    e9.FUTURE_HORIZON = FUTURE_HORIZON
    try:
        return e9._future_outcome(root, state)
    finally:
        e9.FUTURE_NAMESPACE = old_ns
        e9.FUTURE_ENVIRONMENTS = old_n
        e9.FUTURE_HORIZON = old_h


def _outcome_world(row):
    cfg = _cfg(row["regime"])
    state, failure = _selected_candidate(row["root"], cfg)
    if state is None:
        raise AssertionError((row["root"], failure))
    selected = state["selected"]
    if int(selected["pair_index"]) != int(row["pair_index"]):
        raise AssertionError("pair reconstruction mismatch")
    if int(selected["step"]) != int(row["discovery_step"]):
        raise AssertionError("step reconstruction mismatch")

    outcome = _natural_outcome(row["root"], state, cfg)
    return {
        **row,
        "reexpression_count": int(outcome["reexpression_count"]),
        "reexpression_rate": float(outcome["reexpression_rate"]),
        "mean_first_divergence_step": outcome["mean_first_divergence_step"],
        "rollouts": outcome["rollouts"],
    }


def _log_loss(k, p):
    return -(
        k * math.log(p)
        + (FUTURE_ENVIRONMENTS - k) * math.log1p(-p)
    ) / FUTURE_ENVIRONMENTS


def _brier(k, p):
    y = k / FUTURE_ENVIRONMENTS
    return y * (1 - p) ** 2 + (1 - y) * p ** 2


def _bootstrap(values, blocks, seed):
    values = np.asarray(values, dtype=float)
    blocks = np.asarray(blocks, dtype=int)
    rng = np.random.default_rng(seed)
    by_block = {b: np.where(blocks == b)[0] for b in range(4)}
    if any(len(by_block[b]) == 0 for b in range(4)):
        raise AssertionError("bootstrap block unexpectedly empty")

    means = np.empty(BOOTSTRAP_REPS, dtype=float)
    done = 0
    while done < BOOTSTRAP_REPS:
        nrep = min(5000, BOOTSTRAP_REPS - done)
        sums = np.zeros(nrep, dtype=float)
        total = 0
        for b in range(4):
            idx = by_block[b]
            draws = rng.integers(0, len(idx), size=(nrep, len(idx)))
            sums += np.sum(values[idx[draws]], axis=1)
            total += len(idx)
        means[done : done + nrep] = sums / total
        done += nrep

    return {
        "reps": BOOTSTRAP_REPS,
        "seed": seed,
        "mean": float(np.mean(values)),
        "lower95_one_sided": float(np.quantile(means, 0.05)),
        "upper95_one_sided": float(np.quantile(means, 0.95)),
        "two_sided_ci95": [
            float(np.quantile(means, 0.025)),
            float(np.quantile(means, 0.975)),
        ],
    }


def _score_regime(rows, regime):
    rr = [
        r
        for r in rows
        if r["regime"] == regime and r["primary_eligible"]
    ]
    losses = {name: [] for name in ("q50", "b8w", "b16")}
    briers = {name: [] for name in ("q50", "b8w", "b16")}

    for row in rr:
        k = row["reexpression_count"]
        for name, p in row["predictions"].items():
            losses[name].append(_log_loss(k, p))
            briers[name].append(_brier(k, p))

    losses = {k: np.asarray(v, dtype=float) for k, v in losses.items()}
    briers = {k: np.asarray(v, dtype=float) for k, v in briers.items()}
    blocks = np.asarray([r["block"] for r in rr], dtype=int)
    cfg = _cfg(regime)

    d8q = losses["q50"] - losses["b8w"]
    d816 = losses["b8w"] - losses["b16"]
    a = _bootstrap(d8q, blocks, cfg["superiority_seed"])
    b = _bootstrap(d816, blocks, cfg["noninferiority_seed"])

    pass_a = bool(a["mean"] > 0 and a["lower95_one_sided"] > 0)
    pass_b = bool(b["upper95_one_sided"] < NONINFERIORITY_MARGIN)

    coord = np.asarray([r["b8w"] - r["b16"] for r in rr], dtype=float)
    target = np.asarray([r["b16"] for r in rr], dtype=float)
    pred = np.asarray(
        [
            r["predictions"]["b8w"] - r["predictions"]["b16"]
            for r in rr
        ],
        dtype=float,
    )

    rho_coord = spearmanr(
        [r["b8w"] for r in rr],
        [r["b16"] for r in rr],
    )
    rho_out = spearmanr(
        [r["b8w"] for r in rr],
        [r["reexpression_rate"] for r in rr],
    )

    target_sd = float(np.std(target))
    rmse = float(np.sqrt(np.mean(coord * coord)))

    return {
        "n": len(rr),
        "mean_log_loss": {
            name: float(np.mean(losses[name]))
            for name in ("q50", "b8w", "b16")
        },
        "mean_brier": {
            name: float(np.mean(briers[name]))
            for name in ("q50", "b8w", "b16")
        },
        "primary_a_superiority_over_q50": {
            "contrast": "logloss_q50_minus_logloss_b8w",
            "bootstrap": a,
            "pass": pass_a,
        },
        "primary_b_noninferiority_to_b16": {
            "contrast": "logloss_b8w_minus_logloss_b16",
            "margin": NONINFERIORITY_MARGIN,
            "bootstrap": b,
            "pass": pass_b,
        },
        "support": bool(pass_a and pass_b),
        "coordinate_reconstruction": {
            "rmse": rmse,
            "normalized_rmse": rmse / target_sd if target_sd > 0 else None,
            "target_sd": target_sd,
            "mae": float(np.mean(np.abs(coord))),
            "bias": float(np.mean(coord)),
            "spearman_b8w_b16": float(rho_coord.statistic),
        },
        "probability_reconstruction": {
            "rmse": float(np.sqrt(np.mean(pred * pred))),
            "mae": float(np.mean(np.abs(pred))),
            "bias": float(np.mean(pred)),
        },
        "b8w_outcome_spearman": float(rho_out.statistic),
        "weight_summary": {
            "effective_sample_size_mean": float(
                np.mean([r["effective_sample_size"] for r in rr])
            ),
            "effective_sample_size_min": float(
                np.min([r["effective_sample_size"] for r in rr])
            ),
            "max_weight_mean": float(
                np.mean([r["max_weight"] for r in rr])
            ),
            "max_weight_max": float(
                np.max([r["max_weight"] for r in rr])
            ),
            "unique_subsets": len({tuple(r["subset"]) for r in rr}),
        },
        "timing_summary": {
            key: {
                "mean": float(np.mean([r["timing"][key] for r in rr])),
                "median": float(np.median([r["timing"][key] for r in rr])),
            }
            for key in (
                "proposal_seconds",
                "selection_weight_seconds",
                "candidate_boundary_seconds",
                "oracle_extra_boundary_seconds",
            )
        },
        "by_block": {
            str(block): {
                "n": sum(r["block"] == block for r in rr),
                "mean_log_loss": {
                    name: float(
                        np.mean(
                            [
                                _log_loss(
                                    r["reexpression_count"],
                                    r["predictions"][name],
                                )
                                for r in rr
                                if r["block"] == block
                            ]
                        )
                    )
                    for name in ("q50", "b8w", "b16")
                },
            }
            for block in range(4)
        },
    }


def _seed_spaces():
    spaces = {}
    for regime, cfg in REGIMES.items():
        roots = {
            base + 1000 * i
            for base in cfg["block_bases"]
            for i in range(WORLDS_PER_BLOCK)
        }
        disc = {
            root
            + cfg["discovery_namespace"]
            + pair * 100
            + branch * 40
            + step
            for root in roots
            for pair in range(4)
            for branch in range(2)
            for step in range(16)
        }
        cal = {
            root + cfg["calibration_namespace"] + context * 20
            for root in roots
            for context in range(16)
        }
        fut = {
            root + cfg["future_namespace"] + env * 20 + step
            for root in roots
            for env in range(16)
            for step in range(4)
        }
        spaces[regime] = {
            "roots": roots,
            "discovery": disc,
            "calibration": cal,
            "future": fut,
        }
    return spaces


def _seed_integrity():
    spaces = _seed_spaces()

    for regime, ss in spaces.items():
        if (
            ss["discovery"] & ss["calibration"]
            or ss["discovery"] & ss["future"]
            or ss["calibration"] & ss["future"]
        ):
            raise AssertionError(f"{regime} internal seed overlap")

        generated = (
            ss["discovery"] | ss["calibration"] | ss["future"]
        )
        if min(generated) <= PRIOR_GENERATED_SEED_UPPER:
            raise AssertionError(
                f"{regime} fresh generated seed band not separated"
            )

    names = tuple(REGIMES)
    for i, a in enumerate(names):
        for b in names[i + 1 :]:
            for aname, aset in spaces[a].items():
                for bname, bset in spaces[b].items():
                    if aset & bset:
                        raise AssertionError(
                            f"cross-regime seed overlap: "
                            f"{a}:{aname} {b}:{bname}"
                        )

    return {
        regime: {
            "roots": len(ss["roots"]),
            "discovery": len(ss["discovery"]),
            "calibration": len(ss["calibration"]),
            "outcome": len(ss["future"]),
            "root_range": [
                min(ss["roots"]),
                max(ss["roots"]),
            ],
            "generated_seed_range": [
                min(
                    ss["discovery"]
                    | ss["calibration"]
                    | ss["future"]
                ),
                max(
                    ss["discovery"]
                    | ss["calibration"]
                    | ss["future"]
                ),
            ],
            "internal_overlap": 0,
        }
        for regime, ss in spaces.items()
    }


def _write_jsonl(path: Path, rows):
    with path.open("w", encoding="utf-8") as h:
        for row in rows:
            h.write(json.dumps(row, sort_keys=True) + "\n")


def _read_jsonl(path: Path):
    return [
        json.loads(x)
        for x in path.read_text().splitlines()
        if x.strip()
    ]


def _normalize_gate(gate):
    return {
        "primary_total": int(gate["primary_total"]),
        "primary_by_block": {
            int(k): int(v)
            for k, v in gate["primary_by_block"].items()
        },
        "passed": bool(gate["passed"]),
    }


def _expected_jobs(regime):
    return [
        (regime, block, index)
        for block in range(4)
        for index in range(WORLDS_PER_BLOCK)
    ]


def _eligibility_batch(output: Path, regime: str, workers: int):
    output.mkdir(parents=True, exist_ok=True)
    _hash_guards()
    _seed_integrity()

    path = output / f"eligibility_{regime}.jsonl"
    meta = output / f"eligibility_{regime}_phase.json"
    if path.exists() or meta.exists():
        raise FileExistsError(path if path.exists() else meta)

    jobs = _expected_jobs(regime)
    t0 = time.perf_counter()
    with get_context("fork").Pool(workers) as pool:
        rows = pool.map(_eligibility_world, jobs)
    elapsed = time.perf_counter() - t0

    gate = _population_gate(rows, regime)
    _write_jsonl(path, rows)
    payload = {
        "status": "ELIGIBILITY_BATCH_FROZEN",
        "regime": regime,
        "n": len(rows),
        "gate": gate,
        "elapsed_seconds": elapsed,
        "sha256": _sha(path),
    }
    meta.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, sort_keys=True))


def _finalize_eligibility(output: Path):
    hashes = _hash_guards()
    seed_integrity = _seed_integrity()
    rows = []
    batch_hashes = {}
    gates = {}

    for regime in REGIMES:
        path = output / f"eligibility_{regime}.jsonl"
        meta = json.loads(
            (output / f"eligibility_{regime}_phase.json").read_text()
        )
        if _sha(path) != meta["sha256"]:
            raise AssertionError(
                f"{regime} eligibility batch hash mismatch"
            )
        rr = _read_jsonl(path)
        if len(rr) != WORLDS_PER_BLOCK * 4:
            raise AssertionError((regime, len(rr)))

        expected_roots = [
            _cfg(regime)["block_bases"][block] + 1000 * index
            for block in range(4)
            for index in range(WORLDS_PER_BLOCK)
        ]
        if [r["root"] for r in rr] != expected_roots:
            raise AssertionError(
                f"{regime} eligibility roots/order mismatch"
            )
        if any(r["regime"] != regime for r in rr):
            raise AssertionError(
                f"{regime} eligibility regime mismatch"
            )

        gates[regime] = _population_gate(rr, regime)
        batch_hashes[regime] = _sha(path)
        rows.extend(rr)

    canonical = output / "eligibility_rows.jsonl"
    if canonical.exists():
        raise FileExistsError(canonical)
    _write_jsonl(canonical, rows)

    payload = {
        "status": "ELIGIBILITY_FROZEN",
        "gates": gates,
        "all_population_gates_pass": all(
            g["passed"] for g in gates.values()
        ),
        "hash_guards": hashes,
        "seed_integrity": seed_integrity,
        "canonical_eligibility_sha256": _sha(canonical),
        "batch_eligibility_sha256": batch_hashes,
    }
    (output / "eligibility_phase.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, sort_keys=True))


def _load_frozen_eligibility(output: Path):
    phase = json.loads(
        (output / "eligibility_phase.json").read_text()
    )
    canonical = output / "eligibility_rows.jsonl"
    if _sha(canonical) != phase["canonical_eligibility_sha256"]:
        raise AssertionError("canonical eligibility hash mismatch")
    rows = _read_jsonl(canonical)
    gates = {
        regime: _population_gate(rows, regime)
        for regime in REGIMES
    }
    stored = {
        regime: _normalize_gate(phase["gates"][regime])
        for regime in REGIMES
    }
    if gates != stored:
        raise AssertionError("eligibility gate mismatch")
    return phase, rows, gates


def _outcome_batch(output: Path, regime: str, workers: int):
    _hash_guards()
    _seed_integrity()
    phase, rows, gates = _load_frozen_eligibility(output)

    if not all(g["passed"] for g in gates.values()):
        raise RuntimeError(
            "population gate failed; outcome bank must remain closed"
        )

    primary = [
        row
        for row in rows
        if row["regime"] == regime and row["primary_eligible"]
    ]
    if len(primary) != gates[regime]["primary_total"]:
        raise AssertionError(
            (regime, len(primary), gates[regime])
        )

    path = output / f"outcome_{regime}.jsonl"
    meta = output / f"outcome_{regime}_phase.json"
    if path.exists() or meta.exists():
        raise FileExistsError(path if path.exists() else meta)

    t0 = time.perf_counter()
    with get_context("fork").Pool(workers) as pool:
        outcomes = pool.map(_outcome_world, primary)
    elapsed = time.perf_counter() - t0

    if [r["root"] for r in outcomes] != [
        r["root"] for r in primary
    ]:
        raise AssertionError("outcome ordering/root mismatch")

    _write_jsonl(path, outcomes)
    payload = {
        "status": "OUTCOME_BATCH_FROZEN",
        "regime": regime,
        "n": len(outcomes),
        "elapsed_seconds": elapsed,
        "sha256": _sha(path),
        "source_eligibility_sha256": phase[
            "canonical_eligibility_sha256"
        ],
    }
    meta.write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(payload, indent=2, sort_keys=True))


def _finalize_outcomes(output: Path):
    hashes = _hash_guards()
    seed_integrity = _seed_integrity()
    phase, eligibility, gates = _load_frozen_eligibility(output)

    if not all(g["passed"] for g in gates.values()):
        raise RuntimeError("population gate failed")

    outcomes = []
    batch_hashes = {}
    batch_elapsed = {}

    for regime in REGIMES:
        path = output / f"outcome_{regime}.jsonl"
        meta = json.loads(
            (output / f"outcome_{regime}_phase.json").read_text()
        )
        if _sha(path) != meta["sha256"]:
            raise AssertionError(
                f"{regime} outcome batch hash mismatch"
            )
        rr = _read_jsonl(path)
        expected_roots = [
            row["root"]
            for row in eligibility
            if row["regime"] == regime
            and row["primary_eligible"]
        ]
        if len(rr) != gates[regime]["primary_total"]:
            raise AssertionError(
                (regime, len(rr), gates[regime])
            )
        if [r["root"] for r in rr] != expected_roots:
            raise AssertionError(
                f"{regime} outcome roots/order mismatch"
            )

        batch_hashes[regime] = _sha(path)
        batch_elapsed[regime] = float(meta["elapsed_seconds"])
        outcomes.extend(rr)

    canonical = output / "outcome_rows.jsonl"
    if canonical.exists():
        raise FileExistsError(canonical)
    _write_jsonl(canonical, outcomes)

    scores = {
        regime: _score_regime(outcomes, regime)
        for regime in REGIMES
    }
    regime_statuses = {
        regime: (
            "WEIGHTED-B8-TRANSFER-SUPPORT"
            if scores[regime]["support"]
            else "WEIGHTED-B8-TRANSFER-NO-SUPPORT"
        )
        for regime in REGIMES
    }
    status = (
        "SUPPORT"
        if all(
            value == "WEIGHTED-B8-TRANSFER-SUPPORT"
            for value in regime_statuses.values()
        )
        else "NO-SUPPORT"
    )

    summary = {
        "status": status,
        "regime_statuses": regime_statuses,
        "population": {
            regime: {
                **gates[regime],
                "worlds": WORLDS_PER_BLOCK * 4,
                "natural_states": sum(
                    row["regime"] == regime
                    and row["natural_state_found"]
                    for row in eligibility
                ),
                "exclusion_counts": {
                    reason: sum(
                        row["regime"] == regime
                        and not row["primary_eligible"]
                        and (
                            row.get("exclusion_reason")
                            or "unknown"
                        )
                        == reason
                        for row in eligibility
                    )
                    for reason in sorted(
                        {
                            (
                                row.get("exclusion_reason")
                                or "unknown"
                            )
                            for row in eligibility
                            if row["regime"] == regime
                            and not row["primary_eligible"]
                        }
                    )
                },
            }
            for regime in REGIMES
        },
        "scores": scores,
        "hash_guards": hashes,
        "seed_integrity": seed_integrity,
        "canonical_eligibility_sha256": phase[
            "canonical_eligibility_sha256"
        ],
        "outcome_rows_sha256": _sha(canonical),
        "batch_outcome_sha256": batch_hashes,
        "batch_elapsed_seconds": batch_elapsed,
        "frozen_parameters": {
            "worlds_per_block": WORLDS_PER_BLOCK,
            "primary_min_states": PRIMARY_MIN_STATES,
            "primary_min_per_block": PRIMARY_MIN_PER_BLOCK,
            "future_environments": FUTURE_ENVIRONMENTS,
            "future_horizon": FUTURE_HORIZON,
            "bootstrap_reps": BOOTSTRAP_REPS,
            "noninferiority_margin": NONINFERIORITY_MARGIN,
            "regimes": REGIMES,
        },
        "execution": {
            "batched_by_regime": True,
            "eligibility_frozen_before_outcomes": True,
            "calibration_fastpath": True,
            "scientific_algorithm_changed": False,
        },
    }

    (output / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, sort_keys=True))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--phase",
        choices=(
            "eligibility",
            "finalize-eligibility",
            "outcomes",
            "finalize-outcomes",
        ),
        required=True,
    )
    parser.add_argument("--regime", choices=tuple(REGIMES))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=20)
    args = parser.parse_args()

    if (
        args.phase in ("eligibility", "outcomes")
        and args.regime is None
    ):
        raise SystemExit("--regime required for batch phase")
    if (
        args.phase in ("finalize-eligibility", "finalize-outcomes")
        and args.regime is not None
    ):
        raise SystemExit("--regime not allowed for finalize phase")

    if args.phase == "eligibility":
        _eligibility_batch(
            args.output,
            args.regime,
            args.workers,
        )
    elif args.phase == "finalize-eligibility":
        _finalize_eligibility(args.output)
    elif args.phase == "outcomes":
        _outcome_batch(
            args.output,
            args.regime,
            args.workers,
        )
    else:
        _finalize_outcomes(args.output)


if __name__ == "__main__":
    main()
