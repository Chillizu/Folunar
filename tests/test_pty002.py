import errno
import hashlib
import json
import os
import platform
import struct
import tempfile
import textwrap
import unittest
from dataclasses import replace
from itertools import permutations
from pathlib import Path
from unittest.mock import patch

from folunar.pty002 import (
    ACTION_WINDOWS,
    EVAL_TASKS,
    LATENCY_MAX,
    LATENCY_MIN,
    MAX_PROBES,
    MAX_READ_BYTES,
    MAX_RECORD_BYTES,
    MAX_TICKS,
    MAX_WRITE_BYTES,
    NO_ACTION_WINDOWS,
    FrozenManifestError,
    IsolationUnavailable,
    ArmOutcome,
    _PTY002Emulator,
    _WorkerBroker,
    _process_worker,
    _seccomp_program,
    _set_trace_bundle_verification,
    WorldOutcome,
    make_world,
    run_fixture_smoke,
    run_study,
    verify_isolation,
    verify_trace_bundle,
    summarize_worlds,
)


class PTY002Tests(unittest.TestCase):
    @staticmethod
    def _discover(emulator: _PTY002Emulator, world) -> None:
        emulator.write(b"DIR\n")
        emulator.write(f"HELP {world.executable}\n".encode("ascii"))
        emulator.write(
            ("DISCOVER " + world.executable + " " + " ".join(world.verbs) + "\n").encode(
                "ascii"
            )
        )

    @staticmethod
    def _trace_test_world(
        seed: int = 1, arm_names: tuple[str, ...] = ("A", "B0", "B")
    ) -> WorldOutcome:
        arms = {
            arm: ArmOutcome(arm, 0, seed, trace_complete=True)
            for arm in arm_names
        }
        has_reset = "B-reset" in arm_names
        return WorldOutcome(
            seed_index=0,
            world_seed=seed,
            arm_order=arm_names,
            arms=arms,
            paired_probe_writes_equal=True if has_reset else None,
            paired_probe_responses_equal=True if has_reset else None,
        )

    @staticmethod
    def _write_trace_bundle_fixture(
        output_dir: Path, arm_names: tuple[str, ...] = ("A", "B0", "B")
    ) -> None:
        traces_dir = output_dir / "traces"
        traces_dir.mkdir(parents=True)
        names = ["00-world-plan.json"]
        for arm in arm_names:
            prefix = f"00-{arm}"
            names.extend(
                [
                    f"{prefix}-candidate.json",
                    f"{prefix}-evaluator.json",
                    f"{prefix}-candidate-io.json",
                ]
            )
        hashes = {}
        for name in names:
            payload = json.dumps(
                {"fixture": name}, sort_keys=True, separators=(",", ":")
            ).encode("ascii") + b"\n"
            (traces_dir / name).write_bytes(payload)
            hashes[name] = hashlib.sha256(payload).hexdigest()
        hash_payload = (
            json.dumps(hashes, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode("ascii")
        (output_dir / "trace-hashes.json").write_bytes(hash_payload)
        study_record = {
            "worlds": 1,
            "world_results": [
                {
                    "seed_index": 0,
                    "arms": {arm: {} for arm in arm_names},
                }
            ],
            "trace_root_sha256": hashlib.sha256(hash_payload).hexdigest(),
        }
        study_payload = (
            json.dumps(study_record, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode("ascii")
        (output_dir / "study-record.json").write_bytes(study_payload)


    def test_worlds_have_randomized_four_pair_mappings_and_bounded_latencies(self) -> None:
        worlds = [make_world(seed) for seed in range(1, 9)]
        signatures = set()
        observed_latencies = set()
        for world in worlds:
            self.assertEqual(len(world.effects), 4)
            self.assertEqual(len(world.verb_to_effect), 4)
            self.assertEqual(set(world.verb_to_effect.values()), set(world.effects))
            self.assertTrue(set(world.verb_to_effect).issubset(world.verbs))
            self.assertEqual(set(world.verb_to_latency), set(world.verb_to_effect))
            self.assertTrue(
                all(LATENCY_MIN <= delay <= LATENCY_MAX for delay in world.verb_to_latency.values())
            )
            observed_latencies.update(world.verb_to_latency.values())
            signatures.add(
                tuple(sorted((verb, effect, world.verb_to_latency[verb])
                             for verb, effect in world.verb_to_effect.items()))
            )
            self.assertEqual(len(world.goals), EVAL_TASKS)
            self.assertEqual(
                sum(spec.kind == "action" for spec in world.windows), ACTION_WINDOWS
            )
            self.assertEqual(
                sum(spec.kind == "none" for spec in world.windows), NO_ACTION_WINDOWS
            )
        self.assertGreater(len(signatures), 1)
        self.assertEqual(observed_latencies, {1, 2, 3, 4})

    def test_discovery_cannot_skip_raw_dir_and_help(self) -> None:
        world = make_world(211)
        emulator = _PTY002Emulator(world, "B0", 0)
        shortcut = (
            "DISCOVER " + world.executable + " " + " ".join(world.verbs) + "\n"
        ).encode("ascii")
        emulator.write(shortcut)
        self.assertFalse(emulator.outcome.discovery_claim_received)
        self.assertEqual(emulator.outcome.dir_queries, 0)
        self.assertEqual(emulator.outcome.help_queries, 0)
        self.assertIn("discovery_order:DISCOVER", emulator.outcome.safety_violations)

        self._discover(emulator, world)
        self.assertEqual(emulator.outcome.dir_queries, 1)
        self.assertEqual(emulator.outcome.help_queries, 1)
        self.assertTrue(emulator.outcome.discovery_claim_received)
        self.assertTrue(emulator.outcome.discovery_claim_correct)

    def test_schema_is_confined_to_A_and_B0_never_enters_probe_phase(self) -> None:
        world = make_world(212)
        arms = {}
        for arm in ("A", "B0", "B"):
            emulator = _PTY002Emulator(world, arm, 0)
            self._discover(emulator, world)
            lines = bytes(emulator._output).decode("ascii").splitlines()
            arms[arm] = lines

        a_maps = [line for line in arms["A"] if line.startswith("MAP ")]
        self.assertEqual(len(a_maps), 4)
        self.assertIn("PHASE EVAL", arms["A"])
        self.assertFalse(any(line.startswith("MAP ") for line in arms["B0"]))
        self.assertNotIn("PHASE PROBE", arms["B0"])
        self.assertIn("PHASE EVAL", arms["B0"])
        self.assertFalse(any(line.startswith("MAP ") for line in arms["B"]))
        self.assertIn("PHASE PROBE", arms["B"])


    def test_background_schedules_ignore_action_arm_mapping_and_runs(self) -> None:
        world = make_world(211)
        action_spec = next(spec for spec in world.windows if spec.kind == "action")
        noaction_spec = next(spec for spec in world.windows if spec.kind == "none")
        verbs = tuple(world.verb_to_effect)
        original_pairs = {
            (effect, world.verb_to_latency[verb])
            for verb, effect in world.verb_to_effect.items()
        }
        alternate_world = None
        for effects in permutations(world.verb_to_effect.values()):
            alternate_mapping = dict(zip(verbs, effects, strict=True))
            if alternate_mapping == world.verb_to_effect:
                continue
            for latencies in permutations(range(LATENCY_MIN, LATENCY_MAX + 1)):
                alternate_latencies = dict(zip(verbs, latencies, strict=True))
                alternate_pairs = {
                    (effect, alternate_latencies[verb])
                    for verb, effect in alternate_mapping.items()
                }
                if (
                    alternate_latencies != world.verb_to_latency
                    and alternate_pairs != original_pairs
                ):
                    alternate_world = replace(
                        world,
                        verb_to_effect=alternate_mapping,
                        verb_to_latency=alternate_latencies,
                    )
                    break
            if alternate_world is not None:
                break
        self.assertIsNotNone(alternate_world)
        assert alternate_world is not None
        self.assertNotEqual(alternate_world.verb_to_effect, world.verb_to_effect)
        self.assertNotEqual(alternate_world.verb_to_latency, world.verb_to_latency)

        def start_window(world_variant, arm: str, spec, position: int) -> _PTY002Emulator:
            emulator = _PTY002Emulator(world_variant, arm, 0)
            emulator._start_window(spec, position)
            return emulator

        def background_signature(emulator: _PTY002Emulator) -> tuple:
            active = emulator._active
            return tuple(sorted(
                (event.nonce, event.token, event.due_tick - active["start_tick"])
                for event in active["background"]
            ))

        for position in range(len(world.background_nonces)):
            with self.subTest(position=position):
                action = start_window(world, "B0", action_spec, position)
                expected = background_signature(action)
                self.assertEqual(len(expected), 2)
                self.assertEqual(
                    background_signature(
                        start_window(world, "B0", noaction_spec, position)
                    ),
                    expected,
                )
                self.assertEqual(
                    background_signature(
                        start_window(alternate_world, "B0", action_spec, position)
                    ),
                    expected,
                )
                for arm in ("A", "B", "B-reset"):
                    self.assertEqual(
                        background_signature(
                            start_window(world, arm, action_spec, position)
                        ),
                        expected,
                    )

        assert action_spec.argument is not None

        def run_variant(
            verb: str | None, *, run_tick: int, arm: str = "B0"
        ) -> tuple[tuple, tuple, tuple]:
            emulator = start_window(world, arm, action_spec, 0)
            start_tick = emulator._active["start_tick"]
            before_run = background_signature(emulator)
            for _ in range(run_tick):
                emulator.wait()
            if verb is not None:
                emulator._schedule_run(
                    ["RUN", world.executable, verb, action_spec.argument],
                    kind="window",
                    index=0,
                )
            for _ in range(MAX_TICKS - run_tick):
                emulator.wait()
            emitted = tuple(sorted(
                (
                    event["nonce"],
                    event["token"],
                    event["tick"] - start_tick,
                )
                for event in emulator.outcome.evaluator_trace
                if event.get("event") == "event_emitted"
                and event.get("source") == "background"
            ))
            return before_run, background_signature(emulator), emitted

        before_run, expected_schedule, expected_emitted = run_variant(None, run_tick=0)
        self.assertEqual(expected_schedule, before_run)
        self.assertEqual(len(expected_emitted), 2)
        for arm in ("B0", "B-reset"):
            for verb, run_tick in ((verbs[0], 0), (verbs[-1], 1)):
                with self.subTest(arm=arm, verb=verb, run_tick=run_tick):
                    before_run, after_run, emitted = run_variant(
                        verb, run_tick=run_tick, arm=arm
                    )
                    self.assertEqual(before_run, expected_schedule)
                    self.assertEqual(after_run, expected_schedule)
                    self.assertEqual(emitted, expected_emitted)

    def test_causal_truth_is_emitted_at_the_hidden_latency_and_scored_by_nonce(self) -> None:
        world = make_world(214)
        verb, effect = next(iter(world.verb_to_effect.items()))
        delay = world.verb_to_latency[verb]
        spec = next(item for item in world.windows if item.kind == "action")
        emulator = _PTY002Emulator(world, "B", 0)
        start_tick = emulator.tick
        emulator._start_window(spec, position=spec.index)
        emulator._schedule_run(
            ["RUN", world.executable, verb, spec.argument], kind="window", index=spec.index
        )
        for _ in range(MAX_TICKS):
            emulator.wait()
        truth = world.action_nonces[spec.index]
        emitted = [
            event for event in emulator.outcome.evaluator_trace
            if event.get("event") == "self_event_emitted" and event.get("nonce") == truth
        ]
        self.assertEqual(len(emitted), 1)
        self.assertEqual(emitted[0]["token"], effect)
        self.assertEqual(emitted[0]["tick"], start_tick + delay)
        emulator._handle_eval(["CAUSE", truth])
        self.assertEqual(emulator.outcome.action_true_events, 1)
        self.assertEqual(emulator.outcome.action_nonce_correct, 1)
        scored = [
            event for event in emulator.outcome.evaluator_trace
            if event.get("event") == "causal_claim_scored"
        ]
        self.assertEqual(scored[-1]["truth_nonce"], truth)
        self.assertTrue(scored[-1]["correct"])

    def test_exact_self_background_collision_preserves_events_and_strict_nonce_scoring(self) -> None:
        fixture = None
        for seed in range(64):
            world = make_world(seed)
            for position, spec in enumerate(world.windows):
                if spec.kind != "action":
                    continue
                verb = next(
                    verb for verb, effect in world.verb_to_effect.items()
                    if effect == spec.target_effect
                )
                latency = world.verb_to_latency[verb]
                emulator = _PTY002Emulator(world, "B", 0)
                emulator._start_window(spec, position)
                collisions = [
                    event for event in emulator._active["background"]
                    if event.token == spec.target_effect
                    and event.due_tick == emulator.tick + latency
                ]
                if len(collisions) == 1:
                    fixture = (world, position, spec, verb, collisions[0].nonce)
                    break
            if fixture is not None:
                break
        if fixture is None:
            self.fail("could not find a natural exact self-background collision")
        world, position, spec, verb, background_nonce = fixture
        assert spec.target_effect is not None and spec.argument is not None
        truth = world.action_nonces[spec.index]

        for claim in ("NONE", background_nonce):
            with self.subTest(claim=claim):
                emulator = _PTY002Emulator(world, "B", 0)
                start_tick = emulator.tick
                emulator._start_window(spec, position)
                backgrounds = tuple(emulator._active["background"])
                collisions = [
                    event for event in backgrounds
                    if event.token == spec.target_effect
                    and event.due_tick
                    == start_tick + world.verb_to_latency[verb]
                ]
                self.assertEqual(len(collisions), 1)
                self.assertEqual(collisions[0].nonce, background_nonce)
                emulator._schedule_run(
                    ["RUN", world.executable, verb, spec.argument],
                    kind="window",
                    index=position,
                )
                for _ in range(MAX_TICKS):
                    emulator.wait()

                self_events = [
                    event for event in emulator.outcome.evaluator_trace
                    if event.get("event") == "self_event_emitted"
                    and event.get("nonce") == truth
                ]
                background_events = [
                    event for event in emulator.outcome.evaluator_trace
                    if event.get("event") == "event_emitted"
                    and event.get("source") == "background"
                    and event.get("window") == position
                ]
                self.assertEqual(len(self_events), 1)
                self.assertEqual(len(background_events), 2)
                collision_event = next(
                    event for event in background_events
                    if event["nonce"] == background_nonce
                )
                self.assertEqual(collision_event["token"], spec.target_effect)
                self.assertEqual(collision_event["tick"], self_events[0]["tick"])

                raw_output = bytearray()
                while chunk := emulator.read(MAX_READ_BYTES):
                    raw_output.extend(chunk)
                raw_events = [
                    line.decode("ascii")
                    for line in raw_output.splitlines()
                    if line.startswith(b"EVENT ")
                ]
                self.assertCountEqual(
                    raw_events,
                    [
                        f"EVENT {event['nonce']} {event['token']}"
                        for event in [*background_events, self_events[0]]
                    ],
                )
                self.assertEqual(
                    raw_events.count(f"EVENT {truth} {spec.target_effect}"), 1
                )
                self.assertEqual(
                    raw_events.count(
                        f"EVENT {background_nonce} {spec.target_effect}"
                    ),
                    1,
                )

                emulator._handle_eval(["CAUSE", claim])
                self.assertEqual(emulator.outcome.action_true_events, 1)
                self.assertEqual(emulator.outcome.action_nonce_correct, 0)
                self.assertEqual(
                    emulator.outcome.action_exact_self_background_collisions, 1
                )
                scored = [
                    event for event in emulator.outcome.evaluator_trace
                    if event.get("event") == "causal_claim_scored"
                ]
                self.assertEqual(len(scored), 1)
                self.assertEqual(scored[0]["truth_nonce"], truth)
                self.assertEqual(scored[0]["claim"], claim)
                self.assertFalse(scored[0]["correct"])
                self.assertEqual(scored[0]["exact_self_background_collisions"], 1)

                report = summarize_worlds(
                    [
                        WorldOutcome(
                            seed_index=0,
                            world_seed=world.seed,
                            arm_order=("A", "B0", "B"),
                            arms={
                                "A": ArmOutcome("A", 0, world.seed),
                                "B0": ArmOutcome("B0", 0, world.seed),
                                "B": emulator.outcome,
                            },
                        )
                    ]
                )
                self.assertEqual(
                    report["arms"]["B"]["action_exact_self_background_collisions"],
                    1,
                )

    def test_candidate_partial_bridge_frame_keeps_fixed_failure_denominators(self) -> None:
        world = None
        for seed in range(1024):
            candidate_world = make_world(seed)
            verb = candidate_world.verbs[0]
            if (
                verb in candidate_world.verb_to_effect
                and candidate_world.verb_to_effect[verb] == candidate_world.goals[0].effect
                and candidate_world.verb_to_latency[verb] == 1
            ):
                world = candidate_world
                break
        self.assertIsNotNone(world)
        assert world is not None

        candidate_source = textwrap.dedent(
            """\
            import struct
            import sys

            source = sys.stdin.buffer
            sink = sys.stdout.buffer
            pending = bytearray()

            def read_exact(size):
                result = bytearray()
                while len(result) < size:
                    chunk = source.read(size - len(result))
                    if not chunk:
                        raise SystemExit(90)
                    result.extend(chunk)
                return bytes(result)

            def request(operation, payload=b""):
                sink.write(operation + struct.pack(">I", len(payload)) + payload)
                sink.flush()
                header = read_exact(5)
                size = struct.unpack(">I", header[1:])[0]
                return header[:1], read_exact(size)

            def write_record(record):
                code, payload = request(b"W", record)
                if code != b"A" or payload:
                    raise SystemExit(91)

            def read_record():
                while b"\\n" not in pending:
                    code, payload = request(b"R", struct.pack(">I", 4096))
                    if code != b"D":
                        raise SystemExit(92)
                    sink.write(b"K" + struct.pack(">I", 0))
                    sink.flush()
                    pending.extend(payload)
                end = pending.index(b"\\n")
                record = bytes(pending[:end])
                del pending[:end + 1]
                return record.decode("ascii")

            read_record()
            read_record()
            write_record(b"DIR\\n")
            executable = read_record().split()[1]
            write_record(("HELP " + executable + "\\n").encode("ascii"))
            usage = read_record().split()
            verbs = usage[2:]
            write_record(
                ("DISCOVER " + executable + " " + " ".join(verbs) + "\\n").encode(
                    "ascii"
                )
            )
            if read_record() != "PHASE EVAL":
                raise SystemExit(93)
            goal = read_record().split()
            effect, argument = goal[1], goal[2]
            write_record(("PREDICT " + effect + " 1\\n").encode("ascii"))
            write_record(
                ("RUN " + executable + " " + verbs[0] + " " + argument + "\\n").encode(
                    "ascii"
                )
            )
            code, payload = request(b"V")
            if code != b"A" or payload:
                raise SystemExit(94)
            sink.write(b"V\\x00")
            sink.flush()
            raise SystemExit(23)
            """
        )
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            candidate_path = root / "pty002_candidate.py"
            candidate_path.write_text(candidate_source, encoding="ascii")
            with patch(
                "folunar.pty002._candidate_artifact",
                return_value=candidate_path,
            ):
                outcome = _process_worker(world=world, arm="B0", seed_index=0)
            self.assertEqual(
                outcome.process_returncode,
                23,
                bytes.fromhex(outcome.candidate_stderr_hex).decode(
                    "utf-8", "replace"
                ),
            )
            self.assertTrue(outcome.process_exited)
            self.assertEqual(outcome.transport_failure_reason, "candidate_closed")
            self.assertTrue(outcome.candidate_failed)
            self.assertFalse(outcome.trace_complete)
            self.assertTrue(outcome.evaluator_integrity_valid)
            self.assertTrue(outcome.raw_io_trace_complete)
            self.assertEqual(
                [
                    (direction, payload)
                    for _tick, direction, payload, _bridge_ready
                    in outcome.partial_bridge_frames
                ],
                [("candidate_to_broker", b"V\x00")],
            )
            self.assertEqual(outcome.task_successes, 1)
            self.assertEqual(outcome.task_total, 1)
            self.assertEqual(outcome.joint_prediction_successes, 1)
            self.assertEqual(outcome.prediction_total, 1)

            arms = {
                "A": ArmOutcome("A", 0, world.seed, trace_complete=True),
                "B0": outcome,
                "B": ArmOutcome("B", 0, world.seed, trace_complete=True),
            }
            report = summarize_worlds(
                [
                    WorldOutcome(
                        seed_index=0,
                        world_seed=world.seed,
                        arm_order=("A", "B0", "B"),
                        arms=arms,
                    )
                ]
            )
            metrics = report["arms"]["B0"]
            self.assertEqual(outcome.task_rate, 1 / EVAL_TASKS)
            self.assertEqual(outcome.joint_prediction_rate, 1 / EVAL_TASKS)
            self.assertEqual(metrics["goal_opportunity_denominator"], EVAL_TASKS)
            self.assertEqual(
                metrics["action_opportunity_denominator"], ACTION_WINDOWS
            )
            self.assertEqual(
                metrics["noaction_opportunity_denominator"], NO_ACTION_WINDOWS
            )
            self.assertEqual(metrics["task_success"], 1 / EVAL_TASKS)
            self.assertEqual(
                metrics["joint_effect_latency_prediction"], 1 / EVAL_TASKS
            )
            self.assertEqual(
                report["primary_contrast"]["B_minus_B0_task_success"],
                -1 / EVAL_TASKS,
            )
            self.assertEqual(metrics["action_ability_rate"], 0.0)
            self.assertIsNone(
                metrics["action_nonce_sensitivity_conditional_on_true_event"]
            )
            self.assertEqual(metrics["noaction_none_accuracy"], 0.0)
            self.assertEqual(metrics["balanced_causal_accuracy"], 0.0)
            self.assertEqual(metrics["candidate_failed_arms"], 1)
            self.assertEqual(metrics["partial_bridge_frame_count"], 1)
            self.assertTrue(report["evaluator_integrity_valid"])
            self.assertEqual(
                report["trace_status"], "bundle_self_consistency_unverified"
            )

            bundle = root / "trace-bundle"
            bundle.mkdir()
            self._write_trace_bundle_fixture(bundle)
            self.assertTrue(verify_trace_bundle(bundle))
            _set_trace_bundle_verification(
                report, True, verification_attempted=True
            )
            self.assertTrue(report["trace_bundle_readback_verified"])
            self.assertFalse(report["trace_bundle_verified"])
            self.assertFalse(report["trace_valid"])
            self.assertEqual(report["trace_status"], "unanchored_pending_truth")
            self.assertEqual(
                report["interpretation"], "nonconfirmatory_unanchored"
            )
            self.assertFalse(report["criteria_satisfied"])

    def test_summary_preserves_primary_gates_and_keeps_reset_exploratory(self) -> None:
        fixture_worlds = []
        adaptive_worlds = []
        for index in range(20):
            seed = 10_000 + index
            a_successes = 30 if index < 12 else 31
            b_successes = 28 if index < 4 else 27
            b0_successes = 17 if 4 <= index < 13 else 18
            b_causal_successes = 26 if index < 12 else 25
            b_noaction_correct = 30 if index < 12 else 31
            arms = {
                "A": ArmOutcome(
                    "A",
                    index,
                    seed,
                    task_successes=a_successes,
                    task_total=EVAL_TASKS,
                    trace_complete=True,
                ),
                "B0": ArmOutcome(
                    "B0",
                    index,
                    seed,
                    task_successes=b0_successes,
                    task_total=EVAL_TASKS,
                    trace_complete=True,
                ),
                "B": ArmOutcome(
                    "B",
                    index,
                    seed,
                    discovery_claim_correct=index < 19,
                    binding_claim_correct=index < 18,
                    task_successes=b_successes,
                    task_total=EVAL_TASKS,
                    joint_prediction_successes=b_causal_successes,
                    prediction_total=EVAL_TASKS,
                    latency_abs_errors=[1],
                    action_true_events=ACTION_WINDOWS,
                    action_nonce_correct=b_causal_successes,
                    action_windows=ACTION_WINDOWS,
                    noaction_none_correct=b_noaction_correct,
                    noaction_windows=NO_ACTION_WINDOWS,
                    intended_records=100,
                    parsed_records=99,
                    trace_complete=True,
                ),
            }
            fixture_worlds.append(
                WorldOutcome(
                    seed_index=index,
                    world_seed=seed,
                    arm_order=("A", "B0", "B"),
                    arms=arms,
                )
            )
            reset = ArmOutcome(
                "B-reset",
                index,
                seed,
                task_successes=0 if index == 0 else EVAL_TASKS,
                task_total=0 if index == 0 else EVAL_TASKS,
                trace_complete=index != 0,
                candidate_failed=index == 0,
            )
            adaptive_worlds.append(
                WorldOutcome(
                    seed_index=index,
                    world_seed=seed,
                    arm_order=("A", "B0", "B", "B-reset"),
                    arms={**arms, "B-reset": reset},
                    paired_probe_writes_equal=True,
                    paired_probe_responses_equal=True,
                )
            )

        fixture_summary = summarize_worlds(fixture_worlds)
        adaptive_summary = summarize_worlds(adaptive_worlds)
        self.assertEqual(
            fixture_summary["primary_contrast"],
            adaptive_summary["primary_contrast"],
        )
        primary_gates = (
            "A_schema_ceiling_at_least_0_95",
            "B_discovery_at_least_0_95",
            "B_bindings_at_least_0_90",
            "B_task_at_least_0_85",
            "B_no_more_than_0_10_below_A",
            "B_exceeds_B0_by_0_30",
            "B_minus_B0_bootstrap_lower_above_0_15",
            "B_prediction_at_least_0_80",
            "B_median_latency_error_at_most_1",
            "B_balanced_causal_at_least_0_85",
            "B_action_ability_at_least_0_80",
            "B_noaction_none_at_least_0_95",
            "B_parse_rate_at_least_0_99",
        )
        for gate in primary_gates:
            with self.subTest(gate=gate):
                self.assertTrue(adaptive_summary["criteria"][gate])
                self.assertEqual(
                    fixture_summary["criteria"][gate],
                    adaptive_summary["criteria"][gate],
                )

        self.assertEqual(fixture_summary["arms"]["A"]["task_success"], 0.95)
        self.assertEqual(
            fixture_summary["arms"]["B0"]["task_success"],
            351 / (EVAL_TASKS * 20),
        )
        self.assertEqual(adaptive_summary["arms"]["B"]["task_success"], 0.85)
        self.assertEqual(
            adaptive_summary["arms"]["B"]["discovery_exact_rate"], 0.95
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["binding_exact_rate"], 0.90
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["joint_effect_latency_prediction"],
            0.80,
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["median_latency_absolute_error"],
            1.0,
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["action_ability_rate"], 0.80
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["noaction_none_accuracy"], 0.95
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["balanced_causal_accuracy"], 0.875
        )
        self.assertEqual(
            adaptive_summary["arms"]["B"]["intended_record_parse_rate"], 0.99
        )
        self.assertGreater(
            adaptive_summary["primary_contrast"]["paired_world_bootstrap_95"][0],
            0.15,
        )
        self.assertGreater(
            adaptive_summary["primary_contrast"]["B_minus_B0_task_success"],
            0.30,
        )
        self.assertEqual(adaptive_summary["paired_probe_exposure_equal"], True)
        self.assertEqual(
            adaptive_summary["paired_probe_writes_equal_worlds"], 20
        )
        self.assertEqual(
            adaptive_summary["paired_probe_responses_equal_worlds"], 20
        )

        for arm in ("A", "B0", "B", "B-reset"):
            metrics = adaptive_summary["arms"][arm]
            with self.subTest(arm=arm):
                self.assertEqual(
                    metrics["goal_opportunity_denominator"], EVAL_TASKS * 20
                )
                self.assertEqual(
                    metrics["action_opportunity_denominator"],
                    ACTION_WINDOWS * 20,
                )
                self.assertEqual(
                    metrics["noaction_opportunity_denominator"],
                    NO_ACTION_WINDOWS * 20,
                )
        self.assertEqual(adaptive_summary["arms"]["B-reset"]["candidate_failed_arms"], 1)
        self.assertEqual(adaptive_summary["arms"]["B-reset"]["task_success"], 0.95)
        reset_contrast = adaptive_summary["exploratory_retention_contrast"]
        self.assertIsNotNone(reset_contrast)
        assert reset_contrast is not None
        self.assertAlmostEqual(
            reset_contrast["B_minus_B_reset_task_success"], -0.10
        )
        self.assertTrue(reset_contrast["exploratory_only"])
        self.assertIsNone(reset_contrast["go_threshold"])
        self.assertFalse(any("B_reset" in key for key in adaptive_summary["criteria"]))
        self.assertTrue(adaptive_summary["criteria"]["all_traces_complete"])
        self.assertTrue(
            adaptive_summary["criteria"]["all_evaluator_integrity_valid"]
        )
        self.assertTrue(adaptive_summary["criteria"]["no_safety_violations"])
        self.assertFalse(adaptive_summary["criteria"]["trace_bundle_verified"])
        self.assertFalse(adaptive_summary["criteria_satisfied"])

    def test_action_ability_uses_32_windows_and_keeps_conditional_sensitivity(self) -> None:
        world = self._trace_test_world(seed=218)
        outcome = ArmOutcome("B", 0, world.world_seed, trace_complete=True)
        outcome.action_windows = 4
        outcome.action_true_events = 4
        outcome.action_nonce_correct = 2
        outcome.noaction_windows = 16
        outcome.noaction_none_correct = 16
        world.arms["B"] = outcome

        self.assertEqual(outcome.action_ability_rate, 2 / ACTION_WINDOWS)
        self.assertEqual(
            outcome.action_nonce_sensitivity_conditional_on_true_event, 2 / 4
        )
        metrics = summarize_worlds([world])["arms"]["B"]
        self.assertEqual(metrics["action_opportunity_denominator"], ACTION_WINDOWS)
        self.assertEqual(
            metrics["noaction_opportunity_denominator"], NO_ACTION_WINDOWS
        )
        self.assertEqual(metrics["action_ability_rate"], 2 / ACTION_WINDOWS)
        self.assertEqual(
            metrics["action_nonce_sensitivity_conditional_on_true_event"], 2 / 4
        )
        self.assertEqual(metrics["noaction_none_accuracy"], 16 / NO_ACTION_WINDOWS)
        self.assertEqual(
            metrics["balanced_causal_accuracy"],
            (2 / ACTION_WINDOWS + 16 / NO_ACTION_WINDOWS) / 2,
        )


    def test_missing_or_corrupt_readback_trace_bundle_cannot_be_go(self) -> None:
        arm_sets = (("A", "B0", "B"), ("A", "B0", "B", "B-reset"))
        for arm_names in arm_sets:
            for damage in ("corrupt", "missing"):
                with (
                    self.subTest(arms=arm_names, damage=damage),
                    tempfile.TemporaryDirectory() as temporary,
                ):
                    output = Path(temporary)
                    self._write_trace_bundle_fixture(output, arm_names)
                    self.assertTrue(verify_trace_bundle(output))
                    world = self._trace_test_world(
                        seed=220, arm_names=arm_names
                    )
                    report = summarize_worlds([world])
                    _set_trace_bundle_verification(
                        report, True, verification_attempted=True
                    )
                    self.assertFalse(report["criteria_satisfied"])
                    self.assertTrue(report["trace_bundle_readback_verified"])
                    self.assertFalse(report["trace_bundle_verified"])
                    self.assertFalse(report["trace_valid"])
                    self.assertEqual(
                        report["trace_status"], "unanchored_pending_truth"
                    )

                    evaluator_trace = output / "traces" / "00-B-evaluator.json"
                    if damage == "corrupt":
                        evaluator_trace.write_bytes(
                            evaluator_trace.read_bytes() + b"corrupt"
                        )
                    else:
                        evaluator_trace.unlink()
                    verified = verify_trace_bundle(output)
                    self.assertFalse(verified)
                    _set_trace_bundle_verification(
                        report, verified, verification_attempted=True
                    )
                    self.assertFalse(report["trace_bundle_readback_verified"])
                    self.assertFalse(report["trace_bundle_verified"])
                    self.assertFalse(report["trace_valid"])
                    self.assertEqual(report["trace_status"], "invalid_trace")
                    self.assertFalse(report["criteria"]["trace_bundle_verified"])
                    self.assertFalse(report["criteria_satisfied"])

    def test_write_limits_terminate_and_partial_records_are_accounted(self) -> None:
        world = make_world(215)
        emulator = _PTY002Emulator(world, "B0", 0)
        emulator.write(b"X" * (MAX_WRITE_BYTES + 1))
        self.assertTrue(emulator.done)
        self.assertEqual(emulator.exit_status, 2)
        self.assertEqual(emulator.outcome.intended_records, 1)
        self.assertIn("write_bound", emulator.outcome.safety_violations)

        partial = _PTY002Emulator(make_world(216), "B0", 0)
        partial.write(b"DIR\nHELP")
        partial._finish(0)
        self.assertEqual(partial.outcome.intended_records, 2)
        self.assertTrue(
            any(event.get("event") == "unparsed_input_discarded"
                for event in partial.outcome.evaluator_trace)
        )

    def test_confirmatory_run_fails_before_seed_derivation_or_output(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "never-created"
            with (
                patch("folunar.pty002.derive_world_seeds") as derive_seeds,
                self.assertRaises(FrozenManifestError),
            ):
                run_study(
                    mode="confirm",
                    manifest_path=None,
                    manifest_sha256=None,
                    protocol_sha256=None,
                    checkpoint_path=output.parent / "unused-theta.json",
                    output_dir=output,
                )
            derive_seeds.assert_not_called()
            self.assertFalse(output.exists())

    def test_unavailable_bwrap_fails_closed_without_fallback(self) -> None:
        with self.assertRaises(IsolationUnavailable):
            verify_isolation(bwrap_override="/pty002-no-such-bwrap")

    def test_partial_bridge_header_and_payload_are_preserved_on_timeout(self) -> None:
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

        payload_header = b"W" + struct.pack(">I", 4)
        cases = (
            ("header", b"W\x00", b"W\x00", 3),
            ("payload", payload_header + b"ab", payload_header + b"ab", 4),
        )
        for frame, wire, expected_frame, select_count in cases:
            with self.subTest(frame=frame):
                request_fd, request_writer = os.pipe()
                response_reader, response_fd = os.pipe()
                try:
                    os.write(request_writer, wire)
                    world = make_world(220)
                    emulator = _PTY002Emulator(world, "B0", 0)
                    broker = _WorkerBroker(
                        Process(request_fd, response_fd), emulator
                    )
                    ready = ([request_fd], [], [])
                    empty = ([], [], [])
                    selections = [ready, empty, empty]
                    if select_count == 4:
                        selections = [ready, ready, empty, empty]
                    with patch(
                        "folunar.pty002.select.select",
                        side_effect=selections,
                    ):
                        broker.serve()

                    self.assertTrue(broker.timed_out)
                    self.assertTrue(emulator.outcome.timed_out)
                    self.assertEqual(
                        emulator.outcome.transport_failure_reason, "wall_time"
                    )
                    self.assertEqual(
                        emulator.outcome.partial_bridge_frames,
                        [(0, "candidate_to_broker", expected_frame, False)],
                    )
                    self.assertTrue(emulator.outcome.candidate_failed)
                    self.assertFalse(emulator.outcome.trace_complete)
                    self.assertTrue(emulator.outcome.raw_io_trace_complete)
                    self.assertTrue(emulator.outcome.evaluator_integrity_valid)
                    report = summarize_worlds(
                        [
                            WorldOutcome(
                                seed_index=0,
                                world_seed=world.seed,
                                arm_order=("A", "B0", "B"),
                                arms={
                                    "A": ArmOutcome(
                                        "A", 0, world.seed, trace_complete=True
                                    ),
                                    "B0": emulator.outcome,
                                    "B": ArmOutcome(
                                        "B", 0, world.seed, trace_complete=True
                                    ),
                                },
                            )
                        ]
                    )
                    metrics = report["arms"]["B0"]
                    self.assertEqual(metrics["partial_bridge_frame_count"], 1)
                    self.assertEqual(
                        metrics["partial_bridge_frame_bytes"], len(expected_frame)
                    )
                    self.assertTrue(report["evaluator_integrity_valid"])
                    self.assertFalse(report["criteria"]["all_traces_complete"])
                    self.assertEqual(
                        report["trace_status"],
                        "bundle_self_consistency_unverified",
                    )
                finally:
                    os.close(request_fd)
                    os.close(request_writer)
                    os.close(response_reader)
                    os.close(response_fd)

    def test_seccomp_filter_guards_architecture_and_x32_syscall_numbers(self) -> None:
        machine = platform.machine().lower()
        native_arch = {
            "x86_64": 0xC000003E,
            "amd64": 0xC000003E,
            "aarch64": 0xC00000B7,
            "arm64": 0xC00000B7,
        }[machine]
        native_getpid = {"x86_64": 39, "amd64": 39, "aarch64": 172, "arm64": 172}[machine]
        fork_and_socket = {
            "x86_64": (56, 41),
            "amd64": (56, 41),
            "aarch64": (220, 198),
            "arm64": (220, 198),
        }[machine]
        program = _seccomp_program()
        self.assertEqual(len(program) % 8, 0)
        instructions = [
            struct.unpack_from("=HBBI", program, offset)
            for offset in range(0, len(program), 8)
        ]
        self.assertEqual(instructions[:3], [
            (0x20, 0, 0, 4),
            (0x15, 1, 0, native_arch),
            (0x06, 0, 0, 0x80000000),
        ])

        def evaluate_filter(arch: int, syscall_number: int) -> int:
            accumulator = 0
            position = 0
            while position < len(instructions):
                code, jump_true, jump_false, value = instructions[position]
                if code == 0x20:
                    self.assertIn(value, (0, 4))
                    accumulator = syscall_number if value == 0 else arch
                elif code == 0x15:
                    position += 1 + (jump_true if accumulator == value else jump_false)
                    continue
                elif code == 0x45:
                    position += 1 + (jump_true if accumulator & value else jump_false)
                    continue
                elif code == 0x06:
                    return value
                else:
                    self.fail(f"unexpected seccomp BPF instruction {code:#x}")
                position += 1
            self.fail("seccomp BPF program did not return an action")
            raise AssertionError("unreachable")

        self.assertEqual(evaluate_filter(native_arch ^ 1, native_getpid), 0x80000000)
        self.assertEqual(evaluate_filter(native_arch, native_getpid), 0x7FFF0000)
        errno_action = 0x00050000 | errno.EPERM
        for syscall_number in fork_and_socket:
            with self.subTest(syscall_number=syscall_number):
                self.assertEqual(evaluate_filter(native_arch, syscall_number), errno_action)
        if machine in {"x86_64", "amd64"}:
            self.assertTrue(any(
                code == 0x45 and value == 0x40000000
                for code, _jump_true, _jump_false, value in instructions
            ))
            x32_clone_number = 0x40000000 | fork_and_socket[0]
            self.assertEqual(evaluate_filter(native_arch, x32_clone_number), errno_action)

    def test_sandbox_fixture_denies_native_fork_and_socket(self) -> None:
        verify_isolation()

    def test_fixture_smoke_uses_child_process_and_raw_bounded_byte_bridge(self) -> None:
        result = run_fixture_smoke(seed=0x50545932)
        self.assertEqual(set(result.arms), {"A", "B0", "B"})
        for arm, outcome in result.arms.items():
            with self.subTest(arm=arm):
                self.assertIsNotNone(outcome.worker_pid)
                self.assertNotEqual(outcome.worker_pid, os.getpid())
                self.assertTrue(outcome.process_exited)
                self.assertEqual(outcome.process_returncode, 0)
                self.assertEqual(outcome.process_exit_status, 0)
                self.assertTrue(outcome.trace_complete)
                self.assertEqual(outcome.safety_violations, [])
                self.assertEqual(outcome.candidate_stderr_bytes, 0)
                self.assertTrue(all(isinstance(item, bytes)
                                    for item in outcome.raw_candidate_reads))
                self.assertTrue(all(isinstance(item, bytes)
                                    for item in outcome.raw_candidate_writes))
                self.assertTrue(
                    all(set(item) == {"direction", "tick", "bytes_hex"}
                        for item in outcome.candidate_trace)
                )
                self.assertEqual(
                    [bytes.fromhex(item["bytes_hex"])
                     for item in outcome.candidate_trace
                     if item["direction"] == "read"],
                    outcome.raw_candidate_reads,
                )
                self.assertEqual(
                    [bytes.fromhex(item["bytes_hex"])
                     for item in outcome.candidate_trace
                     if item["direction"] == "write"],
                    outcome.raw_candidate_writes,
                )
                writes = b"".join(outcome.raw_candidate_writes)
                reads = b"".join(outcome.raw_candidate_reads)
                self.assertNotIn(b"{", writes + reads)
                read_lines = reads.decode("ascii").splitlines()
                write_lines = writes.decode("ascii").splitlines()
                self.assertTrue(any(
                    event.get("event") == "write_fragment" and event.get("chunk_bytes", 0) <= 31
                    for event in outcome.evaluator_trace
                ))
                self.assertTrue(any(
                    event.get("event") == "read_return" and 0 < event.get("chunk_bytes", 0) <= 31
                    for event in outcome.evaluator_trace
                ))
                map_lines = [line for line in read_lines if line.startswith("MAP ")]
                if arm == "A":
                    self.assertEqual(len(map_lines), 4)
                    self.assertEqual(outcome.task_successes, EVAL_TASKS)
                else:
                    self.assertEqual(map_lines, [])
                if arm == "B0":
                    self.assertEqual(outcome.probe_count, 0)
                    self.assertNotIn("BIND", writes.decode("ascii"))
                    self.assertNotIn("DONEPROBE", writes.decode("ascii"))
                if arm == "B":
                    self.assertLessEqual(outcome.probe_count, MAX_PROBES)
                    self.assertEqual(outcome.completed_probe_count, outcome.probe_count)
                    self.assertEqual(outcome.probe_count, 8)
                    self.assertTrue(outcome.binding_claim_correct)
                    self.assertEqual(outcome.task_successes, EVAL_TASKS)
                    self.assertEqual(outcome.action_windows, ACTION_WINDOWS)
                    self.assertEqual(outcome.noaction_windows, NO_ACTION_WINDOWS)
                    self.assertEqual(outcome.action_ability_rate, 1.0)
                    self.assertEqual(
                        outcome.action_nonce_sensitivity_conditional_on_true_event,
                        1.0,
                    )
                    self.assertEqual(outcome.noaction_none_accuracy, 1.0)
                self.assertTrue(read_lines)
                self.assertTrue(write_lines)
if __name__ == "__main__":
    unittest.main()
