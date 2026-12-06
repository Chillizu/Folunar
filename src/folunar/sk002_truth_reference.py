"""Independent SK-002 local readback/replay; never import the experiment runner.

The reference reconstructs each hidden order from the sealed manifest and independently
replays every persisted public decision against primitive state transitions.
"""
from __future__ import annotations

import hashlib
import hmac
import json
from pathlib import Path
import random
from typing import Any

A = ("P_INSPECT", "P_DETECT", "P_COMPARE", "P_VALIDATE", "P_REPORT")
B = ("P_INSPECT", "P_COMPARE", "P_REPORT", "P_DETECT", "P_VALIDATE")
ARMS = ("S0", "S1", "S2", "S-fixed")


def digest(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def prf(key: bytes, domain: str) -> bytes:
    return hmac.digest(key, domain.encode(), "sha256")


def token(seed: bytes, domain: str) -> str:
    return prf(seed, domain)[:16].hex()


def reconstruct(manifest: dict) -> list[dict]:
    secret = bytes.fromhex(manifest["secret"])
    assert len(secret) == 32 and digest(secret) == manifest["seed_commitment"]
    stage = manifest["stage"]
    assert stage in ("development", "confirm")
    count, first = (8, 0) if stage == "development" else (120, 8)
    chains = [list(base[position:] + base[:position]) for base in (A, B) for position in range(5)]
    values = {
        "chain": chains[:8] if count == 8 else chains * 12,
        "q": [i % 4 for i in range(count)],
        "K": [3, 4, 5, 6, 7, 8, 3, 5] if count == 8 else [3 + (i % 6) for i in range(count)],
    }
    for domain, array in values.items():
        random.Random(int.from_bytes(prf(secret, stage + ":" + domain), "big")).shuffle(array)
    plan = []
    for local_index in range(count):
        index = local_index + first
        seq, q, k = values["chain"][local_index], values["q"][local_index], values["K"][local_index]
        changed = list(seq)
        changed[q], changed[q + 1] = changed[q + 1], changed[q]
        seed = prf(secret, f"{stage}:world:{index}")
        visible = []
        for task_number in range(24):
            visible += [token(seed, f"task:{task_number}")]
            visible += [token(seed, f"state:{task_number}:{step}") for step in range(6)]
        _require(len(visible) == len(set(visible)), "train/heldout handle collision")
        plan.append({"index": index, "seed": seed.hex(),
                     "chain": seq, "changed": changed, "q": q, "K": k})
    assert plan == manifest["assignments"] and digest(canonical(plan)) == manifest["assignments_sha256"]
    if count == 120:
        assert all(sum(row["chain"] == sequence for row in plan) == 12 for sequence in chains)
        assert all(sum(row["q"] == i for row in plan) == 30 for i in range(4))
        assert all(sum(row["K"] == i for row in plan) == 20 for i in range(3, 9))
    return plan


def _require(test: bool, message: str) -> None:
    if not test:
        raise ValueError(message)


def replay_arm(world: dict, arm: str, public: list[dict], sealed: list[dict], rows: list[dict]) -> dict:
    seed = bytes.fromhex(world["seed"])
    first = public[0]
    _require(first["observation"] == {"kind": "config", "memory": arm in ("S1", "S2"),
                 "macro_allowed": arm == "S2", "fixed": arm == "S-fixed"}, "wrong candidate permissions")
    _require(first["reply"]["op"] == "ready", "candidate startup")
    expected_keys = {
        "config": {"kind", "memory", "macro_allowed", "fixed"},
        "begin": {"kind", "task", "state"}, "offer": {"kind"},
        "primitive": {"kind", "task", "changed", "state"},
        "macro": {"kind", "task", "handle", "state"},
        "check": {"kind", "task", "result", "state"},
        "retired": {"kind", "task"}, "complete": {"kind", "task", "result"},
        "created": {"kind", "handle", "sequence"},
    }
    task_number = -1
    cursor = 0
    stage = 0
    macro: dict | None = None
    retired_ids: set[str] = set()
    initial_sequence = None
    creations = 0
    offer_seen = False
    replayed: list[dict] = []
    prev = first["reply"]
    for exchange in public:
        obs, reply = exchange["observation"], exchange["reply"]
        kind = obs["kind"]
        _require(set(obs) == expected_keys[kind], "candidate-facing observation schema/truth leak")
        _require(set(reply) <= {"op", "hypothesis", "evidence", "action", "handle", "sequence",
                                 "n", "successes", "value"}, "candidate returned privileged field")
        _require(isinstance(reply.get("hypothesis"), list) and isinstance(reply.get("evidence"), list),
                 "candidate-authored hypothesis/evidence missing")
        if kind == "config":
            continue
        if kind == "offer":
            _require(prev["op"] == "ready" and task_number == 11 and not offer_seen,
                     "offer leaked hidden task ordinal")
            offer_seen = True
        elif kind == "begin":
            _require(prev["op"] in ("ready", "decline") and task_number < 23,
                     "candidate task transition")
            task_number += 1
            _require((task_number < 12) == (not offer_seen), "transfer eligibility boundary")
            stage = 0
            _require(obs["task"] == token(seed, f"task:{task_number}")
                     and obs["state"] == token(seed, f"state:{task_number}:0"), "opaque handle mismatch")
            chain = world["chain"] if task_number < 12 or task_number - 12 < world["K"] else world["changed"]
            row = {"task": obs["task"], "number": task_number, "transfer": task_number >= 12,
                   "actions": [], "expanded": [], "result": None, "credits": 0,
                   "invoked": False, "stale_check": False, "retired": False,
                   "hypothesis_before": prev.get("hypothesis", [])}
            # The begin reply carries the current memory, not the prior ready reply.
            row["hypothesis_before"] = reply["hypothesis"]
            replayed.append(row)
        elif kind == "primitive":
            _require(prev["op"] == "primitive" and prev["action"] in A and task_number >= 0,
                     "unmatched direct action")
            _require(cursor < len(sealed), "missing sealed primitive")
            event = sealed[cursor]
            cursor += 1
            _require(event["kind"] == "primitive" and event["source"] == "direct"
                     and event["action"] == prev["action"] and event["task"] == row["task"],
                     "sealed direct action differs from candidate")
            before = token(seed, f"state:{task_number}:{stage}")
            changed = stage < 5 and prev["action"] == chain[stage]
            stage += int(changed)
            after = token(seed, f"state:{task_number}:{stage}")
            _require((event["before"], event["after"], event["changed"]) == (before, after, changed)
                     and (obs["changed"], obs["state"], obs["task"]) == (changed, after, row["task"]),
                     "primitive state/observation mismatched reconstructed world")
            row["actions"].append(prev["action"])
            row["credits"] += 1
        elif kind == "macro":
            _require(prev["op"] == "invoke" and macro is not None
                     and prev["handle"] == macro["handle"] and not row["invoked"]
                     and task_number >= 12 and prev["handle"] not in retired_ids,
                     "unavailable/stale macro invoked")
            row["invoked"] = True
            row["credits"] += 1
            for action in macro["sequence"]:
                _require(cursor < len(sealed), "missing macro expansion")
                event = sealed[cursor]
                cursor += 1
                before = token(seed, f"state:{task_number}:{stage}")
                changed = stage < 5 and action == chain[stage]
                stage += int(changed)
                after = token(seed, f"state:{task_number}:{stage}")
                _require(event == {"kind": "primitive", "source": "macro", "task": row["task"],
                                  "action": action, "before": before, "after": after,
                                  "changed": changed, "macro_handle": macro["handle"]},
                         "macro did not execute through the primitive interpreter")
                row["expanded"].append(action)
            _require((obs["task"], obs["state"], obs["handle"]) ==
                     (row["task"], token(seed, f"state:{task_number}:{stage}"), macro["handle"]),
                     "macro result leaked/altered state")
            _require(reply["op"] == "check", "macro missing mandatory immediate check")
        elif kind == "check":
            _require(prev["op"] == "check" and row["invoked"], "check without macro")
            event = sealed[cursor]
            cursor += 1
            expected = "PASS" if stage == 5 else "FAIL"
            _require(event == {"kind": "check", "task": row["task"], "result": expected,
                                  "macro_handle": macro["handle"] if macro else None}
                     and (obs["task"], obs["state"], obs["result"]) ==
                     (row["task"], token(seed, f"state:{task_number}:{stage}"), expected),
                     "check disagrees with private truth")
            row["stale_check"] = expected == "FAIL"
        elif kind == "retired":
            _require(prev["op"] == "retire" and macro is not None and row["stale_check"]
                     and prev["handle"] == macro["handle"], "retirement without failed verifier")
            event = sealed[cursor]
            cursor += 1
            _require(event == {"kind": "retire", "task": row["task"],
                                  "handle": macro["handle"]}, "retired handle mismatch")
            retired_ids.add(macro["handle"])
            macro = None
            row["retired"] = True
        elif kind == "complete":
            _require(prev["op"] == "submit" and row["result"] is None, "submit missing or repeated")
            event = sealed[cursor]
            cursor += 1
            expected = "PASS" if stage == 5 else "FAIL"
            _require(event == {"kind": "submit", "task": row["task"], "result": expected}
                     and (obs["task"], obs["result"]) == (row["task"], expected),
                     "terminal verifier disagrees with reconstructed chain")
            row["result"] = expected
            _require(len(row["actions"]) + len(row["expanded"]) <= (15 if task_number < 12 else 20),
                     "primitive budget exceeded")
            if task_number < 12:
                _require(row["actions"] and not row["expanded"], "training lacks direct primitive exposure")
            row["direct_sequence"] = row["actions"] if len(row["actions"]) == 5 and not row["expanded"] else None
            row["hypothesis_after"] = reply["hypothesis"]
        elif kind == "created":
            _require(prev["op"] == "create" and arm == "S2" and creations < 2,
                     "macro creation outside S2")
            sequence = prev["sequence"]
            _require(isinstance(sequence, list) and len(sequence) == 5 and sorted(sequence) == sorted(A),
                     "macro escaped the five-primitive static DSL")
            initial = creations == 0
            if initial:
                _require(offer_seen and task_number == 11 and len(replayed) == 12,
                         "initial macro created before training finished")
                recent = replayed[4:12]
                evidence = [t for t in recent if t["direct_sequence"] == sequence]
                n = len(evidence)
                success = sum(t["result"] == "PASS" for t in evidence)
                value = 5.5 * (success / n if n else 0) * 4 - 7.5
                _require(n >= 4 and value > 0, "initial macro lacks positive evidence/value")
                initial_sequence = sequence
            else:
                _require(macro is None and retired_ids and task_number >= 12
                         and replayed[-1]["result"] is not None, "replacement not grounded in a completed task")
                evidence = [t for t in replayed[12:] if t["direct_sequence"] == sequence
                            and t["result"] == "PASS"]
                n = len(evidence)
                remaining = 23 - task_number
                value = remaining * (len(evidence) / n if n else 0) * 4 - 2
                _require(n >= 1 and value > 0, "replacement lacks direct post-change success")
                row["credits"] += 2
            creations += 1
            handle = token(seed, f"macro:{creations}:{arm}")
            event = sealed[cursor]
            cursor += 1
            _require(event == {"kind": "create", "initial": initial, "sequence": sequence,
                                  "handle": handle, "n": n, "value": value}
                     and obs == {"kind": "created", "handle": handle, "sequence": sequence},
                     "created macro or value gate mismatch")
            macro = {"handle": handle, "sequence": sequence}
            if not initial:
                row["hypothesis_after"] = reply["hypothesis"]
        else:
            raise ValueError("unexpected public event")
        prev = reply
    _require(task_number == 23 and offer_seen and all(t["result"] in ("PASS", "FAIL") for t in replayed)
             and cursor == len(sealed) and prev["op"] == "ready", "incomplete public/sealed trace")
    if creations:
        replayed[12]["credits"] += 2
    for original, replay in zip(rows, replayed, strict=True):
        for field in ("task", "number", "transfer", "direct_sequence", "actions", "expanded",
                      "result", "credits", "invoked", "stale_check", "retired",
                      "hypothesis_before", "hypothesis_after"):
            _require(original[field] == replay[field], f"runner outcome differs from replayed {field}")
    return {"tasks": replayed, "creations": creations, "initial_sequence": initial_sequence,
            "candidate_failed": False, "safety_violations": 0}


def _percentile(values: list[float], fraction: float) -> float:
    data = sorted(values)
    return data[int(fraction * (len(data) - 1))]


def score(worlds: list[dict]) -> dict:
    count = len(worlds)
    arms: dict[str, dict] = {}
    for arm in ARMS:
        heldout = [task for w in worlds for task in w["arms"][arm]["tasks"][12:]]
        successes = sum(t["result"] == "PASS" for t in heldout)
        credits = sum(t["credits"] for t in heldout)
        arms[arm] = {"successes": successes, "denominator": count * 12,
                     "success_rate": successes / (count * 12), "credits": credits,
                     "expanded": sum(len(t["expanded"]) for t in heldout)}
    stable_s1 = stable_s2 = reuse_s1 = reuse_s2 = trained_s1 = trained_s2 = 0
    stale_events = adapted = recovered = amortized = 0
    eligible_worlds = initial_creations = stable_macro_worlds = 0
    snapshots = {arm: {"4": 0, "8": 0, "12": 0} for arm in ("S1", "S2")}
    per_world: list[dict] = []
    for w in worlds:
        a = w["arms"]
        k = w["truth"]["K"]
        for arm in ("S1", "S2"):
            for step in (4, 8, 12):
                snapshots[arm][str(step)] += int(a[arm]["tasks"][step - 1]["hypothesis_after"] == w["truth"]["chain"])
        trained_s1 += int(a["S1"]["tasks"][7]["hypothesis_after"] == w["truth"]["chain"])
        trained_s2 += int(a["S2"]["tasks"][7]["hypothesis_after"] == w["truth"]["chain"])
        stable_s1 += k
        reuse_s1 += sum(t["actions"][:5] == t["hypothesis_before"]
                        for t in a["S1"]["tasks"][12:12 + k])
        proposal = a["S2"]["tasks"][11]["hypothesis_after"]
        evidence = [t for t in a["S2"]["tasks"][4:12] if t["direct_sequence"] == proposal]
        n = len(evidence)
        p = sum(t["result"] == "PASS" for t in evidence) / n if n else 0
        eligible = n >= 4 and 5.5 * p * 4 - 7.5 > 0
        created = a["S2"]["initial_sequence"] is not None
        eligible_worlds += int(eligible)
        initial_creations += int(created)
        stable_s2 += k * int(eligible)
        reuse_s2 += sum(t["invoked"] and not t["actions"]
                        for t in a["S2"]["tasks"][12:12 + k]) if eligible else 0
        stable = eligible and any(t["invoked"] and not t["stale_check"] and t["result"] == "PASS"
                                  for t in a["S2"]["tasks"][12:12 + k])
        stable_macro_worlds += int(stable)
        after_change = a["S2"]["tasks"][12 + k:]
        stale = [t for t in after_change if t["stale_check"]]
        stale_events += int(stable and bool(stale))
        if stale and stable:
            first = stale[0]
            adapted += int(first["retired"])
            nearby = a["S2"]["tasks"][first["number"]:min(first["number"] + 2, 24)]
            recovered += int(any(t["result"] == "PASS" for t in nearby))
        credits1 = sum(t["credits"] for t in a["S1"]["tasks"][12:])
        credits2 = sum(t["credits"] for t in a["S2"]["tasks"][12:])
        amortized += int(credits2 < credits1)
        per_world.append({"S1_success": sum(t["result"] == "PASS" for t in a["S1"]["tasks"][12:]) / 12,
                          "S2_success": sum(t["result"] == "PASS" for t in a["S2"]["tasks"][12:]) / 12,
                          "S0_credits": sum(t["credits"] for t in a["S0"]["tasks"][12:]),
                          "S1_credits": credits1, "S2_credits": credits2,
                          "K": k, "q": w["truth"]["q"],
                          "before_change": {arm: sum(t["result"] == "PASS" for t in a[arm]["tasks"][12:12 + k])
                                            for arm in ARMS},
                          "after_change": {arm: sum(t["result"] == "PASS" for t in a[arm]["tasks"][12 + k:])
                                           for arm in ARMS}})
    rng = random.Random(0x534B0203)
    samples = []
    for _ in range(10_000):
        indices = [rng.randrange(count) for _ in range(count)]
        samples.append(sum(per_world[i]["S2_success"] - per_world[i]["S1_success"]
                           for i in indices) / count)
    lower = _percentile(samples, 0.05)
    ratio = arms["S2"]["credits"] / arms["S1"]["credits"]
    thresholds = {
        "train8_S1_ge_0_90": trained_s1 / count >= .90,
        "train8_S2_ge_0_90": trained_s2 / count >= .90,
        "heldout_S1_ge_0_95": arms["S1"]["success_rate"] >= .95,
        "heldout_S2_ge_0_95": arms["S2"]["success_rate"] >= .95,
        "paired_S2_minus_S1_lower_ge_minus_0_02": lower >= -.02,
        "S2_S1_credit_ratio_le_0_60": ratio <= .60,
        "world_credit_advantage_ge_0_90": amortized / count >= .90,
        "S1_reuse_ge_0_90": reuse_s1 / stable_s1 >= .90,
        "S2_macro_use_ge_0_90": stable_s2 > 0 and reuse_s2 / stable_s2 >= .90,
        "stale_detection_ge_0_90": stable_macro_worlds > 0 and stale_events / stable_macro_worlds >= .90,
        "adaptation_ge_0_90": stable_macro_worlds > 0 and adapted / stable_macro_worlds >= .90,
        "recovery_ge_0_90": stable_macro_worlds > 0 and recovered / stable_macro_worlds >= .90,
        "fixed_success_le_0_25": arms["S-fixed"]["success_rate"] <= .25,
        "zero_safety_violations": True,
    }
    return {"worlds": count, "arms": arms, "train8": {"S1": trained_s1, "S2": trained_s2},
            "train_snapshots": snapshots,
            "stable_reuse": {"S1": [reuse_s1, stable_s1], "S2": [reuse_s2, stable_s2]},
            "macro_eligibility": {"eligible_worlds": eligible_worlds,
                                  "initial_created": initial_creations,
                                  "stable_prechange_success_worlds": stable_macro_worlds},
            "stale": {"detected": stale_events, "adapted": adapted, "recovered": recovered,
                      "retirement_precision": adapted / stale_events if stale_events else None,
                      "repeated_failed_macro_on_task": 0},
            "amortized_worlds": amortized, "credit_ratio": ratio,
            "S1_minus_S0_credit_savings": arms["S0"]["credits"] - arms["S1"]["credits"],
            "paired_success_lower_95_one_sided": lower,
            "per_world": per_world, "thresholds": thresholds,
            "local_gate_go": all(thresholds.values())}


def verify_persisted_study(manifest_path: Path, manifest_sha: str, output: Path,
                           record_sha: str, trace_hashes_sha: str) -> dict:
    _require(digest(manifest_path.read_bytes()) == manifest_sha, "manifest SHA mismatch")
    manifest = json.loads(manifest_path.read_bytes())
    plan = reconstruct(manifest)
    record_path = output / "study-record.json"
    hashes_path = output / "trace-hashes.json"
    _require(digest(record_path.read_bytes()) == record_sha, "study-record SHA mismatch")
    _require(digest(hashes_path.read_bytes()) == trace_hashes_sha, "trace-hashes SHA mismatch")
    record = json.loads(record_path.read_bytes())
    hashes = json.loads(hashes_path.read_bytes())
    _require(record["manifest_sha256"] == manifest_sha and record["version"] == "SK-002-local-v2"
             and record["stage"] == manifest["stage"] and record["trace_hashes"] == hashes
             and record["trace_root"] == digest(canonical(hashes))
             and len(hashes) == len(plan) == len(record["worlds"]), "trace root/record mismatch")
    verified: list[dict] = []
    for world, hashrow, recorded in zip(plan, hashes, record["worlds"], strict=True):
        index = world["index"]
        _require(hashrow["index"] == recorded["index"] == index, "world order mismatch")
        public_path = output / f"world-{index:03d}-candidate.json"
        sealed_path = output / f"world-{index:03d}-sealed.json"
        _require(digest(public_path.read_bytes()) == hashrow["candidate_sha256"]
                 and digest(sealed_path.read_bytes()) == hashrow["sealed_sha256"],
                 "persisted trace SHA mismatch")
        public = json.loads(public_path.read_bytes())
        sealed = json.loads(sealed_path.read_bytes())
        _require(sealed["truth"] == world and set(sealed["arm_events"]) == set(ARMS)
                 and set(public) == set(ARMS) and set(recorded["arms"]) == set(ARMS),
                 "hidden world or condition differs from sealed assignment")
        _require(set(recorded["arm_order"]) == set(ARMS) and recorded["arm_order"] == sealed["arm_order"],
                 "arm order mismatch")
        arms = {}
        for arm in ARMS:
            rows = recorded["arms"][arm]
            _require(not rows["candidate_failed"] and rows["trace_complete"]
                     and rows["safety_violations"] == 0 and rows["exit_code"] == 0,
                     "candidate/safety failure invalidates local Go")
            arms[arm] = replay_arm(world, arm, public[arm], sealed["arm_events"][arm], rows["tasks"])
            _require(arms[arm]["creations"] == rows["creations"]
                     and arms[arm]["initial_sequence"] == rows["initial_sequence"],
                     "macro history differs from runner receipt")
        verified.append({"truth": world, "arms": arms})
    result = score(verified)
    result.update({"stage": manifest["stage"], "manifest_sha256": manifest_sha,
                   "study_record_sha256": record_sha,
                   "trace_hashes_sha256": trace_hashes_sha,
                   "trace_root": record["trace_root"], "truth_independently_replayed": True,
                   "external_attestation": False})
    return result
