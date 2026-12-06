"""WHOLE-002: fixed-context 100k active-step retention and five-shot transfer.

Development and conditional confirmation each consume one research iteration, never a
separate iteration per frozen world. Do not run a stage before reserving its manifest.
"""
from __future__ import annotations

import argparse

from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import struct
import sys

from folunar import pty002
from folunar.pg003 import SharedInterferenceWorld
import whole001

ROOT = Path(__file__).resolve().parents[1]
VERSION = "WHOLE-002-joint-100k-v1"
DELAY = 100_000
A_TRAIN = 48
B_TRAIN = 5
PROBES_PER_CONTEXT = 64
ARMS = ("pre", "after_delay", "after_B", "e_only", "phi_only", "none")


def sources() -> dict[str, Path]:
    return {
        **whole001.files(),
        "prior_replay": ROOT / "experiments/whole001_replay.py",
        "joint_protocol": ROOT / "docs/experiments/WHOLE-002-joint-100k-v1.md",
        "joint_runner": Path(__file__).resolve(),
        "joint_replay": ROOT / "experiments/whole002_replay.py",
    }


def prepare(root: Path, stage: str) -> dict:
    if stage not in ("development", "confirm"):
        raise ValueError("invalid study stage")
    root.mkdir(parents=True, exist_ok=False)
    package = whole001.bundle(root)
    seeds = [os.urandom(8).hex() for _ in range(1 if stage == "development" else 8)]
    plan = {
        "version": VERSION, "stage": stage, "world_seed_hex": seeds,
        "world_seed_commitments": [hashlib.sha256(bytes.fromhex(seed)).hexdigest() for seed in seeds],
        "schedule": {"train_A": A_TRAIN, "active_unlabelled_steps": DELAY,
                     "delay_session_lengths": [DELAY // 2, DELAY // 2], "train_B": B_TRAIN,
                     "probes_per_context": PROBES_PER_CONTEXT, "probe_arms": list(ARMS)},
        "thresholds": {"pre_A_min": 48, "delayed_A_min": 48, "post_B_min": 45,
                       "B_improvement_min": 12, "old_A_loss_max": 6,
                       "both_vs_null_A_min": 12, "both_vs_null_B_min": 12,
                       "development_successes": 1, "confirm_successes": 7},
        "limits": {"cpu_seconds_per_worker": 120, "address_space_bytes": 2**31,
                   "gpu": 0, "network": 0, "host_files_in_worker": 0},
        "python_version": sys.version.split()[0],
        "source_hashes": {key: whole001.digest(path) for key, path in sources().items()},
        "bundle_sha256": whole001.digest(package),
    }
    target = root / "manifest.json"
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as output:
        output.write(whole001.encoded(plan) + b"\n")
    return {"root": str(root), "stage": stage,
            "manifest_sha256": whole001.digest(target),
            "seed_commitments_sha256": hashlib.sha256(whole001.encoded(plan["world_seed_commitments"])).hexdigest(),
            "source_bundle_sha256": plan["bundle_sha256"]}


def load(root: Path, manifest_sha: str) -> dict:
    target = root / "manifest.json"
    if whole001.digest(target) != manifest_sha:
        raise ValueError("manifest does not match pre-world ledger reservation")
    plan = json.loads(target.read_bytes())
    if (plan["version"] != VERSION or plan["python_version"] != sys.version.split()[0]
        or plan["source_hashes"] != {key: whole001.digest(path) for key, path in sources().items()}
        or plan["bundle_sha256"] != whole001.digest(root / "source-bundle.zip")
        or len(plan["world_seed_hex"]) != (1 if plan["stage"] == "development" else 8)
        or [hashlib.sha256(bytes.fromhex(seed)).hexdigest() for seed in plan["world_seed_hex"]]
           != plan["world_seed_commitments"]):
        raise ValueError("frozen sources, runtime, bundle, seeds or stage differ")
    return plan


def save_state(path: Path, phi: str, episodes: list[dict], session: int) -> str:
    whole001.save(path, phi, episodes, session)
    saved = path / f"state-session-{session}.json"
    if json.loads(saved.read_bytes()) != {"phi": phi, "episodes": episodes, "session": session}:
        raise AssertionError("owner state readback differs")
    return whole001.digest(saved)


def episode_for(observation, truth: int) -> dict:
    return {"id": observation.sample_id, "context_token": observation.context_token,
            "features": list(observation.features), "correct_index": truth}


def check_action(observation, decision: dict) -> None:
    if (decision["action_index"] not in (0, 1)
        or decision["action"] != observation.options[decision["action_index"]]):
        raise AssertionError("isolated worker action is not one of the supplied options")


def study_world(root: Path, seed: int, package: Path, output) -> dict:
    world = SharedInterferenceWorld(seed)
    phi, episodes = whole001.EMPTY_PHI, []
    worker_stats: list[dict] = []
    state_hashes: list[str] = []
    train_correct = {"A": 0, "B": 0}
    accuracy = {arm: {"A": 0, "B": 0} for arm in ARMS}
    delay_correct = {"A": 0, "B": 0}
    world_id = root.name

    def emit(row: dict) -> None:
        output.write(whole001.encoded({"world": world_id, **row}).decode() + "\n")

    def labeled(context: str, total: int, session: int) -> None:
        nonlocal phi, episodes
        worker = whole001.Worker(package, phi)
        try:
            for index in range(total):
                observation = world.sample(context, "train-" + context)
                retrieved = whole001.retrieve(episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                check_action(observation, decision)
                if decision["phi"] != phi:
                    raise AssertionError("unexpected plastic change before feedback")
                truth = world.correct_index(observation)
                feedback = worker.rpc({"op": "feedback", "correct_index": truth})
                if feedback["phi_before"] != phi or feedback["phi"] == phi:
                    raise AssertionError("missing S3 update")
                phi = feedback["phi"]
                train_correct[context] += int(decision["action_index"] == truth)
                episode = episode_for(observation, truth)
                episodes = (episodes + [episode])[-96:]
                emit({"event": "train", "context": context, "index": index,
                      "observation": asdict(observation), "retrieved": retrieved,
                      "decision": decision, "truth": truth, "feedback": feedback, "episode": episode})
            if worker.rpc({"op": "snapshot"})["phi"] != phi:
                raise AssertionError("worker state changed at snapshot")
        finally:
            worker_stats.append(worker.close())
        state_hashes.append(save_state(root, phi, episodes, session))

    def probe(arm: str, observations: list, arm_phi: str, arm_episodes: list[dict]) -> None:
        worker = whole001.Worker(package, arm_phi)
        try:
            for index, observation in enumerate(observations):
                retrieved = whole001.retrieve(arm_episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                check_action(observation, decision)
                cleared = worker.rpc({"op": "clear"})
                if decision["phi"] != arm_phi or cleared["phi"] != arm_phi:
                    raise AssertionError("probe changed state without feedback")
                truth = world.correct_index(observation)
                accuracy[arm][observation.context_name] += int(decision["action_index"] == truth)
                emit({"event": "probe", "arm": arm, "index": index,
                      "observation": asdict(observation), "retrieved": retrieved,
                      "decision": decision, "truth": truth, "clear": cleared})
        finally:
            worker_stats.append(worker.close())

    labeled("A", A_TRAIN, 1)
    probes = ([world.sample("A", "probe") for _ in range(PROBES_PER_CONTEXT)]
              + [world.sample("B", "probe") for _ in range(PROBES_PER_CONTEXT)])
    probe("pre", probes[:PROBES_PER_CONTEXT], phi, episodes)
    for session in (2, 3):
        previous = json.loads((root / f"state-session-{session - 1}.json").read_bytes())
        if previous["phi"] != phi or previous["episodes"] != episodes:
            raise AssertionError("owner checkpoint failed recovery across session")
        worker = whole001.Worker(package, previous["phi"])
        try:
            for index in range((session - 2) * (DELAY // 2), (session - 1) * (DELAY // 2)):
                observation = world.sample("A" if index % 2 == 0 else "B", "delay")
                retrieved = whole001.retrieve(episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                check_action(observation, decision)
                cleared = worker.rpc({"op": "clear"})
                if cleared["phi"] != phi or decision["phi"] != phi:
                    raise AssertionError("unlabelled delay changed plastic state")
                truth = world.correct_index(observation)
                delay_correct[observation.context_name] += int(decision["action_index"] == truth)
                emit({"event": "delay", "index": index, "observation_hash": observation.observation_hash(),
                      "action_index": decision["action_index"], "steps": decision["steps"],
                      "phi": decision["phi"], "truth": truth})
            if worker.rpc({"op": "snapshot"})["phi"] != phi:
                raise AssertionError("delay worker snapshot changed")
        finally:
            worker_stats.append(worker.close())
        state_hashes.append(save_state(root, phi, episodes, session))
    probe("after_delay", probes, phi, episodes)
    labeled("B", B_TRAIN, 4)
    for arm in ("after_B", "e_only", "phi_only", "none"):
        arm_phi = phi if arm in ("after_B", "phi_only") else whole001.EMPTY_PHI
        arm_episodes = episodes if arm in ("after_B", "e_only") else []
        probe(arm, probes, arm_phi, arm_episodes)
    t = {"pre_A_min": accuracy["pre"]["A"] >= 48,
         "delayed_A_min": accuracy["after_delay"]["A"] >= 48,
         "post_B_min": accuracy["after_B"]["B"] >= 45,
         "B_improvement_min": accuracy["after_B"]["B"] - accuracy["after_delay"]["B"] >= 12,
         "old_A_loss_max": accuracy["after_delay"]["A"] - accuracy["after_B"]["A"] <= 6,
         "both_vs_null_A_min": accuracy["after_B"]["A"] - accuracy["none"]["A"] >= 12,
         "both_vs_null_B_min": accuracy["after_B"]["B"] - accuracy["none"]["B"] >= 12}
    if len(worker_stats) != 10 or len(state_hashes) != 4 or len(episodes) != 53:
        raise AssertionError("missing sessions, workers, or feedback-bearing episodes")
    if struct.unpack("!4dQ", bytes.fromhex(phi))[-1] != 53:
        raise AssertionError("wrong number of plastic updates")
    return {"world": world_id, "train_correct": train_correct, "delay_correct": delay_correct,
            "accuracy": accuracy, "checks": t, "pass": all(t.values()),
            "worker_stats": worker_stats, "state_sha256": state_hashes,
            "episode_count": len(episodes), "final_phi": phi}


def run(root: Path, manifest_sha: str) -> dict:
    plan = load(root, manifest_sha)
    if (root / "raw-events.jsonl").exists() or (root / "result.json").exists():
        raise ValueError("stage already spent; never rerun study worlds")
    pty002.verify_isolation()
    with (root / "raw-events.jsonl").open("x", encoding="utf-8") as output:
        results = []
        for index, seed in enumerate(plan["world_seed_hex"]):
            world_root = root / f"world-{index:03d}"
            world_root.mkdir(exist_ok=False)
            results.append(study_world(world_root, int(seed, 16), root / "source-bundle.zip", output))
    passes = sum(result["pass"] for result in results)
    required = plan["thresholds"]["development_successes" if plan["stage"] == "development" else "confirm_successes"]
    metrics = {"version": VERSION, "stage": plan["stage"], "manifest_sha256": manifest_sha,
               "raw_sha256": whole001.digest(root / "raw-events.jsonl"),
               "worlds": results, "passed_worlds": passes, "required_passed_worlds": required,
               "status": "ADVANCE" if plan["stage"] == "development" and passes >= required
                         else "LOCAL_SYNTHETIC_GO" if plan["stage"] == "confirm" and passes >= required
                         else "NO_GO"}
    target = root / "result.json"
    with target.open("x", encoding="utf-8") as output:
        output.write(whole001.encoded(metrics).decode() + "\n")
    return {"result_sha256": whole001.digest(target), "status": metrics["status"],
            "passed_worlds": passes, "worlds": len(results), "raw_sha256": metrics["raw_sha256"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "run"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--stage", choices=("development", "confirm"))
    parser.add_argument("--manifest-sha256", default="")
    args = parser.parse_args()
    if args.operation == "prepare":
        if not args.stage:
            parser.error("prepare requires --stage")
        result = prepare(args.root.resolve(), args.stage)
    else:
        if not args.manifest_sha256:
            parser.error("run requires pre-world manifest SHA-256")
        result = run(args.root.resolve(), args.manifest_sha256)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
