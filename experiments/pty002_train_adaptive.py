#!/usr/bin/env python3
"""Train the PTY-002 adaptive event scorer from synthetic truth, offline only."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import torch
import torch.nn.functional as torch_functional

from folunar.pty002 import (
    GENERATOR_VERSION as PTY_GENERATOR_VERSION,
    PROTOCOL_VERSION as PTY_PROTOCOL_VERSION,
    _background_events,
    make_world,
)
from folunar.pty002_adaptive_candidate import (
    FEATURE_NAMES,
    GENERATOR_VERSION,
    OPTIMIZER_PROVENANCE,
    PROTOCOL_VERSION,
    ROWS_PER_WORLD,
    SMOKE_NAMESPACE,
    SMOKE_WORLD_COUNT,
    THETA_FORMAT,
    THETA_VERSION,
    TRAINING_NAMESPACE,
    TRAIN_WORLD_COUNT,
    ThetaModel,
    choose_unknown_verb,
    event_features,
)


def _world_seed(namespace: str, index: int) -> int:
    material = f"{namespace}:{index:06d}".encode("ascii")
    return int.from_bytes(hashlib.sha256(material).digest()[:8], "big")


def _seed_vector(namespace: str, world_count: int) -> list[int]:
    seeds = [_world_seed(namespace, index) for index in range(world_count)]
    if len(set(seeds)) != world_count:
        raise RuntimeError("synthetic training seed collision")
    return seeds


def _append_row(
    features: list[tuple[float, ...]],
    labels: list[float],
    *,
    action_present: bool,
    target_effect: str | None,
    profile: tuple[str, int] | None,
    event_token: str,
    event_tick: int,
    is_self: bool,
) -> None:
    features.append(
        event_features(
            action_present=action_present,
            target_effect=target_effect,
            profile=profile,
            event_token=event_token,
            event_tick=event_tick,
        )
    )
    labels.append(float(is_self))


def _world_examples(seed: int, seed_index: int) -> tuple[list[tuple[float, ...]], list[float]]:
    """Build exactly 64 event rows from distinct synthetic windows in one world."""
    world = make_world(seed, seed_index=seed_index)
    actions: list[tuple[int, Any]] = []
    no_actions: list[tuple[int, Any]] = []
    for position, spec in enumerate(world.windows):
        if spec.kind == "action":
            actions.append((position, spec))
        else:
            no_actions.append((position, spec))
    if len(actions) != 32 or len(no_actions) != 32:
        raise RuntimeError("synthetic world has an unexpected window schedule")

    features: list[tuple[float, ...]] = []
    labels: list[float] = []

    for position, spec in actions[:16]:
        assert spec.target_effect is not None and spec.argument is not None
        verb = next(
            verb
            for verb in world.verbs
            if world.verb_to_effect.get(verb) == spec.target_effect
        )
        profile = (spec.target_effect, world.verb_to_latency[verb])
        backgrounds = _background_events(world, position, start_tick=0)
        if not backgrounds:
            raise RuntimeError("synthetic action window has no background event")
        _append_row(
            features,
            labels,
            action_present=True,
            target_effect=spec.target_effect,
            profile=profile,
            event_token=profile[0],
            event_tick=profile[1],
            is_self=True,
        )
        background = backgrounds[0]
        _append_row(
            features,
            labels,
            action_present=True,
            target_effect=spec.target_effect,
            profile=profile,
            event_token=background.token,
            event_tick=background.due_tick,
            is_self=False,
        )

    for position, spec in actions[16:]:
        assert spec.target_effect is not None and spec.argument is not None
        verb = choose_unknown_verb(world.verbs, spec.target_effect, spec.argument)
        backgrounds = _background_events(world, position, start_tick=0)
        if not backgrounds:
            raise RuntimeError("synthetic action window has no background event")
        actual_effect = world.verb_to_effect.get(verb)
        if actual_effect is None:
            event = backgrounds[0]
            _append_row(
                features,
                labels,
                action_present=True,
                target_effect=spec.target_effect,
                profile=None,
                event_token=event.token,
                event_tick=event.due_tick,
                is_self=False,
            )
        else:
            _append_row(
                features,
                labels,
                action_present=True,
                target_effect=spec.target_effect,
                profile=None,
                event_token=actual_effect,
                event_tick=world.verb_to_latency[verb],
                is_self=True,
            )

    for position, _spec in no_actions[:16]:
        backgrounds = _background_events(world, position, start_tick=0)
        if not backgrounds:
            raise RuntimeError("synthetic no-action window has no background event")
        event = backgrounds[0]
        _append_row(
            features,
            labels,
            action_present=False,
            target_effect=None,
            profile=None,
            event_token=event.token,
            event_tick=event.due_tick,
            is_self=False,
        )

    if len(features) != ROWS_PER_WORLD or len(labels) != ROWS_PER_WORLD:
        raise RuntimeError("synthetic sampler did not produce exactly 64 rows")
    return features, labels


def _training_examples(
    namespace: str, world_count: int
) -> tuple[list[tuple[float, ...]], list[float], list[int]]:
    seeds = _seed_vector(namespace, world_count)
    features: list[tuple[float, ...]] = []
    labels: list[float] = []
    for seed_index, seed in enumerate(seeds):
        rows, row_labels = _world_examples(seed, seed_index)
        features.extend(rows)
        labels.extend(row_labels)
    if len(features) != world_count * ROWS_PER_WORLD:
        raise RuntimeError("synthetic training example count is inconsistent")
    return features, labels, seeds


def _fit_theta(
    features: list[tuple[float, ...]], labels: list[float]
) -> tuple[list[float], float, int]:
    torch.manual_seed(int(OPTIMIZER_PROVENANCE["seed"]))
    torch.use_deterministic_algorithms(
        bool(OPTIMIZER_PROVENANCE["deterministic_algorithms"])
    )
    torch.set_num_threads(int(OPTIMIZER_PROVENANCE["threads"]))
    x = torch.tensor(features, dtype=torch.float64, device="cpu")
    y = torch.tensor(labels, dtype=torch.float64, device="cpu")
    weights = torch.nn.Parameter(torch.zeros(len(FEATURE_NAMES), dtype=torch.float64))
    bias = torch.nn.Parameter(torch.zeros((), dtype=torch.float64))
    optimizer = torch.optim.LBFGS(
        [weights, bias],
        lr=float(OPTIMIZER_PROVENANCE["lr"]),
        max_iter=int(OPTIMIZER_PROVENANCE["iterations"]),
        max_eval=int(OPTIMIZER_PROVENANCE["max_eval"]),
        tolerance_grad=float(OPTIMIZER_PROVENANCE["tolerance_grad"]),
        tolerance_change=float(OPTIMIZER_PROVENANCE["tolerance_change"]),
        history_size=int(OPTIMIZER_PROVENANCE["history_size"]),
        line_search_fn=OPTIMIZER_PROVENANCE["line_search_fn"],
    )

    def closure() -> torch.Tensor:
        optimizer.zero_grad()
        logits = x @ weights + bias
        loss = torch_functional.binary_cross_entropy_with_logits(logits, y)
        loss = loss + (float(OPTIMIZER_PROVENANCE["l2"]) / 2.0) * torch.sum(
            weights * weights
        )
        loss.backward()
        return loss

    optimizer.step(closure)
    completed_iterations = optimizer.state[weights].get("n_iter")
    if (
        type(completed_iterations) is not int
        or completed_iterations != OPTIMIZER_PROVENANCE["iterations"]
    ):
        raise RuntimeError(
            f"torch L-BFGS completed {completed_iterations!r} iterations; "
            f"expected {OPTIMIZER_PROVENANCE['iterations']}"
        )
    fitted_weights = [float(value) for value in weights.detach().tolist()]
    fitted_bias = float(bias.detach().item())
    if not all(math.isfinite(value) for value in (*fitted_weights, fitted_bias)):
        raise RuntimeError("torch produced a non-finite theta parameter")
    return fitted_weights, fitted_bias, completed_iterations


def _make_checkpoint(
    weights: list[float],
    bias: float,
    *,
    namespace: str,
    seeds: list[int],
    torch_version: str,
    optimizer_iterations_completed: int,
) -> dict[str, Any]:
    seed_payload = json.dumps(seeds, separators=(",", ":")).encode("ascii")
    return {
        "format": THETA_FORMAT,
        "version": THETA_VERSION,
        "scorer": {
            "kind": "binary_logistic",
            "feature_names": list(FEATURE_NAMES),
            "weights": weights,
            "bias": bias,
            "threshold": 0.5,
        },
        "provenance": {
            "protocol_version": PROTOCOL_VERSION,
            "generator_version": GENERATOR_VERSION,
            "evaluator_generator_version": PTY_GENERATOR_VERSION,
            "evaluator_protocol_version": PTY_PROTOCOL_VERSION,
            "training_namespace": namespace,
            "seed_list_sha256": hashlib.sha256(seed_payload).hexdigest(),
            "world_count": len(seeds),
            "example_count": len(seeds) * ROWS_PER_WORLD,
            "rows_per_world": ROWS_PER_WORLD,
            "optimizer_iterations_completed": optimizer_iterations_completed,
            "optimizer": dict(OPTIMIZER_PROVENANCE),
            "torch_version": torch_version,
            "dataset": "offline make_world and evaluator _background_events truth",
            "candidate_visible_features": list(FEATURE_NAMES),
        },
    }


def train_checkpoint(output: Path, *, smoke: bool = False) -> dict[str, Any]:
    """Fit and write either the fixed trainer checkpoint or an isolated smoke model."""
    namespace = SMOKE_NAMESPACE if smoke else TRAINING_NAMESPACE
    world_count = SMOKE_WORLD_COUNT if smoke else TRAIN_WORLD_COUNT
    features, labels, seeds = _training_examples(namespace, world_count)
    weights, bias, optimizer_iterations_completed = _fit_theta(features, labels)
    payload = _make_checkpoint(
        weights,
        bias,
        namespace=namespace,
        seeds=seeds,
        torch_version=str(torch.__version__),
        optimizer_iterations_completed=optimizer_iterations_completed,
    )
    ThetaModel.from_payload(payload, allow_smoke=smoke)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    if smoke:
        model = ThetaModel.load(output, allow_smoke=True)
        token = "A" * 16
        positive = event_features(
            action_present=True,
            target_effect=token,
            profile=(token, 2),
            event_token=token,
            event_tick=2,
        )
        no_action = event_features(
            action_present=False,
            target_effect=None,
            profile=None,
            event_token=token,
            event_tick=2,
        )
        if model.probability(positive) <= model.probability(no_action):
            raise RuntimeError("theta inference smoke did not separate causal evidence")
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="fit two isolated synthetic worlds in the separate smoke namespace",
    )
    args = parser.parse_args(argv)
    payload = train_checkpoint(args.output, smoke=args.smoke)
    print(
        json.dumps(
            {
                "output": str(args.output),
                "training_namespace": payload["provenance"]["training_namespace"],
                "world_count": payload["provenance"]["world_count"],
                "example_count": payload["provenance"]["example_count"],
                "seed_list_sha256": payload["provenance"]["seed_list_sha256"],
                "torch_version": payload["provenance"]["torch_version"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
