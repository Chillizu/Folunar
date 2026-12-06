"""WHOLE-001 independent trace verifier: reconstructs hidden world and S3 state."""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import shutil
import struct
import sys

from folunar.pg003 import SharedInterferenceWorld

ROOT = Path(__file__).resolve().parents[1]
EMPTY = [0., 0., 0., 0.]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def packed(weights: list[float], count: int) -> str:
    return struct.pack("!4dQ", *weights, count).hex()


def score(weights: list[float], obs) -> float:
    c0, c1 = obs.context_cue
    x0, x1 = obs.features
    return c0 * (weights[0] * x0 + weights[1] * x1) + c1 * (weights[2] * x0 + weights[3] * x1)


def fallback(obs) -> int:
    data = f"{obs.sample_id}|{obs.context_token}|{obs.options[0]}|{obs.options[1]}|{obs.surface_token}"
    return hashlib.sha256(data.encode()).digest()[0] & 1


def expected_retrieval(episodes: list[dict], obs) -> list[dict]:
    matches = []
    for episode in episodes:
        if episode["context_token"] == obs.context_token:
            similarity = max(0., sum(a * b for a, b in zip(episode["features"], obs.features, strict=True)))
            if similarity > 0:
                matches.append({"id": episode["id"], "correct_index": episode["correct_index"],
                                "similarity": min(1., similarity)})
    return sorted(matches, key=lambda row: (-row["similarity"], row["id"]))[:3]


def expected_decision(weights: list[float], obs, retrieved: list[dict],
                      recent: deque[tuple[str, float]]) -> dict:
    plastic = score(weights, obs)
    weight_sum = sum(row["similarity"] for row in retrieved)
    vote = sum((2 * row["correct_index"] - 1) * row["similarity"] for row in retrieved)
    episodic = 0.35 * vote / weight_sum if weight_sum else 0.0
    working = 0.05 * sum(error for token, error in recent if token == obs.context_token)
    drive = plastic + episodic + working
    h = z = 0.0
    for step in range(1, 33):
        next_h = math.tanh(0.75 * h + 0.25 * drive)
        next_z = math.tanh(0.5 * z + 0.5 * drive + 0.1 * h)
        converged = step >= 2 and max(abs(next_h - h), abs(next_z - z)) < 0.005
        h, z = next_h, next_z
        if converged:
            break
    action = int(z >= 0) if z else ((1 if plastic >= 0 else 0) if plastic else fallback(obs))
    return {"action": obs.options[action], "action_index": action, "steps": step,
            "plastic_score": plastic, "episodic_score": episodic,
            "working_score": working, "retrieved_ids": [r["id"] for r in retrieved]}

def update(weights: list[float], obs, truth: int) -> None:
    c0, c1 = obs.context_cue
    x0, x1 = obs.features
    old_score = score(weights, obs)
    old_action = (1 if old_score >= 0 else 0) if old_score else fallback(obs)
    if old_action != truth:
        projection0 = c0 * weights[0] + c1 * weights[2]
        projection1 = c0 * weights[1] + c1 * weights[3]
        weights[0] -= .5 * c0 * projection0
        weights[1] -= .5 * c0 * projection1
        weights[2] -= .5 * c1 * projection0
        weights[3] -= .5 * c1 * projection1
    sign = 1. if truth == 1 else -1.
    weights[0] += sign * c0 * x0
    weights[1] += sign * c0 * x1
    weights[2] += sign * c1 * x0
    weights[3] += sign * c1 * x1


def replay(root: Path, expected_manifest_sha: str) -> dict:
    manifest_file = root / "manifest.json"
    if sha(manifest_file) != expected_manifest_sha:
        raise ValueError("manifest differs from reserved hash")
    manifest = json.loads(manifest_file.read_bytes())
    if sha(root / "source-bundle.zip") != manifest["bundle_sha256"]:
        raise ValueError("source bundle changed")
    for name, expected in manifest["source_hashes"].items():
        path = (ROOT / "src/folunar" / name.split("/", 1)[1]) if name.startswith("package/") else {
            "protocol": ROOT / "docs/experiments/WHOLE-001-local-v1.md",
            "runner": ROOT / "experiments/whole001.py",
            "reference": Path(__file__),
            "worker": ROOT / "src/folunar/whole001_candidate.py",
            "bridge": ROOT / "src/folunar/pty002_wire.py",
            "python_binary": Path(sys.executable).resolve(),
            "bwrap_binary": Path(shutil.which("bwrap") or "/nonexistent/bwrap").resolve(),
        }[name]
        if sha(path) != expected:
            raise ValueError(f"source changed: {name}")
    raw = root / "raw-events.jsonl"
    result = json.loads((root / "result.json").read_bytes())
    if result["raw_sha256"] != sha(raw) or result["manifest_sha256"] != expected_manifest_sha:
        raise ValueError("result does not identify these raw bytes and manifest")
    world = SharedInterferenceWorld(int(manifest["world_seed_hex"], 16))
    weights = EMPTY.copy()
    episodes: list[dict] = []
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    count = 0
    train_correct = 0
    probe_correct = {arm: 0 for arm in manifest["arms"]}
    records = [json.loads(line) for line in raw.read_text().splitlines()]
    if len(records) != 96 + 32 * 4 or len(manifest["arms"]) != 4:
        raise ValueError("incomplete trace")
    for index in range(96):
        row = records[index]
        if index == 48:
            recent.clear()  # process restart resets x but not owner-held E or phi
        session = 1 if index < 48 else 2
        obs = world.sample("A" if index % 2 == 0 else "B", "train")
        if row["event"] != "train" or row["index"] != index or row["session"] != session or row["observation"] != json.loads(json.dumps(asdict(obs))):
            raise ValueError(f"unreproducible training observation {index}")
        retrieval = expected_retrieval(episodes, obs)
        if row["retrieved"] != retrieval:
            raise ValueError(f"retrieval differs at {index}")
        decision = row["decision"]
        if any(decision[key] != value for key, value in expected_decision(weights, obs, retrieval, recent).items()):
            raise ValueError(f"worker action or recurrent computation differs at {index}")
        before = packed(weights, count)
        expected_working = 0 if index in (0, 48) else min(4, index if index < 48 else index - 48)
        if decision["phi"] != before or decision["working_state"] != expected_working or decision["retrieved_ids"] != [r["id"] for r in retrieval]:
            raise ValueError(f"worker input state differs at {index}")
        truth = world.correct_index(obs)
        if row["truth"] != truth or decision["action"] != obs.options[decision["action_index"]]:
            raise ValueError(f"hidden truth/action differs at {index}")
        train_correct += int(decision["action_index"] == truth)
        recent.append((obs.context_token, float(truth - decision["action_index"])))
        update(weights, obs, truth)
        count += 1
        after = packed(weights, count)
        feedback = row["feedback"]
        if feedback["phi_before"] != before or feedback["phi"] != after:
            raise ValueError(f"S3 update differs at {index}")
        episode = {"id": obs.sample_id, "context_token": obs.context_token,
                   "features": list(obs.features), "correct_index": truth}
        if row["episode"] != episode:
            raise ValueError(f"external episode differs at {index}")
        episodes.append(episode)
        episodes = episodes[-96:]
        if index in (47, 95):
            checkpoint = json.loads((root / f"state-session-{session}.json").read_bytes())
            if checkpoint != {"phi": after, "episodes": episodes, "session": session}:
                raise ValueError(f"owner checkpoint differs after session {session}")
            if sha(root / f"state-session-{session}.json") != result[f"session{session}_state_sha256"]:
                raise ValueError(f"checkpoint hash differs after session {session}")
    probes = [world.sample("A" if i % 2 == 0 else "B", "probe") for i in range(32)]
    for arm_index, arm in enumerate(manifest["arms"]):
        arm_phi = packed(weights, count) if arm in ("both", "phi_only") else packed(EMPTY, 0)
        arm_episodes = episodes if arm in ("both", "e_only") else []
        arm_weights = weights if arm in ("both", "phi_only") else EMPTY
        arm_recent: deque[tuple[str, float]] = deque(maxlen=4)
        for index, obs in enumerate(probes):
            row = records[96 + arm_index * 32 + index]
            if row["event"] != "probe" or row["arm"] != arm or row["index"] != index or row["observation"] != json.loads(json.dumps(asdict(obs))):
                raise ValueError(f"unreproducible probe {arm}:{index}")
            if row["retrieved"] != expected_retrieval(arm_episodes, obs):
                raise ValueError(f"probe retrieval differs {arm}:{index}")
            decision = row["decision"]
            if any(decision[key] != value for key, value in expected_decision(arm_weights, obs, row["retrieved"], arm_recent).items()):
                raise ValueError(f"worker probe action or recurrent computation differs {arm}:{index}")
            truth = world.correct_index(obs)
            if (row["truth"] != truth or decision["phi"] != arm_phi
                or row["clear"]["phi"] != arm_phi
                or decision["action"] != obs.options[decision["action_index"]]
                or decision["retrieved_ids"] != [r["id"] for r in row["retrieved"]]):
                raise ValueError(f"probe action/state differs {arm}:{index}")
            probe_correct[arm] += int(decision["action_index"] == truth)
    if (result["training_correct"] != train_correct
        or result["probe_correct"] != probe_correct
        or result["final_phi"] != packed(weights, count)
        or result["episode_count"] != len(episodes)
        or len(result["worker_stats"]) != 6
        or any(worker["exit_code"] != 0 or worker["cpu_seconds"] < 0 for worker in result["worker_stats"])):
        raise ValueError("result metrics/resources do not match raw replay")
    verdict = {"status": "independent raw replay passed", "train_rows": 96, "probe_rows": 128,
               "training_correct": train_correct, "probe_correct": probe_correct,
               "raw_sha256": sha(raw), "manifest_sha256": expected_manifest_sha,
               "result_sha256": sha(root / "result.json")}
    with (root / "replay.json").open("x", encoding="utf-8") as output:
        output.write(json.dumps(verdict, sort_keys=True) + "\n")
    return verdict


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(replay(args.root, args.manifest_sha256), sort_keys=True))


if __name__ == "__main__":
    main()
