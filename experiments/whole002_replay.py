"""WHOLE-002 independent world/decision/update replay; never invokes candidate worker."""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import shutil
import sys

from folunar.pg003 import SharedInterferenceWorld
import whole001_replay as reference

ROOT = Path(__file__).resolve().parents[1]
ARMS = ("pre", "after_delay", "after_B", "e_only", "phi_only", "none")
EMPTY = [0., 0., 0., 0.]


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned_sources() -> dict[str, Path]:
    old = {
        "protocol": ROOT / "docs/experiments/WHOLE-001-local-v1.md",
        "runner": ROOT / "experiments/whole001.py",
        "reference": ROOT / "experiments/whole001_replay.py",
        "worker": ROOT / "src/folunar/whole001_candidate.py",
        "bridge": ROOT / "src/folunar/pty002_wire.py",
        "python_binary": Path(sys.executable).resolve(),
        "bwrap_binary": Path(shutil.which("bwrap") or "/nonexistent/bwrap").resolve(),
        "prior_replay": ROOT / "experiments/whole001_replay.py",
        "joint_protocol": ROOT / "docs/experiments/WHOLE-002-joint-100k-v1.md",
        "joint_runner": ROOT / "experiments/whole002.py",
        "joint_replay": Path(__file__).resolve(),
    }
    for source in sorted((ROOT / "src/folunar").glob("*.py")):
        old[f"package/{source.name}"] = source
    return old


def next_row(lines, world_name: str, event: str, **fields) -> dict:
    row = json.loads(next(lines))
    if row.get("world") != world_name or row.get("event") != event:
        raise ValueError(f"trace discontinuity: {world_name}:{event}")
    if any(row.get(key) != value for key, value in fields.items()):
        raise ValueError(f"wrong trace stage or index: {world_name}:{event}:{fields}")
    return row


def expected_episode(obs, truth: int) -> dict:
    return {"id": obs.sample_id, "context_token": obs.context_token,
            "features": list(obs.features), "correct_index": truth}


def check_decision(row: dict, obs, retrieval: list[dict], weights: list[float],
                   count: int, recent: deque[tuple[str, float]]) -> int:
    decision = row["decision"]
    expected = reference.expected_decision(weights, obs, retrieval, recent)
    if (row["observation"] != asdict(obs) or row["retrieved"] != retrieval
        or any(decision.get(key) != value for key, value in expected.items())
        or decision["retrieved_ids"] != [entry["id"] for entry in retrieval]
        or decision["phi"] != reference.packed(weights, count)
        or decision["working_state"] != len(recent)):
        raise ValueError("observation, retrieval, recurrent action or checkpoint differs")
    truth = row["truth"]
    if type(truth) is not int or truth not in (0, 1):
        raise ValueError("hidden truth is not a binary label")
    return truth


def world_replay(root: Path, world: SharedInterferenceWorld, rows, observed: dict, limits: dict) -> dict:
    weights, count, episodes = EMPTY.copy(), 0, []
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    train_correct = {"A": 0, "B": 0}
    delay_correct = {"A": 0, "B": 0}
    accuracy = {arm: {"A": 0, "B": 0} for arm in ARMS}
    hashes = []
    name = root.name

    def checkpoint(session: int) -> None:
        phi = reference.packed(weights, count)
        target = root / f"state-session-{session}.json"
        if json.loads(target.read_bytes()) != {"phi": phi, "episodes": episodes, "session": session}:
            raise ValueError("owner checkpoint not reconstructible")
        hashes.append(digest(target))

    def train(context: str, length: int) -> None:
        nonlocal count
        recent.clear()
        for index in range(length):
            obs = world.sample(context, "train-" + context)
            row = next_row(rows, name, "train", context=context, index=index)
            retrieval = reference.expected_retrieval(episodes, obs)
            truth = check_decision(row, obs, retrieval, weights, count, recent)
            if truth != world.correct_index(obs):
                raise ValueError("hidden training truth mismatch")
            action = row["decision"]["action_index"]
            train_correct[context] += int(action == truth)
            recent.append((obs.context_token, float(truth - action)))
            before = reference.packed(weights, count)
            reference.update(weights, obs, truth)
            count += 1
            if (row["feedback"]["phi_before"] != before
                or row["feedback"]["phi"] != reference.packed(weights, count)):
                raise ValueError("independent S3 update mismatch")
            episode = expected_episode(obs, truth)
            if row["episode"] != episode:
                raise ValueError("recorded episode was not earned from this feedback")
            episodes.append(episode)
            episodes[:] = episodes[-96:]

    def probe(arm: str, inputs: list, use_phi: bool, use_e: bool) -> None:
        arm_weights, arm_count = (weights, count) if use_phi else (EMPTY, 0)
        arm_episodes = episodes if use_e else []
        for index, obs in enumerate(inputs):
            row = next_row(rows, name, "probe", arm=arm, index=index)
            retrieval = reference.expected_retrieval(arm_episodes, obs)
            truth = check_decision(row, obs, retrieval, arm_weights, arm_count, deque(maxlen=4))
            if (truth != world.correct_index(obs)
                or row["clear"]["phi"] != reference.packed(arm_weights, arm_count)
                or row["clear"]["working_state"] != 0):
                raise ValueError("hidden probe truth or feedback-free state mismatch")
            accuracy[arm][obs.context_name] += int(row["decision"]["action_index"] == truth)

    train("A", 48)
    checkpoint(1)
    probes = [world.sample("A", "probe") for _ in range(64)] + [world.sample("B", "probe") for _ in range(64)]
    probe("pre", probes[:64], True, True)
    for session in (2, 3):
        for index in range((session - 2) * 50_000, (session - 1) * 50_000):
            context = "A" if index % 2 == 0 else "B"
            obs = world.sample(context, "delay")
            row = next_row(rows, name, "delay", index=index)
            retrieval = reference.expected_retrieval(episodes, obs)
            expected = reference.expected_decision(weights, obs, retrieval, deque(maxlen=4))
            truth = world.correct_index(obs)
            if (row != {"world": name, "event": "delay", "index": index,
                        "observation_hash": obs.observation_hash(),
                        "action_index": expected["action_index"], "steps": expected["steps"],
                        "phi": reference.packed(weights, count), "truth": truth}):
                raise ValueError(f"100k-step active action trace mismatches at {index}")
            delay_correct[context] += int(expected["action_index"] == truth)
        checkpoint(session)
    probe("after_delay", probes, True, True)
    train("B", 5)
    checkpoint(4)
    probe("after_B", probes, True, True)
    probe("e_only", probes, False, True)
    probe("phi_only", probes, True, False)
    probe("none", probes, False, False)
    thresholds = limits
    checks = {"pre_A_min": accuracy["pre"]["A"] >= thresholds["pre_A_min"],
              "delayed_A_min": accuracy["after_delay"]["A"] >= thresholds["delayed_A_min"],
              "post_B_min": accuracy["after_B"]["B"] >= thresholds["post_B_min"],
              "B_improvement_min": accuracy["after_B"]["B"] - accuracy["after_delay"]["B"] >= thresholds["B_improvement_min"],
              "old_A_loss_max": accuracy["after_delay"]["A"] - accuracy["after_B"]["A"] <= thresholds["old_A_loss_max"],
              "both_vs_null_A_min": accuracy["after_B"]["A"] - accuracy["none"]["A"] >= thresholds["both_vs_null_A_min"],
              "both_vs_null_B_min": accuracy["after_B"]["B"] - accuracy["none"]["B"] >= thresholds["both_vs_null_B_min"]}
    if (observed["world"] != name or observed["train_correct"] != train_correct
        or observed["delay_correct"] != delay_correct or observed["accuracy"] != accuracy
        or observed["checks"] != checks or observed["pass"] != all(checks.values())
        or observed["state_sha256"] != hashes or observed["final_phi"] != reference.packed(weights, count)
        or observed["episode_count"] != len(episodes) or count != 53 or len(observed["worker_stats"]) != 10
        or any(worker["exit_code"] != 0 or worker["stderr"] or worker["cpu_seconds"] < 0
               for worker in observed["worker_stats"])):
        raise ValueError("reported outcomes, checkpoints, or resource measurements differ")
    return {"world": name, "checks": checks, "pass": all(checks.values()),
            "accuracy": accuracy, "delay_correct": delay_correct}


def replay(root: Path, manifest_sha: str) -> dict:
    manifest = root / "manifest.json"
    if digest(manifest) != manifest_sha:
        raise ValueError("manifest differs from pre-run ledger")
    plan = json.loads(manifest.read_bytes())
    if (plan["version"] != "WHOLE-002-joint-100k-v1" or plan["python_version"] != sys.version.split()[0]
        or plan["source_hashes"] != {key: digest(path) for key, path in pinned_sources().items()}
        or digest(root / "source-bundle.zip") != plan["bundle_sha256"]
        or [hashlib.sha256(bytes.fromhex(seed)).hexdigest() for seed in plan["world_seed_hex"]]
           != plan["world_seed_commitments"]):
        raise ValueError("frozen sources or world seeds changed")
    raw = root / "raw-events.jsonl"
    result = json.loads((root / "result.json").read_bytes())
    if result["raw_sha256"] != digest(raw) or result["manifest_sha256"] != manifest_sha:
        raise ValueError("result does not identify raw evidence")
    with raw.open(encoding="utf-8") as evidence:
        rows = iter(evidence)
        outcomes = [world_replay(root / f"world-{index:03d}", SharedInterferenceWorld(int(seed, 16)),
                                 rows, observed, plan["thresholds"])
                    for index, (seed, observed) in enumerate(zip(plan["world_seed_hex"], result["worlds"], strict=True))]
        if next(rows, None) is not None:
            raise ValueError("unexplained extra trace rows")
    passes = sum(item["pass"] for item in outcomes)
    required = plan["thresholds"]["development_successes" if plan["stage"] == "development" else "confirm_successes"]
    status = ("ADVANCE" if plan["stage"] == "development" and passes >= required
              else "LOCAL_SYNTHETIC_GO" if plan["stage"] == "confirm" and passes >= required
              else "NO_GO")
    if result["passed_worlds"] != passes or result["required_passed_worlds"] != required or result["status"] != status:
        raise ValueError("reported threshold verdict is inconsistent with replay")
    verdict = {"status": status, "passed_worlds": passes, "world_count": len(outcomes),
               "raw_sha256": digest(raw), "result_sha256": digest(root / "result.json"),
               "manifest_sha256": manifest_sha, "total_decision_rows": len(outcomes) * 100_757}
    with (root / "replay.json").open("x", encoding="utf-8") as output:
        output.write(json.dumps(verdict, sort_keys=True) + "\n")
    return verdict


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(replay(args.root.resolve(), args.manifest_sha256), sort_keys=True))


if __name__ == "__main__":
    main()
