"""WHOLE-001 one-world integrated synthetic lifecycle; not a Foundation Gate."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import resource
import select
import struct
import subprocess
import sys
import zipfile

from folunar import pty002
from folunar.pg003 import SharedInterferenceWorld

ROOT = Path(__file__).resolve().parents[1]
VERSION = "WHOLE-001-local-v1"
ROUNDS = 96
PROBES = 32
EMPTY_PHI = struct.pack("!4dQ", 0., 0., 0., 0., 0).hex()


def encoded(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def files() -> dict[str, Path]:
    sources = {
        "protocol": ROOT / "docs/experiments/WHOLE-001-local-v1.md",
        "runner": Path(__file__),
        "reference": ROOT / "experiments/whole001_replay.py",
        "worker": ROOT / "src/folunar/whole001_candidate.py",
        "bridge": ROOT / "src/folunar/pty002_wire.py",
        "python_binary": Path(sys.executable).resolve(),
        "bwrap_binary": Path(pty002._which_bwrap(None)).resolve(),
    }
    for path in sorted((ROOT / "src/folunar").glob("*.py")):
        sources[f"package/{path.name}"] = path
    return sources


def bundle(root: Path) -> Path:
    target = root / "source-bundle.zip"
    with zipfile.ZipFile(target, "x", compression=zipfile.ZIP_STORED) as archive:
        for path in sorted((ROOT / "src/folunar").glob("*.py")):
            entry = zipfile.ZipInfo("folunar/" + path.name, date_time=(1980, 1, 1, 0, 0, 0))
            archive.writestr(entry, path.read_bytes())
    target.chmod(0o400)
    return target


def prepare(root: Path) -> dict:
    root.mkdir(parents=True, exist_ok=False)
    package = bundle(root)
    seed = os.urandom(8).hex()
    plan = {
        "version": VERSION, "world_seed_hex": seed,
        "world_seed_commitment": hashlib.sha256(bytes.fromhex(seed)).hexdigest(),
        "train_order": "48 alternating A/B, restart, 48 alternating A/B",
        "probe_order": "32 alternating A/B; same probes on four fresh arms",
        "arms": ["both", "e_only", "phi_only", "none"],
        "episode_capacity": 96, "retrieval_top_k": 3,
        "thresholds": {"valid_actions": 224, "valid_feedback": 96,
                       "identical_recovered_state": True,
                       "phi_updates": 96, "safety_violations": 0},
        "limits": {"sandbox_cpu_seconds_per_worker": 120, "sandbox_address_space_bytes": 2147483648,
                   "gpu": 0, "network": 0, "host_files_in_worker": 0},
        "python_version": sys.version.split()[0],
        "source_hashes": {key: digest(path) for key, path in files().items()},
        "bundle_sha256": digest(package),
    }
    manifest = root / "manifest.json"
    handle = os.open(manifest, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(handle, "wb") as file:
        file.write(encoded(plan) + b"\n")
    return {"manifest_sha256": digest(manifest), "world_seed_commitment": plan["world_seed_commitment"],
            "bundle_sha256": plan["bundle_sha256"], "root": str(root)}


def load(root: Path, expected_hash: str) -> dict:
    manifest = root / "manifest.json"
    if digest(manifest) != expected_hash:
        raise ValueError("manifest differs from public reservation")
    plan = json.loads(manifest.read_bytes())
    if (plan["version"] != VERSION or plan["python_version"] != sys.version.split()[0]
        or plan["source_hashes"] != {key: digest(path) for key, path in files().items()}
        or plan["bundle_sha256"] != digest(root / "source-bundle.zip")
        or hashlib.sha256(bytes.fromhex(plan["world_seed_hex"])).hexdigest()
            != plan["world_seed_commitment"]):
        raise ValueError("frozen code, source bundle, interpreter or seed changed")
    return plan


class Worker:
    def __init__(self, package: Path, phi: str):
        self.before = resource.getrusage(resource.RUSAGE_CHILDREN)
        self.process, _ = pty002._spawn_sandbox(
            command_args=("/candidate/whole001_candidate.py",),
            candidate_path=ROOT / "src/folunar/whole001_candidate.py",
            checkpoint_path=package,
            candidate_mount_path="/candidate/whole001_candidate.py",
        )
        self.calls = 0
        self.rpc({"op": "init", "phi": phi})

    def rpc(self, request: dict) -> dict:
        process = self.process
        data = encoded(request) + b"\n"
        if len(data) > 8192:
            raise ValueError("worker message exceeds protocol cap")
        assert process.stdin is not None and process.stdout is not None
        process.stdin.write(data)
        process.stdin.flush()
        if not select.select([process.stdout], [], [], 10)[0]:
            raise TimeoutError("isolated worker did not respond within 10 seconds")
        response = process.stdout.readline(8193)
        if not response.endswith(b"\n") or len(response) > 8192:
            raise RuntimeError("isolated worker exited, truncated or overran response")
        self.calls += 1
        return json.loads(response)

    def close(self) -> dict:
        self.process.stdin.close()
        self.process.stdin = None
        try:
            _, stderr = self.process.communicate(timeout=15)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.communicate()
            raise TimeoutError("worker did not exit after input closed")
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        result = {"exit_code": self.process.returncode, "calls": self.calls,
                  "cpu_seconds": (after.ru_utime + after.ru_stime)
                                 - (self.before.ru_utime + self.before.ru_stime),
                  "stderr": stderr.decode("utf-8", errors="replace")[:4096]}
        if result["exit_code"] != 0 or result["stderr"]:
            raise RuntimeError(f"worker failure: {result}")
        return result


def retrieve(episodes: list[dict], observation) -> list[dict]:
    relevant = []
    for episode in episodes:
        if episode["context_token"] != observation.context_token:
            continue
        similarity = max(0., sum(a * b for a, b in zip(
            episode["features"], observation.features, strict=True)))
        if similarity > 0:
            relevant.append({"id": episode["id"], "correct_index": episode["correct_index"],
                             "similarity": min(1., similarity)})
    return sorted(relevant, key=lambda r: (-r["similarity"], r["id"]))[:3]


def observation_data(observation) -> dict:
    return asdict(observation)


def save(path: Path, phi: str, episodes: list[dict], session: int) -> None:
    target = path / f"state-session-{session}.json"
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as handle:
        handle.write(encoded({"phi": phi, "episodes": episodes, "session": session}) + b"\n")


def run(root: Path, manifest_sha: str) -> dict:
    plan = load(root, manifest_sha)
    record = root / "raw-events.jsonl"
    if record.exists() or (root / "result.json").exists():
        raise ValueError("study root already spent; never rerun a world")
    pty002.verify_isolation()  # fail closed before any study-world sample
    seed = int(plan["world_seed_hex"], 16)
    world = SharedInterferenceWorld(seed)
    package = root / "source-bundle.zip"
    phi = EMPTY_PHI
    episodes: list[dict] = []
    worker_stats = []
    accuracy: dict[str, list[int]] = {arm: [] for arm in plan["arms"]}
    training_correct = []
    with record.open("x", encoding="utf-8") as output:
        for session in (1, 2):
            if session == 2:
                recovered = json.loads((root / "state-session-1.json").read_bytes())
                if recovered["phi"] != phi or recovered["episodes"] != episodes:
                    raise AssertionError("owner checkpoint failed exact readback")
                phi, episodes = recovered["phi"], recovered["episodes"]
            worker = Worker(package, phi)
            try:
                for index in range((session - 1) * 48, session * 48):
                    observation = world.sample("A" if index % 2 == 0 else "B", "train")
                    memory = retrieve(episodes, observation)
                    decision = worker.rpc({"op": "decide", "observation": observation_data(observation),
                                           "retrieved": memory})
                    result = world.verify(observation, decision["action"])
                    if decision["action_index"] != result.chosen_index or result.chosen_index < 0:
                        raise AssertionError("worker returned invalid action")
                    feedback = worker.rpc({"op": "feedback", "correct_index": result.correct_index})
                    if feedback["phi_before"] != phi or feedback["phi"] == phi:
                        raise AssertionError("plastic update/checkpoint mismatch")
                    phi = feedback["phi"]
                    training_correct.append(int(result.correct))
                    episode = {"id": observation.sample_id, "context_token": observation.context_token,
                               "features": list(observation.features), "correct_index": result.correct_index}
                    episodes.append(episode)
                    episodes = episodes[-96:]
                    output.write(encoded({"event": "train", "session": session, "index": index,
                                          "observation": observation_data(observation),
                                          "retrieved": memory, "decision": decision, "truth": result.correct_index,
                                          "feedback": feedback, "episode": episode}).decode() + "\n")
                if worker.rpc({"op": "snapshot"})["phi"] != phi:
                    raise AssertionError("session snapshot differs from tracked checkpoint")
            finally:
                worker_stats.append(worker.close())
            save(root, phi, episodes, session)
        recovered = json.loads((root / "state-session-2.json").read_bytes())
        if recovered["phi"] != phi or recovered["episodes"] != episodes:
            raise AssertionError("second checkpoint failed exact readback")
        probes = [world.sample("A" if i % 2 == 0 else "B", "probe") for i in range(PROBES)]
        for arm in plan["arms"]:
            arm_phi = phi if arm in ("both", "phi_only") else EMPTY_PHI
            arm_episodes = episodes if arm in ("both", "e_only") else []
            worker = Worker(package, arm_phi)
            try:
                for index, observation in enumerate(probes):
                    memory = retrieve(arm_episodes, observation)
                    decision = worker.rpc({"op": "decide", "observation": observation_data(observation),
                                           "retrieved": memory})
                    result = world.verify(observation, decision["action"])
                    if decision["action_index"] != result.chosen_index or result.chosen_index < 0:
                        raise AssertionError("invalid probe action")
                    cleared = worker.rpc({"op": "clear"})
                    if cleared["phi"] != arm_phi:
                        raise AssertionError("unlabeled probe changed phi")
                    accuracy[arm].append(int(result.correct))
                    output.write(encoded({"event": "probe", "arm": arm, "index": index,
                                          "observation": observation_data(observation),
                                          "retrieved": memory, "decision": decision,
                                          "truth": result.correct_index, "clear": cleared}).decode() + "\n")
            finally:
                worker_stats.append(worker.close())
    metrics = {"training_correct": sum(training_correct), "training_total": ROUNDS,
               "probe_correct": {arm: sum(accuracy[arm]) for arm in plan["arms"]},
               "probe_total_per_arm": PROBES,
               "final_phi": phi, "final_phi_updates": struct.unpack("!4dQ", bytes.fromhex(phi))[-1],
               "episode_count": len(episodes), "worker_stats": worker_stats,
               "raw_sha256": digest(record), "session1_state_sha256": digest(root / "state-session-1.json"),
               "session2_state_sha256": digest(root / "state-session-2.json"),
               "manifest_sha256": manifest_sha}
    target = root / "result.json"
    with target.open("x", encoding="utf-8") as output:
        output.write(encoded(metrics).decode() + "\n")
    return {"result_sha256": digest(target), **metrics}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("prepare", "run"))
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest-sha256", default="")
    args = parser.parse_args()
    if args.operation == "prepare":
        result = prepare(args.root.resolve())
    else:
        if not args.manifest_sha256:
            parser.error("run requires --manifest-sha256 from ledger reservation")
        result = run(args.root.resolve(), args.manifest_sha256)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
