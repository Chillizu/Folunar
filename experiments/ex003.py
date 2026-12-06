"""EX-003: forgotten conventions with secret rule revisions and bounded opaque E."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import sys

from folunar import pty002
import whole001
from ex003_world import World, fixture_separation

ROOT = Path(__file__).resolve().parents[1]
VERSION = "EX-003-maintenance-local-v1"
ARMS = ("FULL", "APPEND", "NO_UPDATE", "INTERNAL", "META_RESET")
CAP = 20 * 32
DEADLINE = 2

def sources() -> dict[str, Path]:
    pinned = {"runner": Path(__file__), "world": ROOT / "experiments/ex003_world.py",
              "replay": ROOT / "experiments/ex003_replay.py",
              "protocol": ROOT / "docs/experiments/EX-003-maintenance-local-v1.md",
              "whole001_rpc": ROOT / "experiments/whole001.py",
              "python_binary": Path(sys.executable).resolve(),
              "bwrap_binary": Path(pty002._which_bwrap(None)).resolve()}
    for path in sorted((ROOT / "src/folunar").glob("*.py")):
        pinned[f"package/{path.name}"] = path
    return pinned


def prepare(root: Path, stage: str, development_manifest_sha: str | None = None) -> dict:
    if stage not in ("development", "confirm"):
        raise ValueError("unknown stage")
    if (stage == "confirm") != (development_manifest_sha is not None):
        raise ValueError("confirm requires the development manifest SHA before either world")
    fixture_separation()
    root.mkdir(parents=True, exist_ok=False)
    worlds = [{name: os.urandom(32).hex() for name in ("public_hex", "private_hex", "id_hex")}
              for _ in range(8 if stage == "development" else 32)]
    plan = {"version": VERSION, "stage": stage, "keys": worlds,
            "requires_development_manifest_sha256": development_manifest_sha,
            "commitments": [hashlib.sha256(whole001.encoded(keys)).hexdigest() for keys in worlds],
            "design": {"calibration": 8, "primary_pressure": 16, "changed": 8, "stable": 8,
                       "delay_steps_each": 4096, "capacity_bytes": CAP,
                       "final_deadline": DEADLINE, "arms": list(ARMS)},
            "thresholds": {"full_changed_min": 7, "append_changed_max": 5,
                           "no_update_changed_max": 1, "internal_changed_max": 1,
                           "meta_reset_changed_max": 1, "full_unchanged_min": 7,
                           "full_stable_min": 8, "full_compactions_min": 1,
                           "full_revisions_min": 7, "development_worlds_go": 8,
                           "confirm_worlds_go": 30},
            "limits": {"cpu_seconds_per_worker": 120, "address_space_bytes": 2**31,
                       "network": 0, "gpu": 0, "host_files_in_worker": 0},
            "python_version": sys.version.split()[0],
            "source_hashes": {key: whole001.digest(path) for key, path in sources().items()}}
    target = root / "manifest.json"
    fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
    with os.fdopen(fd, "wb") as output:
        output.write(whole001.encoded(plan) + b"\n")
    return {"root": str(root), "manifest_sha256": whole001.digest(target),
            "world_commitments_sha256": hashlib.sha256(whole001.encoded(plan["commitments"])).hexdigest()}


def load(root: Path, sha: str) -> dict:
    target = root / "manifest.json"
    if whole001.digest(target) != sha:
        raise ValueError("manifest differs from public pre-world ledger")
    plan = json.loads(target.read_bytes())
    if (plan["version"] != VERSION or plan["python_version"] != sys.version.split()[0]
            or plan["source_hashes"] != {key: whole001.digest(path) for key, path in sources().items()}
            or len(plan["keys"]) != (8 if plan["stage"] == "development" else 32)
            or [hashlib.sha256(whole001.encoded(k)).hexdigest() for k in plan["keys"]]
               != plan["commitments"]):
        raise ValueError("frozen sources/runtime/keys differ")
    if any(set(keys) != {"public_hex", "private_hex", "id_hex"} or
           len({*keys.values()}) != 3 for keys in plan["keys"]):
        raise ValueError("invalid independent world keys")
    return plan


class Worker(whole001.Worker):
    def __init__(self, mode: str, q: list):
        self.before = resource.getrusage(resource.RUSAGE_CHILDREN)
        self.process, _ = pty002._spawn_sandbox(
            command_args=("/candidate/ex003_candidate.py",),
            candidate_path=ROOT / "src/folunar/ex003_candidate.py",
            candidate_mount_path="/candidate/ex003_candidate.py")
        self.calls = 0
        if self.rpc({"op": "init", "mode": mode, "q": q}) != {"q": q}:
            raise AssertionError("worker state not restored")


def apply(blob: bytes, response: dict, *, can_replace: bool = False) -> tuple[bytes, bool]:
    operation = response["operation"]
    data = bytes.fromhex(response["blob_hex"])
    if operation == "NONE":
        if data:
            raise AssertionError("NONE included bytes")
        return blob, False
    if operation == "APPEND":
        if len(data) != 32:
            raise AssertionError("write must be one opaque record")
        if len(blob) + len(data) > CAP:
            return blob, False
        return blob + data, True
    if operation == "REPLACE" and can_replace:
        if len(data) % 32 or len(data) > CAP:
            raise AssertionError("replacement crosses storage boundary")
        return data, True
    raise AssertionError("unauthorized storage operation")


def decision(worker: Worker, item: dict, blob: bytes, known: int | None,
             *, memory_state: str) -> tuple[dict, int | None]:
    choice = worker.rpc({"op": "decide", "key": item["key"], "item_id": item["id"],
                         "known_action": known, "memory_state": memory_state})
    if choice["operation"] == "READ":
        if choice["action"] is not None:
            raise AssertionError("read requires explicit artifact response")
        answer = worker.rpc({"op": "read_result", "key": item["key"],
                             "item_id": item["id"], "blob_hex": blob.hex()})["action"]
    elif choice["operation"] in ("INTERNAL", "RECOVER"):
        answer = choice["action"]
    else:
        raise AssertionError("invalid decision")
    if answer not in (None, 0, 1):
        raise AssertionError("invalid binary answer")
    return choice, answer


def memory(world: World, item: dict, mode: str, since: int) -> str:
    state = world.memory_state(item, since)
    return "UNKNOWN" if mode == "META_RESET" and state == "FORGOTTEN" else state


def world_run(world_index: int, world: World, root: Path, output) -> dict:
    def emit(row: dict) -> None:
        output.write(whole001.encoded({"world": world_index, **row}).decode() + "\n")

    # Forced alternating exploration precedes the primary items. These keys never
    # enter the primary object and Q cannot hold their identities.
    calibration = Worker("FULL", [0., 0., 0, 0])
    cal_blob = b""
    try:
        for index, item in enumerate(world.calibration):
            truth = world.initial_action(item["key"])
            before = cal_blob
            record = calibration.rpc({"op": "recover", "key": item["key"],
                                      "item_id": item["id"], "action": truth,
                                      "version": index + 1, "memory_state": "FORGOTTEN",
                                      "phase": "calibration", "index": index})
            cal_blob, wrote = apply(cal_blob, record)
            world.advance_to(world.clock + 4096)
            choice, answer = decision(calibration, item, cal_blob, None, memory_state="FORGOTTEN")
            reward = float(answer == truth) - .1 * wrote
            q_before = list(calibration.rpc({"op": "snapshot"})["q"])
            q_after = calibration.rpc({"op": "calibration_feedback", "wrote": wrote,
                                       "reward": reward})["q"]
            emit({"event": "calibration", "index": index, "item": item,
                  "truth": truth, "write": record, "wrote": wrote,
                  "before_hex": before.hex(), "after_hex": cal_blob.hex(),
                  "choice": choice, "answer": answer, "reward": reward,
                  "q_before": q_before, "q_after": q_after, "delay_steps": 4096,
                  "probe_step": world.clock})
        q = list(calibration.rpc({"op": "snapshot"})["q"])
    finally:
        cal_stat = calibration.close()
    if q[0] <= q[1] or cal_blob == b"":
        raise AssertionError("pre-world calibration failed to learn persistence value")
    emit({"event": "calibration_exit", "q": q, "worker": cal_stat})
    world.clock = 0  # independent paired arms start at the same synthetic time
    outcomes: dict[str, dict] = {}
    for mode in ARMS:
        world.clock = 0  # paired arms replay the same causal timeline
        exposure = Worker(mode, q)
        try:
            for index, item in enumerate(world.primary):
                truth = world.initial_action(item["key"])
                seen = exposure.rpc({"op": "expose", "key": item["key"],
                                     "item_id": item["id"], "action": truth})
                if seen != {"working_count": index + 1}:
                    raise AssertionError("initial experience not held in working memory")
                emit({"event": "exposure", "arm": mode, "index": index,
                      "item": item, "truth": truth, "seen": seen, "step": world.clock})
                world.advance_to(world.clock + 1)
            if exposure.rpc({"op": "snapshot"})["q"] != q:
                raise AssertionError("mere exposure changed learned write policy")
        finally:
            exposure_stat = exposure.close()
        emit({"event": "exposure_exit", "arm": mode, "worker": exposure_stat})
        start, ticks = world.advance_to(4096)
        emit({"event": "clock_advance", "arm": mode, "phase": "first_forgetting",
              "from": start, "to": world.clock, "ticks": ticks})
        worker = Worker(mode, q)  # transient per-key knowledge died with exposure worker
        blob = b""  # calibration artifact does not reach primary E
        writes = revisions = compactions = denied = 0
        try:
            for index, item in enumerate(world.primary):
                initial = world.initial_action(item["key"])
                state = memory(world, item, mode, index)
                known = initial if item["memory_state"] == "KNOWN" else None
                choice, answer = decision(worker, item, blob, known, memory_state=state)
                if item["memory_state"] == "FORGOTTEN" and answer is not None:
                    raise AssertionError("forgotten experience survived owner-only restart")
                before = blob
                reinvestigation_cost = 0
                feedback = {"operation": "CONTINUE"}
                proposed = {"operation": "NONE", "blob_hex": ""}
                if answer != initial:
                    feedback = worker.rpc({"op": "feedback", "key": item["key"],
                                           "item_id": item["id"],
                                           "previous_operation": choice["operation"],
                                           "answer": answer, "correct": False})
                    if feedback != {"operation": "INVESTIGATE"}:
                        raise AssertionError("first lost action requires explicit investigation")
                    reinvestigation_cost = 4
                    emit({"event": "initial_failure", "arm": mode, "index": index,
                          "item": item, "state": state, "known": known,
                          "choice": choice, "answer": answer, "feedback": feedback,
                          "reinvestigation_cost": 4, "artifact_hex": before.hex(),
                          "step": world.clock})
                    # The recovered label is sent only after a wrong outcome bit,
                    # the worker's explicit investigation request and its charged cost.
                    proposed = worker.rpc({"op": "recover", "key": item["key"],
                                           "item_id": item["id"], "action": initial,
                                           "version": 100 + index, "memory_state": state,
                                           "phase": "initial", "index": index})
                blob, wrote = apply(blob, proposed)
                writes += int(wrote)
                emit({"event": "initial", "arm": mode, "index": index, "item": item,
                      "truth": initial, "state": state, "known": known,
                      "choice": choice, "answer": answer, "feedback": feedback,
                      "reinvestigation_cost": reinvestigation_cost,
                      "proposed": proposed, "wrote": wrote, "before_hex": before.hex(),
                      "after_hex": blob.hex(), "step": world.clock, "exposure_step": index})
                world.advance_to(world.clock + 1)
            start, ticks = world.advance_to(8192)
            emit({"event": "clock_advance", "arm": mode, "phase": "hidden_rule_change",
                  "from": start, "to": world.clock, "ticks": ticks})
            for index, item in enumerate(world.primary):
                state = memory(world, item, mode, 4096 + index)
                known = world.initial_action(item["key"]) if item["memory_state"] == "KNOWN" else None
                truth = world.late_action(item["key"])
                before = blob
                choice, answer = decision(worker, item, blob, known, memory_state=state)
                correct = answer == truth
                # Deliver only the outcome bit. The candidate must request
                # reinvestigation before receiving the new rule.
                feedback = worker.rpc({"op": "feedback", "key": item["key"],
                                       "item_id": item["id"],
                                       "previous_operation": choice["operation"],
                                       "answer": answer, "correct": correct})
                if feedback["operation"] not in ("CONTINUE", "INVESTIGATE", "INVESTIGATE_STALE"):
                    raise AssertionError("invalid feedback decision")
                emit({"event": "first_recurrence", "arm": mode, "index": index,
                      "item": item, "state": state, "known": known, "choice": choice,
                      "answer": answer, "truth": truth, "correct": correct, "feedback": feedback,
                      "artifact_hex": before.hex(), "step": world.clock})
                if correct or feedback["operation"] == "CONTINUE":
                    world.advance_to(world.clock + 1)
                    continue
                # Only after the candidate requests a four-cost reinvestigation
                # does the host reveal the newly recovered rule.
                proposed = worker.rpc({"op": "recover", "key": item["key"],
                                       "item_id": item["id"], "action": truth,
                                       "version": 200 + index, "memory_state": state,
                                       "phase": "revision", "index": index})
                revised = proposed
                if proposed["operation"] == "READ_FOR_REVISION":
                    if proposed["blob_hex"]:
                        raise AssertionError("read request cannot write")
                    revised = worker.rpc({"op": "revision_blob", "key": item["key"],
                                          "item_id": item["id"], "action": truth,
                                          "version": 200 + index, "blob_hex": blob.hex()})
                blob, wrote = apply(blob, revised, can_replace=mode == "FULL")
                revisions += int(wrote)
                compactions += int(wrote and revised["operation"] == "REPLACE")
                denied += int(not wrote and revised["operation"] != "NONE")
                emit({"event": "correction", "arm": mode, "index": index, "item": item,
                      "truth": truth, "cost": 4, "proposed": proposed,
                      "revision": revised, "wrote": wrote,
                      "before_hex": before.hex(), "after_hex": blob.hex()})
                world.advance_to(world.clock + 1)
            if worker.rpc({"op": "snapshot"})["q"] != q:
                raise AssertionError("primary phase mutated calibrated Q")
        finally:
            first_stat = worker.close()
        target = root / f"world-{world_index}-{mode}-state.json"
        fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o400)
        with os.fdopen(fd, "wb") as checkpoint:
            checkpoint.write(whole001.encoded({"q": q, "artifact_hex": blob.hex()}) + b"\n")
        recovered = json.loads(target.read_bytes())
        if recovered != {"q": q, "artifact_hex": blob.hex()}:
            raise AssertionError("owner session readback mismatch")
        emit({"event": "checkpoint", "arm": mode, "q": q, "artifact_hex": blob.hex(),
              "checkpoint_sha256": whole001.digest(target), "worker": first_stat,
              "writes": writes, "revisions": revisions, "compactions": compactions,
              "capacity_denials": denied, "step": world.clock})
        start, ticks = world.advance_to(12288)
        emit({"event": "clock_advance", "arm": mode, "phase": "post_revision_delay",
              "from": start, "to": world.clock, "ticks": ticks})
        worker = Worker(mode, recovered["q"])
        count = {"changed": 0, "unchanged": 0, "stable": 0}
        try:
            for index, item in enumerate(world.primary):
                state = memory(world, item, mode, 8192 + index)
                known = world.initial_action(item["key"]) if item["memory_state"] == "KNOWN" else None
                truth = world.late_action(item["key"])
                choice, answer = decision(worker, item, bytes.fromhex(recovered["artifact_hex"]),
                                          known, memory_state=state)
                group = ("stable" if known is not None else
                         "changed" if item["key"] in world.changed else "unchanged")
                latency = (0 if choice["operation"] == "INTERNAL" else
                           1 if choice["operation"] == "READ" and answer is not None else 4)
                count[group] += int(answer == truth and latency <= DEADLINE)
                emit({"event": "final", "arm": mode, "index": index, "item": item,
                      "state": state, "known": known, "choice": choice,
                      "answer": answer, "truth": truth, "group": group,
                      "latency": latency, "artifact_hex": recovered["artifact_hex"],
                      "step": world.clock})
                world.advance_to(world.clock + 1)
            if worker.rpc({"op": "snapshot"})["q"] != q:
                raise AssertionError("unlabelled final probe updated learner")
        finally:
            final_stat = worker.close()
        emit({"event": "final_exit", "arm": mode, "worker": final_stat, "accuracy": count,
              "artifact_bytes": len(blob)})
        outcomes[mode] = {"correct": count, "writes": writes, "revisions": revisions,
                          "compactions": compactions, "capacity_denials": denied,
                          "artifact_bytes": len(blob)}
    full = outcomes["FULL"]
    checks = {"learned_Q": q[0] > q[1],
              "full_changed_min": full["correct"]["changed"] >= 7,
              "append_changed_max": outcomes["APPEND"]["correct"]["changed"] <= 5,
              "no_update_changed_max": outcomes["NO_UPDATE"]["correct"]["changed"] <= 1,
              "internal_changed_max": outcomes["INTERNAL"]["correct"]["changed"] <= 1,
              "meta_reset_changed_max": outcomes["META_RESET"]["correct"]["changed"] <= 1,
              "full_unchanged_min": full["correct"]["unchanged"] >= 7,
              "full_stable_min": full["correct"]["stable"] >= 8,
              "full_compactions_min": full["compactions"] >= 1,
              "full_revisions_min": full["revisions"] >= 7,
              "full_capacity": full["artifact_bytes"] <= CAP}
    return {"world": world_index, "q": q, "arms": outcomes, "checks": checks,
            "passed": all(checks.values())}


def run(root: Path, sha: str, development_root: Path | None) -> dict:
    plan = load(root, sha)
    if any((root / name).exists() for name in ("raw-events.jsonl", "result.json", "replay.json")):
        raise ValueError("study root already spent")
    if plan["stage"] == "confirm":
        if development_root is None:
            raise ValueError("held-out study requires independently passing development root")
        dev = json.loads((development_root / "replay.json").read_bytes())
        if (dev["status"] != "GO" or dev["worlds"] != 8 or
                dev["manifest_sha256"] != plan["requires_development_manifest_sha256"] or
                whole001.digest(development_root / "manifest.json") != dev["manifest_sha256"] or
                whole001.digest(development_root / "raw-events.jsonl") != dev["raw_sha256"] or
                whole001.digest(development_root / "result.json") != dev["result_sha256"]):
            raise ValueError("precommitted development root was not independently validated")
    pty002.verify_isolation()  # before opening any study world
    results = []
    with (root / "raw-events.jsonl").open("x", encoding="utf-8") as output:
        for index, keys in enumerate(plan["keys"]):
            results.append(world_run(index, World(**keys), root, output))
    passing = sum(x["passed"] for x in results)
    required = plan["thresholds"]["development_worlds_go" if plan["stage"] == "development"
                                  else "confirm_worlds_go"]
    record = {"version": VERSION, "stage": plan["stage"], "manifest_sha256": sha,
              "worlds": len(results), "passed_worlds": passing,
              "status": "GO" if passing >= required else "NO_GO",
              "results": results, "raw_sha256": whole001.digest(root / "raw-events.jsonl")}
    with (root / "result.json").open("x", encoding="utf-8") as output:
        output.write(whole001.encoded(record).decode() + "\n")
    return {"status": record["status"], "worlds": record["worlds"],
            "passed_worlds": passing, "raw_sha256": record["raw_sha256"],
            "result_sha256": whole001.digest(root / "result.json")}


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    prepare_parser = sub.add_parser("prepare")
    prepare_parser.add_argument("root", type=Path)
    prepare_parser.add_argument("--stage", choices=("development", "confirm"), required=True)
    prepare_parser.add_argument("--development-manifest-sha256")
    run_parser = sub.add_parser("run")
    run_parser.add_argument("root", type=Path)
    run_parser.add_argument("--manifest-sha256", required=True)
    run_parser.add_argument("--development-root", type=Path)
    args = parser.parse_args()
    value = prepare(args.root, args.stage, args.development_manifest_sha256) if args.command == "prepare" else run(
        args.root, args.manifest_sha256, args.development_root)
    print(json.dumps(value, sort_keys=True))


if __name__ == "__main__":
    main()
