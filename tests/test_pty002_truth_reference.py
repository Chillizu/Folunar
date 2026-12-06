from __future__ import annotations

import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from folunar import pty002
from folunar.pty002_truth_reference import (
    FIXTURE_ARMS,
    REFERENCE_SPEC_SHA256,
    STUDY_ARMS,
    TruthReplayError,
    derive_world_plan,
    expected_arm_order,
    ordered_seed_commitment,
    verify_bundle,
    verify_persisted_study,
)


_SEED = 0x50545932
_SALT = bytes.fromhex("00112233445566778899aabbccddeeff")
_OUTCOME_FIELDS = (
    "dir_queries",
    "help_queries",
    "discovery_claim_correct",
    "discovery_claim_received",
    "probe_count",
    "completed_probe_count",
    "invalid_command_count",
    "binding_claim_count",
    "binding_claim_correct",
    "task_successes",
    "task_total",
    "joint_prediction_successes",
    "prediction_total",
    "latency_abs_errors",
    "action_true_events",
    "action_nonce_correct",
    "action_exact_self_background_collisions",
    "noaction_false_self_count",
    "action_windows",
    "noaction_none_correct",
    "noaction_windows",
    "intended_records",
    "parsed_records",
    "protocol_errors",
    "trace_complete",
    "evaluator_integrity_valid",
    "raw_io_trace_complete",
    "process_exit_status",
)


def _candidate_io(outcome: pty002.ArmOutcome) -> dict[str, object]:
    trace = outcome.candidate_trace
    reads = [event for event in trace if event["direction"] == "read"]
    writes = [event for event in trace if event["direction"] == "write"]
    return {
        "bridge_operations_schema_version": 1,
        "transport_failure_reason": outcome.transport_failure_reason,
        "raw_candidate_reads": [
            {"tick": event["tick"], "bytes_hex": event["bytes_hex"]}
            for event in reads
        ],
        "raw_candidate_writes": [
            {"tick": event["tick"], "bytes_hex": event["bytes_hex"]}
            for event in writes
        ],
        "raw_candidate_read_chunks_hex": [payload.hex() for payload in outcome.raw_candidate_reads],
        "raw_candidate_write_chunks_hex": [payload.hex() for payload in outcome.raw_candidate_writes],
        "candidate_io_trace": trace,
        "partial_bridge_frames": [
            {
                "tick": tick,
                "direction": direction,
                "bytes_hex": payload.hex(),
                "bridge_data_pending": bridge_ready,
                "failure_reason": outcome.transport_failure_reason,
            }
            for tick, direction, payload, bridge_ready in outcome.partial_bridge_frames
        ],
        "unacknowledged_bridge_frames": [
            {
                "tick": tick,
                "direction": direction,
                "bytes_hex": payload.hex(),
                "failure_reason": reason,
            }
            for tick, direction, payload, reason in outcome.unacknowledged_bridge_frames
        ],
        "bridge_operations": outcome.bridge_operations,
    }


def _make_bundle(world: pty002.WorldOutcome, *, split: str = "fixture") -> dict[str, object]:
    seeds = (world.world_seed,)
    return {
        "protocol": "PTY-002-v1",
        "generator": "pty002-raw-stream-v3",
        "generator_spec_sha256": REFERENCE_SPEC_SHA256,
        "split": split,
        "run_id": f"pty002-direct-{split}-{world.world_seed:016x}",
        "reservation_id": "non-study-fixture",
        "seed_salt_hex": _SALT.hex(),
        "seed_commitment": ordered_seed_commitment(seeds, _SALT),
        "worlds": [
            {
                "seed_index": world.seed_index,
                "world_seed": world.world_seed,
                "arm_order": list(world.arm_order),
                "hidden_world_plan": world.hidden_world_plan,
                "arms": {
                    arm: {
                        "candidate_io": _candidate_io(outcome),
                        "evaluator_trace": outcome.evaluator_trace,
                        "reported_outcome": {
                            field: getattr(outcome, field) for field in _OUTCOME_FIELDS
                        },
                    }
                    for arm, outcome in world.arms.items()
                },
            }
        ],
    }

def _canonical_payload(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")

def _write_persisted_fixture(
    output_dir: Path, world: pty002.WorldOutcome, bundle: dict[str, object]
) -> tuple[str, str]:
    traces_dir = output_dir / "traces"
    traces_dir.mkdir(parents=True)
    trace_values: dict[str, object] = {
        f"{world.seed_index:02d}-world-plan.json": world.hidden_world_plan,
    }
    for arm, outcome in world.arms.items():
        prefix = f"{world.seed_index:02d}-{arm}"
        trace_values[f"{prefix}-candidate.json"] = outcome.candidate_trace
        trace_values[f"{prefix}-evaluator.json"] = outcome.evaluator_trace
        trace_values[f"{prefix}-candidate-io.json"] = _candidate_io(outcome)
    trace_hashes = {}
    for name, value in trace_values.items():
        payload = _canonical_payload(value)
        (traces_dir / name).write_bytes(payload)
        trace_hashes[name] = hashlib.sha256(payload).hexdigest()
    hashes_payload = _canonical_payload(dict(sorted(trace_hashes.items())))
    (output_dir / "trace-hashes.json").write_bytes(hashes_payload)
    persisted_world = pty002.world_to_dict(world, include_traces=False)
    for arm in world.arms:
        persisted_world["arms"][arm]["task_successes"] = 999
        persisted_world["arms"][arm]["task_total"] = 999
    study_record = {
        "protocol": "PTY-002-v1",
        "generator": "pty002-raw-stream-v3",
        "manifest_provenance_scope": "local_only",
        "protocol_sha256": "c7078e78c2c6829a089b2fd1373a0125d28d38e95e5f831bec5b4aebc98f9ee4",
        "mode": "adaptive-fixture",
        "reservation_id": "non-study-fixture",
        "seed_commitment": bundle["seed_commitment"],
        "worlds": 1,
        "world_results": [persisted_world],
        "trace_root_sha256": hashlib.sha256(hashes_payload).hexdigest(),
        "summary": {"criteria_satisfied": False, "task_successes": 0},
    }
    record_payload = _canonical_payload(study_record)
    (output_dir / "study-record.json").write_bytes(record_payload)
    return hashlib.sha256(record_payload).hexdigest(), hashlib.sha256(hashes_payload).hexdigest()


def _replay_candidate_failure(
    seed: int,
    candidate_source: str,
    *,
    wall_time_seconds: float | None = None,
    checkpoint_source: Path | None = None,
) -> tuple[dict[str, object], dict[str, pty002.ArmOutcome]]:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        candidate = root / "candidate.py"
        candidate.write_text(candidate_source, encoding="utf-8")
        checkpoint = root / "model.json"
        if checkpoint_source is None:
            checkpoint.write_text("{}\n", encoding="utf-8")
        else:
            checkpoint.write_bytes(checkpoint_source.read_bytes())
        hidden_world = pty002.make_world(seed, seed_index=0)
        outcomes = {}
        def run_workers() -> None:
            for arm in FIXTURE_ARMS:
                outcomes[arm] = pty002._process_worker(
                    world=hidden_world,
                    arm=arm,
                    seed_index=0,
                    checkpoint_path=checkpoint,
                    candidate_path=candidate,
                    bridge_path=pty002._bridge_artifact(),
                    allow_smoke=True,
                )
        if wall_time_seconds is None:
            run_workers()
        else:
            with patch.object(pty002, "WALL_TIME_SECONDS", wall_time_seconds):
                run_workers()
        world = pty002.WorldOutcome(
            seed_index=0,
            world_seed=seed,
            arm_order=expected_arm_order(seed, arms=FIXTURE_ARMS),
            arms=outcomes,
            hidden_world_plan=pty002._hidden_world_plan(hidden_world, seed_index=0),
        )
        bundle = _make_bundle(world)
        for arm_record in bundle["worlds"][0]["arms"].values():
            arm_record.pop("reported_outcome")
        return verify_bundle(bundle, (seed,)), outcomes

class PTY002TruthReferenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        # This is the existing non-study, three-arm static-candidate smoke path;
        # it neither derives formal seeds nor creates a study reservation.
        cls.generated = pty002.run_fixture_smoke(seed=_SEED)
        cls.bundle = _make_bundle(cls.generated)

    def test_direct_fixture_replays_all_candidate_receipts_before_scoring(self) -> None:
        result = verify_bundle(self.bundle, (_SEED,))
        self.assertEqual(result["status"], "truth_replay_verified")
        self.assertFalse(result["study_authorization_verified"])
        self.assertFalse(result["external_root_anchored"])
        self.assertFalse(result["scores_unsealed"])
        self.assertEqual(result["world_count"], 1)
        replayed = result["worlds"][0]
        self.assertEqual(set(replayed["arms"]), set(FIXTURE_ARMS))
        self.assertEqual(replayed["arm_order"], list(self.generated.arm_order))
        for arm in FIXTURE_ARMS:
            with self.subTest(arm=arm):
                score = replayed["arms"][arm]
                original = self.generated.arms[arm]
                self.assertEqual(score["task_denominator"], 32)
                self.assertEqual(score["task_successes"], original.task_successes)
                self.assertEqual(score["action_exact_self_nonce_denominator"], 32)
                self.assertEqual(score["noaction_none_denominator"], 32)
                self.assertEqual(score["noaction_false_self_count"], original.noaction_false_self_count)
                self.assertTrue(score["trace_complete"])

    def test_adaptive_fixture_replays_four_bwrap_arms_and_rejects_tampering(self) -> None:
        root = Path(pty002.__file__).resolve().parents[2]
        trainer = pty002._trainer_artifact()
        source_root = str(Path(pty002.__file__).resolve().parents[1])
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join(
            part for part in (source_root, environment.get("PYTHONPATH", "")) if part
        )
        seed = 0x505459A0
        with tempfile.TemporaryDirectory() as temporary:
            checkpoint = Path(temporary) / "smoke-model.json"
            subprocess.run(
                [sys.executable, str(trainer), "--output", str(checkpoint), "--smoke"],
                cwd=root,
                env=environment,
                check=True,
                capture_output=True,
                text=True,
            )
            provenance = json.loads(checkpoint.read_text(encoding="utf-8"))["provenance"]
            self.assertEqual(provenance["world_count"], 2)
            self.assertEqual(provenance["example_count"], 128)
            self.assertEqual(provenance["optimizer_iterations_completed"], 200)
            world = pty002.run_adaptive_world(
                seed, checkpoint_path=checkpoint, seed_index=0, allow_smoke=True
            )
            bundle = _make_bundle(world, split="adaptive-fixture")
            receipts = Path(temporary) / "persisted-study"
            record_pin, hashes_pin = _write_persisted_fixture(receipts, world, bundle)
            persisted_result = verify_persisted_study(
                receipts, (seed,), _SALT, record_pin, hashes_pin
            )
            study_record_path = receipts / "study-record.json"
            study_record = json.loads(study_record_path.read_text(encoding="utf-8"))
            study_record["world_results"][0]["arms"]["A"]["process_returncode"] = 23
            study_record_payload = _canonical_payload(study_record)
            study_record_path.write_bytes(study_record_payload)
            record_pin = hashlib.sha256(study_record_payload).hexdigest()
            failed_persisted = verify_persisted_study(
                receipts, (seed,), _SALT, record_pin, hashes_pin
            )
            failed_score = failed_persisted["worlds"][0]["arms"]["A"]
            self.assertTrue(failed_score["candidate_failure"])
            self.assertEqual(failed_score["candidate_failure_reason"], "nonzero_exit")
            self.assertFalse(failed_score["trace_complete"])
            self.assertEqual(failed_score["task_total"], 32)
            self.assertEqual(failed_score["task_denominator"], 32)
            self.assertEqual(failed_score["action_exact_self_nonce_denominator"], 32)
            self.assertEqual(failed_score["noaction_none_denominator"], 32)
            candidate_receipt = receipts / "traces" / "00-A-candidate.json"
            candidate_payload = candidate_receipt.read_bytes()
            candidate_receipt.write_bytes(candidate_payload + b" ")
            with self.assertRaises(TruthReplayError):
                verify_persisted_study(
                    receipts, (seed,), _SALT, record_pin, hashes_pin
                )
            candidate_receipt.write_bytes(candidate_payload)
            (receipts / "traces" / "00-A-evaluator.json").unlink()
            with self.assertRaises(TruthReplayError):
                verify_persisted_study(
                    receipts, (seed,), _SALT, record_pin, hashes_pin
                )

        result = verify_bundle(bundle, (seed,))
        self.assertEqual(persisted_result["status"], "truth_replay_verified")
        self.assertEqual(persisted_result["world_count"], 1)
        for arm in STUDY_ARMS:
            persisted_score = persisted_result["worlds"][0]["arms"][arm]
            direct_score = result["worlds"][0]["arms"][arm]
            self.assertEqual(persisted_score["task_successes"], direct_score["task_successes"])
            self.assertEqual(persisted_score["task_total"], direct_score["task_total"])
            self.assertEqual(persisted_score["task_denominator"], 32)
            self.assertEqual(persisted_score["action_exact_self_nonce_denominator"], 32)
            self.assertEqual(persisted_score["noaction_none_denominator"], 32)
            self.assertTrue(persisted_score["trace_complete"], arm)
        self.assertEqual(result["scope"]["split"], "adaptive-fixture")
        self.assertFalse(result["study_authorization_verified"])
        self.assertEqual(set(result["worlds"][0]["arms"]), set(STUDY_ARMS))
        self.assertEqual(result["worlds"][0]["arm_order"], list(expected_arm_order(seed)))
        for arm in STUDY_ARMS:
            score = result["worlds"][0]["arms"][arm]
            self.assertTrue(score["trace_complete"], arm)
            self.assertEqual(score["task_denominator"], 32, arm)

        operation_tampered = copy.deepcopy(bundle)
        operations = operation_tampered["worlds"][0]["arms"]["A"]["candidate_io"]["bridge_operations"]
        operations[0]["tick_before"] += 1
        with self.assertRaises(TruthReplayError):
            verify_bundle(operation_tampered, (seed,))

        truth_tampered = copy.deepcopy(bundle)
        truth = truth_tampered["worlds"][0]["arms"]["B"]["evaluator_trace"]
        scored = next(event for event in truth if event["event"] == "task_scored")
        scored["success"] = not scored["success"]
        with self.assertRaises(TruthReplayError):
            verify_bundle(truth_tampered, (seed,))

    def test_candidate_close_and_walltime_preserve_prefix_with_fixed_itt_denominators(self) -> None:
        candidate_closed_source = (
            "class AdaptiveCandidate:\n"
            "    def __init__(self, *args, **kwargs): pass\n"
            "    def run(self): return\n"
        )
        closed_result, closed_outcomes = _replay_candidate_failure(
            0x505459A1, candidate_closed_source
        )
        walltime_source = (
            "import time\n"
            "class AdaptiveCandidate:\n"
            "    def __init__(self, *args, **kwargs): pass\n"
            "    def run(self): time.sleep(30)\n"
        )
        walltime_result, walltime_outcomes = _replay_candidate_failure(
            0x505459A2, walltime_source, wall_time_seconds=1
        )
        for reason, result, outcomes in (
            ("candidate_closed", closed_result, closed_outcomes),
            ("wall_time", walltime_result, walltime_outcomes),
        ):
            for arm in FIXTURE_ARMS:
                with self.subTest(reason=reason, arm=arm):
                    outcome = outcomes[arm]
                    self.assertEqual(outcome.transport_failure_reason, reason)
                    score = result["worlds"][0]["arms"][arm]
                    self.assertEqual(score["candidate_failure_reason"], reason)
                    self.assertTrue(score["candidate_failure"])
                    self.assertFalse(score["trace_complete"])
                    self.assertEqual(score["task_total"], outcome.task_total)
                    self.assertEqual(score["task_total"], 0)
                    self.assertEqual(score["task_successes"], 0)
                    self.assertEqual(score["task_denominator"], 32)
                    self.assertEqual(score["task_success"], 0.0)
                    self.assertEqual(score["prediction_denominator"], 32)
                    self.assertEqual(score["action_windows"], 0)
                    self.assertEqual(score["action_exact_self_nonce_denominator"], 32)
                    self.assertEqual(score["noaction_windows"], 0)
                    self.assertEqual(score["noaction_none_denominator"], 32)
                    self.assertFalse(any(event.get("event") == "task_scored" for event in outcome.evaluator_trace))

    def test_candidate_exit_after_observed_goal_scores_prefix_with_fixed_denominators(self) -> None:
        root = Path(pty002.__file__).resolve().parents[2]
        source_root = str(Path(pty002.__file__).resolve().parents[1])
        environment = os.environ.copy()
        environment["PYTHONPATH"] = os.pathsep.join(
            part for part in (source_root, environment.get("PYTHONPATH", "")) if part
        )
        candidate_source = pty002._adaptive_candidate_artifact().read_text(encoding="utf-8")
        goal_branch = (
            '            if line.startswith("GOAL "):\n'
            '                self._task(line)\n'
        )
        self.assertEqual(candidate_source.count(goal_branch), 1)
        candidate_source = candidate_source.replace(
            goal_branch, goal_branch + "                return\n", 1
        )
        with tempfile.TemporaryDirectory() as temporary:
            checkpoint = Path(temporary) / "smoke-model.json"
            subprocess.run(
                [
                    sys.executable,
                    str(pty002._trainer_artifact()),
                    "--output",
                    str(checkpoint),
                    "--smoke",
                ],
                cwd=root,
                env=environment,
                check=True,
                capture_output=True,
                text=True,
            )
            result, outcomes = _replay_candidate_failure(
                0x505459A3, candidate_source, checkpoint_source=checkpoint
            )
        for arm in FIXTURE_ARMS:
            with self.subTest(arm=arm):
                outcome = outcomes[arm]
                self.assertEqual(outcome.transport_failure_reason, "candidate_closed")
                scored_events = [
                    event
                    for event in outcome.evaluator_trace
                    if event.get("event") == "task_scored"
                ]
                score = result["worlds"][0]["arms"][arm]
                self.assertGreater(score["task_total"], 0)
                self.assertLess(score["task_total"], 32)
                self.assertEqual(score["task_total"], len(scored_events))
                self.assertEqual(
                    score["task_successes"],
                    sum(event["success"] for event in scored_events),
                )
                self.assertEqual(score["candidate_failure_reason"], "candidate_closed")
                self.assertFalse(score["trace_complete"])
                self.assertEqual(score["task_denominator"], 32)
                self.assertEqual(score["prediction_denominator"], 32)
                self.assertEqual(score["action_exact_self_nonce_denominator"], 32)
                self.assertEqual(score["noaction_none_denominator"], 32)

    def test_nonzero_candidate_returncode_uses_per_arm_status_and_keeps_itt_denominator(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        arm_record = bundle["worlds"][0]["arms"]["A"]
        arm_record.pop("reported_outcome")
        arm_record["candidate_process_returncode"] = 23
        result = verify_bundle(bundle, (_SEED,))
        score = result["worlds"][0]["arms"]["A"]
        self.assertEqual(score["candidate_failure_reason"], "nonzero_exit")
        self.assertFalse(score["trace_complete"])
        self.assertEqual(score["task_total"], self.generated.arms["A"].task_total)
        self.assertEqual(score["task_denominator"], 32)
        self.assertEqual(score["action_exact_self_nonce_denominator"], 32)
        self.assertEqual(score["noaction_none_denominator"], 32)

    def test_broker_fault_cannot_be_reclassified_as_candidate_failure(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        candidate_io = bundle["worlds"][0]["arms"]["A"]["candidate_io"]
        candidate_io["transport_failure_reason"] = "broker_fault"
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_reference_rebuilds_canonical_world_plan(self) -> None:
        expected = derive_world_plan(_SEED, seed_index=0)
        self.assertEqual(expected, self.generated.hidden_world_plan)

    def test_collision_events_keep_distinct_nonces_and_multiplicity(self) -> None:
        arm = self.generated.arms["B0"]
        collision = next(
            event
            for event in arm.evaluator_trace
            if event.get("event") == "causal_claim_scored"
            and event.get("exact_self_background_collisions", 0) > 0
        )
        window = collision["window"]
        self_event = next(
            event
            for event in arm.evaluator_trace
            if event.get("event") == "self_event_emitted"
            and event.get("kind") == "window"
            and event.get("index") == window
        )
        background = [
            event
            for event in arm.evaluator_trace
            if event.get("event") == "event_emitted"
            and event.get("window") == window
            and event.get("tick") == self_event["tick"]
            and event.get("token") == self_event["token"]
        ]
        self.assertEqual(len(background), collision["exact_self_background_collisions"])
        self.assertGreater(len(background), 0)
        self.assertEqual(len({event["nonce"] for event in background}), len(background))
        self.assertNotIn(self_event["nonce"], {event["nonce"] for event in background})
        visible = b"".join(arm.raw_candidate_reads)
        for event in (self_event, *background):
            line = f"EVENT {event['nonce']} {event['token']}\n".encode()
            self.assertEqual(visible.count(line), 1)

    def test_four_arm_order_uses_seeded_shuffle_not_map_order(self) -> None:
        order = expected_arm_order(_SEED)
        self.assertEqual(order, ("A", "B-reset", "B0", "B"))
        self.assertEqual(set(order), set(STUDY_ARMS))
        self.assertEqual(
            REFERENCE_SPEC_SHA256,
            "17bb2d3b36ff914406a68735e57ba96b7ae1303486794305de5e633b555fd853",
        )

    def test_rejects_tampered_nested_hidden_truth(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        plan = bundle["worlds"][0]["hidden_world_plan"]
        verb = next(iter(plan["verb_to_latency"]))
        plan["verb_to_latency"][verb] = 1 if plan["verb_to_latency"][verb] != 1 else 2
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_rejects_missing_k_receipt_and_sequence_gap(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        ops = bundle["worlds"][0]["arms"]["A"]["candidate_io"]["bridge_operations"]
        del ops[next(index for index, row in enumerate(ops) if row["op"] == "K")]
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_r_receipt_cannot_claim_reverse_acknowledgement(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        ops = bundle["worlds"][0]["arms"]["A"]["candidate_io"]["bridge_operations"]
        read = next(row for row in ops if row["op"] == "R")
        read["acknowledges_sequence"] = 1
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_rejects_tampered_candidate_read_bytes(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        ops = bundle["worlds"][0]["arms"]["B0"]["candidate_io"]["bridge_operations"]
        read = next(row for row in ops if row["op"] == "R")
        payload = read["response_payload_hex"]
        read["response_payload_hex"] = ("00" if not payload.startswith("00") else "ff") + payload[2:]
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_evaluator_truth_is_comparison_only_and_tampering_fails(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        trace = bundle["worlds"][0]["arms"]["A"]["evaluator_trace"]
        scored = next(event for event in trace if event["event"] == "task_scored")
        scored["success"] = not scored["success"]
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))

    def test_rejects_tampered_ordered_seed_commitment(self) -> None:
        bundle = copy.deepcopy(self.bundle)
        bundle["seed_commitment"] = "0" * 64
        with self.assertRaises(TruthReplayError):
            verify_bundle(bundle, (_SEED,))
        with self.assertRaises(TruthReplayError):
            verify_bundle(self.bundle, (_SEED + 1,))

    def test_seed_commitment_preserves_vector_order(self) -> None:
        left = ordered_seed_commitment((1, 2), _SALT)
        right = ordered_seed_commitment((2, 1), _SALT)
        self.assertNotEqual(left, right)


if __name__ == "__main__":
    unittest.main()
