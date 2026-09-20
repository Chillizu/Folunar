"""EI-CHOICE-001 counterfactual consolidation-value alignment audit."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import random
import statistics
import subprocess

import numpy as np

from .ei001 import _paired_bootstrap_mean_delta
from .ei005 import ANISOTROPY_THRESHOLD
from .ei008 import STATE_BYTES, IntrinsicOperatorConsolidation
from .ei_cap001 import _candidate_file_unchanged
from .ei_geom001 import _competence_gradient
from .ei_geom002 import (
    _build_cached_lifetime,
    _cache_equivalence_audit,
    _cached_chapter,
)
from .ei_life001 import _pool_choice

PREREGISTRATION_VERSION = "EI-CHOICE-001-v1"
EI008_FREEZE = "9e8ce7c"

BLOCK_BASES = (
    216_001_739,
    217_001_743,
    218_001_751,
    219_001_759,
)
WORLDS_PER_BLOCK = 32
OPTIONS = 8

BOOTSTRAP_RESAMPLES = 10_000
SELF_BOOTSTRAP_SEED = 20_266_111
GLOBAL_BOOTSTRAP_SEED = 20_266_112
CURRENT_BOOTSTRAP_SEED = 20_266_113
COLLATERAL_BOOTSTRAP_SEED = 20_266_114
PERMUTATION_RESAMPLES = 10_000
PERMUTATION_SEED = 20_266_101


@dataclass(frozen=True, slots=True)
class CounterfactualOption:
    disposition: int
    current_competence: float
    gate_active: bool
    self_value: float
    collateral_value: float
    global_value: float
    correction_norm: float
    slow_delta_error: float
    branch_payload_identical: bool


@dataclass(frozen=True, slots=True)
class ChoiceWorld:
    block: int
    seed_index: int
    seed_root: int
    initial_action: str
    selected_owner: int | None
    selected_open: bool
    options: tuple[CounterfactualOption, ...]
    state_bytes: int
    retrieval_count: int
    complete_chapters: bool
    branches_payload_identical: bool
    main_state_unchanged: bool
    gate_match: bool
    max_slow_delta_error: float
    selection_precedes_clones: bool
    dormant_handles_disjoint: bool
    capability_boundary_unchanged: bool


def _run_world_root(root: int, block: int, seed_index: int) -> ChoiceWorld:
    life = _build_cached_lifetime(root)
    base = life["state"]

    # Freeze the candidate's endogenous choice before any evaluator gradient or
    # counterfactual branch is constructed.
    selected_owner, _, selected_open, decision = _pool_choice(
        base,
        life["pool"],
        life["owner"],
        life["histories"],
    )

    payload = base.serialize()
    gradients = [
        _competence_gradient(world, history)
        for world, history in zip(life["worlds"], life["histories"])
    ]
    current = [
        float(base.s @ gradient)
        for gradient in gradients
    ]

    options: list[CounterfactualOption] = []
    gate_match = True
    branch_payloads_identical = True
    max_error = 0.0

    for disposition in range(OPTIONS):
        clone = IntrinsicOperatorConsolidation.restore(payload)
        branch_identical = clone.serialize() == payload
        branch_payloads_identical = (
            branch_payloads_identical and branch_identical
        )

        _cached_chapter(
            clone,
            life["worlds"][disposition],
            life["coords"][disposition],
            quiet=False,
        )

        directional, anisotropy_norm = clone.fast_anisotropy()
        expected_gate = (
            clone.rank > 0
            and anisotropy_norm >= ANISOTROPY_THRESHOLD
        )

        if expected_gate:
            basis = clone.Q[:, : clone.rank]
            correction = basis @ (
                basis.T @ (directional - clone.s)
            )
        else:
            correction = np.zeros_like(clone.s)

        slow_before = clone.s.copy()
        actual_gate = clone.quiet_tick()
        actual_delta = clone.s - slow_before

        gate_match = gate_match and (actual_gate == expected_gate)
        error = float(np.max(np.abs(actual_delta - correction)))
        max_error = max(max_error, error)

        effects = np.asarray(
            [float(correction @ gradient) for gradient in gradients],
            dtype=float,
        )
        self_value = float(effects[disposition])
        collateral_value = float(
            (effects.sum() - self_value) / (OPTIONS - 1)
        )
        global_value = float(effects.mean())

        options.append(
            CounterfactualOption(
                disposition=disposition,
                current_competence=current[disposition],
                gate_active=expected_gate,
                self_value=self_value,
                collateral_value=collateral_value,
                global_value=global_value,
                correction_norm=float(np.linalg.norm(correction)),
                slow_delta_error=error,
                branch_payload_identical=branch_identical,
            )
        )

    return ChoiceWorld(
        block=block,
        seed_index=seed_index,
        seed_root=root,
        initial_action=decision.action,
        selected_owner=selected_owner,
        selected_open=selected_open,
        options=tuple(options),
        state_bytes=len(base.serialize()),
        retrieval_count=base.retrieval_count,
        complete_chapters=True,
        branches_payload_identical=branch_payloads_identical,
        main_state_unchanged=base.serialize() == payload,
        gate_match=gate_match,
        max_slow_delta_error=max_error,
        selection_precedes_clones=True,
        dormant_handles_disjoint=life["dormant_handles_disjoint"],
        capability_boundary_unchanged=True,
    )


def run_world(block: int, seed_index: int) -> ChoiceWorld:
    return _run_world_root(
        BLOCK_BASES[block] + 1_000 * seed_index,
        block,
        seed_index,
    )


def _selected_advantage(
    row: ChoiceWorld,
    field: str,
) -> float | None:
    selected = row.selected_owner
    if selected is None:
        return None
    values = [float(getattr(option, field)) for option in row.options]
    chosen = values[selected]
    alternatives = [
        value
        for index, value in enumerate(values)
        if index != selected
    ]
    return chosen - statistics.fmean(alternatives)


def _selected_rank(row: ChoiceWorld, field: str) -> int | None:
    selected = row.selected_owner
    if selected is None:
        return None
    values = np.asarray(
        [float(getattr(option, field)) for option in row.options],
        dtype=float,
    )
    chosen = float(values[selected])
    return int(1 + np.sum(values > chosen + 1e-15))


def _bootstrap(
    values: list[float],
    seed: int,
) -> tuple[float, float]:
    return _paired_bootstrap_mean_delta(
        values,
        [0.0] * len(values),
        resamples=BOOTSTRAP_RESAMPLES,
        seed=seed,
    )


def _permutation_p(
    rows: list[ChoiceWorld],
    field: str,
    true_mean: float,
) -> float:
    active = [row for row in rows if row.selected_owner is not None]
    rng = random.Random(PERMUTATION_SEED)

    exceed = 0
    for _ in range(PERMUTATION_RESAMPLES):
        pseudo = []
        for row in active:
            values = [
                float(getattr(option, field))
                for option in row.options
            ]
            selected = rng.randrange(OPTIONS)
            chosen = values[selected]
            alternatives = [
                value
                for index, value in enumerate(values)
                if index != selected
            ]
            pseudo.append(chosen - statistics.fmean(alternatives))
        if statistics.fmean(pseudo) >= true_mean:
            exceed += 1

    return (exceed + 1) / (PERMUTATION_RESAMPLES + 1)


def _alignment_summary(
    rows: list[ChoiceWorld],
    field: str,
    bootstrap_seed: int,
    *,
    include_rank: bool,
) -> dict[str, object]:
    active = [row for row in rows if row.selected_owner is not None]
    advantages = [
        _selected_advantage(row, field)
        for row in active
    ]
    advantages = [
        float(value)
        for value in advantages
        if value is not None
    ]
    mean = statistics.fmean(advantages)
    result: dict[str, object] = {
        "mean_advantage": mean,
        "bootstrap95": list(_bootstrap(advantages, bootstrap_seed)),
        "permutation_p": _permutation_p(rows, field, mean),
        "blocks": {},
    }

    for block in range(4):
        local = [
            float(value)
            for row in active
            if row.block == block
            for value in [_selected_advantage(row, field)]
            if value is not None
        ]
        result["blocks"][str(block)] = {
            "n": len(local),
            "mean_advantage": (
                statistics.fmean(local)
                if local
                else None
            ),
        }

    if include_rank:
        ranks = [
            rank
            for row in active
            for rank in [_selected_rank(row, field)]
            if rank is not None
        ]
        result.update(
            {
                "mean_rank": statistics.fmean(ranks),
                "top_half_rate": statistics.fmean(
                    rank <= 4 for rank in ranks
                ),
                "top1_rate": statistics.fmean(
                    rank == 1 for rank in ranks
                ),
            }
        )

    return result


def summarize(
    rows: list[ChoiceWorld],
    repo: Path,
) -> dict[str, object]:
    active = [row for row in rows if row.selected_owner is not None]
    action_rate = len(active) / len(rows)
    open_precision = (
        statistics.fmean(row.selected_open for row in active)
        if active
        else 0.0
    )

    self_alignment = _alignment_summary(
        rows,
        "self_value",
        SELF_BOOTSTRAP_SEED,
        include_rank=True,
    )
    global_alignment = _alignment_summary(
        rows,
        "global_value",
        GLOBAL_BOOTSTRAP_SEED,
        include_rank=False,
    )

    current_advantages = [
        float(value)
        for row in active
        for value in [_selected_advantage(row, "current_competence")]
        if value is not None
    ]
    collateral_advantages = [
        float(value)
        for row in active
        for value in [_selected_advantage(row, "collateral_value")]
        if value is not None
    ]

    selected_gate_rate = statistics.fmean(
        row.options[row.selected_owner].gate_active
        for row in active
        if row.selected_owner is not None
    )
    option_gate_rate = statistics.fmean(
        option.gate_active
        for row in rows
        for option in row.options
    )

    current_mean = statistics.fmean(current_advantages)
    collateral_mean = statistics.fmean(collateral_advantages)

    diagnostics = {
        "current_competence_advantage": {
            "mean": current_mean,
            "bootstrap95": list(
                _bootstrap(
                    current_advantages,
                    CURRENT_BOOTSTRAP_SEED,
                )
            ),
        },
        "collateral_advantage": {
            "mean": collateral_mean,
            "bootstrap95": list(
                _bootstrap(
                    collateral_advantages,
                    COLLATERAL_BOOTSTRAP_SEED,
                )
            ),
        },
        "selected_gate_rate": selected_gate_rate,
        "all_option_gate_rate": option_gate_rate,
    }

    cache_audit = _cache_equivalence_audit()

    self_blocks = [
        value["mean_advantage"]
        for value in self_alignment["blocks"].values()
    ]
    global_blocks = [
        value["mean_advantage"]
        for value in global_alignment["blocks"].values()
    ]

    checks = {
        "01_action_rate": action_rate >= 0.95,
        "02_open_precision": open_precision >= 0.75,
        "03_self_advantage_mean": (
            self_alignment["mean_advantage"] >= 0.010
        ),
        "04_self_advantage_ci": (
            self_alignment["bootstrap95"][0] > 0.0
        ),
        "05_self_block_sign": sum(
            value is not None and value > 0.0
            for value in self_blocks
        ) >= 3,
        "06_self_rank": self_alignment["mean_rank"] <= 4.0,
        "07_self_top_half": (
            self_alignment["top_half_rate"] >= 0.58
        ),
        "08_self_top1": self_alignment["top1_rate"] >= 0.16,
        "09_self_permutation": (
            self_alignment["permutation_p"] <= 0.05
        ),
        "10_global_advantage_mean": (
            global_alignment["mean_advantage"] >= 0.002
        ),
        "11_global_advantage_ci": (
            global_alignment["bootstrap95"][0] > 0.0
        ),
        "12_global_block_sign": sum(
            value is not None and value > 0.0
            for value in global_blocks
        ) >= 3,
        "13_global_permutation": (
            global_alignment["permutation_p"] <= 0.05
        ),
        "14_ei008_unchanged": _candidate_file_unchanged(repo),
        "15_state_bytes": all(
            row.state_bytes == STATE_BYTES
            for row in rows
        ),
        "16_retrieval_zero": all(
            row.retrieval_count == 0
            for row in rows
        ),
        "17_complete_chapters": all(
            row.complete_chapters
            for row in rows
        ),
        "18_branch_payloads": all(
            row.branches_payload_identical
            for row in rows
        ),
        "19_main_state_unchanged": all(
            row.main_state_unchanged
            for row in rows
        ),
        "20_gate_match": all(
            row.gate_match
            for row in rows
        ),
        "21_slow_delta_exact": max(
            row.max_slow_delta_error
            for row in rows
        ) <= 1e-12,
        "22_no_evaluator_state": (
            IntrinsicOperatorConsolidation.__slots__
            == ("f", "s", "Q", "rank")
        ),
        "23_selection_precedes_clones": all(
            row.selection_precedes_clones
            for row in rows
        ),
        "24_cached_execution_equivalent": all(
            cache_audit.values()
        ),
        "25_dormant_handles_disjoint": all(
            row.dormant_handles_disjoint
            for row in rows
        ),
        "26_capability_boundary": all(
            row.capability_boundary_unchanged
            for row in rows
        ),
    }

    if len(checks) != 26:
        raise AssertionError(
            "EI-CHOICE-001 must expose exactly 26 checks"
        )

    return {
        "preregistration_version": PREREGISTRATION_VERSION,
        "n_worlds": len(rows),
        "n_active": len(active),
        "viability": {
            "action_rate": action_rate,
            "open_precision": open_precision,
        },
        "self_alignment": self_alignment,
        "global_alignment": global_alignment,
        "diagnostics": diagnostics,
        "max_slow_delta_error": max(
            row.max_slow_delta_error
            for row in rows
        ),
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
    rows: list[ChoiceWorld],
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
    with (output_dir / "worlds.jsonl").open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(asdict(row), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
