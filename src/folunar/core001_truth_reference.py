"""Independent seed/truth/S3/recurrence regeneration for CORE-001."""
from __future__ import annotations

import hashlib
import hmac
import json
import math
from pathlib import Path
import random
import statistics

from . import ind002_truth_reference as reference


def relax(model: reference.Model, obs: dict) -> dict:
    c0, c1 = obs["cue"]
    x0, x1 = obs["features"]
    w00, w01, w10, w11 = model.weights
    evidence = c0 * (w00*x0+w01*x1) + c1 * (w10*x0+w11*x1)
    hidden = output = 0.0
    steps: list[int] = []
    converged = False
    for turn in range(1, 65):
        new_hidden = math.tanh(.75*hidden + .10*evidence)
        new_output = math.tanh(.45*output + .40*x0 + .65*hidden)
        steps.append(int(new_output >= 0))
        converged = turn >= 2 and max(abs(new_hidden-hidden), abs(new_output-output)) < .005
        hidden, output = new_hidden, new_output
        if converged:
            break
    cut_hidden = 0.0
    for _ in range(turn):
        cut_hidden = math.tanh(.45*cut_hidden + .40*x0)
    return {"first": steps[0], "action": steps[-1], "signs": steps,
            "steps": turn, "converged": converged,
            "disconnected": int(cut_hidden >= 0), "direct_s3": model.action(obs)}


def rows(model: reference.Model, probes: list[dict], relation: tuple) -> list[dict]:
    return [{"input": obs, "hash": reference.observation_hash(obs),
             "truth": reference.hidden(relation, obs), **relax(model, obs)}
            for obs in probes]


def reproduce(index: int, seed_hex: str) -> dict:
    seed = int(seed_hex, 16)
    angle = random.Random(seed).random() * math.tau
    relation = reference.matrix(angle+math.pi/3)
    model = reference.Model()
    training_stream = reference.sequence(seed, 0xA51CE, 80)
    paired = reference.probes(seed, .125)
    delayed_grid = reference.probes(seed, .375)
    old_features = {tuple(round(n, 12) for n in obs["features"]) for obs in training_stream}
    new_features = {tuple(round(n, 12) for n in obs["features"]) for obs in paired+delayed_grid}
    training = []
    checkpoints = {}
    for number, obs in enumerate(training_stream, 1):
        label = reference.hidden(relation, obs)
        prior = model.action(obs)
        model.learn(obs, label)
        training.append({"input": obs, "truth": label, "prior": prior,
                         "state_after": model.dump()})
        if number in (12, 80):
            checkpoints[str(number)] = {"state": model.dump(),
                                        "rows": rows(model, paired, relation)}
    before = model.dump()
    distractors = reference.sequence(seed ^ 0xD15AAA, 0xC011AB1E, 4096)
    digester = hashlib.sha256()
    for obs in distractors:
        digester.update(reference.observation_hash(obs).encode())
        relax(model, obs)
    delayed = rows(model, delayed_grid, relation)
    return {"index": index, "seed": seed_hex, "training": training,
            "checkpoints": checkpoints, "delayed": delayed,
            "state_after_delay": model.dump(),
            "distractor_hash": digester.hexdigest(),
            "distractor_count": len(distractors),
            "training_probe_overlap": bool(old_features & new_features),
            "post_training_unchanged": before == model.dump()}


def summarize(worlds: list[dict]) -> dict:
    if not worlds:
        raise AssertionError("no reference worlds")
    initial = [v for w in worlds for v in w["checkpoints"]["12"]["rows"]]
    learned = [v for w in worlds for v in w["checkpoints"]["80"]["rows"]]
    after = [v for w in worlds for v in w["delayed"]]
    assert len(initial) == len(learned) == len(after) == 64*len(worlds)
    def acc(data: list[dict], field: str) -> float:
        return sum(row["truth"] == row[field] for row in data) / len(data)
    e_steps = statistics.fmean(row["steps"] for row in initial)
    l_steps = statistics.fmean(row["steps"] for row in learned)
    metrics = {"early_accuracy": acc(initial, "action"),
               "late_accuracy": acc(learned, "action"),
               "delayed_accuracy": acc(after, "action"),
               "early_first_accuracy": acc(initial, "first"),
               "early_disconnected_accuracy": acc(initial, "disconnected"),
               "early_direct_accuracy": acc(initial, "direct_s3"),
               "late_direct_accuracy": acc(learned, "direct_s3"),
               "early_steps": e_steps, "late_steps": l_steps,
               "late_converged": sum(v["converged"] for v in learned)/len(learned),
               "early_changed_action": sum(v["first"] != v["action"] for v in initial)/len(initial),
               "early_gain": acc(initial, "action")-acc(initial, "first"),
               "step_reduction": e_steps-l_steps, "step_ratio": l_steps/e_steps}
    matched = all(all(a["input"] == b["input"] and a["hash"] == b["hash"] and
                          a["truth"] == b["truth"] for a, b in zip(
                          w["checkpoints"]["12"]["rows"], w["checkpoints"]["80"]["rows"], strict=True))
                  for w in worlds)
    valid = all(w["post_training_unchanged"] and
                w["state_after_delay"] == w["checkpoints"]["80"]["state"] and
                w["distractor_count"] == 4096 and not w["training_probe_overlap"] and
                len(bytes.fromhex(w["state_after_delay"])) == 40 and
                all(len(w["checkpoints"][str(k)]["rows"]) == 64 for k in (12, 80)) and
                len(w["delayed"]) == 64 and
                all(r["action"] == r["signs"][-1] and len(r["signs"]) == r["steps"] <= 64
                    for branch in (w["checkpoints"]["12"]["rows"],
                                   w["checkpoints"]["80"]["rows"], w["delayed"])
                    for r in branch) for w in worlds)
    checks = {"paired_and_disjoint": matched and valid,
              "early_competence": metrics["early_accuracy"] >= .58,
              "late_competence": metrics["late_accuracy"] >= .85 and
                                 metrics["late_accuracy"] >= metrics["early_accuracy"],
              "compute_declines": metrics["step_ratio"] <= .75 and
                                  metrics["step_reduction"] >= 2.,
              "late_converges": metrics["late_converged"] >= .95,
              "iterations_matter": metrics["early_gain"] >= .08 and
                                   metrics["early_changed_action"] >= .08 and
                                   metrics["early_disconnected_accuracy"] <=
                                   metrics["early_first_accuracy"]+.04,
              "guidance_removed": metrics["delayed_accuracy"] >= .85 and
                                  metrics["delayed_accuracy"] >= metrics["late_accuracy"]-.03}
    return {"worlds": len(worlds), "metrics": metrics, "checks": checks,
            "passes": all(checks.values())}


def replay(manifest: Path, expected_hash: str, output: Path) -> dict:
    if reference.file_hash(manifest) != expected_hash:
        raise AssertionError("manifest commitment mismatch")
    plan = json.loads(manifest.read_bytes())
    root = bytes.fromhex(plan["secret"])
    if not (len(root) == 32 and hashlib.sha256(root).hexdigest() == plan["root_commitment"]):
        raise AssertionError("root commitment mismatch")
    stage = plan["stage"]
    assert plan["version"] == "CORE-001-local-v1" and stage in ("development", "confirm")
    assert plan["worlds"] == (8 if stage == "development" else 128)
    assert plan["assignments"] == [hmac.digest(root, f"{stage}:{i}".encode(), "sha256")[:8].hex()
                                   for i in range(plan["worlds"])]
    assert hashlib.sha256(json.dumps(plan["assignments"], sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest() == plan["seed_list_sha256"]
    recorded = json.loads((output / "study-record.json").read_bytes())
    assert recorded["version"] == plan["version"] and recorded["stage"] == stage
    assert recorded["manifest_sha256"] == expected_hash and len(recorded["worlds"]) == plan["worlds"]
    worlds = []
    for i, seed in enumerate(plan["assignments"]):
        fresh = reproduce(i, seed)
        if fresh != recorded["worlds"][i]:
            raise AssertionError(f"independent recurrent/hidden/S3 trace mismatch world {i}")
        worlds.append(fresh)
    result = summarize(worlds)
    assert result == recorded["summary"], "independent frozen scoring mismatch"
    return {"version": plan["version"], "stage": stage,
            "manifest_sha256": expected_hash,
            "record_sha256": reference.file_hash(output / "study-record.json"),
            "worlds": len(worlds), "summary": result}
