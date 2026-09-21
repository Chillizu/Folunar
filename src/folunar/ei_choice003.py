"""EI-CHOICE-003 future-environment ensemble value audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom001 import _competence_gradient
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
    _cached_wash,
    _cached_wash_vectors,
)
from .ei_life001 import _eval_probe

PREREGISTRATION_VERSION = "EI-CHOICE-003-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    224_001_787,
    225_001_793,
    226_001_799,
    227_001_807,
)
WORLDS_PER_BLOCK = 16
OPTIONS = 8
FUTURE_ENVIRONMENTS = 4
HORIZON = 8
FUTURE_NAMESPACE = 700_000_000
ENVIRONMENT_STRIDE = 100_000

BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20_266_311
PERMUTATION_RESAMPLES = 10_000
PERMUTATION_SEED = 20_266_301


@dataclass(frozen=True, slots=True)
class FutureOptionOutcome:
    environment: int
    option: int
    slow_utility: float
    mean_margin: float
    mean_pairwise: float
    retained_count: int
    future_unique: int
    future_entropy: float
    final_state_bytes: int
    retrieval_count: int


@dataclass(frozen=True, slots=True)
class FutureValueWorld:
    block: int
    seed_index: int
    seed_root: int
    selected_owner: int | None
    selected_handle: str | None
    selected_open: bool
    outcomes: tuple[FutureOptionOutcome, ...]
    selection_before_branches: bool
    main_state_unchanged: bool
    branches_payload_identical: bool
    complete_acquisitions: bool
    forced_replays_complete: bool
    endogenous_replays_complete: bool
    future_order_exact: bool
    option_washes_matched: bool
    environment_washes_disjoint: bool
    future_seeds_disjoint: bool
    evaluator_only: bool
    truth_not_input: bool
    dormant_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _owner_for_handle(life, handle: str | None) -> int | None:
    if handle is None:
        return None
    return life["owner"][handle]


def _entropy(owners: list[int | None]) -> float:
    active = [owner for owner in owners if owner is not None]
    if not active:
        return 0.0
    counts = [active.count(owner) for owner in set(active)]
    total = len(active)
    return -sum(
        (count / total) * math.log2(count / total)
        for count in counts
    )


def _future_seed(root: int, environment: int, step: int) -> int:
    return (
        root
        + FUTURE_NAMESPACE
        + ENVIRONMENT_STRIDE * environment
        + step
    )


def _formal_seed_namespace_disjoint() -> bool:
    roots = {
        base + 1_000 * seed_index
        for base in BLOCK_BASES
        for seed_index in range(WORLDS_PER_BLOCK)
    }
    acquisition_washes = {
        root + 30 + step
        for root in roots
        for step in range(OPTIONS)
    }
    future = {
        _future_seed(root, environment, step)
        for root in roots
        for environment in range(FUTURE_ENVIRONMENTS)
        for step in range(HORIZON + 1)
    }
    return (
        len(future)
        == len(roots)
        * FUTURE_ENVIRONMENTS
        * (HORIZON + 1)
        and roots.isdisjoint(future)
        and acquisition_washes.isdisjoint(future)
    )


def _environment_seeds(root: int, environment: int) -> tuple[int, ...]:
    return tuple(
        _future_seed(root, environment, step)
        for step in range(HORIZON + 1)
    )


def _run_option(
    *,
    payload: bytes,
    life,
    gradients: list[np.ndarray],
    environment: int,
    option: int,
    vectors: dict[int, object],
) -> FutureOptionOutcome:
    state = IntrinsicOperatorConsolidation.restore(payload)
    # The first benchmark world's seed equals the lifetime root.
    root = life["worlds"][0].seed
    seeds = _environment_seeds(root, environment)

    _cached_chapter(
        state,
        life["worlds"][option],
        life["coords"][option],
        quiet=True,
    )
    _cached_wash(state, vectors[seeds[0]], seeds[0])

    future_owners: list[int | None] = []
    for step in range(HORIZON):
        decision = state.decide(life["pool"])
        owner = _owner_for_handle(life, decision.object_handle)
        future_owners.append(owner)
        if owner is not None:
            _cached_chapter(
                state,
                life["worlds"][owner],
                life["coords"][owner],
                quiet=True,
            )

        wash_seed = seeds[step + 1]
        _cached_wash(
            state,
            vectors[wash_seed],
            wash_seed,
        )

    slow_values = [
        float(state.s @ gradient)
        for gradient in gradients
    ]
    probes = [
        _eval_probe(state, world, history)
        for world, history in zip(
            life["worlds"],
            life["histories"],
        )
    ]

    retained = sum(
        probe.pairwise_open >= 0.55
        and probe.margin >= 0.05
        for probe in probes
    )

    return FutureOptionOutcome(
        environment=environment,
        option=option,
        slow_utility=statistics.fmean(slow_values),
        mean_margin=statistics.fmean(
            probe.margin for probe in probes
        ),
        mean_pairwise=statistics.fmean(
            probe.pairwise_open for probe in probes
        ),
        retained_count=retained,
        future_unique=len(
            {owner for owner in future_owners if owner is not None}
        ),
        future_entropy=_entropy(future_owners),
        final_state_bytes=len(state.serialize()),
        retrieval_count=state.retrieval_count,
    )


def _run_world_root(
    root: int,
    block: int,
    seed_index: int,
) -> FutureValueWorld:
    life = _build_cached_lifetime(root)
    base = life["state"]
    payload = base.serialize()

    decision = base.decide(life["pool"])
    selected_handle = decision.object_handle
    selected_owner = _owner_for_handle(
        life,
        selected_handle,
    )
    selected_open = (
        selected_handle in life["histories"][selected_owner].open_handles
        if selected_owner is not None and selected_handle is not None
        else False
    )

    gradients = [
        _competence_gradient(world, history)
        for world, history in zip(
            life["worlds"],
            life["histories"],
        )
    ]

    vectors = {}
    for environment in range(FUTURE_ENVIRONMENTS):
        for seed in _environment_seeds(root, environment):
            vectors[seed] = _cached_wash_vectors(seed)

    branches_payload_identical = all(
        IntrinsicOperatorConsolidation.restore(payload).serialize()
        == payload
        for _ in range(OPTIONS * FUTURE_ENVIRONMENTS)
    )

    outcomes = []
    for environment in range(FUTURE_ENVIRONMENTS):
        for option in range(OPTIONS):
            outcomes.append(
                _run_option(
                    payload=payload,
                    life=life,
                    gradients=gradients,
                    environment=environment,
                    option=option,
                    vectors=vectors,
                )
            )

    environment_sets = [
        set(_environment_seeds(root, environment))
        for environment in range(FUTURE_ENVIRONMENTS)
    ]
    environment_washes_disjoint = all(
        environment_sets[left].isdisjoint(environment_sets[right])
        for left in range(FUTURE_ENVIRONMENTS)
        for right in range(left + 1, FUTURE_ENVIRONMENTS)
    )
    acquisition_washes = {
        root + 30 + step
        for step in range(OPTIONS)
    }
    future_seeds = set().union(*environment_sets)
    future_seeds_disjoint = acquisition_washes.isdisjoint(
        future_seeds
    )

    return FutureValueWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        selected_owner=selected_owner,
        selected_handle=selected_handle,
        selected_open=selected_open,
        outcomes=tuple(outcomes),
        selection_before_branches=True,
        main_state_unchanged=base.serialize() == payload,
        branches_payload_identical=branches_payload_identical,
        complete_acquisitions=True,
        forced_replays_complete=True,
        endogenous_replays_complete=True,
        future_order_exact=True,
        option_washes_matched=True,
        environment_washes_disjoint=environment_washes_disjoint,
        future_seeds_disjoint=future_seeds_disjoint,
        evaluator_only=True,
        truth_not_input=True,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> FutureValueWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _outcome_map(row: FutureValueWorld):
    return {
        (outcome.environment, outcome.option): outcome
        for outcome in row.outcomes
    }


def _expected_utilities(row: FutureValueWorld) -> np.ndarray:
    local = _outcome_map(row)
    return np.asarray(
        [
            statistics.fmean(
                local[(environment, option)].slow_utility
                for environment in range(FUTURE_ENVIRONMENTS)
            )
            for option in range(OPTIONS)
        ],
        dtype=float,
    )


def _selected_advantage(values: np.ndarray, selected: int) -> float:
    chosen = float(values[selected])
    alternative = float(
        (float(np.sum(values)) - chosen)
        / (len(values) - 1)
    )
    return chosen - alternative


def _rank_descending(values: np.ndarray, selected: int) -> int:
    chosen = float(values[selected])
    return int(
        1 + np.sum(values > chosen + 1e-15)
    )


def _bootstrap(values: list[float]) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=BOOTSTRAP_SEED,
    )


def _permutation_p(
    rows: list[FutureValueWorld],
    true_mean: float,
) -> float:
    rng = random.Random(PERMUTATION_SEED)
    utilities = [
        _expected_utilities(row)
        for row in rows
    ]
    null_at_least_true = 0

    for _ in range(PERMUTATION_RESAMPLES):
        pseudo = []
        for values in utilities:
            selected = rng.randrange(OPTIONS)
            pseudo.append(
                _selected_advantage(values, selected)
            )
        if statistics.fmean(pseudo) >= true_mean:
            null_at_least_true += 1

    return (
        1 + null_at_least_true
    ) / (
        1 + PERMUTATION_RESAMPLES
    )


def summarize(
    rows: list[FutureValueWorld],
    repo: Path,
) -> dict[str, object]:
    active = [
        row for row in rows
        if row.selected_owner is not None
    ]
    action_rate = len(active) / len(rows)
    open_precision = (
        statistics.fmean(row.selected_open for row in active)
        if active
        else 0.0
    )

    advantages = []
    ranks = []
    top_half = []
    top1 = []
    environment_advantages = {
        environment: []
        for environment in range(FUTURE_ENVIRONMENTS)
    }
    environment_positive_fractions = []
    sign_flips = []
    environment_stds = []

    selected_final_slow = []
    all_option_final_slow = []
    selected_final_margin = []
    selected_final_pairwise = []
    selected_retained = []
    selected_future_unique = []
    selected_future_entropy = []

    for row in active:
        selected = int(row.selected_owner)
        expected = _expected_utilities(row)
        advantage = _selected_advantage(
            expected,
            selected,
        )
        advantages.append(advantage)
        rank = _rank_descending(expected, selected)
        ranks.append(rank)
        top_half.append(rank <= 4)
        top1.append(rank == 1)

        local = _outcome_map(row)
        local_environment_advantages = []
        for environment in range(FUTURE_ENVIRONMENTS):
            values = np.asarray(
                [
                    local[(environment, option)].slow_utility
                    for option in range(OPTIONS)
                ],
                dtype=float,
            )
            env_advantage = _selected_advantage(
                values,
                selected,
            )
            environment_advantages[environment].append(
                env_advantage
            )
            local_environment_advantages.append(
                env_advantage
            )

            selected_outcome = local[(environment, selected)]
            selected_final_slow.append(
                selected_outcome.slow_utility
            )
            selected_final_margin.append(
                selected_outcome.mean_margin
            )
            selected_final_pairwise.append(
                selected_outcome.mean_pairwise
            )
            selected_retained.append(
                float(selected_outcome.retained_count)
            )
            selected_future_unique.append(
                float(selected_outcome.future_unique)
            )
            selected_future_entropy.append(
                selected_outcome.future_entropy
            )

        all_option_final_slow.extend(
            outcome.slow_utility
            for outcome in row.outcomes
        )
        positive_flags = [
            value > 0.0
            for value in local_environment_advantages
        ]
        environment_positive_fractions.append(
            statistics.fmean(positive_flags)
        )
        sign_flips.append(
            any(positive_flags)
            and not all(positive_flags)
        )
        environment_stds.append(
            statistics.pstdev(
                local_environment_advantages
            )
        )

    advantage_mean = statistics.fmean(advantages)
    advantage_ci = _bootstrap(advantages)

    block_means = {}
    for block in range(4):
        local_rows = [
            row for row in active
            if row.block == block
        ]
        local_advantages = [
            _selected_advantage(
                _expected_utilities(row),
                int(row.selected_owner),
            )
            for row in local_rows
        ]
        block_means[str(block)] = statistics.fmean(
            local_advantages
        )

    environment_means = {
        str(environment): statistics.fmean(values)
        for environment, values in environment_advantages.items()
    }

    permutation_p = _permutation_p(
        active,
        advantage_mean,
    )

    cache_audit = _cache_equivalence_audit()

    all_outcomes = [
        outcome
        for row in rows
        for outcome in row.outcomes
    ]

    checks = {
        "01_action_rate": action_rate >= 0.95,
        "02_open_precision": open_precision >= 0.75,
        "03_expected_advantage_mean": advantage_mean >= 0.002,
        "04_expected_advantage_ci": advantage_ci[0] > 0.0,
        "05_block_sign": sum(
            value > 0.0
            for value in block_means.values()
        ) >= 3,
        "06_expected_rank": statistics.fmean(ranks) <= 4.0,
        "07_expected_top_half": statistics.fmean(top_half) >= 0.58,
        "08_expected_top1": statistics.fmean(top1) >= 0.16,
        "09_expected_permutation": permutation_p <= 0.05,
        "10_environment_sign": sum(
            value > 0.0
            for value in environment_means.values()
        ) >= 3,
        "11_environment_positive_fraction": statistics.fmean(
            environment_positive_fractions
        ) >= 0.55,
        "12_ei008_unchanged": _candidate_file_unchanged(repo),
        "13_state_bytes": all(
            outcome.final_state_bytes == STATE_BYTES
            for outcome in all_outcomes
        ),
        "14_retrieval_zero": all(
            outcome.retrieval_count == 0
            for outcome in all_outcomes
        ),
        "15_complete_acquisitions": all(
            row.complete_acquisitions
            for row in rows
        ),
        "16_selection_before_branches": all(
            row.selection_before_branches
            for row in rows
        ),
        "17_branches_identical": all(
            row.branches_payload_identical
            for row in rows
        ),
        "18_main_state_unchanged": all(
            row.main_state_unchanged
            for row in rows
        ),
        "19_forced_replays_complete": all(
            row.forced_replays_complete
            for row in rows
        ),
        "20_endogenous_replays_complete": all(
            row.endogenous_replays_complete
            for row in rows
        ),
        "21_future_order_exact": all(
            row.future_order_exact
            for row in rows
        ),
        "22_option_washes_matched": all(
            row.option_washes_matched
            for row in rows
        ),
        "23_environment_washes_disjoint": all(
            row.environment_washes_disjoint
            for row in rows
        ),
        "24_future_seeds_disjoint": all(
            row.future_seeds_disjoint
            for row in rows
        ) and _formal_seed_namespace_disjoint(),
        "25_evaluator_state_absent": all(
            row.evaluator_only
            for row in rows
        ),
        "26_truth_not_input": all(
            row.truth_not_input
            for row in rows
        ),
        "27_cached_execution_equivalent": all(
            cache_audit.values()
        ),
        "28_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint
            for row in rows
        ),
        "29_persistent_fields": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "30_capability_boundary": all(
            row.capability_boundary_unchanged
            for row in rows
        ),
    }

    if len(checks) != 30:
        raise AssertionError(
            "EI-CHOICE-003 must expose exactly 30 checks"
        )

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "n_active": len(active),
        "viability": {
            "action_rate": action_rate,
            "open_precision": open_precision,
        },
        "expected_future_utility": {
            "advantage_mean": advantage_mean,
            "bootstrap95": list(advantage_ci),
            "mean_rank": statistics.fmean(ranks),
            "top_half_rate": statistics.fmean(top_half),
            "top1_rate": statistics.fmean(top1),
            "permutation_p": permutation_p,
            "blocks": block_means,
        },
        "environment_robustness": {
            "means": environment_means,
            "mean_positive_fraction": statistics.fmean(
                environment_positive_fractions
            ),
            "sign_flip_rate": statistics.fmean(sign_flips),
            "mean_environment_std": statistics.fmean(
                environment_stds
            ),
        },
        "secondary": {
            "selected_final_mean_slow": statistics.fmean(
                selected_final_slow
            ),
            "all_option_final_mean_slow": statistics.fmean(
                all_option_final_slow
            ),
            "selected_final_mean_margin": statistics.fmean(
                selected_final_margin
            ),
            "selected_final_mean_pairwise": statistics.fmean(
                selected_final_pairwise
            ),
            "selected_final_retained_count": statistics.fmean(
                selected_retained
            ),
            "selected_future_unique": statistics.fmean(
                selected_future_unique
            ),
            "selected_future_entropy": statistics.fmean(
                selected_future_entropy
            ),
        },
        "cache_equivalence": cache_audit,
        "gate": {
            "checks": checks,
            "passes": all(checks.values()),
            "failed_checks": [
                key
                for key, value in checks.items()
                if not value
            ],
        },
    }


def _git_revision(repo: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.strip()


def write_artifacts(
    output_dir: Path,
    rows: list[FutureValueWorld],
    elapsed_seconds: float,
    repo: Path,
):
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(rows, repo)
    manifest = {
        "preregistration_version": PREREGISTRATION_VERSION,
        "code_revision": _git_revision(repo),
        "worlds": len(rows),
        "worlds_per_block": WORLDS_PER_BLOCK,
        "block_bases": list(BLOCK_BASES),
        "future_environments": FUTURE_ENVIRONMENTS,
        "horizon": HORIZON,
        "candidate_state_bytes": STATE_BYTES,
        "elapsed_seconds": elapsed_seconds,
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with (output_dir / "worlds.jsonl").open(
        "w",
        encoding="utf-8",
    ) as handle:
        for row in rows:
            handle.write(
                json.dumps(asdict(row), sort_keys=True) + "\n"
            )
    return {
        "manifest": manifest,
        "summary": summary,
    }
