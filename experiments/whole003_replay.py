"""WHOLE-003 independent 100k-step replay; candidate worker is never imported."""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import sys

import whole001_replay as reference
import whole002_replay as prior
from whole003_world import SeparatedRuleWorld, fixture_separation

ROOT = Path(__file__).resolve().parents[1]
EMPTY = [0., 0., 0., 0.]
ARMS = ("pre", "after_delay", "after_B", "e_only", "phi_only", "none")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned_sources() -> dict[str, Path]:
    return {**prior.pinned_sources(),
            "separated_world": ROOT / "experiments/whole003_world.py",
            "joint003_protocol": ROOT / "docs/experiments/WHOLE-003-separated-100k-v1.md",
            "joint003_runner": ROOT / "experiments/whole003.py",
            "joint003_replay": Path(__file__).resolve()}


def correct_index(observation, rule_key_hex: str) -> int:
    """Host-only truth independently reconstructed from private key and current features."""
    key = bytes.fromhex(rule_key_hex)
    encoded = hashlib.blake2b(observation.context_name.encode(), key=key, digest_size=8).digest()
    angle = (int.from_bytes(encoded, "big") / (1 << 64)) * (2. * math.pi)
    return int(math.cos(angle) * observation.features[0]
               + math.sin(angle) * observation.features[1] >= 0.)


def normalized(observation) -> dict:
    """Compare actual JSON-shaped arrays rather than dataclass tuple objects."""
    return json.loads(json.dumps(asdict(observation)))


def fetch(lines, name: str, event: str, **fields) -> dict:
    row = json.loads(next(lines))
    if (row.get("world") != name or row.get("event") != event
        or any(row.get(key) != value for key, value in fields.items())):
        raise ValueError(f"trace is incomplete or reordered at {name}:{event}:{fields}")
    return row


def check_decision(row: dict, observation, retrieved: list[dict], weights: list[float],
                   count: int, recent: deque[tuple[str, float]], secret: str) -> int:
    expected = reference.expected_decision(weights, observation, retrieved, recent)
    decision = row["decision"]
    if (row["observation"] != normalized(observation)
        or row["retrieved"] != retrieved
        or any(decision.get(key) != value for key, value in expected.items())
        or decision["retrieved_ids"] != [episode["id"] for episode in retrieved]
        or decision["phi"] != reference.packed(weights, count)
        or decision["working_state"] != len(recent)):
        raise ValueError("observation, retrieval or recurrent worker decision mismatches")
    truth = correct_index(observation, secret)
    if type(row["truth"]) is not int or row["truth"] != truth:
        raise ValueError("hidden truth differs from independent keyed-rule calculation")
    return truth


def replay_world(root: Path, keys: dict, lines, result: dict, thresholds: dict) -> dict:
    world = SeparatedRuleWorld(**keys)
    name = root.name
    weights, count, episodes = EMPTY.copy(), 0, []
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    train_correct = {"A": 0, "B": 0}
    delay_correct = {"A": 0, "B": 0}
    accuracy = {arm: {"A": 0, "B": 0} for arm in ARMS}
    snapshots = []

    def checkpoint(session: int) -> None:
        target = root / f"state-session-{session}.json"
        if json.loads(target.read_bytes()) != {"phi": reference.packed(weights, count),
                                               "episodes": episodes, "session": session}:
            raise ValueError("owner checkpoint does not reconstruct from trace")
        snapshots.append(sha(target))

    def train(context: str, length: int) -> None:
        nonlocal count
        recent.clear()  # labeled sessions always use newly created workers
        for index in range(length):
            obs = world.sample(context, "train-" + context)
            row = fetch(lines, name, "train", context=context, index=index)
            memory = reference.expected_retrieval(episodes, obs)
            truth = check_decision(row, obs, memory, weights, count, recent, keys["rule_key_hex"])
            if world.correct_index(obs) != truth:
                raise ValueError("world and independent keyed truth diverged")
            action = row["decision"]["action_index"]
            train_correct[context] += int(action == truth)
            recent.append((obs.context_token, float(truth - action)))
            previous = reference.packed(weights, count)
            reference.update(weights, obs, truth)
            count += 1
            if (row["feedback"]["phi_before"] != previous
                or row["feedback"]["phi"] != reference.packed(weights, count)):
                raise ValueError("independent S3 update differs")
            episode = {"id": obs.sample_id, "context_token": obs.context_token,
                       "features": list(obs.features), "correct_index": truth}
            if row["episode"] != episode:
                raise ValueError("episode not derived from recorded feedback")
            episodes.append(episode)
            episodes[:] = episodes[-96:]

    def probe(arm: str, probes: list, retain_phi: bool, retain_e: bool) -> None:
        armed_weights, armed_count = (weights, count) if retain_phi else (EMPTY, 0)
        armed_episodes = episodes if retain_e else []
        for index, obs in enumerate(probes):
            row = fetch(lines, name, "probe", arm=arm, index=index)
            memory = reference.expected_retrieval(armed_episodes, obs)
            truth = check_decision(row, obs, memory, armed_weights, armed_count,
                                   deque(maxlen=4), keys["rule_key_hex"])
            if (row["clear"]["phi"] != reference.packed(armed_weights, armed_count)
                or row["clear"]["working_state"] != 0):
                raise ValueError("probe changed state without feedback")
            accuracy[arm][obs.context_name] += int(row["decision"]["action_index"] == truth)

    train("A", 48)
    checkpoint(1)
    probes = [world.sample("A", "probe") for _ in range(64)] + [world.sample("B", "probe") for _ in range(64)]
    probe("pre", probes[:64], True, True)
    for session in (2, 3):
        for index in range((session - 2) * 50_000, (session - 1) * 50_000):
            context = "A" if index % 2 == 0 else "B"
            observation = world.sample(context, "delay")
            row = fetch(lines, name, "delay", index=index)
            retrieved = reference.expected_retrieval(episodes, observation)
            expected = reference.expected_decision(weights, observation, retrieved, deque(maxlen=4))
            truth = correct_index(observation, keys["rule_key_hex"])
            if row != {"world": name, "event": "delay", "index": index,
                       "observation_hash": observation.observation_hash(),
                       "action_index": expected["action_index"], "steps": expected["steps"],
                       "phi": reference.packed(weights, count), "truth": truth}:
                raise ValueError(f"active delay trace differs at {index}")
            delay_correct[context] += int(expected["action_index"] == truth)
        checkpoint(session)
    probe("after_delay", probes, True, True)
    train("B", 5)
    checkpoint(4)
    probe("after_B", probes, True, True)
    probe("e_only", probes, False, True)
    probe("phi_only", probes, True, False)
    probe("none", probes, False, False)
    a = accuracy
    checks = {"pre_A_min": a["pre"]["A"] >= thresholds["pre_A_min"],
              "delayed_A_min": a["after_delay"]["A"] >= thresholds["delayed_A_min"],
              "post_B_min": a["after_B"]["B"] >= thresholds["post_B_min"],
              "B_improvement_min": a["after_B"]["B"] - a["after_delay"]["B"] >= thresholds["B_improvement_min"],
              "old_A_loss_max": a["after_delay"]["A"] - a["after_B"]["A"] <= thresholds["old_A_loss_max"],
              "both_vs_null_A_min": a["after_B"]["A"] - a["none"]["A"] >= thresholds["both_vs_null_A_min"],
              "both_vs_null_B_min": a["after_B"]["B"] - a["none"]["B"] >= thresholds["both_vs_null_B_min"]}
    if (result["world"] != name or result["train_correct"] != train_correct
        or result["delay_correct"] != delay_correct or result["accuracy"] != accuracy
        or result["checks"] != checks or result["pass"] != all(checks.values())
        or result["state_sha256"] != snapshots
        or result["final_phi"] != reference.packed(weights, count) or count != 53
        or result["episode_count"] != len(episodes) or len(result["worker_stats"]) != 10
        or any(item["exit_code"] != 0 or item["stderr"] or item["cpu_seconds"] < 0
               for item in result["worker_stats"])):
        raise ValueError("reported outcome, owner state or worker resources differ")
    return {"world": name, "pass": all(checks.values()), "checks": checks,
            "accuracy": accuracy, "delay_correct": delay_correct}


def replay(root: Path, manifest_sha: str) -> dict:
    fixture_separation()
    manifest = root / "manifest.json"
    if sha(manifest) != manifest_sha:
        raise ValueError("pre-world manifest hash mismatch")
    plan = json.loads(manifest.read_bytes())
    if (plan["version"] != "WHOLE-003-separated-100k-v1"
        or plan["python_version"] != sys.version.split()[0]
        or plan["source_hashes"] != {name: sha(path) for name, path in pinned_sources().items()}
        or sha(root / "source-bundle.zip") != plan["bundle_sha256"]
        or [hashlib.sha256(json.dumps(keys, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for keys in plan["world_keys"]] != plan["world_commitments"]):
        raise ValueError("frozen source, source bundle or independent keys differ")
    raw = root / "raw-events.jsonl"
    result = json.loads((root / "result.json").read_bytes())
    if result["raw_sha256"] != sha(raw) or result["manifest_sha256"] != manifest_sha:
        raise ValueError("result does not identify this exact evidence")
    with raw.open(encoding="utf-8") as evidence:
        lines = iter(evidence)
        worlds = [replay_world(root / f"world-{index:03d}", keys, lines, observed, plan["thresholds"])
                  for index, (keys, observed) in enumerate(zip(plan["world_keys"], result["worlds"], strict=True))]
        if next(lines, None) is not None:
            raise ValueError("extra unaccounted trace rows")
    passed = sum(world["pass"] for world in worlds)
    required = plan["thresholds"]["development_successes" if plan["stage"] == "development" else "confirm_successes"]
    status = ("ADVANCE" if plan["stage"] == "development" and passed >= required
              else "LOCAL_SYNTHETIC_GO" if plan["stage"] == "confirm" and passed >= required
              else "NO_GO")
    if (result["passed_worlds"] != passed or result["required_passed_worlds"] != required
        or result["status"] != status):
        raise ValueError("reported Go/No-Go differs from independently calculated checks")
    verdict = {"status": status, "worlds": len(worlds), "passed_worlds": passed,
               "decision_rows": len(worlds) * 100_757,
               "raw_sha256": sha(raw), "result_sha256": sha(root / "result.json"),
               "manifest_sha256": manifest_sha}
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
