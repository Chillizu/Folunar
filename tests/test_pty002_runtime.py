from __future__ import annotations

import hashlib
import io
import json
import os
import struct
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from folunar import pty002, pty002_wire


class PTY002RuntimeTests(unittest.TestCase):
    def test_partial_broker_read_response_is_not_a_candidate_read(self) -> None:
        class Endpoint:
            def __init__(self, descriptor: int) -> None:
                self.descriptor = descriptor

            def fileno(self) -> int:
                return self.descriptor

        class Process:
            def __init__(self, stdout_fd: int, stdin_fd: int) -> None:
                self.stdout = Endpoint(stdout_fd)
                self.stdin = Endpoint(stdin_fd)

            @staticmethod
            def poll() -> None:
                return None

        for reason, expected_integrity in (
            (pty002._BridgeFailureReason.BROKER_FAULT, False),
            (pty002._BridgeFailureReason.CANDIDATE_CLOSED, True),
        ):
            with self.subTest(reason=reason.value):
                worker_read, worker_write = os.pipe()
                reply_read, reply_write = os.pipe()
                try:
                    os.write(
                        worker_write,
                        b"R" + struct.pack(">I", 4) + struct.pack(">I", 64),
                    )
                    emulator = pty002._PTY002Emulator(
                        pty002.make_world(712), "B0", 0
                    )
                    broker = pty002._WorkerBroker(
                        Process(worker_read, reply_write), emulator
                    )
                    partial_responses: list[bytes] = []

                    def inject_write_failure(
                        _fd: int, response: bytes, _deadline: float
                    ) -> None:
                        self.assertTrue(response.startswith(b"D"))
                        partial = response[: max(1, min(len(response) - 1, 8))]
                        partial_responses.append(partial)
                        raise pty002._BridgeWriteFailure(partial, reason)

                    with patch.object(
                        pty002, "_write_all", side_effect=inject_write_failure
                    ):
                        broker.serve()

                    outcome = emulator.outcome
                    partial_response = partial_responses[0]
                    self.assertEqual(
                        outcome.partial_bridge_frames,
                        [(0, "broker_to_candidate", partial_response, False)],
                    )
                    self.assertEqual(outcome.transport_failure_reason, reason.value)
                    self.assertEqual(outcome.raw_candidate_reads, [])
                    self.assertFalse(
                        any(
                            event.get("direction") == "read"
                            for event in outcome.candidate_trace
                        )
                    )
                    self.assertFalse(
                        any(
                            event.get("event") == "read_return"
                            for event in outcome.evaluator_trace
                        )
                    )
                    self.assertTrue(outcome.candidate_failed is (
                        reason is pty002._BridgeFailureReason.CANDIDATE_CLOSED
                    ))
                    self.assertFalse(outcome.trace_complete)
                    self.assertEqual(
                        outcome.raw_io_trace_complete, expected_integrity
                    )
                    self.assertEqual(
                        outcome.evaluator_integrity_valid, expected_integrity
                    )
                    persisted = json.loads(pty002._candidate_io_payload(outcome))
                    self.assertEqual(
                        persisted["partial_bridge_frames"][0]["bytes_hex"],
                        partial_response.hex(),
                    )
                    self.assertEqual(
                        persisted["transport_failure_reason"], reason.value
                    )
                    self.assertEqual(persisted["raw_candidate_reads"], [])
                finally:
                    for descriptor in (
                        worker_read,
                        worker_write,
                        reply_read,
                        reply_write,
                    ):
                        os.close(descriptor)


    def test_full_pipe_response_without_receipt_is_not_a_candidate_read(self) -> None:
        class Endpoint:
            def __init__(self, descriptor: int) -> None:
                self.descriptor = descriptor

            def fileno(self) -> int:
                return self.descriptor

        class Process:
            def __init__(self, stdout_fd: int, stdin_fd: int) -> None:
                self.stdout = Endpoint(stdout_fd)
                self.stdin = Endpoint(stdin_fd)
                self.returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

        for reason in (
            pty002._BridgeFailureReason.CANDIDATE_CLOSED,
            pty002._BridgeFailureReason.WALL_TIME,
            pty002._BridgeFailureReason.BROKER_FAULT,
        ):
            with self.subTest(reason=reason.value):
                worker_read, worker_write = os.pipe()
                response_read, response_write = os.pipe()
                open_fds = {worker_read, worker_write, response_read, response_write}

                def close_fd(descriptor: int) -> None:
                    if descriptor in open_fds:
                        os.close(descriptor)
                        open_fds.remove(descriptor)

                try:
                    process = Process(worker_read, response_write)
                    os.write(
                        worker_write,
                        b"R" + struct.pack(">I", 4) + struct.pack(">I", 64),
                    )
                    emulator = pty002._PTY002Emulator(
                        pty002.make_world(713), "B0", 0
                    )
                    broker = pty002._WorkerBroker(process, emulator)
                    original_read_exact = pty002._read_exact_fd
                    read_calls = 0

                    def read_receipt_or_fault(
                        descriptor: int, size: int, deadline: float
                    ) -> bytes:
                        nonlocal read_calls
                        read_calls += 1
                        if (
                            reason is pty002._BridgeFailureReason.BROKER_FAULT
                            and read_calls == 3
                        ):
                            raise OSError("injected broker read fault")
                        return original_read_exact(descriptor, size, deadline)

                    written_responses: list[bytes] = []

                    def queue_then_fail(
                        _fd: int, response: bytes, _deadline: float
                    ) -> None:
                        self.assertTrue(response.startswith(b"D"))
                        self.assertEqual(
                            os.write(response_write, response), len(response)
                        )
                        written_responses.append(response)
                        if reason is pty002._BridgeFailureReason.WALL_TIME:
                            broker.deadline = 0
                        elif reason is pty002._BridgeFailureReason.CANDIDATE_CLOSED:
                            close_fd(response_read)
                            close_fd(worker_write)
                            process.returncode = 0
                    with (
                        patch.object(
                            pty002, "_write_all", side_effect=queue_then_fail
                        ),
                        patch.object(
                            pty002,
                            "_read_exact_fd",
                            side_effect=read_receipt_or_fault,
                        ),
                    ):
                        broker.serve()

                    response = written_responses[0]
                    outcome = emulator.outcome
                    self.assertEqual(outcome.raw_candidate_reads, [])
                    self.assertFalse(
                        any(
                            event.get("direction") == "read"
                            for event in outcome.candidate_trace
                        )
                    )
                    self.assertFalse(
                        any(
                            event.get("event") == "read_return"
                            for event in outcome.evaluator_trace
                        )
                    )
                    self.assertEqual(
                        outcome.unacknowledged_bridge_frames,
                        [
                            (
                                0,
                                "broker_to_candidate",
                                response,
                                reason.value,
                            )
                        ],
                    )
                    self.assertEqual(
                        outcome.candidate_failed,
                        reason is not pty002._BridgeFailureReason.BROKER_FAULT,
                    )
                    self.assertFalse(outcome.trace_complete)
                    expected_integrity = (
                        reason is not pty002._BridgeFailureReason.BROKER_FAULT
                    )
                    self.assertEqual(
                        outcome.raw_io_trace_complete, expected_integrity
                    )
                    self.assertEqual(
                        outcome.evaluator_integrity_valid, expected_integrity
                    )
                    self.assertEqual(
                        outcome.timed_out,
                        reason is pty002._BridgeFailureReason.WALL_TIME,
                    )
                    persisted = json.loads(pty002._candidate_io_payload(outcome))
                    self.assertEqual(
                        persisted["bridge_operations_schema_version"], 1
                    )
                    self.assertEqual(
                        persisted["unacknowledged_bridge_frames"][0]["bytes_hex"],
                        response.hex(),
                    )
                    self.assertEqual(persisted["raw_candidate_reads"], [])
                    [read_operation] = persisted["bridge_operations"]
                    self.assertEqual(read_operation["sequence"], 1)
                    self.assertEqual(read_operation["op"], "R")
                    self.assertEqual(read_operation["requested"], 64)
                    self.assertEqual(read_operation["response_status"], "written")
                    self.assertIsNone(read_operation["response_payload_hex"])
                    self.assertEqual(read_operation["receipt_status"], "missing")
                    self.assertIsNone(read_operation["receipt_sequence"])
                    self.assertIsNone(read_operation["acknowledges_sequence"])
                    self.assertEqual(read_operation["fault"], reason.value)
                    public = pty002._public_outcome(outcome)
                    self.assertEqual(public["unacknowledged_bridge_frame_count"], 1)
                    self.assertEqual(
                        public["unacknowledged_bridge_frame_bytes"], len(response)
                    )
                    self.assertNotIn("unacknowledged_bridge_frames", public)
                    self.assertNotIn("bridge_operations", public)
                    summary = pty002.summarize_worlds(
                        [
                            pty002.WorldOutcome(
                                seed_index=0,
                                world_seed=outcome.world_seed,
                                arm_order=("A", "B0", "B"),
                                arms={
                                    "A": pty002.ArmOutcome(
                                        "A", 0, outcome.world_seed, trace_complete=True
                                    ),
                                    "B0": outcome,
                                    "B": pty002.ArmOutcome(
                                        "B", 0, outcome.world_seed, trace_complete=True
                                    ),
                                },
                            )
                        ]
                    )
                    summary_arm = summary["arms"]["B0"]
                    is_broker_fault = (
                        reason is pty002._BridgeFailureReason.BROKER_FAULT
                    )
                    self.assertEqual(
                        summary_arm["candidate_failed_arms"],
                        int(not is_broker_fault),
                    )
                    self.assertEqual(summary_arm["trace_incomplete_arms"], 1)
                    self.assertEqual(
                        summary_arm["instrument_invalid_arms"],
                        int(is_broker_fault),
                    )
                finally:
                    for descriptor in tuple(open_fds):
                        close_fd(descriptor)

    def test_bridge_operations_reconstruct_bytes_and_waits_without_evaluator_trace(
        self,
    ) -> None:
        class Endpoint:
            def __init__(self, descriptor: int) -> None:
                self.descriptor = descriptor

            def fileno(self) -> int:
                return self.descriptor

        class Process:
            def __init__(self, stdout_fd: int, stdin_fd: int) -> None:
                self.stdout = Endpoint(stdout_fd)
                self.stdin = Endpoint(stdin_fd)
                self.returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

        def request(operation: bytes, payload: bytes = b"") -> bytes:
            return operation + struct.pack(">I", len(payload)) + payload

        worker_read, worker_write = os.pipe()
        response_read, response_write = os.pipe()
        open_fds = {worker_read, worker_write, response_read, response_write}

        def close_fd(descriptor: int) -> None:
            if descriptor in open_fds:
                os.close(descriptor)
                open_fds.remove(descriptor)

        try:
            process = Process(worker_read, response_write)
            initial_requests = (
                request(b"W", b"abc")
                + request(b"V")
                + request(b"R", struct.pack(">I", 64))
            )
            self.assertEqual(
                os.write(worker_write, initial_requests), len(initial_requests)
            )
            emulator = pty002._PTY002Emulator(pty002.make_world(714), "B0", 0)
            broker = pty002._WorkerBroker(process, emulator)
            responses: list[bytes] = []

            def receive_and_ack(_fd: int, response: bytes, _deadline: float) -> None:
                self.assertEqual(os.write(response_write, response), len(response))
                received = bytearray()
                while len(received) < len(response):
                    received.extend(
                        os.read(response_read, len(response) - len(received))
                    )
                self.assertEqual(bytes(received), response)
                responses.append(response)
                if response.startswith(b"D"):
                    receipt_and_status = request(b"K") + request(b"S")
                    self.assertEqual(
                        os.write(worker_write, receipt_and_status),
                        len(receipt_and_status),
                    )
                elif response.startswith(b"S"):
                    process.returncode = 0

            with patch.object(pty002, "_write_all", side_effect=receive_and_ack):
                broker.serve()

            outcome = emulator.outcome
            self.assertEqual(
                [response[:1] for response in responses],
                [b"A", b"A", b"D", b"S"],
            )
            outcome.evaluator_trace.clear()
            candidate_io = json.loads(pty002._candidate_io_payload(outcome))
            self.assertNotIn("evaluator_trace", candidate_io)
            self.assertEqual(candidate_io["bridge_operations_schema_version"], 1)
            operations = candidate_io["bridge_operations"]
            self.assertTrue(
                {
                    "hidden_world_plan",
                    "world_seed",
                    "score",
                    "reported_outcome",
                }.isdisjoint(candidate_io)
            )
            operation_fields = {
                "sequence",
                "op",
                "payload_hex",
                "requested",
                "tick_before",
                "tick_after",
                "response_status",
                "response_payload_hex",
                "receipt_status",
                "receipt_sequence",
                "acknowledges_sequence",
                "fault",
            }
            for row in operations:
                self.assertEqual(set(row), operation_fields)
            self.assertEqual(
                [row["sequence"] for row in operations], [1, 2, 3, 4, 5]
            )
            self.assertEqual(
                [row["op"] for row in operations], ["W", "V", "R", "K", "S"]
            )
            self.assertEqual(
                [row["response_status"] for row in operations],
                ["written", "written", "written", "not_applicable", "written"],
            )
            self.assertEqual(
                [row["receipt_status"] for row in operations],
                [
                    "not_required",
                    "not_required",
                    "acknowledged",
                    "accepted",
                    "not_required",
                ],
            )
            tick = 0
            for row in operations:
                self.assertEqual(row["tick_before"], tick)
                if row["op"] == "V":
                    tick += 1
                self.assertEqual(row["tick_after"], tick)
                self.assertIsNone(row["fault"])
            self.assertEqual(operations[0]["payload_hex"], b"abc".hex())
            self.assertEqual(
                operations[2]["payload_hex"], struct.pack(">I", 64).hex()
            )
            self.assertEqual(operations[2]["requested"], 64)
            self.assertEqual(
                operations[2]["response_payload_hex"], responses[2][5:].hex()
            )
            self.assertEqual(operations[2]["receipt_sequence"], 4)
            self.assertEqual(operations[3]["acknowledges_sequence"], 3)
            self.assertEqual(
                operations[4]["response_payload_hex"], struct.pack(">i", -1).hex()
            )
            self.assertEqual(
                [
                    bytes.fromhex(row["payload_hex"])
                    for row in operations
                    if row["op"] == "W"
                ],
                [b"abc"],
            )
            self.assertEqual(
                [
                    bytes.fromhex(row["response_payload_hex"])
                    for row in operations
                    if row["op"] == "R"
                ],
                [responses[2][5:]],
            )
            self.assertNotIn(
                "bridge_operations", pty002._public_outcome(outcome)
            )
        finally:
            for descriptor in tuple(open_fds):
                close_fd(descriptor)


    def test_read_receipt_cannot_acknowledge_twice(self) -> None:
        class Endpoint:
            def __init__(self, descriptor: int) -> None:
                self.descriptor = descriptor

            def fileno(self) -> int:
                return self.descriptor

        class Process:
            def __init__(self, stdout_fd: int, stdin_fd: int) -> None:
                self.stdout = Endpoint(stdout_fd)
                self.stdin = Endpoint(stdin_fd)
                self.returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

            def kill(self) -> None:
                self.returncode = -9

        worker_read, worker_write = os.pipe()
        response_read, response_write = os.pipe()
        try:
            request = b"R" + struct.pack(">I", 4) + struct.pack(">I", 64)
            self.assertEqual(os.write(worker_write, request), len(request))
            process = Process(worker_read, response_write)
            emulator = pty002._PTY002Emulator(pty002.make_world(716), "B0", 0)
            broker = pty002._WorkerBroker(process, emulator)

            def send_duplicate_receipt(
                _fd: int, response: bytes, _deadline: float
            ) -> None:
                self.assertEqual(os.write(response_write, response), len(response))
                received = bytearray()
                while len(received) < len(response):
                    received.extend(
                        os.read(response_read, len(response) - len(received))
                    )
                self.assertEqual(bytes(received), response)
                receipts = b"K" + struct.pack(">I", 0)
                self.assertEqual(os.write(worker_write, receipts * 2), 10)

            with patch.object(
                pty002, "_write_all", side_effect=send_duplicate_receipt
            ):
                broker.serve()

            operations = emulator.outcome.bridge_operations
            self.assertEqual([row["op"] for row in operations], ["R", "K", "K"])
            self.assertEqual(operations[0]["receipt_sequence"], 2)
            self.assertEqual(operations[1]["acknowledges_sequence"], 1)
            self.assertEqual(operations[1]["receipt_status"], "accepted")
            self.assertEqual(operations[2]["receipt_status"], "rejected")
            self.assertEqual(operations[2]["fault"], "unexpected_read_receipt")
            self.assertEqual(len(emulator.outcome.raw_candidate_reads), 1)
            self.assertEqual(
                emulator.outcome.transport_failure_reason,
                pty002._BridgeFailureReason.CANDIDATE_PROTOCOL.value,
            )
        finally:
            for descriptor in (
                worker_read,
                worker_write,
                response_read,
                response_write,
            ):
                os.close(descriptor)

    def test_wait_tick_is_recorded_when_response_send_fails(self) -> None:
        class Endpoint:
            def __init__(self, descriptor: int) -> None:
                self.descriptor = descriptor

            def fileno(self) -> int:
                return self.descriptor

        class Process:
            def __init__(self, stdout_fd: int, stdin_fd: int) -> None:
                self.stdout = Endpoint(stdout_fd)
                self.stdin = Endpoint(stdin_fd)
                self.returncode: int | None = None

            def poll(self) -> int | None:
                return self.returncode

        worker_read, worker_write = os.pipe()
        response_read, response_write = os.pipe()
        try:
            self.assertEqual(
                os.write(worker_write, b"V" + struct.pack(">I", 0)), 5
            )
            process = Process(worker_read, response_write)
            emulator = pty002._PTY002Emulator(pty002.make_world(715), "B0", 0)
            broker = pty002._WorkerBroker(process, emulator)
            failure = pty002._BridgeWriteFailure(
                b"", pty002._BridgeFailureReason.BROKER_FAULT
            )
            with patch.object(pty002, "_write_all", side_effect=failure):
                broker.serve()
            [operation] = emulator.outcome.bridge_operations
            self.assertEqual(operation["op"], "V")
            self.assertEqual(operation["sequence"], 1)
            self.assertEqual(operation["tick_before"], 0)
            self.assertEqual(operation["tick_after"], 1)
            self.assertEqual(operation["response_status"], "failed")
            self.assertEqual(operation["receipt_status"], "not_required")
            self.assertIsNone(operation["response_payload_hex"])
            self.assertEqual(operation["fault"], "broker_fault")
        finally:
            for descriptor in (
                worker_read,
                worker_write,
                response_read,
                response_write,
            ):
                os.close(descriptor)

    def test_raw_bridge_receipts_only_fully_validated_read_responses(
        self,
    ) -> None:
        class Stream:
            def __init__(self, payload: bytes) -> None:
                self.buffer = io.BytesIO(payload)

        request = b"R" + struct.pack(">I", 4) + struct.pack(">I", 3)
        receipt = b"K" + struct.pack(">I", 0)
        for data, should_return in ((b"abc", True), (b"abcd", False)):
            with self.subTest(data=data):
                input_stream = Stream(
                    b"D" + struct.pack(">I", len(data)) + data
                )
                output_stream = Stream(b"")
                with (
                    patch.object(pty002_wire.sys, "stdin", input_stream),
                    patch.object(pty002_wire.sys, "stdout", output_stream),
                ):
                    bridge = pty002_wire.RawBridge()
                    if should_return:
                        self.assertEqual(bridge.read(3), data)
                    else:
                        with self.assertRaises(pty002_wire.BridgeError):
                            bridge.read(3)
                self.assertEqual(
                    output_stream.buffer.getvalue(),
                    request + (receipt if should_return else b""),
                )

    def test_stdlib_tree_identity_is_stable_and_binds_files_and_symlinks(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "z.py").write_bytes(b"z\n")
            (root / "a.py").write_bytes(b"a\n")
            (root / "alias.py").symlink_to("a.py")

            original = pty002._stable_tree_sha256(root)
            self.assertEqual(original, pty002._stable_tree_sha256(root))

            (root / "a.py").write_bytes(b"changed\n")
            self.assertNotEqual(original, pty002._stable_tree_sha256(root))
            (root / "alias.py").unlink()
            (root / "alias.py").symlink_to("z.py")
            self.assertNotEqual(original, pty002._stable_tree_sha256(root))

    def test_stdlib_tree_identity_fails_closed_on_special_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            os.mkfifo(root / "runtime-pipe")
            with self.assertRaises(pty002.IsolationUnavailable):
                pty002._stable_tree_sha256(root)

    def test_bwrap_mounts_only_candidate_and_shared_bridge_read_only(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            candidate = root / "candidate.py"
            bridge = root / "pty002_wire.py"
            candidate.write_bytes(b"pass\n")
            bridge.write_bytes(b"pass\n")
            command = pty002._bwrap_base(
                bwrap_path="/usr/bin/bwrap",
                candidate_path=candidate,
                bridge_path=bridge,
                seccomp_fd=9,
                runtime=pty002._runtime_profile(),
                command_args=("/candidate/pty002_candidate.py", "A"),
            )

            mounts = {
                command[index + 1]: command[index + 2]
                for index, value in enumerate(command[:-2])
                if value == "--ro-bind"
            }
            self.assertEqual(mounts[str(candidate)], "/candidate/pty002_candidate.py")
            self.assertEqual(mounts[str(bridge)], "/candidate/pty002_wire.py")
            self.assertNotIn("/candidate/pty002.py", mounts.values())
            self.assertNotIn(str(Path(pty002.__file__).resolve()), mounts)

    def test_local_frozen_manifest_opens_gate_and_rejects_tampering(self) -> None:
        from folunar import pty002_adaptive_candidate as adaptive

        identity = pty002.RuntimeIdentity(
            runtime_sha256="1" * 64,
            bridge_sha256="d" * 64,
            prompt_sha256="3" * 64,
            budget_sha256="4" * 64,
            analysis_sha256="5" * 64,
        )
        provenance = {
            "training_namespace": adaptive.TRAINING_NAMESPACE,
            "seed_list_sha256": "6" * 64,
            "world_count": 256,
            "example_count": 16_384,
            "rows_per_world": 64,
            "optimizer_iterations_completed": 200,
        }
        artifact_hashes = {
            "candidate_sha256": "a" * 64,
            "model_sha256": "b" * 64,
            "trainer_sha256": "c" * 64,
            "bridge_sha256": "d" * 64,
        }
        test_seed_vector = tuple(range(1, pty002.DEVELOPMENT_WORLDS + 1))
        seed_key = b"k" * 32
        seed_salt = b"s" * 32
        protocol_sha256 = "f" * 64

        class ReachedIsolation(Exception):
            pass

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkpoint_path = root / "canonical-theta.json"
            runner_path = root / "pty002-runner.py"
            runner_path.write_bytes(b"frozen local runner\n")
            output_dir = root / "study"

            manifest = {
                "schema_version": 1,
                "provenance_scope": "local_only",
                "mode": "development",
                "protocol_version": pty002.PROTOCOL_VERSION,
                "protocol_sha256": protocol_sha256,
                "runner_sha256": pty002._file_sha256(runner_path),
                "candidate_sha256": artifact_hashes["candidate_sha256"],
                "trainer_sha256": artifact_hashes["trainer_sha256"],
                "bridge_sha256": artifact_hashes["bridge_sha256"],
                "runtime_identity": {
                    "runtime_sha256": identity.runtime_sha256,
                    "bridge_sha256": identity.bridge_sha256,
                    "prompt_sha256": identity.prompt_sha256,
                    "budget_sha256": identity.budget_sha256,
                    "analysis_sha256": identity.analysis_sha256,
                },
                "checkpoint_sha256": artifact_hashes["model_sha256"],
                "model_provenance_sha256": hashlib.sha256(
                    pty002._canonical_json(provenance)
                ).hexdigest(),
                "theta_provenance": {
                    "training_namespace": adaptive.TRAINING_NAMESPACE,
                    "seed_list_sha256": provenance["seed_list_sha256"],
                    "world_count": 256,
                    "example_count": 16_384,
                    "rows_per_world": 64,
                    "optimizer_iterations_completed": 200,
                },
                "seed_master_key_hex": seed_key.hex(),
                "seed_salt_hex": seed_salt.hex(),
                "seed_commitment": pty002.seed_vector_commitment(
                    test_seed_vector, seed_salt
                ),
                "reservation_id": "0b9d4fa2-3312-4cf0-80fe-b4a451933caf",
                "bootstrap_seed": pty002.BOOTSTRAP_SEED,
            }

            def write_manifest(payload: dict[str, object], name: str) -> tuple[Path, str]:
                path = root / name
                path.write_bytes(pty002._canonical_json(payload))
                path.chmod(0o444)
                return path, hashlib.sha256(path.read_bytes()).hexdigest()

            manifest_path, manifest_sha256 = write_manifest(manifest, "manifest.json")
            with (
                patch.object(pty002, "_runner_artifact", return_value=runner_path),
                patch.object(pty002, "_adaptive_artifact_hashes", return_value=artifact_hashes),
                patch.object(pty002, "_canonical_model_provenance", return_value=provenance),
                patch.object(pty002, "_runtime_identities", return_value=identity),
                patch.object(
                    pty002, "derive_world_seeds", return_value=test_seed_vector
                ) as derive_seeds,
                patch.object(pty002, "_run_adaptive_world_snapshot") as run_world,
            ):
                with patch.object(
                    pty002, "verify_isolation", side_effect=ReachedIsolation
                ) as verify_isolation:
                    with self.assertRaises(ReachedIsolation):
                        pty002.run_study(
                            mode="development",
                            manifest_path=manifest_path,
                            manifest_sha256=manifest_sha256,
                            protocol_sha256=protocol_sha256,
                            checkpoint_path=checkpoint_path,
                            output_dir=output_dir,
                        )
                    verify_isolation.assert_called_once()
                derive_seeds.assert_called_once_with(
                    seed_key, "development", pty002.DEVELOPMENT_WORLDS
                )
                run_world.assert_not_called()
                self.assertFalse(output_dir.exists())

                bad_commitment = dict(manifest)
                bad_commitment["seed_commitment"] = "0" * 64
                bad_path, bad_sha256 = write_manifest(
                    bad_commitment, "bad-commitment.json"
                )
                with patch.object(pty002, "verify_isolation") as verify_isolation:
                    with self.assertRaises(pty002.FrozenManifestError):
                        pty002.run_study(
                            mode="development",
                            manifest_path=bad_path,
                            manifest_sha256=bad_sha256,
                            protocol_sha256=protocol_sha256,
                            checkpoint_path=checkpoint_path,
                            output_dir=output_dir,
                        )
                    verify_isolation.assert_not_called()
                self.assertEqual(derive_seeds.call_count, 2)

                missing_field = dict(manifest)
                missing_field.pop("trainer_sha256")
                missing_path, missing_sha256 = write_manifest(
                    missing_field, "missing-field.json"
                )
                with self.assertRaises(pty002.FrozenManifestError):
                    pty002.run_study(
                        mode="development",
                        manifest_path=missing_path,
                        manifest_sha256=missing_sha256,
                        protocol_sha256=protocol_sha256,
                        checkpoint_path=checkpoint_path,
                        output_dir=output_dir,
                    )
                self.assertEqual(derive_seeds.call_count, 2)

                changed_manifest = dict(manifest)
                changed_manifest["reservation_id"] = "4a2e1ae5-92c8-47b2-b492-c8ad2c81b73a"
                changed_path, _changed_sha256 = write_manifest(
                    changed_manifest, "changed-manifest.json"
                )
                with self.assertRaises(pty002.FrozenManifestError):
                    pty002.run_study(
                        mode="development",
                        manifest_path=changed_path,
                        manifest_sha256=manifest_sha256,
                        protocol_sha256=protocol_sha256,
                        checkpoint_path=checkpoint_path,
                        output_dir=output_dir,
                    )
                self.assertEqual(derive_seeds.call_count, 2)

                writable_path, writable_sha256 = write_manifest(
                    manifest, "writable-manifest.json"
                )
                writable_path.chmod(0o644)
                with self.assertRaises(pty002.FrozenManifestError):
                    pty002.run_study(
                        mode="development",
                        manifest_path=writable_path,
                        manifest_sha256=writable_sha256,
                        protocol_sha256=protocol_sha256,
                        checkpoint_path=checkpoint_path,
                        output_dir=output_dir,
                    )
                self.assertEqual(derive_seeds.call_count, 2)

                output_dir.mkdir()
                with patch.object(pty002, "verify_local_manifest") as verify_manifest:
                    with self.assertRaises(pty002.PTY002Error):
                        pty002.run_study(
                            mode="development",
                            manifest_path=manifest_path,
                            manifest_sha256=manifest_sha256,
                            protocol_sha256=protocol_sha256,
                            checkpoint_path=checkpoint_path,
                            output_dir=output_dir,
                        )
                    verify_manifest.assert_not_called()


    def test_runtime_identity_failure_prevents_valid_trace_status(self) -> None:
        summary = {
            "evaluator_integrity_valid": True,
            "runtime_identity_valid": False,
            "criteria": {"runtime_identity_valid": False},
            "criteria_satisfied": False,
            "worlds": 16,
        }
        pty002._set_trace_bundle_verification(
            summary, True, verification_attempted=True
        )
        self.assertFalse(summary["trace_valid"])
        self.assertEqual(summary["trace_status"], "invalid_trace")
        self.assertFalse(summary["criteria_satisfied"])



if __name__ == "__main__":
    unittest.main()
