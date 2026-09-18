"""Frozen IND-001 developmental individualization experiment."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import random
import statistics
import subprocess
import time

from .pg003 import SharedExperience, SharedObservation
from .pg005 import ErrorGatedProjectedFastMatrix
from .pg006 import restore_s3

PREREGISTRATION_VERSION = "IND-001-v1"
GENERATOR_VERSION = "ind001-divergent-life-v1"
FROZEN_SEEDS = 128
WORLD_SEED_BASE = 13_000_041
LIFE_EXPERIENCES = 80
PRIMARY_PROBES = 64
COMMON_EXPERIENCES = 40
POST_PROBES = 64
MILESTONES = (5, 10, 20, 40)

SQRT_HALF = 1.0 / math.sqrt(2.0)
C0 = (1.0, 0.0)
C1 = (0.0, 1.0)
C_EVAL = (SQRT_HALF, SQRT_HALF)


def rotation(angle: float) -> tuple[float, float, float, float]:
    c = math.cos(angle)
    s = math.sin(angle)
    return (c, -s, s, c)


def hidden_label(
    matrix: tuple[float, float, float, float],
    observation: SharedObservation,
) -> int:
    c0, c1 = observation.context_cue
    x0, x1 = observation.features
    m00, m01, m10, m11 = matrix
    score = c0 * (m00 * x0 + m01 * x1) + c1 * (m10 * x0 + m11 * x1)
    return 1 if score >= 0.0 else 0


def _unit(angle: float) -> tuple[float, float]:
    return (math.cos(angle), math.sin(angle))


def _feature_key(features: tuple[float, float]) -> tuple[float, float]:
    return (round(features[0], 12), round(features[1], 12))


def make_observation(
    *,
    sample_id: str,
    cue: tuple[float, float],
    features: tuple[float, float],
) -> SharedObservation:
    return SharedObservation(
        sample_id=sample_id,
        context_name="shared",
        context_token="shared-context",
        context_cue=cue,
        features=features,
        options=("--left", "--right"),
        surface_token=f"surface-{sample_id}",
    )


@dataclass(frozen=True, slots=True)
class IND001WorldResult:
    seed_index: int
    world_seed: int
    initial_payload_identical: bool
    initial_objects_distinct: bool
    post_life_payload_different: bool
    state_l2_distance: float
    primary_disagreement: float
    a_life_alignment: float
    b_life_alignment: float
    a_pre_common_accuracy: float
    b_pre_common_accuracy: float
    reset_disagreement: float
    swap_a_matches_original_b: float
    swap_b_matches_original_a: float
    primary_observation_hash_identical: bool
    life_probe_feature_overlap: bool
    state_bytes: int
    a_post_common_accuracy: float
    b_post_common_accuracy: float
    post_common_disagreement: float
    a_common_improvement: float
    b_common_improvement: float
    readaptation_curve_a: dict[str, float]
    readaptation_curve_b: dict[str, float]


class IND001World:
    def __init__(self, seed: int) -> None:
        self.seed = seed
        self.rng = random.Random(seed)
        self.base_angle = self.rng.random() * 2.0 * math.pi
        self.matrix_a = rotation(self.base_angle + math.pi / 3.0)
        self.matrix_b = rotation(self.base_angle - math.pi / 3.0)
        self.matrix_common = rotation(self.base_angle + math.pi)

    def _life_sequence(
        self,
        *,
        clone_tag: str,
        count: int,
    ) -> list[SharedObservation]:
        # Independent experience streams, identical observation schema.
        stream_seed = self.seed ^ (0xA51CE if clone_tag == "A" else 0xB71FE)
        rng = random.Random(stream_seed)
        observations: list[SharedObservation] = []
        for index in range(count):
            cue = C0 if index % 2 == 0 else C1
            angle = rng.random() * 2.0 * math.pi
            observations.append(
                make_observation(
                    sample_id=f"life-{clone_tag}-{self.seed}-{index}",
                    cue=cue,
                    features=_unit(angle),
                )
            )
        return observations

    def life_a(self) -> list[SharedObservation]:
        return self._life_sequence(clone_tag="A", count=LIFE_EXPERIENCES)

    def life_b(self) -> list[SharedObservation]:
        return self._life_sequence(clone_tag="B", count=LIFE_EXPERIENCES)

    def primary_probes(self) -> list[SharedObservation]:
        return [
            make_observation(
                sample_id=f"primary-{self.seed}-{index}",
                cue=C_EVAL,
                features=_unit(2.0 * math.pi * (index + 0.5) / PRIMARY_PROBES),
            )
            for index in range(PRIMARY_PROBES)
        ]

    def common_sequence(self) -> list[SharedObservation]:
        rng = random.Random(self.seed ^ 0xC011AB1E)
        observations: list[SharedObservation] = []
        for index in range(COMMON_EXPERIENCES):
            cue = C0 if index % 2 == 0 else C1
            observations.append(
                make_observation(
                    sample_id=f"common-{self.seed}-{index}",
                    cue=cue,
                    features=_unit(rng.random() * 2.0 * math.pi),
                )
            )
        return observations

    def post_probes(self) -> list[SharedObservation]:
        return [
            make_observation(
                sample_id=f"post-{self.seed}-{index}",
                cue=C_EVAL,
                features=_unit(2.0 * math.pi * (index + 0.25) / POST_PROBES),
            )
            for index in range(POST_PROBES)
        ]


def _train(
    state: ErrorGatedProjectedFastMatrix,
    observations: list[SharedObservation],
    matrix: tuple[float, float, float, float],
) -> None:
    for observation in observations:
        state.update(
            SharedExperience(
                observation=observation,
                correct_index=hidden_label(matrix, observation),
            )
        )


def _actions(
    state: ErrorGatedProjectedFastMatrix,
    observations: list[SharedObservation],
) -> list[int]:
    return [state.decide_index(observation) for observation in observations]


def _accuracy(
    state: ErrorGatedProjectedFastMatrix,
    matrix: tuple[float, float, float, float],
    observations: list[SharedObservation],
) -> float:
    return sum(
        state.decide_index(observation) == hidden_label(matrix, observation)
        for observation in observations
    ) / len(observations)


def _disagreement(
    a: ErrorGatedProjectedFastMatrix,
    b: ErrorGatedProjectedFastMatrix,
    observations: list[SharedObservation],
) -> float:
    return sum(
        a.decide_index(observation) != b.decide_index(observation)
        for observation in observations
    ) / len(observations)


def _payload_weights(payload: bytes) -> tuple[float, float, float, float]:
    import struct

    w00, w01, w10, w11, _count = struct.unpack("!4dQ", payload)
    return (w00, w01, w10, w11)


def _l2(a: tuple[float, ...], b: tuple[float, ...]) -> float:
    return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5


def run_world(seed_index: int) -> IND001WorldResult:
    world_seed = WORLD_SEED_BASE + seed_index
    world = IND001World(world_seed)

    clone_a = ErrorGatedProjectedFastMatrix()
    clone_b = ErrorGatedProjectedFastMatrix()
    initial_a = clone_a.serialize()
    initial_b = clone_b.serialize()

    life_a = world.life_a()
    life_b = world.life_b()
    probes = world.primary_probes()

    lifetime_features = {
        _feature_key(observation.features)
        for observation in life_a + life_b
    }
    probe_features = {_feature_key(observation.features) for observation in probes}

    _train(clone_a, life_a, world.matrix_a)
    _train(clone_b, life_b, world.matrix_b)

    payload_a = clone_a.serialize()
    payload_b = clone_b.serialize()
    actions_a = _actions(clone_a, probes)
    actions_b = _actions(clone_b, probes)

    primary_hash_identical = all(
        left.observation_hash() == right.observation_hash()
        for left, right in zip(probes, probes)
    )

    reset_a = ErrorGatedProjectedFastMatrix()
    reset_b = ErrorGatedProjectedFastMatrix()

    swapped_shell_a = restore_s3(payload_b)
    swapped_shell_b = restore_s3(payload_a)
    swap_a = _actions(swapped_shell_a, probes)
    swap_b = _actions(swapped_shell_b, probes)

    a_pre_common = _accuracy(clone_a, world.matrix_common, probes)
    b_pre_common = _accuracy(clone_b, world.matrix_common, probes)

    common = world.common_sequence()
    curve_a: dict[str, float] = {}
    curve_b: dict[str, float] = {}
    post_probes = world.post_probes()

    for index, observation in enumerate(common, start=1):
        experience = SharedExperience(
            observation=observation,
            correct_index=hidden_label(world.matrix_common, observation),
        )
        clone_a.update(experience)
        clone_b.update(experience)
        if index in MILESTONES:
            curve_a[str(index)] = _accuracy(
                clone_a,
                world.matrix_common,
                post_probes,
            )
            curve_b[str(index)] = _accuracy(
                clone_b,
                world.matrix_common,
                post_probes,
            )

    a_post = _accuracy(clone_a, world.matrix_common, post_probes)
    b_post = _accuracy(clone_b, world.matrix_common, post_probes)
    post_disagreement = _disagreement(clone_a, clone_b, post_probes)

    return IND001WorldResult(
        seed_index=seed_index,
        world_seed=world_seed,
        initial_payload_identical=initial_a == initial_b,
        initial_objects_distinct=clone_a is not clone_b,
        post_life_payload_different=payload_a != payload_b,
        state_l2_distance=_l2(
            _payload_weights(payload_a),
            _payload_weights(payload_b),
        ),
        primary_disagreement=sum(a != b for a, b in zip(actions_a, actions_b))
        / len(probes),
        a_life_alignment=_accuracy(restore_s3(payload_a), world.matrix_a, probes),
        b_life_alignment=_accuracy(restore_s3(payload_b), world.matrix_b, probes),
        a_pre_common_accuracy=a_pre_common,
        b_pre_common_accuracy=b_pre_common,
        reset_disagreement=_disagreement(reset_a, reset_b, probes),
        swap_a_matches_original_b=sum(a == b for a, b in zip(swap_a, actions_b))
        / len(probes),
        swap_b_matches_original_a=sum(a == b for a, b in zip(swap_b, actions_a))
        / len(probes),
        primary_observation_hash_identical=primary_hash_identical,
        life_probe_feature_overlap=bool(lifetime_features & probe_features),
        state_bytes=len(payload_a),
        a_post_common_accuracy=a_post,
        b_post_common_accuracy=b_post,
        post_common_disagreement=post_disagreement,
        a_common_improvement=a_post - a_pre_common,
        b_common_improvement=b_post - b_pre_common,
        readaptation_curve_a=curve_a,
        readaptation_curve_b=curve_b,
    )


def run_experiment(*, seeds: int) -> tuple[list[IND001WorldResult], float]:
    started = time.perf_counter()
    results = [run_world(index) for index in range(seeds)]
    return results, time.perf_counter() - started


def summarize(results: list[IND001WorldResult]) -> dict[str, object]:
    if not results:
        raise ValueError("results must not be empty")

    mean = lambda field: statistics.fmean(getattr(r, field) for r in results)

    curves_a = {
        str(m): statistics.fmean(r.readaptation_curve_a[str(m)] for r in results)
        for m in MILESTONES
    }
    curves_b = {
        str(m): statistics.fmean(r.readaptation_curve_b[str(m)] for r in results)
        for m in MILESTONES
    }

    metrics = {
        "initial_payload_identity_rate": sum(r.initial_payload_identical for r in results)
        / len(results),
        "distinct_object_rate": sum(r.initial_objects_distinct for r in results)
        / len(results),
        "post_life_state_difference_rate": sum(r.post_life_payload_different for r in results)
        / len(results),
        "mean_state_l2_distance": mean("state_l2_distance"),
        "primary_disagreement": mean("primary_disagreement"),
        "a_life_alignment": mean("a_life_alignment"),
        "b_life_alignment": mean("b_life_alignment"),
        "a_pre_common_accuracy": mean("a_pre_common_accuracy"),
        "b_pre_common_accuracy": mean("b_pre_common_accuracy"),
        "reset_disagreement": mean("reset_disagreement"),
        "swap_a_matches_original_b": mean("swap_a_matches_original_b"),
        "swap_b_matches_original_a": mean("swap_b_matches_original_a"),
        "primary_observation_hash_identity_rate": sum(
            r.primary_observation_hash_identical for r in results
        )
        / len(results),
        "life_probe_feature_overlap_rate": sum(
            r.life_probe_feature_overlap for r in results
        )
        / len(results),
        "state_bytes": sorted({r.state_bytes for r in results}),
        "a_post_common_accuracy": mean("a_post_common_accuracy"),
        "b_post_common_accuracy": mean("b_post_common_accuracy"),
        "post_common_disagreement": mean("post_common_disagreement"),
        "a_common_improvement": mean("a_common_improvement"),
        "b_common_improvement": mean("b_common_improvement"),
        "readaptation_curve_a": curves_a,
        "readaptation_curve_b": curves_b,
    }

    checks = {
        "initial_payload_identical": metrics["initial_payload_identity_rate"] == 1.0,
        "post_life_states_differ_gte_0_99": metrics["post_life_state_difference_rate"] >= 0.99,
        "primary_disagreement_gte_0_55": metrics["primary_disagreement"] >= 0.55,
        "a_life_alignment_gte_0_85": metrics["a_life_alignment"] >= 0.85,
        "b_life_alignment_gte_0_85": metrics["b_life_alignment"] >= 0.85,
        "reset_disagreement_lte_0_01": metrics["reset_disagreement"] <= 0.01,
        "swap_a_matches_b_eq_1": metrics["swap_a_matches_original_b"] == 1.0,
        "swap_b_matches_a_eq_1": metrics["swap_b_matches_original_a"] == 1.0,
        "primary_observations_identical": metrics[
            "primary_observation_hash_identity_rate"
        ] == 1.0,
        "a_post_common_gte_0_85": metrics["a_post_common_accuracy"] >= 0.85,
        "b_post_common_gte_0_85": metrics["b_post_common_accuracy"] >= 0.85,
        "post_disagreement_lte_0_20": metrics["post_common_disagreement"] <= 0.20,
        "a_common_improvement_gte_0_20": metrics["a_common_improvement"] >= 0.20,
        "b_common_improvement_gte_0_20": metrics["b_common_improvement"] >= 0.20,
        "life_probe_overlap_eq_0": metrics["life_probe_feature_overlap_rate"] == 0.0,
        "state_fixed_40": metrics["state_bytes"] == [40],
    }

    return {
        "metrics": metrics,
        "gate": {
            "checks": checks,
            "automated_passes": all(checks.values()),
            "capability_boundary_review_required": True,
        },
    }


def _git_revision(repo: Path) -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=repo,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def write_run_artifacts(
    *,
    output_dir: Path,
    results: list[IND001WorldResult],
    elapsed_seconds: float,
    repo: Path,
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = summarize(results)
    manifest = {
        "preregistration": PREREGISTRATION_VERSION,
        "generator_version": GENERATOR_VERSION,
        "code_revision": _git_revision(repo),
        "world_seed_formula": f"{WORLD_SEED_BASE} + seed_index",
        "seeds": FROZEN_SEEDS,
        "life_experiences": LIFE_EXPERIENCES,
        "primary_probes": PRIMARY_PROBES,
        "common_experiences": COMMON_EXPERIENCES,
        "post_probes": POST_PROBES,
        "elapsed_seconds": elapsed_seconds,
        "finished_at": datetime.now(timezone.utc).isoformat(),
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
        for result in results:
            handle.write(json.dumps(asdict(result), sort_keys=True) + "\n")
    return {"manifest": manifest, "summary": summary}
