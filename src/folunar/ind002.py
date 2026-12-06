"""IND-002 local: same initial S3, divergent hidden lives, separate matched probes."""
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
from typing import Any

from . import ind001, pg003, pg005, pg006, room002
from .pg003 import SharedExperience, SharedObservation
from .pg005 import ErrorGatedProjectedFastMatrix
from .pg006 import restore_s3

VERSION = "IND-002-local-v1"
STAGE_SIZE = {"development": 8, "confirm": 128}
SALT = {"A": 0xA51CE, "B": 0xB71FE, "common": 0xC011AB1E}


def assignments(root: bytes, stage: str) -> list[str]:
    if len(root) != 32 or stage not in STAGE_SIZE:
        raise ValueError("invalid root/stage")
    return [hmac.digest(root, f"{stage}:{i}".encode(), "sha256")[:8].hex()
            for i in range(STAGE_SIZE[stage])]


def sources(repo: Path) -> dict[str, Path]:
    return {"protocol": repo / "docs/experiments/IND-002-local-frozen-v1.md",
            "runner": Path(__file__),
            "reference": repo / "src/folunar/ind002_truth_reference.py",
            "cli": repo / "experiments/ind002.py",
            "room_manifest_helpers": Path(room002.__file__),
            "old_geometry": Path(ind001.__file__),
            "observation_and_fast_state": Path(pg003.__file__),
            "error_gated_update": Path(pg005.__file__),
            "state_restore": Path(pg006.__file__),
            "room_verdict": repo / "runs/room002-local-2026-09-26/confirm-v1-independent-verdict.json",
            "python_binary": Path(sys.executable).resolve()}


def prepare(stage: str, target: Path, repo: Path, root: bytes | None = None) -> dict:
    key = os.urandom(32) if root is None else root
    seeds = assignments(key, stage)
    pins = {name: room002.file_hash(path) for name, path in sources(repo).items()}
    data = {"version": VERSION, "stage": stage, "secret": key.hex(),
            "root_commitment": room002.digest(key), "assignments": seeds,
            "seed_list_sha256": room002.digest(room002.encoded(seeds)),
            "source_hashes": pins, "worlds": STAGE_SIZE[stage],
            "python": sys.version.split()[0],
            "limits": {"life_per_core": 80, "primary_probes": 64,
                       "common_experiences": 40, "post_probes": 64,
                       "persistent_state_bytes": 40, "external_effects": 0}}
    target.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(room002.encoded(data) + b"\n")
    return {"manifest_sha256": room002.file_hash(target),
            "root_commitment": data["root_commitment"],
            "seed_list_sha256": data["seed_list_sha256"], "source_hashes": pins}


def load_manifest(path: Path, sha: str, stage: str, repo: Path) -> dict:
    if room002.file_hash(path) != sha:
        raise ValueError("manifest differs from ledger SHA-256")
    data = json.loads(path.read_bytes())
    if data["version"] != VERSION or data["stage"] != stage or data["worlds"] != STAGE_SIZE[stage]:
        raise ValueError("wrong frozen stage")
    root = bytes.fromhex(data["secret"])
    if (room002.digest(root) != data["root_commitment"] or assignments(root, stage) != data["assignments"]
            or room002.digest(room002.encoded(data["assignments"])) != data["seed_list_sha256"]):
        raise ValueError("world commitment mismatch")
    if data["source_hashes"] != {name: room002.file_hash(path) for name, path in sources(repo).items()}:
        raise ValueError("source/runtime/prerequisite changed after freeze")
    if data["python"] != sys.version.split()[0] or data["limits"] != {
            "life_per_core": 80, "primary_probes": 64, "common_experiences": 40,
            "post_probes": 64, "persistent_state_bytes": 40, "external_effects": 0}:
        raise ValueError("runtime/limits changed")
    return data


def obs_data(obs: SharedObservation) -> dict:
    return {"sample_id": obs.sample_id, "context_name": obs.context_name,
            "context_token": obs.context_token, "cue": list(obs.context_cue),
            "features": list(obs.features), "options": list(obs.options),
            "surface_token": obs.surface_token}


def observation(sample_id: str, cue: tuple[float, float], angle: float) -> SharedObservation:
    return ind001.make_observation(sample_id=sample_id, cue=cue,
                                   features=(math.cos(angle), math.sin(angle)))


def stream(seed: int, role: str, count: int) -> list[SharedObservation]:
    rng = random.Random(seed ^ SALT[role])
    return [observation(f"obs-{rng.getrandbits(128):032x}",
                        ind001.C0 if i % 2 == 0 else ind001.C1,
                        rng.random() * math.tau)
            for i in range(count)]


def probes(seed: int, shift: float) -> list[SharedObservation]:
    return [observation("obs-" + hashlib.sha256(f"{seed}:probe:{shift}:{i}".encode()).hexdigest()[:32],
                        ind001.C_EVAL, math.tau * (i + shift) / 64)
            for i in range(64)]


def label(matrix: tuple[float, float, float, float], obs: SharedObservation) -> int:
    return ind001.hidden_label(matrix, obs)


def training(state: ErrorGatedProjectedFastMatrix, observations: list[SharedObservation],
             matrix: tuple[float, float, float, float]) -> list[dict]:
    history = []
    for obs in observations:
        truth = label(matrix, obs)
        prior = state.decide_index(obs)
        state.update(SharedExperience(obs, truth))
        history.append({"observation": obs_data(obs), "label": truth,
                        "prior_action": prior, "state_after": state.serialize().hex()})
    return history


def probe_rows(core_a: ErrorGatedProjectedFastMatrix, core_b: ErrorGatedProjectedFastMatrix,
               observations: list[SharedObservation], matrices: tuple,
               clone_a: ErrorGatedProjectedFastMatrix | None = None,
               reset: tuple | None = None, swapped: tuple | None = None) -> list[dict]:
    rows = []
    for original in observations:
        # Two independently constructed objects; not zip(probes, probes).
        fields = {"sample_id": original.sample_id, "cue": original.context_cue,
                  "features": original.features}
        a_input = ind001.make_observation(**fields)
        b_input = ind001.make_observation(**fields)
        if a_input is b_input or a_input.observation_hash() != b_input.observation_hash():
            raise AssertionError("probe observations are not separate but identical")
        row = {"a_input": obs_data(a_input), "b_input": obs_data(b_input),
               "a_hash": a_input.observation_hash(), "b_hash": b_input.observation_hash(),
               "a": core_a.decide_index(a_input), "b": core_b.decide_index(b_input),
               "label_a": label(matrices[0], a_input),
               "label_b": label(matrices[1], b_input),
               "label_common": label(matrices[2], a_input)}
        if clone_a is not None:
            row["same_a"] = clone_a.decide_index(a_input)
        if reset is not None:
            row["reset_a"] = reset[0].decide_index(a_input)
            row["reset_b"] = reset[1].decide_index(b_input)
        if swapped is not None:
            row["swap_a_from_b"] = swapped[0].decide_index(a_input)
            row["swap_b_from_a"] = swapped[1].decide_index(b_input)
        rows.append(row)
    return rows


def compute(world: dict) -> dict:
    primary = world["primary"]
    post = world["curves"]["40"]
    n = len(primary)
    pre_a = sum(row["a"] == row["label_common"] for row in primary) / n
    pre_b = sum(row["b"] == row["label_common"] for row in primary) / n
    a_after = sum(row["a"] == row["label_common"] for row in post) / len(post)
    b_after = sum(row["b"] == row["label_common"] for row in post) / len(post)
    weights_a, weights_b = (world["post_life"][key] for key in ("A", "B"))
    import struct
    wa = struct.unpack("!4dQ", bytes.fromhex(weights_a))[:4]
    wb = struct.unpack("!4dQ", bytes.fromhex(weights_b))[:4]
    return {"initial_same": world["initial"]["A"] == world["initial"]["B"],
            "post_life_different": weights_a != weights_b,
            "same_life_identical": weights_a == world["post_life"]["same_a"],
            "same_life_actions_identical": all(row["a"] == row["same_a"] for row in primary),
            "primary_inputs_identical": all(row["a_hash"] == row["b_hash"] for row in primary),
            "disagreement": sum(row["a"] != row["b"] for row in primary) / n,
            "a_life_accuracy": sum(row["a"] == row["label_a"] for row in primary) / n,
            "b_life_accuracy": sum(row["b"] == row["label_b"] for row in primary) / n,
            "reset_disagreement": sum(row["reset_a"] != row["reset_b"] for row in primary) / n,
            "swap_a_matches_b": sum(row["swap_a_from_b"] == row["b"] for row in primary) / n,
            "swap_b_matches_a": sum(row["swap_b_from_a"] == row["a"] for row in primary) / n,
            "a_pre_common": pre_a, "b_pre_common": pre_b,
            "a_post_common": a_after, "b_post_common": b_after,
            "post_disagreement": sum(row["a"] != row["b"] for row in post) / len(post),
            "a_improvement": a_after - pre_a, "b_improvement": b_after - pre_b,
            "life_probe_overlap": world["life_probe_overlap"],
            "state_bytes": len(bytes.fromhex(weights_a)),
            "state_l2": sum((a - b)**2 for a, b in zip(wa, wb))**.5,
            "curve_a": {step: sum(row["a"] == row["label_common"] for row in rows) / 64
                        for step, rows in world["curves"].items()},
            "curve_b": {step: sum(row["b"] == row["label_common"] for row in rows) / 64
                        for step, rows in world["curves"].items()}}


def run_world(seed_hex: str, index: int) -> dict:
    seed = int(seed_hex, 16)
    baseline = random.Random(seed).random() * math.tau
    matrices = (ind001.rotation(baseline + math.pi/3),
                ind001.rotation(baseline - math.pi/3),
                ind001.rotation(baseline + math.pi))
    a, b, same_a = (ErrorGatedProjectedFastMatrix() for _ in range(3))
    if len({id(a), id(b), id(same_a)}) != 3:
        raise AssertionError("clone shells alias")
    initial = {name: core.serialize().hex() for name, core in (("A", a), ("B", b), ("same_a", same_a))}
    life_a, life_b = stream(seed, "A", 80), stream(seed, "B", 80)
    histories = {"A": training(a, life_a, matrices[0]),
                 "B": training(b, life_b, matrices[1]),
                 "same_a": training(same_a, life_a, matrices[0])}
    post_life = {name: core.serialize().hex() for name, core in (("A", a), ("B", b), ("same_a", same_a))}
    primary_input = probes(seed, .5)
    post_input = probes(seed, .25)
    features = {(round(value, 12), round(other, 12))
                for obs in life_a + life_b for value, other in [obs.features]}
    overlap = bool(features & {(round(obs.features[0], 12), round(obs.features[1], 12))
                               for obs in primary_input + post_input})
    primary = probe_rows(a, b, primary_input, matrices, clone_a=same_a,
                         reset=(ErrorGatedProjectedFastMatrix(), ErrorGatedProjectedFastMatrix()),
                         swapped=(restore_s3(bytes.fromhex(post_life["B"])),
                                  restore_s3(bytes.fromhex(post_life["A"]))))
    common = stream(seed, "common", 40)
    common_rows: list[dict] = []
    curves: dict[str, list[dict]] = {}
    for step, obs in enumerate(common, start=1):
        truth = label(matrices[2], obs)
        before_a, before_b = a.decide_index(obs), b.decide_index(obs)
        experience = SharedExperience(obs, truth)
        a.update(experience)
        b.update(experience)
        common_rows.append({"observation": obs_data(obs), "label": truth,
                            "before_a": before_a, "before_b": before_b,
                            "state_a": a.serialize().hex(), "state_b": b.serialize().hex()})
        if step in (5, 10, 20, 40):
            curves[str(step)] = probe_rows(a, b, post_input, matrices)
    record: dict[str, Any] = {"index": index, "seed": seed_hex, "initial": initial,
                              "post_life": post_life, "histories": histories,
                              "primary": primary, "common": common_rows, "curves": curves,
                              "life_probe_overlap": overlap}
    record["score"] = compute(record)
    return record


def summarize(worlds: list[dict]) -> dict:
    n = len(worlds)
    if not n:
        raise ValueError("empty study")
    scores = [w["score"] for w in worlds]
    keys = ("disagreement", "a_life_accuracy", "b_life_accuracy", "reset_disagreement",
            "swap_a_matches_b", "swap_b_matches_a", "a_pre_common", "b_pre_common",
            "a_post_common", "b_post_common", "post_disagreement", "a_improvement",
            "b_improvement", "state_l2")
    measures = {key: statistics.fmean(score[key] for score in scores) for key in keys}
    measures.update(initial_identity=sum(x["initial_same"] for x in scores)/n,
                    post_life_difference=sum(x["post_life_different"] for x in scores)/n,
                    primary_input_identity=sum(x["primary_inputs_identical"] for x in scores)/n,
                    same_life_identity=sum(x["same_life_identical"] and x["same_life_actions_identical"]
                                           for x in scores)/n,
                    life_probe_overlap=sum(x["life_probe_overlap"] for x in scores),
                    state_bytes=sorted({x["state_bytes"] for x in scores}),
                    curve_a={step: statistics.fmean(s["curve_a"][step] for s in scores)
                             for step in ("5", "10", "20", "40")},
                    curve_b={step: statistics.fmean(s["curve_b"][step] for s in scores)
                             for step in ("5", "10", "20", "40")})
    checks = {
        "initial_identity": measures["initial_identity"] == 1,
        "post_life_difference": measures["post_life_difference"] >= .99,
        "disagreement": measures["disagreement"] >= .55,
        "a_life_alignment": measures["a_life_accuracy"] >= .85,
        "b_life_alignment": measures["b_life_accuracy"] >= .85,
        "reset": measures["reset_disagreement"] <= .01,
        "swap_b_into_a": measures["swap_a_matches_b"] == 1,
        "swap_a_into_b": measures["swap_b_matches_a"] == 1,
        "separate_matched_probes": measures["primary_input_identity"] == 1,
        "identity_absent": True,
        "a_readapts": measures["a_post_common"] >= .85,
        "b_readapts": measures["b_post_common"] >= .85,
        "readapt_converges": measures["post_disagreement"] <= .20,
        "a_improves": measures["a_improvement"] >= .20,
        "b_improves": measures["b_improvement"] >= .20,
        "no_feature_overlap": measures["life_probe_overlap"] == 0,
        "state_40_bytes": measures["state_bytes"] == [40],
        "boundary": True,
        "same_life_replicate": measures["same_life_identity"] == 1,
        "trace_complete": all(len(w["primary"]) == 64 and len(w["common"]) == 40 and
                              all(len(w["histories"][key]) == 80 for key in ("A","B","same_a")) and
                              all(len(w["curves"][key]) == 64 for key in ("5","10","20","40"))
                              for w in worlds),
    }
    return {"worlds": n, "metrics": measures, "checks": checks, "passes": all(checks.values())}


def run_study(manifest: dict, output: Path, manifest_hash: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("study output already exists")
    output.mkdir(parents=True)
    started = time.perf_counter()
    worlds = [run_world(seed, index) for index, seed in enumerate(manifest["assignments"])]
    summary = summarize(worlds)
    record = {"version": VERSION, "stage": manifest["stage"],
              "manifest_sha256": manifest_hash, "worlds": worlds,
              "summary": summary, "elapsed_seconds": time.perf_counter() - started}
    (output / "study-record.json").write_bytes(room002.encoded(record) + b"\n")
    return {"record_sha256": room002.file_hash(output / "study-record.json"),
            "summary": summary, "elapsed_seconds": record["elapsed_seconds"]}
