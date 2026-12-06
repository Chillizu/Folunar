from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from folunar.pty002 import _background_events, make_world
from folunar.pty002_adaptive_candidate import (
    FEATURE_NAMES,
    GENERATOR_VERSION,
    OPTIMIZER_PROVENANCE,
    PROTOCOL_VERSION,
    ROWS_PER_WORLD,
    SMOKE_NAMESPACE,
    SMOKE_WORLD_COUNT,
    THETA_FORMAT,
    THETA_VERSION,
    TRAINING_NAMESPACE,
    TRAIN_WORLD_COUNT,
    AdaptiveCandidate,
    FastAssociation,
    ThetaModel,
    event_features,
    main,
)
from folunar.pty002_candidate import StaticCandidate
from folunar.pty002_wire import RawTerminal


def _token(char: str) -> str:
    return char * 16


def _seed_digest(namespace: str, world_count: int) -> str:
    seeds = [
        int.from_bytes(
            hashlib.sha256(f"{namespace}:{index:06d}".encode("ascii")).digest()[:8],
            "big",
        )
        for index in range(world_count)
    ]
    payload = json.dumps(seeds, separators=(",", ":")).encode("ascii")
    return hashlib.sha256(payload).hexdigest()


def _checkpoint(
    path: Path,
    *,
    namespace: str = TRAINING_NAMESPACE,
    world_count: int = TRAIN_WORLD_COUNT,
) -> None:
    payload = {
        "format": THETA_FORMAT,
        "version": THETA_VERSION,
        "scorer": {
            "kind": "binary_logistic",
            "feature_names": list(FEATURE_NAMES),
            "weights": [0.0] * len(FEATURE_NAMES),
            "bias": 0.0,
            "threshold": 0.5,
        },
        "provenance": {
            "protocol_version": PROTOCOL_VERSION,
            "generator_version": GENERATOR_VERSION,
            "evaluator_generator_version": GENERATOR_VERSION,
            "evaluator_protocol_version": PROTOCOL_VERSION,
            "training_namespace": namespace,
            "seed_list_sha256": _seed_digest(namespace, world_count),
            "world_count": world_count,
            "example_count": world_count * ROWS_PER_WORLD,
            "rows_per_world": ROWS_PER_WORLD,
            "optimizer_iterations_completed": 200,
            "optimizer": dict(OPTIMIZER_PROVENANCE),
            "torch_version": "test-only",
            "dataset": "offline make_world and evaluator _background_events truth",
            "candidate_visible_features": list(FEATURE_NAMES),
        },
    }
    path.write_text(json.dumps(payload), encoding="utf-8")


class FakeBridge:
    def __init__(self) -> None:
        self.tick = 0

    def wait(self) -> None:
        self.tick += 1


class ProbeTerminal:
    def __init__(self, observations: dict[str, list[tuple[str, int]]]) -> None:
        self.bridge = FakeBridge()
        self.observations = observations
        self.current_verb: str | None = None
        self.delivered_ticks: set[int] = set()
        self.writes: list[str] = []

    def write(self, record: str) -> None:
        self.writes.append(record)
        parts = record.split()
        if len(parts) == 4 and parts[0] == "RUN":
            self.current_verb = parts[2]
            self.bridge.tick = 0
            self.delivered_ticks.clear()

    def events_at_current_tick(self) -> list[tuple[str, str]]:
        if self.current_verb is None or self.bridge.tick in self.delivered_ticks:
            return []
        self.delivered_ticks.add(self.bridge.tick)
        return [
            ("event", f"EVENT {_token('N')} {effect}")
            for effect, latency in self.observations.get(self.current_verb, [])
            if self.bridge.tick == latency
        ]


class WindowTerminal:
    def __init__(self, events: dict[int, list[str]]) -> None:
        self.bridge = FakeBridge()
        self.events = events
        self.delivered_ticks: set[int] = set()
        self.writes: list[str] = []

    def write(self, record: str) -> None:
        self.writes.append(record)

    def events_at_current_tick(self) -> list[tuple[str, str]]:
        tick = self.bridge.tick
        if tick in self.delivered_ticks:
            return []
        self.delivered_ticks.add(tick)
        return [("event", event) for event in self.events.get(tick, [])]


class ChunkBridge:
    def __init__(self, chunks: list[bytes]) -> None:
        self.chunks = chunks

    def read(self, _size: int) -> bytes:
        return self.chunks.pop(0) if self.chunks else b""


class WorkerBridge(FakeBridge):
    @property
    def process_exited(self) -> bool:
        return True

    @property
    def exit_status(self) -> int:
        return 0


class ScriptedWorkerTerminal:
    def __init__(self, executable: str, verbs: tuple[str, ...], effect: str) -> None:
        argument = _token("Q")
        self.bridge = WorkerBridge()
        self.records = iter(
            (
                "PTY2",
                "PROMPT generic",
                f"ENTRY {executable}",
                f"USAGE {executable} {' '.join(verbs)}",
                "PHASE EVAL",
                f"GOAL {effect} {argument}",
                f"WINDOW ACTION {effect} {argument}",
                "WINDOW NONE",
                "CLOSE",
            )
        )
        self.effect = effect
        self.mode = ""
        self.run_start_tick: int | None = None
        self.emitted = False
        self.writes: list[str] = []

    def line(self) -> str:
        record = next(self.records)
        if record.startswith("GOAL "):
            self.mode = "goal"
        elif record.startswith("WINDOW ACTION "):
            self.mode = "action"
        elif record == "WINDOW NONE":
            self.mode = "none"
        return record

    def write(self, record: str) -> None:
        self.writes.append(record)
        if record.startswith("RUN "):
            self.run_start_tick = self.bridge.tick
            self.emitted = False

    def events_at_current_tick(self) -> list[tuple[str, str]]:
        if self.emitted or self.run_start_tick is None:
            return []
        delay = 1 if self.mode == "goal" else 2 if self.mode == "action" else 0
        if delay and self.bridge.tick == self.run_start_tick + delay:
            self.emitted = True
            nonce = _token("N" if self.mode == "goal" else "P")
            return [("event", f"EVENT {nonce} {self.effect}")]
        return []


class PTY002AdaptiveCandidateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.checkpoint = Path(self.tempdir.name) / "model.json"
        _checkpoint(self.checkpoint)
        self.verbs = tuple(_token(char) for char in "ABCDEFGH")
        self.executable = _token("X")
        self.effect = _token("Y")

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def _candidate(self, arm: str, terminal) -> AdaptiveCandidate:
        candidate = AdaptiveCandidate(arm, self.checkpoint, terminal=terminal)
        candidate.executable = self.executable
        candidate.verbs = self.verbs
        candidate.phi = FastAssociation(self.verbs)
        return candidate

    def test_wire_parser_discards_the_rest_of_an_oversized_fragmented_record(self) -> None:
        bridge = ChunkBridge([b"X" * 256, b"spoof\nVALID\n"])
        terminal = RawTerminal(bridge)

        self.assertEqual(terminal.drain(), ["VALID"])
        self.assertEqual(terminal.protocol_errors, 1)

        with self.assertRaisesRegex(ValueError, "single line"):
            terminal.write("DIR\nDISCOVER")

    def test_checkpoint_enforces_training_budget_seed_and_optimizer(self) -> None:
        payload = json.loads(self.checkpoint.read_text(encoding="utf-8"))

        wrong_rows = copy.deepcopy(payload)
        wrong_rows["provenance"]["world_count"] = 2
        wrong_rows["provenance"]["example_count"] = 2 * ROWS_PER_WORLD
        with self.assertRaisesRegex(ValueError, "training counts"):
            ThetaModel.from_payload(wrong_rows)

        wrong_seed = copy.deepcopy(payload)
        wrong_seed["provenance"]["seed_list_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "seed-list commitment"):
            ThetaModel.from_payload(wrong_seed)

        wrong_optimizer = copy.deepcopy(payload)
        wrong_optimizer["provenance"]["optimizer"]["iterations"] += 1
        with self.assertRaisesRegex(ValueError, "optimizer provenance"):
            ThetaModel.from_payload(wrong_optimizer)
        wrong_completed_iterations = copy.deepcopy(payload)
        wrong_completed_iterations["provenance"]["optimizer_iterations_completed"] = 199
        with self.assertRaisesRegex(ValueError, "completed optimizer iterations"):
            ThetaModel.from_payload(wrong_completed_iterations)
        duplicate = Path(self.tempdir.name) / "duplicate.json"
        duplicate.write_text('{"format":"first","format":"second"}', encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            ThetaModel.load(duplicate)

    def test_worker_accepts_only_validated_smoke_namespace_when_enabled(self) -> None:
        smoke_checkpoint = Path(self.tempdir.name) / "smoke.json"
        _checkpoint(
            smoke_checkpoint,
            namespace=SMOKE_NAMESPACE,
            world_count=SMOKE_WORLD_COUNT,
        )

        with self.assertRaisesRegex(ValueError, "accepted training namespace"):
            ThetaModel.load(smoke_checkpoint)
        model = ThetaModel.load(smoke_checkpoint, allow_smoke=True)
        self.assertEqual(model.threshold, 0.5)
        with self.assertRaisesRegex(ValueError, "accepted training namespace"):
            AdaptiveCandidate("B0", smoke_checkpoint, terminal=ProbeTerminal({}))
        AdaptiveCandidate(
            "B0", smoke_checkpoint, terminal=ProbeTerminal({}), allow_smoke=True
        )
        with patch(
            "sys.argv", ["pty002_adaptive_candidate.py", "B0", str(smoke_checkpoint)]
        ):
            self.assertEqual(main(), 70)

    def test_smoke_training_records_exact_lbfgs_iterations(self) -> None:
        try:
            from experiments.pty002_train_adaptive import train_checkpoint
        except ModuleNotFoundError as error:
            if error.name == "torch":
                self.skipTest("offline trainer smoke needs optional torch")
            raise

        checkpoint = Path(self.tempdir.name) / "trained-smoke.json"
        payload = train_checkpoint(checkpoint, smoke=True)
        provenance = payload["provenance"]
        self.assertEqual(provenance["training_namespace"], SMOKE_NAMESPACE)
        self.assertEqual(
            provenance["example_count"], SMOKE_WORLD_COUNT * ROWS_PER_WORLD
        )
        self.assertEqual(provenance["optimizer"]["max_eval"], 201)
        self.assertEqual(provenance["optimizer_iterations_completed"], 200)

    def test_adaptive_worker_runs_a_bounded_scripted_episode(self) -> None:
        terminal = ScriptedWorkerTerminal(self.executable, self.verbs, self.effect)
        candidate = AdaptiveCandidate("B0", self.checkpoint, terminal=terminal)

        candidate.run()

        causes = [record for record in terminal.writes if record.startswith("CAUSE ")]
        self.assertEqual(causes, [f"CAUSE {_token('P')}", "CAUSE NONE"])
        self.assertEqual(sum(record.startswith("RUN ") for record in terminal.writes), 2)
        self.assertIn("PREDICT " + self.effect + " 1", terminal.writes)
        self.assertLessEqual(terminal.bridge.tick, 17)

    def test_synthetic_rows_match_runtime_candidate_feature_contexts(self) -> None:
        try:
            from experiments.pty002_train_adaptive import _world_examples
        except ModuleNotFoundError as error:
            if error.name == "torch":
                self.skipTest("offline trainer parity needs optional torch")
            raise

        seed = 12345
        seed_index = 7
        world = make_world(seed, seed_index=seed_index)
        rows, labels = _world_examples(seed, seed_index)
        actions = [
            (position, spec)
            for position, spec in enumerate(world.windows)
            if spec.kind == "action"
        ]
        no_actions = [
            (position, spec)
            for position, spec in enumerate(world.windows)
            if spec.kind != "action"
        ]
        known = self._candidate("B", ProbeTerminal({}))
        known.verbs = world.verbs
        known.phi = FastAssociation(world.verbs)
        for verb, effect in world.verb_to_effect.items():
            known.phi.observe_probe_event(verb, effect, world.verb_to_latency[verb])
        unprofiled = self._candidate("B0", ProbeTerminal({}))
        unprofiled.verbs = world.verbs
        unprofiled.phi = FastAssociation(world.verbs)

        expected_rows: list[tuple[float, ...]] = []
        expected_labels: list[float] = []
        saw_functional_unprofiled = False
        saw_inert_unprofiled = False
        for position, spec in actions[:16]:
            assert spec.target_effect is not None and spec.argument is not None
            verb, association = known._for_effect(spec.target_effect, spec.argument)
            profile = known.phi.lookup(verb)
            self.assertEqual(association, profile)
            self.assertIsNotNone(profile)
            backgrounds = _background_events(world, position, start_tick=0)
            expected_rows.extend(
                (
                    event_features(
                        action_present=True,
                        target_effect=spec.target_effect,
                        profile=profile,
                        event_token=profile[0],
                        event_tick=profile[1],
                    ),
                    event_features(
                        action_present=True,
                        target_effect=spec.target_effect,
                        profile=profile,
                        event_token=backgrounds[0].token,
                        event_tick=backgrounds[0].due_tick,
                    ),
                )
            )
            expected_labels.extend((1.0, 0.0))

        for position, spec in actions[16:]:
            assert spec.target_effect is not None and spec.argument is not None
            verb, association = unprofiled._for_effect(spec.target_effect, spec.argument)
            profile = unprofiled.phi.lookup(verb)
            self.assertIsNone(association)
            self.assertIsNone(profile)
            actual_effect = world.verb_to_effect.get(verb)
            if actual_effect is None:
                saw_inert_unprofiled = True
                event = _background_events(world, position, start_tick=0)[0]
                event_token, event_tick, label = event.token, event.due_tick, 0.0
            else:
                saw_functional_unprofiled = True
                event_token = actual_effect
                event_tick = world.verb_to_latency[verb]
                label = 1.0
            expected_rows.append(
                event_features(
                    action_present=True,
                    target_effect=spec.target_effect,
                    profile=profile,
                    event_token=event_token,
                    event_tick=event_tick,
                )
            )
            expected_labels.append(label)

        for position, _spec in no_actions[:16]:
            event = _background_events(world, position, start_tick=0)[0]
            expected_rows.append(
                event_features(
                    action_present=False,
                    target_effect=None,
                    profile=None,
                    event_token=event.token,
                    event_tick=event.due_tick,
                )
            )
            expected_labels.append(0.0)

        self.assertTrue(saw_functional_unprofiled)
        self.assertTrue(saw_inert_unprofiled)
        self.assertEqual(rows, expected_rows)
        self.assertEqual(labels, expected_labels)

    def test_probe_event_and_counted_wait_update_phi(self) -> None:
        verb = self.verbs[2]
        terminal = ProbeTerminal({verb: [(self.effect, 3)]})
        candidate = self._candidate("B", terminal)

        candidate._probe_one(verb, "A" + "A" * 15)

        self.assertEqual(candidate.phi.lookup(verb), (self.effect, 3))
        self.assertEqual(terminal.bridge.tick, 8)
        selected_verb, association = candidate._for_effect(self.effect, _token("Z"))
        self.assertEqual((selected_verb, association), (verb, (self.effect, 3)))

    def test_probe_learns_every_valid_event_until_window_exhausted(self) -> None:
        verb = self.verbs[0]
        second_effect = _token("Z")
        terminal = ProbeTerminal(
            {verb: [(self.effect, 2), (second_effect, 2), (self.effect, 4)]}
        )
        candidate = self._candidate("B", terminal)

        candidate._probe_one(verb, "A" + "A" * 15)

        self.assertEqual(candidate.phi.counts[0][:2], [2, 1])
        self.assertEqual(candidate.phi.wait_sums[0][:2], [6, 2])
        self.assertEqual(candidate.phi.lookup(verb), (self.effect, 3))
        self.assertEqual(terminal.bridge.tick, 8)

    def test_phi_freezes_cells_at_count_and_wait_sum_caps(self) -> None:
        verb = self.verbs[0]
        phi = FastAssociation((verb,))
        for _ in range(255):
            phi.observe_probe_event(verb, self.effect, 4)

        self.assertEqual(phi.counts[0][0], 255)
        self.assertEqual(phi.wait_sums[0][0], 1020)
        phi.observe_probe_event(verb, self.effect, 1)
        self.assertEqual(phi.counts[0][0], 255)
        self.assertEqual(phi.wait_sums[0][0], 1020)


    def test_B_reset_runs_equal_probes_then_erases_phi_before_goals(self) -> None:
        observed_verb = self.verbs[0]
        terminal = ProbeTerminal({observed_verb: [(self.effect, 2)]})
        candidate = self._candidate("B-reset", terminal)

        candidate._probe()
        retained_terminal = ProbeTerminal({observed_verb: [(self.effect, 2)]})
        retained_candidate = self._candidate("B", retained_terminal)
        retained_candidate._probe()

        reset_runs = [record for record in terminal.writes if record.startswith("RUN ")]
        retained_runs = [
            record for record in retained_terminal.writes if record.startswith("RUN ")
        ]
        self.assertEqual(reset_runs, retained_runs)
        self.assertEqual(len(retained_runs), 8)
        self.assertEqual(retained_candidate.phi.lookup(observed_verb), (self.effect, 2))

        self.assertEqual(sum(record.startswith("RUN ") for record in terminal.writes), 8)
        self.assertIn(f"BIND {observed_verb} {self.effect} 2", terminal.writes)
        self.assertEqual(terminal.writes[-1], "DONEPROBE")
        self.assertIsNone(candidate.phi.lookup(observed_verb))
        _, association = candidate._for_effect(self.effect, _token("Z"))
        self.assertIsNone(association)

        candidate.phi.observe_probe_event(observed_verb, self.effect, 2)
        candidate._task(f"GOAL {self.effect} {_token('Q')}")
        self.assertIsNone(candidate.phi.lookup(observed_verb))
        self.assertTrue(terminal.writes[-2].startswith("PREDICT "))

    def test_B0_resets_phi_before_each_goal(self) -> None:
        terminal = ProbeTerminal({})
        candidate = self._candidate("B0", terminal)
        candidate.phi.observe_probe_event(self.verbs[0], self.effect, 1)

        candidate._task(f"GOAL {self.effect} {_token('Q')}")

        self.assertIsNone(candidate.phi.lookup(self.verbs[0]))
        self.assertTrue(terminal.writes[0].startswith("PREDICT "))
        self.assertEqual(sum(record.startswith("RUN ") for record in terminal.writes), 1)

    def test_only_A_accepts_and_initializes_byte_schema_map(self) -> None:
        class MapTerminal:
            def __init__(self, records: tuple[str, ...]) -> None:
                self.records = iter(records)

            def line(self) -> str:
                return next(self.records)

        verb = self.verbs[1]
        schema = f"MAP {verb} {self.effect} 4"
        ceiling = self._candidate("A", ProbeTerminal({}))
        ceiling.terminal = MapTerminal((schema, "PHASE EVAL"))
        self.assertEqual(ceiling._read_map_phase(), "PHASE EVAL")
        self.assertEqual(ceiling.phi.lookup(verb), (self.effect, 4))

        for arm in ("B0", "B", "B-reset"):
            with self.subTest(arm=arm):
                candidate = self._candidate(arm, ProbeTerminal({}))
                candidate.terminal = MapTerminal((schema,))
                with self.assertRaises(ValueError):
                    candidate._read_map_phase()
                self.assertIsNone(candidate.phi.lookup(verb))

    def test_theta_event_score_selects_matching_observation(self) -> None:
        target_nonce = _token("N")
        terminal = WindowTerminal(
            {
                2: [
                    f"EVENT {target_nonce} {self.effect}",
                    f"EVENT {_token('P')} {_token('W')}",
                ]
            }
        )
        candidate = self._candidate("B", terminal)
        candidate.phi.observe_probe_event(self.verbs[0], self.effect, 2)
        weights = [0.0] * len(FEATURE_NAMES)
        weights[FEATURE_NAMES.index("profile_match_joint")] = 8.0
        candidate.theta = ThetaModel(tuple(weights), -4.0, 0.5)

        candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

        self.assertEqual(terminal.writes[-1], f"CAUSE {target_nonce}")

    def test_exact_match_does_not_bypass_theta_confidence_threshold(self) -> None:
        nonce = _token("N")
        terminal = WindowTerminal({2: [f"EVENT {nonce} {self.effect}"]})
        candidate = self._candidate("B", terminal)
        candidate.phi.observe_probe_event(self.verbs[0], self.effect, 2)
        candidate.theta = ThetaModel((0.0,) * len(FEATURE_NAMES), 0.0, 0.51)

        candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

        self.assertEqual(terminal.writes[-1], "CAUSE NONE")

    def test_exact_collision_is_not_attributed_by_random_stream_order(self) -> None:
        events = (
            f"EVENT {_token('N')} {self.effect}",
            f"EVENT {_token('P')} {self.effect}",
        )
        weights = [0.0] * len(FEATURE_NAMES)
        weights[FEATURE_NAMES.index("profile_match_joint")] = 8.0

        for order in (events, tuple(reversed(events))):
            with self.subTest(order=order):
                terminal = WindowTerminal({2: list(order)})
                candidate = self._candidate("B", terminal)
                candidate.phi.observe_probe_event(self.verbs[0], self.effect, 2)
                candidate.theta = ThetaModel(tuple(weights), -4.0, 0.5)

                candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

                self.assertEqual(terminal.writes[-1], "CAUSE NONE")

    def test_window_features_use_waits_local_to_the_window(self) -> None:
        nonce = _token("N")
        terminal = WindowTerminal({23: [f"EVENT {nonce} {self.effect}"]})
        terminal.bridge.tick = 20
        candidate = self._candidate("B", terminal)
        candidate.phi.observe_probe_event(self.verbs[0], self.effect, 2)

        class RecordingTheta:
            threshold = 0.5

            def __init__(self) -> None:
                self.features: list[tuple[float, ...]] = []

            def probability(self, features: tuple[float, ...]) -> float:
                self.features.append(features)
                return 0.9

        recorder = RecordingTheta()
        candidate.theta = recorder
        candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

        features = recorder.features[0]
        self.assertEqual(
            features[FEATURE_NAMES.index("event_tick_scaled")],
            3 / 8,
        )
        self.assertEqual(features[FEATURE_NAMES.index("event_tick_zero")], 0.0)
        self.assertEqual(features[FEATURE_NAMES.index("event_tick_1_to_4")], 1.0)
        self.assertEqual(terminal.writes[-1], f"CAUSE {nonce}")

    def test_evaluation_events_never_update_probe_phi(self) -> None:
        verb = self.verbs[0]
        terminal = ProbeTerminal({verb: [(self.effect, 2)]})
        candidate = self._candidate("B", terminal)
        candidate.phi.observe_probe_event(verb, self.effect, 2)
        before = (candidate.phi.counts[0][0], candidate.phi.wait_sums[0][0])

        candidate._task(f"GOAL {self.effect} {_token('Q')}")
        candidate.terminal = WindowTerminal(
            {2: [f"EVENT {_token('P')} {self.effect}"]}
        )
        candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

        self.assertEqual(
            (candidate.phi.counts[0][0], candidate.phi.wait_sums[0][0]),
            before,
        )

    def test_static_fixture_rejects_malformed_event_tokens(self) -> None:
        candidate = StaticCandidate("A")
        candidate.executable = self.executable
        candidate.verbs = self.verbs
        candidate.verb_effect = {self.verbs[0]: self.effect}
        candidate.verb_latency = {self.verbs[0]: 2}
        terminal = WindowTerminal({2: [f"EVENT invalid {self.effect}"]})
        candidate.terminal = terminal

        candidate._window(f"WINDOW ACTION {self.effect} {_token('Q')}")

        self.assertEqual(terminal.writes[-1], "CAUSE NONE")

    def test_missing_model_fails_closed(self) -> None:
        missing = Path(self.tempdir.name) / "missing.json"
        with self.assertRaises(FileNotFoundError):
            AdaptiveCandidate("B", missing)


if __name__ == "__main__":
    unittest.main()
