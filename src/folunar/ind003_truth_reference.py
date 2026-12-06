"""Independent v2 readback: reuse the independent v1 S3 truth engine, not evaluator."""
from __future__ import annotations

import hashlib
import hmac
import json
import math
from pathlib import Path
import random

from . import ind002_truth_reference as truth


def reproduce(index: int, seed_hex: str) -> dict:
    world = truth.reproduce(index, seed_hex)
    seed = int(seed_hex, 16)
    alpha = random.Random(seed).random() * math.tau
    relations = (truth.matrix(alpha + math.pi/3),
                 truth.matrix(alpha - math.pi/3), truth.matrix(alpha + math.pi))
    a = truth.Model(world["post_life"]["A"])
    b = truth.Model(world["post_life"]["B"])
    before = truth.probe_rows(a, b, truth.probes(seed, .25), relations)
    world["pre_common"] = before
    score = truth.score(world)
    score["a_pre_common"] = sum(row["a"] == row["label_common"] for row in before) / 64
    score["b_pre_common"] = sum(row["b"] == row["label_common"] for row in before) / 64
    score["a_improvement"] = score["a_post_common"] - score["a_pre_common"]
    score["b_improvement"] = score["b_post_common"] - score["b_pre_common"]
    score["paired_probe_identity"] = all(
        (prior["a_hash"], prior["b_hash"]) == (later["a_hash"], later["b_hash"])
        and prior["a_input"] == later["a_input"] and prior["b_input"] == later["b_input"]
        for rows in world["curves"].values()
        for prior, later in zip(before, rows, strict=True))
    world["score"] = score
    return world


def summarize(worlds: list[dict]) -> dict:
    summary = truth.summarize(worlds)
    summary["checks"]["paired_pre_post_common"] = all(
        len(world["pre_common"]) == 64 and world["score"]["paired_probe_identity"]
        for world in worlds)
    summary["passes"] = all(summary["checks"].values())
    return summary


def replay(manifest: Path, manifest_sha: str, output: Path) -> dict:
    assert truth.file_hash(manifest) == manifest_sha, "v2 manifest differs from ledger"
    plan = json.loads(manifest.read_bytes())
    assert plan["version"] == "IND-002-local-v2"
    root = bytes.fromhex(plan["secret"])
    assert len(root) == 32 and hashlib.sha256(root).hexdigest() == plan["root_commitment"]
    assert plan["worlds"] == (8 if plan["stage"] == "development" else 128)
    assert plan["assignments"] == [hmac.digest(root, f"{plan['stage']}:{i}".encode(), "sha256")[:8].hex()
                                    for i in range(plan["worlds"])]
    assert hashlib.sha256(json.dumps(plan["assignments"], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest() == plan["seed_list_sha256"]
    source = output / "study-record.json"
    recorded = json.loads(source.read_bytes())
    assert recorded["version"] == plan["version"] and recorded["stage"] == plan["stage"]
    assert recorded["manifest_sha256"] == manifest_sha and len(recorded["worlds"]) == plan["worlds"]
    worlds = []
    for index, seed in enumerate(plan["assignments"]):
        expected = reproduce(index, seed)
        if expected != recorded["worlds"][index]:
            raise AssertionError(f"world {index} independently paired S3 replay mismatch")
        worlds.append(expected)
    summary = summarize(worlds)
    assert summary == recorded["summary"], "paired metric or frozen thresholds differ"
    return {"version": plan["version"], "stage": plan["stage"],
            "manifest_sha256": manifest_sha, "record_sha256": truth.file_hash(source),
            "worlds": len(worlds), "paired_primary_probes": len(worlds)*64,
            "paired_common_probes_per_phase": len(worlds)*64, "summary": summary}
