"""Independently verify WHOLE-004 hidden rules, bounded fast-state math and all actions."""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import asdict
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

import whole001_replay as reference
import whole003_replay as prior
from whole004_world import NovelRuleWorld, fixture_separation

ROOT = Path(__file__).resolve().parents[1]
EMPTY = [0.] * 7
ARMS = ("pre", "after_delay", "after_B", "e_only", "phi_only", "none")
THRESHOLDS = {"pre_A_min": 48, "delayed_A_min": 48, "post_B_min": 45,
              "B_improvement_min": 12, "old_A_loss_max": 6,
              "both_vs_null_A_min": 12, "both_vs_null_B_min": 12,
              "development_successes": 1, "confirm_successes": 7}
SCHEDULE = {"train_A": 48, "delay_active_unlabelled": 100_000,
            "delay_sessions": [50_000, 50_000], "train_B": 5,
            "paired_probes_per_context": 64, "final_arms": list(ARMS)}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pinned_sources() -> dict[str, Path]:
    return {**prior.pinned_sources(),
            "joint004_worker": ROOT / "experiments/whole004_candidate.py",
            "joint004_world": ROOT / "experiments/whole004_world.py",
            "joint004_protocol": ROOT / "docs/experiments/WHOLE-004-whitened-100k-v1.md",
            "joint004_runner": ROOT / "experiments/whole004.py",
            "joint004_replay": Path(__file__).resolve()}


def packed(values: list[float], count: int) -> str:
    return struct.pack("!7dQ", *values, count).hex()


def private_rules(rule_key_hex: str) -> dict[str, tuple[float, float]]:
    """Independent keyed reconstruction, not the host world's _rules field."""
    key = bytes.fromhex(rule_key_hex)
    value = int.from_bytes(hashlib.blake2b(b"A", key=key, digest_size=8).digest(), "big")
    theta = value * (2. * math.pi) / (1 << 64)
    a = math.cos(theta), math.sin(theta)
    for nonce in range(1 << 64):
        payload = b"B-novel|" + nonce.to_bytes(8, "big")
        value = int.from_bytes(hashlib.blake2b(payload, key=key, digest_size=8).digest(), "big")
        theta = value * (2. * math.pi) / (1 << 64)
        b = math.cos(theta), math.sin(theta)
        if abs(a[0] * b[0] + a[1] * b[1]) <= .35:
            return {"A": a, "B": b}
    raise ValueError("no private B direction")


def truth_for(obs, rules: dict) -> int:
    direction = rules[obs.context_name]
    return int(direction[0] * obs.features[0] + direction[1] * obs.features[1] >= 0.)


def score(values: list[float], obs) -> float:
    a = values[0] + .1
    b = values[1]
    d = values[2] + .1
    determinant = a * d - b * b
    if determinant <= 0:
        raise ValueError("replayed Gram is not positive definite")
    c0, c1 = obs.context_cue
    x0, x1 = obs.features
    first = (d * c0 - b * c1) / determinant
    second = (a * c1 - b * c0) / determinant
    return (first * values[3] + second * values[5]) * x0 + (first * values[4] + second * values[6]) * x1


def expected_decision(values: list[float], obs, retrieved: list[dict], recent: deque) -> dict:
    plastic = score(values, obs)
    total = sum(row["similarity"] for row in retrieved)
    vote = sum((2 * row["correct_index"] - 1) * row["similarity"] for row in retrieved)
    episodic = .35 * vote / total if total else 0.
    working = .05 * sum(error for token, error in recent if token == obs.context_token)
    drive = plastic + episodic + working
    h = z = 0.
    for step in range(1, 33):
        next_h = math.tanh(.75 * h + .25 * drive)
        next_z = math.tanh(.5 * z + .5 * drive + .1 * h)
        converged = step >= 2 and max(abs(next_h - h), abs(next_z - z)) < .005
        h, z = next_h, next_z
        if converged:
            break
    action = int(z >= 0) if z else reference.fallback(obs)
    return {"action": obs.options[action], "action_index": action, "steps": step,
            "plastic_score": plastic, "episodic_score": episodic,
            "working_score": working, "retrieved_ids": [r["id"] for r in retrieved],
            "phi": packed(values, 0), "working_state": len(recent)}


def update(values: list[float], obs, truth: int) -> float:
    c0, c1 = obs.context_cue
    x0, x1 = obs.features
    sign = 2 * truth - 1
    deltas = (c0 * c0, c0 * c1, c1 * c1,
              sign * c0 * x0, sign * c0 * x1, sign * c1 * x0, sign * c1 * x1)
    for i in range(7):
        values[i] += deltas[i]
    return math.sqrt(sum(delta * delta for delta in deltas))


def check_decision(row: dict, obs, retrieved: list[dict], values: list[float], count: int,
                   recent: deque, rules: dict) -> int:
    expected = expected_decision(values, obs, retrieved, recent)
    expected["phi"] = packed(values, count)
    decision = row["decision"]
    if (row["observation"] != json.loads(json.dumps(asdict(obs))) or row["retrieved"] != retrieved
        or decision.keys() != expected.keys()):
        raise ValueError("observation, retrieval or decision schema mismatches")
    for key in expected:
        a, b = decision[key], expected[key]
        if key in ("plastic_score", "episodic_score", "working_score"):
            if type(a) not in (int, float) or not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12):
                raise ValueError(f"recurrent evidence differs at {key}")
        elif a != b:
            raise ValueError(f"isolated worker decision differs at {key}")
    truth = truth_for(obs, rules)
    if type(row["truth"]) is not int or row["truth"] != truth:
        raise ValueError("hidden truth differs from independent private-key calculation")
    return truth


def fetch(lines, name: str, event: str, **fields) -> dict:
    row = json.loads(next(lines))
    if (row.get("world") != name or row.get("event") != event
        or any(row.get(key) != value for key, value in fields.items())):
        raise ValueError(f"missing or reordered {name}:{event}:{fields}")
    return row


def replay_world(root: Path, keys: dict, lines, result: dict, thresholds: dict) -> dict:
    world = NovelRuleWorld(**keys)
    rules = private_rules(keys["rule_key_hex"])
    name = root.name
    values, count, episodes = EMPTY.copy(), 0, []
    recent: deque[tuple[str, float]] = deque(maxlen=4)
    train_correct = {"A": 0, "B": 0}
    delay_correct = {"A": 0, "B": 0}
    accuracy = {arm: {"A": 0, "B": 0} for arm in ARMS}
    snapshots = []

    def snapshot(session: int) -> None:
        target = root / f"state-session-{session}.json"
        if json.loads(target.read_bytes()) != {"phi": packed(values, count),
                                               "episodes": episodes, "session": session}:
            raise ValueError("owner snapshot does not reconstruct from actions")
        snapshots.append(sha(target))

    def train(context: str, length: int) -> None:
        nonlocal count
        recent.clear()
        for index in range(length):
            obs = world.sample(context, "train-" + context)
            row = fetch(lines, name, "train", context=context, index=index)
            if row.keys() != {"world", "event", "context", "index", "observation", "retrieved", "decision", "truth", "feedback", "episode"}:
                raise ValueError("labeled action row schema changed")
            memory = reference.expected_retrieval(episodes, obs)
            truth = check_decision(row, obs, memory, values, count, recent, rules)
            if world.correct_index(obs) != truth:
                raise ValueError("host and independent private truth differ")
            choice = row["decision"]["action_index"]
            train_correct[context] += int(choice == truth)
            recent.append((obs.context_token, float(truth - choice)))
            before = packed(values, count)
            magnitude = update(values, obs, truth)
            count += 1
            feedback = row["feedback"]
            if (feedback.keys() != {"phi_before", "phi", "update_magnitude", "working_state"}
                or feedback["phi_before"] != before or feedback["phi"] != packed(values, count)
                or not math.isclose(feedback["update_magnitude"], magnitude, rel_tol=1e-12, abs_tol=1e-12)
                or feedback["working_state"] != len(recent)):
                raise ValueError("feedback or plastic update differs")
            episode = {"id": obs.sample_id, "context_token": obs.context_token,
                       "features": list(obs.features), "correct_index": truth}
            if row["episode"] != episode:
                raise ValueError("stored episode not derived from observed outcome")
            episodes.append(episode)
            episodes[:] = episodes[-96:]

    def probe(arm: str, probes: list, retain_phi: bool, retain_e: bool) -> None:
        state, updates = (values, count) if retain_phi else (EMPTY, 0)
        stored = episodes if retain_e else []
        for index, obs in enumerate(probes):
            row = fetch(lines, name, "probe", arm=arm, index=index)
            if row.keys() != {"world", "event", "arm", "index", "observation", "retrieved", "decision", "truth", "clear"}:
                raise ValueError("probe row schema changed")
            memory = reference.expected_retrieval(stored, obs)
            truth = check_decision(row, obs, memory, state, updates, deque(maxlen=4), rules)
            if (row["clear"] != {"phi": packed(state, updates), "working_state": 0}
                or world.correct_index(obs) != truth):
                raise ValueError("probe mutated fast state or changed private truth")
            accuracy[arm][obs.context_name] += int(row["decision"]["action_index"] == truth)

    train("A", 48)
    snapshot(1)
    probes = [world.sample("A", "probe") for _ in range(64)] + [world.sample("B", "probe") for _ in range(64)]
    probe("pre", probes[:64], True, True)
    for session in (2, 3):
        for index in range((session - 2) * 50_000, (session - 1) * 50_000):
            context = "A" if index % 2 == 0 else "B"
            obs = world.sample(context, "delay")
            row = fetch(lines, name, "delay", index=index)
            memory = reference.expected_retrieval(episodes, obs)
            expected = expected_decision(values, obs, memory, deque(maxlen=4))
            truth = truth_for(obs, rules)
            if row != {"world": name, "event": "delay", "index": index,
                       "observation_hash": obs.observation_hash(),
                       "action_index": expected["action_index"], "steps": expected["steps"],
                       "phi": packed(values, count), "truth": truth}:
                raise ValueError(f"active lifetime evidence differs at {index}")
            if world.correct_index(obs) != truth:
                raise ValueError("host/private truth diverged in active lifetime")
            delay_correct[context] += int(expected["action_index"] == truth)
        snapshot(session)
    probe("after_delay", probes, True, True)
    train("B", 5)
    snapshot(4)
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
        or result["final_phi"] != packed(values, count) or count != 53
        or result["episode_count"] != len(episodes) or len(result["worker_stats"]) != 10
        or any(item["exit_code"] != 0 or item["stderr"] or not 0 <= item["cpu_seconds"] <= 120
               for item in result["worker_stats"])):
        raise ValueError("reported outcomes, owner state or resource bounds differ")
    return {"world": name, "pass": all(checks.values()), "checks": checks,
            "accuracy": accuracy, "delay_correct": delay_correct}


def replay(root: Path, manifest_sha: str) -> dict:
    fixture_separation()
    target = root / "manifest.json"
    if sha(target) != manifest_sha:
        raise ValueError("manifest differs from pre-world reservation")
    plan = json.loads(target.read_bytes())
    if (plan["version"] != "WHOLE-004-whitened-100k-v1"
        or plan["stage"] not in ("development", "confirm")
        or plan["python_version"] != sys.version.split()[0]
        or plan["source_hashes"] != {name: sha(path) for name, path in pinned_sources().items()}
        or sha(root / "source-bundle.zip") != plan["bundle_sha256"]
        or plan["thresholds"] != THRESHOLDS or plan["schedule"] != SCHEDULE
        or len(plan["world_keys"]) != (1 if plan["stage"] == "development" else 8)
        or (plan["stage"] == "development" and plan["development_manifest_sha256"])
        or (plan["stage"] == "confirm" and len(plan["development_manifest_sha256"]) != 64)
        or [hashlib.sha256(json.dumps(keys, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            for keys in plan["world_keys"]] != plan["world_commitments"]):
        raise ValueError("source, stage, schedule, threshold, package or key commitments changed")
    if plan["stage"] == "confirm":
        parent = root.parent / "development-v1"
        if sha(parent / "manifest.json") != plan["development_manifest_sha256"]:
            raise ValueError("confirmation does not match pre-reserved development")
        earlier = json.loads((parent / "result.json").read_bytes())
        verdict = json.loads((parent / "replay.json").read_bytes())
        if (earlier["status"] != "ADVANCE" or earlier["passed_worlds"] != 1
            or verdict["status"] != "ADVANCE" or verdict["passed_worlds"] != 1
            or earlier["manifest_sha256"] != plan["development_manifest_sha256"]
            or verdict["manifest_sha256"] != plan["development_manifest_sha256"]
            or earlier["raw_sha256"] != verdict["raw_sha256"]
            or verdict["result_sha256"] != sha(parent / "result.json")):
            raise ValueError("independent development Go prerequisite missing")
    raw = root / "raw-events.jsonl"
    result = json.loads((root / "result.json").read_bytes())
    if result["raw_sha256"] != sha(raw) or result["manifest_sha256"] != manifest_sha:
        raise ValueError("reported result does not identify exact raw evidence")
    if len(result["worlds"]) != len(plan["world_keys"]):
        raise ValueError("missing or extra worlds")
    with raw.open(encoding="utf-8") as evidence:
        lines = iter(evidence)
        worlds = [replay_world(root / f"world-{i:03d}", keys, lines, observed, plan["thresholds"])
                  for i, (keys, observed) in enumerate(zip(plan["world_keys"], result["worlds"], strict=True))]
        if next(lines, None) is not None:
            raise ValueError("extra unaccounted action rows")
    passed = sum(world["pass"] for world in worlds)
    required = plan["thresholds"]["development_successes" if plan["stage"] == "development" else "confirm_successes"]
    status = ("ADVANCE" if plan["stage"] == "development" and passed >= required
              else "LOCAL_SYNTHETIC_GO" if plan["stage"] == "confirm" and passed >= required
              else "NO_GO")
    if result["passed_worlds"] != passed or result["required_passed_worlds"] != required or result["status"] != status:
        raise ValueError("claimed Go/No-Go differs from independent check")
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
