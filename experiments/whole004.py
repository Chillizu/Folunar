"""WHOLE-004: ridge-whitened shared fast state over 100k active isolated actions."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import resource
import struct
import sys

from folunar import pty002
import whole001
import whole002
import whole003
from whole004_world import NovelRuleWorld, fixture_separation

ROOT = Path(__file__).resolve().parents[1]
VERSION = "WHOLE-004-whitened-100k-v1"
EMPTY_PHI = struct.pack("!7dQ", *([0.] * 7), 0).hex()
ARMS = ("pre", "after_delay", "after_B", "e_only", "phi_only", "none")
THRESHOLDS = {"pre_A_min": 48, "delayed_A_min": 48, "post_B_min": 45,
              "B_improvement_min": 12, "old_A_loss_max": 6,
              "both_vs_null_A_min": 12, "both_vs_null_B_min": 12,
              "development_successes": 1, "confirm_successes": 7}


class Worker(whole001.Worker):
    """Reuse the existing read-only sandbox and byte-capped RPC, mount only this worker."""

    def __init__(self, package: Path, phi: str):
        self.before = resource.getrusage(resource.RUSAGE_CHILDREN)
        self.process, _ = pty002._spawn_sandbox(
            command_args=("/candidate/whole004_candidate.py",),
            candidate_path=ROOT / "experiments/whole004_candidate.py",
            checkpoint_path=package,
            candidate_mount_path="/candidate/whole004_candidate.py",
        )
        self.calls = 0
        self.rpc({"op": "init", "phi": phi})


def sources() -> dict[str, Path]:
    return {**whole003.sources(),
            "joint004_worker": ROOT / "experiments/whole004_candidate.py",
            "joint004_world": ROOT / "experiments/whole004_world.py",
            "joint004_protocol": ROOT / "docs/experiments/WHOLE-004-whitened-100k-v1.md",
            "joint004_runner": Path(__file__).resolve(),
            "joint004_replay": ROOT / "experiments/whole004_replay.py"}


def prepare(root: Path, stage: str, development_sha: str = "") -> dict:
    if stage not in ("development", "confirm"):
        raise ValueError("unknown stage")
    if stage == "confirm" and (len(development_sha) != 64 or
                               any(ch not in "0123456789abcdef" for ch in development_sha)):
        raise ValueError("confirmation must bind the pre-reserved development manifest")
    if stage == "development" and development_sha:
        raise ValueError("development cannot bind a predecessor")
    fixture_separation()
    root.mkdir(parents=True, exist_ok=False)
    package = whole001.bundle(root)
    worlds = [{key: os.urandom(32).hex() for key in ("public_seed_hex", "rule_key_hex", "id_key_hex")}
              for _ in range(1 if stage == "development" else 8)]
    schedule = {"train_A": 48, "delay_active_unlabelled": 100_000,
                "delay_sessions": [50_000, 50_000], "train_B": 5,
                "paired_probes_per_context": 64, "final_arms": list(ARMS)}
    plan = {"version": VERSION, "stage": stage, "world_keys": worlds,
            "development_manifest_sha256": development_sha,
            "world_commitments": [hashlib.sha256(whole001.encoded(keys)).hexdigest() for keys in worlds],
            "schedule": schedule, "thresholds": THRESHOLDS,
            "limits": {"cpu_seconds_per_worker": 120, "address_space_bytes": 2**31,
                       "gpu": 0, "network": 0, "host_files_in_worker": 0},
            "python_version": sys.version.split()[0],
            "source_hashes": {name: whole001.digest(path) for name, path in sources().items()},
            "bundle_sha256": whole001.digest(package)}
    manifest = root / "manifest.json"
    fd = os.open(manifest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as output:
        output.write(whole001.encoded(plan) + b"\n")
    return {"root": str(root), "stage": stage, "manifest_sha256": whole001.digest(manifest),
            "world_commitments_sha256": hashlib.sha256(whole001.encoded(plan["world_commitments"])).hexdigest(),
            "source_bundle_sha256": plan["bundle_sha256"]}


def load(root: Path, expected_sha: str) -> dict:
    target = root / "manifest.json"
    if whole001.digest(target) != expected_sha:
        raise ValueError("manifest differs from prior ledger reservation")
    plan = json.loads(target.read_bytes())
    if (plan["version"] != VERSION or plan["python_version"] != sys.version.split()[0]
        or plan["stage"] not in ("development", "confirm")
        or plan["source_hashes"] != {name: whole001.digest(path) for name, path in sources().items()}
        or plan["bundle_sha256"] != whole001.digest(root / "source-bundle.zip")
        or len(plan["world_keys"]) != (1 if plan["stage"] == "development" else 8)
        or (plan["stage"] == "development" and plan["development_manifest_sha256"])
        or (plan["stage"] == "confirm" and len(plan["development_manifest_sha256"]) != 64)
        or [hashlib.sha256(whole001.encoded(keys)).hexdigest() for keys in plan["world_keys"]]
           != plan["world_commitments"] or plan["thresholds"] != THRESHOLDS):
        raise ValueError("frozen source, runtime, source bundle, keys or checks differ")
    for keys in plan["world_keys"]:
        if set(keys) != {"public_seed_hex", "rule_key_hex", "id_key_hex"}:
            raise ValueError("missing private, public or opaque-ID key")
    return plan


def study_world(root: Path, keys: dict, package: Path, output) -> dict:
    world = NovelRuleWorld(**keys)
    phi, episodes = EMPTY_PHI, []
    workers, snapshots = [], []
    train_correct = {"A": 0, "B": 0}
    delay_correct = {"A": 0, "B": 0}
    accuracy = {arm: {"A": 0, "B": 0} for arm in ARMS}

    def emit(row: dict) -> None:
        output.write(whole001.encoded({"world": root.name, **row}).decode() + "\n")

    def persist(session: int) -> None:
        snapshots.append(whole002.save_state(root, phi, episodes, session))

    def learn(context: str, length: int, session: int) -> None:
        nonlocal phi, episodes
        worker = Worker(package, phi)
        try:
            for index in range(length):
                observation = world.sample(context, "train-" + context)
                retrieved = whole001.retrieve(episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                whole002.check_action(observation, decision)
                if decision["phi"] != phi:
                    raise AssertionError("unlabeled candidate update")
                truth = world.correct_index(observation)
                feedback = worker.rpc({"op": "feedback", "correct_index": truth})
                if feedback["phi_before"] != phi or feedback["phi"] == phi:
                    raise AssertionError("plastic update missing")
                phi = feedback["phi"]
                train_correct[context] += int(decision["action_index"] == truth)
                episode = whole002.episode_for(observation, truth)
                episodes = (episodes + [episode])[-96:]
                emit({"event": "train", "context": context, "index": index,
                      "observation": asdict(observation), "retrieved": retrieved,
                      "decision": decision, "truth": truth, "feedback": feedback, "episode": episode})
            if worker.rpc({"op": "snapshot"})["phi"] != phi:
                raise AssertionError("worker state differs from owner")
        finally:
            workers.append(worker.close())
        persist(session)

    def probe(arm: str, observations: list, arm_phi: str, arm_episodes: list[dict]) -> None:
        worker = Worker(package, arm_phi)
        try:
            for index, observation in enumerate(observations):
                retrieved = whole001.retrieve(arm_episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                whole002.check_action(observation, decision)
                cleared = worker.rpc({"op": "clear"})
                if decision["phi"] != arm_phi or cleared["phi"] != arm_phi:
                    raise AssertionError("unlabeled probe modified fast state")
                truth = world.correct_index(observation)
                accuracy[arm][observation.context_name] += int(decision["action_index"] == truth)
                emit({"event": "probe", "arm": arm, "index": index,
                      "observation": asdict(observation), "retrieved": retrieved,
                      "decision": decision, "truth": truth, "clear": cleared})
        finally:
            workers.append(worker.close())

    learn("A", 48, 1)
    probes = [world.sample("A", "probe") for _ in range(64)] + [world.sample("B", "probe") for _ in range(64)]
    probe("pre", probes[:64], phi, episodes)
    for session in (2, 3):
        recovered = json.loads((root / f"state-session-{session - 1}.json").read_bytes())
        if recovered != {"phi": phi, "episodes": episodes, "session": session - 1}:
            raise AssertionError("owner-held state not recovered after clean session")
        worker = Worker(package, phi)
        try:
            for index in range((session - 2) * 50_000, (session - 1) * 50_000):
                observation = world.sample("A" if index % 2 == 0 else "B", "delay")
                retrieved = whole001.retrieve(episodes, observation)
                decision = worker.rpc({"op": "decide", "observation": asdict(observation),
                                       "retrieved": retrieved})
                whole002.check_action(observation, decision)
                cleared = worker.rpc({"op": "clear"})
                if decision["phi"] != phi or cleared["phi"] != phi:
                    raise AssertionError("unlabeled lifetime changed fast state")
                truth = world.correct_index(observation)
                delay_correct[observation.context_name] += int(decision["action_index"] == truth)
                emit({"event": "delay", "index": index,
                      "observation_hash": observation.observation_hash(),
                      "action_index": decision["action_index"], "steps": decision["steps"],
                      "phi": phi, "truth": truth})
            if worker.rpc({"op": "snapshot"})["phi"] != phi:
                raise AssertionError("lifetime worker drifted")
        finally:
            workers.append(worker.close())
        persist(session)
    probe("after_delay", probes, phi, episodes)
    learn("B", 5, 4)
    for arm in ("after_B", "e_only", "phi_only", "none"):
        probe(arm, probes, phi if arm in ("after_B", "phi_only") else EMPTY_PHI,
              episodes if arm in ("after_B", "e_only") else [])
    a = accuracy
    checks = {"pre_A_min": a["pre"]["A"] >= 48,
              "delayed_A_min": a["after_delay"]["A"] >= 48,
              "post_B_min": a["after_B"]["B"] >= 45,
              "B_improvement_min": a["after_B"]["B"] - a["after_delay"]["B"] >= 12,
              "old_A_loss_max": a["after_delay"]["A"] - a["after_B"]["A"] <= 6,
              "both_vs_null_A_min": a["after_B"]["A"] - a["none"]["A"] >= 12,
              "both_vs_null_B_min": a["after_B"]["B"] - a["none"]["B"] >= 12}
    if (len(workers) != 10 or len(snapshots) != 4 or len(episodes) != 53
        or struct.unpack("!7dQ", bytes.fromhex(phi))[-1] != 53):
        raise AssertionError("incomplete bounded 48+5 experience schedule")
    return {"world": root.name, "train_correct": train_correct, "delay_correct": delay_correct,
            "accuracy": accuracy, "checks": checks, "pass": all(checks.values()),
            "worker_stats": workers, "state_sha256": snapshots,
            "episode_count": len(episodes), "final_phi": phi}


def run(root: Path, manifest_sha: str) -> dict:
    plan = load(root, manifest_sha)
    if plan["stage"] == "confirm":
        parent = root.parent / "development-v1"
        if whole001.digest(parent / "manifest.json") != plan["development_manifest_sha256"]:
            raise ValueError("confirmation does not match the development manifest")
        earlier = json.loads((parent / "result.json").read_bytes())
        verdict = json.loads((parent / "replay.json").read_bytes())
        if (earlier["status"] != "ADVANCE" or earlier["passed_worlds"] != 1
            or verdict["status"] != "ADVANCE" or verdict["passed_worlds"] != 1
            or earlier["manifest_sha256"] != plan["development_manifest_sha256"]
            or verdict["manifest_sha256"] != plan["development_manifest_sha256"]
            or earlier["raw_sha256"] != verdict["raw_sha256"]
            or verdict["result_sha256"] != whole001.digest(parent / "result.json")):
            raise ValueError("independently replayed development Go is missing or inconsistent")
    if (root / "raw-events.jsonl").exists() or (root / "result.json").exists():
        raise ValueError("study world already started; no reruns")
    fixture_separation()
    pty002.verify_isolation()
    results = []
    with (root / "raw-events.jsonl").open("x", encoding="utf-8") as output:
        for index, keys in enumerate(plan["world_keys"]):
            world_root = root / f"world-{index:03d}"
            world_root.mkdir(exist_ok=False)
            results.append(study_world(world_root, keys, root / "source-bundle.zip", output))
    passed = sum(world["pass"] for world in results)
    required = plan["thresholds"]["development_successes" if plan["stage"] == "development" else "confirm_successes"]
    status = ("ADVANCE" if plan["stage"] == "development" and passed >= required
              else "LOCAL_SYNTHETIC_GO" if plan["stage"] == "confirm" and passed >= required
              else "NO_GO")
    result = {"version": VERSION, "stage": plan["stage"], "manifest_sha256": manifest_sha,
              "raw_sha256": whole001.digest(root / "raw-events.jsonl"), "worlds": results,
              "passed_worlds": passed, "required_passed_worlds": required, "status": status}
    target = root / "result.json"
    with target.open("x", encoding="utf-8") as output:
        output.write(whole001.encoded(result).decode() + "\n")
    return {"status": status, "passed_worlds": passed, "worlds": len(results),
            "raw_sha256": result["raw_sha256"], "result_sha256": whole001.digest(target)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "run"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--stage", choices=("development", "confirm"))
    parser.add_argument("--development-manifest-sha256", default="")
    parser.add_argument("--manifest-sha256", default="")
    args = parser.parse_args()
    if args.operation == "prepare":
        if not args.stage:
            parser.error("prepare requires --stage")
        result = prepare(args.root.resolve(), args.stage, args.development_manifest_sha256)
    else:
        if not args.manifest_sha256:
            parser.error("run requires a reserved manifest SHA-256")
        result = run(args.root.resolve(), args.manifest_sha256)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
