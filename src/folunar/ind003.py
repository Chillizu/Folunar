"""IND-002 local-v2: paired pre/post-common probe contrast on the same grid."""
from __future__ import annotations

import hmac
import json
import math
import os
from pathlib import Path
import random
import sys
import time

from . import ind002, room002
from .pg006 import restore_s3

VERSION = "IND-002-local-v2"


def sources(repo: Path) -> dict[str, Path]:
    return {**{"v1_" + name: path for name, path in ind002.sources(repo).items()},
            "protocol": repo / "docs/experiments/IND-002-local-frozen-v2.md",
            "runner": Path(__file__),
            "reference": repo / "src/folunar/ind003_truth_reference.py",
            "old_independent_reference": repo / "src/folunar/ind002_truth_reference.py",
            "cli": repo / "experiments/ind003.py"}


def prepare(stage: str, target: Path, repo: Path, root: bytes | None = None) -> dict:
    key = os.urandom(32) if root is None else root
    seeds = ind002.assignments(key, stage)
    pins = {name: room002.file_hash(path) for name, path in sources(repo).items()}
    config = {"version": VERSION, "stage": stage, "secret": key.hex(),
              "root_commitment": room002.digest(key), "assignments": seeds,
              "seed_list_sha256": room002.digest(room002.encoded(seeds)),
              "source_hashes": pins, "worlds": ind002.STAGE_SIZE[stage],
              "python": sys.version.split()[0],
              "limits": {"life_per_core": 80, "primary_probes": 64,
                         "paired_common_probes": 64, "common_experiences": 40,
                         "persistent_state_bytes": 40, "external_effects": 0}}
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(room002.encoded(config) + b"\n")
    return {"manifest_sha256": room002.file_hash(target),
            "root_commitment": config["root_commitment"],
            "seed_list_sha256": config["seed_list_sha256"], "source_hashes": pins}


def load_manifest(path: Path, sha: str, stage: str, repo: Path) -> dict:
    if room002.file_hash(path) != sha:
        raise ValueError("v2 manifest differs from pre-run ledger")
    data = json.loads(path.read_bytes())
    if data["version"] != VERSION or data["stage"] != stage or data["worlds"] != ind002.STAGE_SIZE[stage]:
        raise ValueError("incorrect v2 stage")
    key = bytes.fromhex(data["secret"])
    if (room002.digest(key) != data["root_commitment"] or
            ind002.assignments(key, stage) != data["assignments"] or
            room002.digest(room002.encoded(data["assignments"])) != data["seed_list_sha256"]):
        raise ValueError("v2 world seed commitment changed")
    if data["source_hashes"] != {name: room002.file_hash(p) for name, p in sources(repo).items()}:
        raise ValueError("v2 source, prerequisite or runtime changed")
    if data["python"] != sys.version.split()[0] or data["limits"] != {
            "life_per_core": 80, "primary_probes": 64, "paired_common_probes": 64,
            "common_experiences": 40, "persistent_state_bytes": 40, "external_effects": 0}:
        raise ValueError("v2 resource limits changed")
    return data


def paired_score(world: dict) -> dict:
    score = ind002.compute(world)
    before = world["pre_common"]
    post = world["curves"]["40"]
    if len(before) != len(post) or len(before) != 64:
        raise AssertionError("unpaired readaptation denominator")
    score["a_pre_common"] = sum(row["a"] == row["label_common"] for row in before) / 64
    score["b_pre_common"] = sum(row["b"] == row["label_common"] for row in before) / 64
    score["a_improvement"] = score["a_post_common"] - score["a_pre_common"]
    score["b_improvement"] = score["b_post_common"] - score["b_pre_common"]
    score["paired_probe_identity"] = all(
        (pre["a_hash"], pre["b_hash"]) == (after["a_hash"], after["b_hash"])
        and pre["a_input"] == after["a_input"] and pre["b_input"] == after["b_input"]
        for rows in world["curves"].values()
        for pre, after in zip(before, rows, strict=True))
    return score


def run_world(seed_hex: str, index: int) -> dict:
    world = ind002.run_world(seed_hex, index)
    seed = int(seed_hex, 16)
    angle = random.Random(seed).random() * math.tau
    relations = (ind002.ind001.rotation(angle + math.pi/3),
                 ind002.ind001.rotation(angle - math.pi/3),
                 ind002.ind001.rotation(angle + math.pi))
    a, b = (restore_s3(bytes.fromhex(world["post_life"][role])) for role in ("A", "B"))
    # Read-only held-out quarter-grid probes: independent shell restore avoids
    # ever updating the original A/B lives before the 40 common experiences.
    world["pre_common"] = ind002.probe_rows(a, b, ind002.probes(seed, .25), relations)
    world["score"] = paired_score(world)
    return world


def summarize(worlds: list[dict]) -> dict:
    result = ind002.summarize(worlds)
    result["checks"]["paired_pre_post_common"] = all(
        len(w["pre_common"]) == 64 and w["score"]["paired_probe_identity"]
        for w in worlds)
    result["passes"] = all(result["checks"].values())
    return result


def run_study(manifest: dict, output: Path, manifest_hash: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("v2 study output exists; never rerun a spent root")
    output.mkdir(parents=True)
    start = time.perf_counter()
    worlds = [run_world(seed, index) for index, seed in enumerate(manifest["assignments"])]
    summary = summarize(worlds)
    record = {"version": VERSION, "stage": manifest["stage"],
              "manifest_sha256": manifest_hash, "worlds": worlds,
              "summary": summary, "elapsed_seconds": time.perf_counter() - start}
    (output / "study-record.json").write_bytes(room002.encoded(record) + b"\n")
    return {"record_sha256": room002.file_hash(output / "study-record.json"),
            "summary": summary, "elapsed_seconds": record["elapsed_seconds"]}
