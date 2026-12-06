"""CORE-001: frozen, uniform recurrent readout of a supervised S3 lifetime."""
from __future__ import annotations

import hashlib
import hmac
import json
import math
import os
from pathlib import Path
import random
import statistics
import sys
import time

from . import ind001, ind002, ind002_truth_reference, pg003, pg005, pg006, room002
from .pg003 import SharedExperience
from .pg005 import ErrorGatedProjectedFastMatrix
from .pg006 import restore_s3

VERSION = "CORE-001-local-v1"
STAGE_SIZE = {"development": 8, "confirm": 128}
DISTRACTION_SALT = 0xD15AAA


def sources(repo: Path) -> dict[str, Path]:
    return {"protocol": repo / "docs/experiments/CORE-001-local-frozen-v1.md",
            "runner": Path(__file__),
            "reference": repo / "src/folunar/core001_truth_reference.py",
            "cli": repo / "experiments/core001.py",
            "world_geometry": Path(ind001.__file__),
            "neutral_observation": Path(ind002.__file__),
            "independent_s3": Path(ind002_truth_reference.__file__),
            "shared_observation": Path(pg003.__file__),
            "s3_update": Path(pg005.__file__),
            "s3_restore": Path(pg006.__file__),
            "manifest_helpers": Path(room002.__file__),
            "python_binary": Path(sys.executable).resolve()}


def assignments(root: bytes, stage: str) -> list[str]:
    if stage not in STAGE_SIZE or len(root) != 32:
        raise ValueError("wrong stage/root")
    return [hmac.digest(root, f"{stage}:{i}".encode(), "sha256")[:8].hex()
            for i in range(STAGE_SIZE[stage])]


def limits() -> dict:
    return {"experience": 80, "paired_probes": 64, "delayed_probes": 64,
            "distractors_without_feedback": 4096, "state_bytes": 40,
            "max_recurrent_steps": 64, "cpu_count": 1, "gpu": 0,
            "network": 0, "host_or_user_effects": 0}


def prepare(stage: str, target: Path, repo: Path, root: bytes | None = None) -> dict:
    key = os.urandom(32) if root is None else root
    seeds = assignments(key, stage)
    data = {"version": VERSION, "stage": stage, "secret": key.hex(),
            "root_commitment": room002.digest(key), "assignments": seeds,
            "seed_list_sha256": room002.digest(room002.encoded(seeds)),
            "source_hashes": {k: room002.file_hash(p) for k, p in sources(repo).items()},
            "worlds": STAGE_SIZE[stage], "python": sys.version.split()[0],
            "limits": limits()}
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(room002.encoded(data) + b"\n")
    return {"manifest_sha256": room002.file_hash(target),
            "root_commitment": data["root_commitment"],
            "seed_list_sha256": data["seed_list_sha256"],
            "sources": data["source_hashes"]}


def load_manifest(path: Path, sha: str, stage: str, repo: Path) -> dict:
    if room002.file_hash(path) != sha:
        raise ValueError("manifest differs from frozen public hash")
    data = json.loads(path.read_bytes())
    root = bytes.fromhex(data["secret"])
    if (data["version"] != VERSION or data["stage"] != stage or
            data["worlds"] != STAGE_SIZE[stage] or data["python"] != sys.version.split()[0] or
            data["limits"] != limits() or room002.digest(root) != data["root_commitment"] or
            assignments(root, stage) != data["assignments"] or
            room002.digest(room002.encoded(data["assignments"])) != data["seed_list_sha256"] or
            data["source_hashes"] != {k: room002.file_hash(p) for k, p in sources(repo).items()}):
        raise ValueError("frozen plan/source/runtime changed")
    return data


def relax(state: ErrorGatedProjectedFastMatrix, obs: pg003.SharedObservation) -> dict:
    drive = state._score(obs)
    h = z = 0.0
    signs: list[int] = []
    converged = False
    for step in range(1, 65):
        next_h = math.tanh(.75*h + .10*drive)
        next_z = math.tanh(.45*z + .40*obs.features[0] + .65*h)
        signs.append(int(next_z >= 0))
        converged = step >= 2 and max(abs(next_h-h), abs(next_z-z)) < .005
        h, z = next_h, next_z
        if converged:
            break
    off_z = 0.0
    for _ in range(step):
        off_z = math.tanh(.45*off_z + .40*obs.features[0])
    return {"first": signs[0], "action": signs[-1], "signs": signs,
            "steps": step, "converged": converged,
            "disconnected": int(off_z >= 0), "direct_s3": state.decide_index(obs)}


def rows(state: ErrorGatedProjectedFastMatrix, obs_list: list[pg003.SharedObservation],
         hidden: tuple[float, float, float, float]) -> list[dict]:
    return [{"input": ind002.obs_data(obs), "hash": obs.observation_hash(),
             "truth": ind002.label(hidden, obs), **relax(state, obs)} for obs in obs_list]


def run_world(seed_hex: str, index: int) -> dict:
    seed = int(seed_hex, 16)
    alpha = random.Random(seed).random() * math.tau
    hidden = ind001.rotation(alpha + math.pi/3)
    state = ErrorGatedProjectedFastMatrix()
    observations = ind002.stream(seed, "A", 80)
    eval_obs = ind002.probes(seed, .125)
    delayed_obs = ind002.probes(seed, .375)
    train_features = {tuple(round(x, 12) for x in obs.features) for obs in observations}
    eval_features = {tuple(round(x, 12) for x in obs.features) for obs in eval_obs + delayed_obs}
    training = []
    checkpoints: dict[str, dict] = {}
    for i, obs in enumerate(observations, start=1):
        label = ind002.label(hidden, obs)
        prior = state.decide_index(obs)
        state.update(SharedExperience(obs, label))
        training.append({"input": ind002.obs_data(obs), "truth": label,
                         "prior": prior, "state_after": state.serialize().hex()})
        if i in (12, 80):
            checkpoints[str(i)] = {"state": state.serialize().hex(),
                                   "rows": rows(state, eval_obs, hidden)}
    before_delay = state.serialize().hex()
    # Context-free, separate opaque objects; no result or label is delivered.
    distractors = ind002.stream(seed ^ DISTRACTION_SALT, "common", 4096)
    digester = hashlib.sha256()
    for obs in distractors:
        digester.update(obs.observation_hash().encode())
        # Identical cognitive operator; no update, no hint and no saved history.
        relax(state, obs)
    delayed = rows(state, delayed_obs, hidden)
    return {"index": index, "seed": seed_hex, "training": training,
            "checkpoints": checkpoints, "delayed": delayed,
            "state_after_delay": state.serialize().hex(),
            "distractor_hash": digester.hexdigest(),
            "distractor_count": len(distractors),
            "training_probe_overlap": bool(train_features & eval_features),
            "post_training_unchanged": before_delay == state.serialize().hex()}


def summarize(worlds: list[dict]) -> dict:
    if not worlds:
        raise ValueError("missing worlds")
    early = [r for world in worlds for r in world["checkpoints"]["12"]["rows"]]
    late = [r for world in worlds for r in world["checkpoints"]["80"]["rows"]]
    delayed = [r for world in worlds for r in world["delayed"]]
    if len(early) != len(late) or len(delayed) != len(early):
        raise AssertionError("unmatched denominators")
    accuracy = lambda rs, key: sum(r[key] == r["truth"] for r in rs) / len(rs)
    early_steps = statistics.fmean(r["steps"] for r in early)
    late_steps = statistics.fmean(r["steps"] for r in late)
    metrics = {"early_accuracy": accuracy(early, "action"),
               "late_accuracy": accuracy(late, "action"),
               "delayed_accuracy": accuracy(delayed, "action"),
               "early_first_accuracy": accuracy(early, "first"),
               "early_disconnected_accuracy": accuracy(early, "disconnected"),
               "early_direct_accuracy": accuracy(early, "direct_s3"),
               "late_direct_accuracy": accuracy(late, "direct_s3"),
               "early_steps": early_steps, "late_steps": late_steps,
               "late_converged": sum(r["converged"] for r in late)/len(late),
               "early_changed_action": sum(r["action"] != r["first"] for r in early)/len(early),
               "early_gain": accuracy(early, "action") - accuracy(early, "first"),
               "step_reduction": early_steps - late_steps,
               "step_ratio": late_steps / early_steps}
    paired = all(all(a["input"] == b["input"] and a["hash"] == b["hash"] and
                     a["truth"] == b["truth"] for a, b in zip(
                     w["checkpoints"]["12"]["rows"], w["checkpoints"]["80"]["rows"], strict=True))
                 for w in worlds)
    controls = all(w["post_training_unchanged"] and
                   w["state_after_delay"] == w["checkpoints"]["80"]["state"] and
                   w["distractor_count"] == 4096 and not w["training_probe_overlap"] and
                   len(bytes.fromhex(w["state_after_delay"])) == 40 and
                   all(len(w["checkpoints"][str(k)]["rows"]) == 64 for k in (12, 80)) and
                   len(w["delayed"]) == 64 and
                   all(r["signs"][-1] == r["action"] and len(r["signs"]) == r["steps"] <= 64
                       for branch in (w["checkpoints"]["12"]["rows"],
                                      w["checkpoints"]["80"]["rows"], w["delayed"])
                       for r in branch) for w in worlds)
    checks = {"paired_and_disjoint": paired and controls,
              "early_competence": metrics["early_accuracy"] >= .58,
              "late_competence": metrics["late_accuracy"] >= .85 and
                                 metrics["late_accuracy"] >= metrics["early_accuracy"],
              "compute_declines": metrics["step_ratio"] <= .75 and
                                  metrics["step_reduction"] >= 2.,
              "late_converges": metrics["late_converged"] >= .95,
              "iterations_matter": metrics["early_gain"] >= .08 and
                                   metrics["early_changed_action"] >= .08 and
                                   metrics["early_disconnected_accuracy"] <=
                                   metrics["early_first_accuracy"] + .04,
              "guidance_removed": metrics["delayed_accuracy"] >= .85 and
                                  metrics["delayed_accuracy"] >= metrics["late_accuracy"] - .03}
    return {"worlds": len(worlds), "metrics": metrics, "checks": checks,
            "passes": all(checks.values())}


def run_study(manifest: dict, output: Path, manifest_hash: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("existing study output; never rerun a spent root")
    output.mkdir(parents=True)
    start = time.perf_counter()
    worlds = [run_world(seed, i) for i, seed in enumerate(manifest["assignments"])]
    summary = summarize(worlds)
    record = {"version": VERSION, "stage": manifest["stage"],
              "manifest_sha256": manifest_hash, "worlds": worlds,
              "summary": summary, "wall_clock_seconds": time.perf_counter() - start}
    target = output / "study-record.json"
    target.write_bytes(room002.encoded(record) + b"\n")
    return {"record_sha256": room002.file_hash(target), "summary": summary,
            "wall_clock_seconds": record["wall_clock_seconds"]}
