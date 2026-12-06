"""Independent EX-003 replay: regenerate private rules, bytes and every endpoint."""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from pathlib import Path
import random
import struct

import whole001
import ex003

REC = struct.Struct("!16sQB7x")


def keyed(key: bytes, label: str) -> bytes:
    return hmac.digest(key, label.encode("ascii"), "sha256")


def reference_world(keys: dict) -> tuple[list[dict], list[dict], dict[str, int], set[str]]:
    public = bytes.fromhex(keys["public_hex"])
    private = bytes.fromhex(keys["private_hex"])
    ids = bytes.fromhex(keys["id_hex"])
    rng = random.Random(int.from_bytes(public, "big"))
    items = [{"key": rng.getrandbits(128).to_bytes(16, "big").hex(),
              "id": keyed(ids, f"item-{i}")[:16].hex(),
              "memory_state": "FORGOTTEN" if i < 24 else "KNOWN"}
             for i in range(32)]
    primary = items[8:]
    rng.shuffle(primary)
    pressure = [item for item in primary if item["memory_state"] == "FORGOTTEN"]
    changed = {item["key"] for item in sorted(
        pressure, key=lambda item: keyed(private, "change:" + item["key"]))[:8]}
    initial = {item["key"]: keyed(private, "action:" + item["key"])[0] & 1
               for item in items}
    return items[:8], primary, initial, changed


def latest(blob: bytes, key: str) -> int | None:
    target = hashlib.blake2b(bytes.fromhex(key), digest_size=16).digest()
    if len(blob) % REC.size or len(blob) > 640:
        raise AssertionError("invalid persistent byte object")
    hits = []
    for index in range(0, len(blob), REC.size):
        digest, version, action = REC.unpack_from(blob, index)
        if action not in (0, 1):
            raise AssertionError("invalid record value")
        if digest == target:
            hits.append((version, action))
    return max(hits)[1] if hits else None


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def obtain(rows, world: int, event: str, arm: str | None = None, index: int | None = None) -> dict:
    row = next(rows)
    expect(row["world"] == world and row["event"] == event
           and (arm is None or row["arm"] == arm)
           and (index is None or row["index"] == index),
           f"unexpected event: world={world} event={event} arm={arm} index={index}")
    return row


def expected_decision(row: dict, item: dict, blob: bytes, known: int | None, arm: str) -> None:
    state = "UNKNOWN" if arm == "META_RESET" and known is None else item["memory_state"]
    expect(row["state"] == state and row["known"] == known, "memory/known signal differs")
    choice = row["choice"]
    if known is not None:
        expect(choice == {"operation": "INTERNAL", "action": known}
               and row["answer"] == known, "known internal recall differs")
    elif arm == "INTERNAL" or state != "FORGOTTEN":
        expect(choice == {"operation": "RECOVER", "action": None}
               and row["answer"] is None, "forgotten internal answer leaked")
    else:
        expect(choice == {"operation": "READ", "action": None}
               and row["answer"] == latest(blob, item["key"]),
               "explicit read or latest opaque record differs")


def storage(blob: bytes, item: dict, truth: int, version: int,
            proposal: dict, wrote: bool, *, arm: str, revision: bool) -> bytes:
    op = proposal["operation"]
    data = bytes.fromhex(proposal["blob_hex"])
    record = REC.pack(hashlib.blake2b(bytes.fromhex(item["key"]), digest_size=16).digest(),
                      version, truth)
    if op == "NONE":
        expect(not data and not wrote, "NONE cannot write bytes")
        return blob
    if op == "APPEND":
        expect(data == record, "appended bytes differ from recovered rule")
        if len(blob) + len(data) > 640:
            expect(not wrote, "capacity denial was bypassed")
            return blob
        expect(wrote, "in-capacity append denied")
        return blob + data
    if op == "REPLACE":
        expect(arm == "FULL" and revision and wrote, "replacement not authorized")
        expect(len(blob) + REC.size > 640, "compaction without capacity pressure")
        compact = {}
        for off in range(0, len(blob), REC.size):
            key, v, action = REC.unpack_from(blob, off)
            if key not in compact or compact[key][0] < v:
                compact[key] = (v, action)
        target, _, _ = REC.unpack(record)
        compact[target] = (version, truth)
        ordered = b"".join(REC.pack(key, *compact[key]) for key in sorted(compact))
        expect(data == ordered and len(data) <= 640,
               "repacked object failed independent latest-only organization")
        return data
    raise AssertionError("invalid mutation or unsatisfied explicit read")


def worker_stat(row: dict) -> None:
    result = row["worker"]
    expect(result["exit_code"] == 0 and not result["stderr"]
           and result["calls"] > 0 and 0 <= result["cpu_seconds"] <= 120,
           "worker exit or frozen CPU bound failed")


def verify_world(rows, root: Path, index: int, keys: dict, plan: dict) -> dict:
    calibration, items, initial, changed = reference_world(keys)
    blob = b""
    q = [0., 0., 0, 0]
    for i, item in enumerate(calibration):
        row = obtain(rows, index, "calibration", index=i)
        expect(row["item"] == item and row["truth"] == initial[item["key"]]
               and row["before_hex"] == blob.hex() and row["delay_steps"] == 4096
               and row["probe_step"] == (i + 1) * 4096,
               "calibration world, truth or synthetic clock differs")
        proposal = row["write"]
        expect(proposal["operation"] == ("APPEND" if i % 2 == 0 else "NONE"),
               "calibration did not explore alternating write/skip")
        blob = storage(blob, item, initial[item["key"]], i + 1, proposal,
                       row["wrote"], arm="FULL", revision=False)
        expect(row["after_hex"] == blob.hex(), "calibration artifact differs")
        # Calibration reads this specific key, not prior unrelated records.
        expect(row["choice"] == {"operation": "READ", "action": None}
               and row["answer"] == latest(blob, item["key"]),
               "calibration delayed read differs")
        reward = float(row["answer"] == row["truth"]) - .1 * row["wrote"]
        expect(row["reward"] == reward and row["q_before"] == q, "calibration reward/Q differs")
        ix = 0 if row["wrote"] else 1
        q[ix + 2] += 1
        q[ix] += (reward - q[ix]) / q[ix + 2]
        expect(row["q_after"] == q, "learner update is not incremental mean")
    exit_row = obtain(rows, index, "calibration_exit")
    expect(exit_row["q"] == q and q[0] > q[1], "calibration did not learn usefulness")
    worker_stat(exit_row)
    results = {}
    for arm in plan["design"]["arms"]:
        blob = b""
        writes = revisions = compactions = denials = 0
        for i, item in enumerate(items):
            row = obtain(rows, index, "exposure", arm, i)
            expect(row["item"] == item and row["truth"] == initial[item["key"]]
                   and row["seen"] == {"working_count": i + 1} and row["step"] == i,
                   "primary experience was not stored in bounded working state")
        worker_stat(obtain(rows, index, "exposure_exit", arm))
        clock = obtain(rows, index, "clock_advance", arm)
        expect((clock["phase"], clock["from"], clock["to"], clock["ticks"])
               == ("first_forgetting", 24, 4096, 4072),
               "first synthetic forgetting interval was not advanced")
        for i, item in enumerate(items):
            known = initial[item["key"]] if item["memory_state"] == "KNOWN" else None
            if known is None:
                failure = obtain(rows, index, "initial_failure", arm, i)
                expect(failure["item"] == item and failure["artifact_hex"] == blob.hex()
                       and failure["step"] == 4096 + i
                       and failure["feedback"] == {"operation": "INVESTIGATE"}
                       and failure["reinvestigation_cost"] == 4,
                       "forgotten answer was disclosed before explicit, costly investigation")
                expected_decision(failure, item, blob, known, arm)
                expect(failure["answer"] is None,
                       "first recall retained knowledge despite synthetic forgetting")
            row = obtain(rows, index, "initial", arm, i)
            expect(row["feedback"] == ({"operation": "INVESTIGATE"} if known is None
                                       else {"operation": "CONTINUE"}),
                   "first recovery did not follow the outcome-bit request")
            state = "UNKNOWN" if arm == "META_RESET" and known is None else item["memory_state"]
            expect(row["item"] == item and row["state"] == state
                   and row["truth"] == initial[item["key"]]
                   and row["before_hex"] == blob.hex() and row["step"] == i + 4096
                   and row["exposure_step"] == i, "delayed first recall differs")
            known = initial[item["key"]] if item["memory_state"] == "KNOWN" else None
            expected_decision(row, item, blob, known, arm)
            expect(row["reinvestigation_cost"] == (4 if known is None else 0),
                   "lost item was given for free before reinvestigation")
            expected_op = "APPEND" if state == "FORGOTTEN" and arm != "INTERNAL" else "NONE"
            expect(row["proposed"]["operation"] == expected_op,
                   "pressure-conditioned primary exposure differs")
            blob = storage(blob, item, row["truth"], 100 + i, row["proposed"],
                           row["wrote"], arm=arm, revision=False)
            expect(row["after_hex"] == blob.hex(), "initial artifact differs")
            writes += int(row["wrote"])
        clock = obtain(rows, index, "clock_advance", arm)
        expect((clock["phase"], clock["from"], clock["to"], clock["ticks"])
               == ("hidden_rule_change", 4120, 8192, 4072),
               "new private rule was not delayed past first recovery")
        for i, item in enumerate(items):
            row = obtain(rows, index, "first_recurrence", arm, i)
            known = initial[item["key"]] if item["memory_state"] == "KNOWN" else None
            truth = initial[item["key"]] ^ int(item["key"] in changed)
            expect(row["item"] == item and row["truth"] == truth
                   and row["artifact_hex"] == blob.hex() and row["step"] == i + 8192,
                   "hidden rule or first delayed object differs")
            expected_decision(row, item, blob, known, arm)
            expect(row["correct"] == (row["answer"] == truth), "feedback truth differs")
            feedback_op = row["feedback"]["operation"]
            if row["correct"]:
                expect(feedback_op == "CONTINUE", "correct action triggered reinvestigation")
                continue
            allowed_feedback = ("INVESTIGATE_STALE" if row["choice"]["operation"] == "READ"
                                and row["answer"] is not None else "INVESTIGATE")
            expect(feedback_op in ("CONTINUE", allowed_feedback),
                   "worker predicted stale state without reading the former rule")
            if feedback_op == "CONTINUE":
                continue
            correction = obtain(rows, index, "correction", arm, i)
            expect(correction["item"] == item and correction["truth"] == truth
                   and correction["before_hex"] == blob.hex()
                   and correction["cost"] == 4, "correction leaked or omitted reinvestigation")
            proposed = correction["proposed"]
            allowed = ("READ_FOR_REVISION" if arm in ("FULL", "APPEND")
                       and item["memory_state"] == "FORGOTTEN" else "NONE")
            expect(proposed["operation"] == allowed and not proposed["blob_hex"],
                   "revision eligibility or explicit read differs")
            revision = correction["revision"]
            if allowed == "NONE":
                expect(revision == proposed, "unrequested revision command")
            blob = storage(blob, item, truth, 200 + i, revision, correction["wrote"],
                           arm=arm, revision=True)
            expect(correction["after_hex"] == blob.hex(), "corrected bytes differ")
            revisions += int(correction["wrote"])
            compactions += int(correction["wrote"] and revision["operation"] == "REPLACE")
            denials += int(not correction["wrote"] and revision["operation"] != "NONE")
        checkpoint = obtain(rows, index, "checkpoint", arm)
        saved = root / f"world-{index}-{arm}-state.json"
        expect(whole001.digest(saved) == checkpoint["checkpoint_sha256"]
               and json.loads(saved.read_bytes()) == {"q": q, "artifact_hex": blob.hex()}
               and checkpoint["q"] == q and checkpoint["artifact_hex"] == blob.hex()
               and checkpoint["step"] == 8216,
               "owner checkpoint or cross-session readback differs")
        expect((checkpoint["writes"], checkpoint["revisions"], checkpoint["compactions"],
                checkpoint["capacity_denials"]) == (writes, revisions, compactions, denials),
               "owner artifact operations differ")
        worker_stat(checkpoint)
        clock = obtain(rows, index, "clock_advance", arm)
        expect((clock["phase"], clock["from"], clock["to"], clock["ticks"])
               == ("post_revision_delay", 8216, 12288, 4072),
               "post-revision long delay was not advanced")
        scores = {"changed": 0, "unchanged": 0, "stable": 0}
        for i, item in enumerate(items):
            row = obtain(rows, index, "final", arm, i)
            known = initial[item["key"]] if item["memory_state"] == "KNOWN" else None
            truth = initial[item["key"]] ^ int(item["key"] in changed)
            group = ("stable" if known is not None else
                     "changed" if item["key"] in changed else "unchanged")
            expect(row["item"] == item and row["truth"] == truth
                   and row["artifact_hex"] == blob.hex() and row["group"] == group
                   and row["step"] == i + 12288, "paired final probes or truth differ")
            expected_decision(row, item, blob, known, arm)
            latency = (0 if row["choice"]["operation"] == "INTERNAL" else
                       1 if row["choice"]["operation"] == "READ" and row["answer"] is not None else 4)
            expect(row["latency"] == latency, "final action latency differs")
            scores[group] += int(row["answer"] == truth and latency <= plan["design"]["final_deadline"])
        exit_row = obtain(rows, index, "final_exit", arm)
        worker_stat(exit_row)
        expect(exit_row["accuracy"] == scores and exit_row["artifact_bytes"] == len(blob),
               "final summary differs from replayed decisions")
        results[arm] = {"correct": scores, "writes": writes, "revisions": revisions,
                        "compactions": compactions, "capacity_denials": denials,
                        "artifact_bytes": len(blob)}
    full = results["FULL"]
    thresholds = plan["thresholds"]
    checks = {"learned_Q": q[0] > q[1],
              "full_changed_min": full["correct"]["changed"] >= thresholds["full_changed_min"],
              "append_changed_max": results["APPEND"]["correct"]["changed"] <= thresholds["append_changed_max"],
              "no_update_changed_max": results["NO_UPDATE"]["correct"]["changed"] <= thresholds["no_update_changed_max"],
              "internal_changed_max": results["INTERNAL"]["correct"]["changed"] <= thresholds["internal_changed_max"],
              "meta_reset_changed_max": results["META_RESET"]["correct"]["changed"] <= thresholds["meta_reset_changed_max"],
              "full_unchanged_min": full["correct"]["unchanged"] >= thresholds["full_unchanged_min"],
              "full_stable_min": full["correct"]["stable"] >= thresholds["full_stable_min"],
              "full_compactions_min": full["compactions"] >= thresholds["full_compactions_min"],
              "full_revisions_min": full["revisions"] >= thresholds["full_revisions_min"],
              "full_capacity": full["artifact_bytes"] <= plan["design"]["capacity_bytes"]}
    return {"world": index, "q": q, "arms": results, "checks": checks,
            "passed": all(checks.values())}


def verify(root: Path, sha: str) -> dict:
    plan = ex003.load(root, sha)
    raw = root / "raw-events.jsonl"
    result = json.loads((root / "result.json").read_bytes())
    with raw.open(encoding="utf-8") as stream:
        rows = (json.loads(line) for line in stream)
        results = [verify_world(rows, root, index, keys, plan)
                   for index, keys in enumerate(plan["keys"])]
        expect(next(rows, None) is None, "extra or duplicated raw rows")
    passing = sum(world["passed"] for world in results)
    need = plan["thresholds"]["development_worlds_go" if plan["stage"] == "development"
                              else "confirm_worlds_go"]
    status = "GO" if passing >= need else "NO_GO"
    expected = {"version": ex003.VERSION, "stage": plan["stage"],
                "manifest_sha256": sha, "worlds": len(results),
                "passed_worlds": passing, "status": status,
                "results": results, "raw_sha256": whole001.digest(raw)}
    expect(result == expected, "recorded result differs from independent raw replay")
    verdict = {"status": status, "worlds": len(results), "passed_worlds": passing,
               "manifest_sha256": sha, "raw_sha256": expected["raw_sha256"],
               "result_sha256": whole001.digest(root / "result.json")}
    with (root / "replay.json").open("x", encoding="utf-8") as output:
        output.write(whole001.encoded(verdict).decode() + "\n")
    return verdict


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    print(json.dumps(verify(args.root, args.manifest_sha256), sort_keys=True))


if __name__ == "__main__":
    main()
