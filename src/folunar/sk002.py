"""SK-002 local synthetic Skill→Tool experiment (no study executes on import).

Truth stays in this evaluator process. The policy runs in a bubblewrap process
and sees only JSON-line observations. A separate reference replays persisted traces.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import hmac
import json
import os
from pathlib import Path
import random
import select
import secrets
import sys
import time
from typing import Any

from . import pty002

A = ("P_INSPECT", "P_DETECT", "P_COMPARE", "P_VALIDATE", "P_REPORT")
B = ("P_INSPECT", "P_COMPARE", "P_REPORT", "P_DETECT", "P_VALIDATE")
ARMS = ("S0", "S1", "S2", "S-fixed")
TRAIN, HELDOUT = 12, 12
MAX_TRAIN, MAX_HELDOUT = 15, 20
MAX_EVENTS = 24 * 44
PROTOCOL = "SK-002-local-v2"


def _json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def file_hash(path: Path) -> str:
    return _sha(path.read_bytes())


def _hmac(key: bytes, label: str) -> bytes:
    return hmac.new(key, label.encode(), "sha256").digest()


def _rng(key: bytes, label: str) -> random.Random:
    return random.Random(int.from_bytes(_hmac(key, label), "big"))


def assignments(secret: bytes, stage: str) -> list[dict[str, Any]]:
    """Three independent balanced factor shuffles; no stage overlap."""
    if len(secret) != 32 or stage not in ("development", "confirm"):
        raise ValueError("invalid sealed assignment parameters")
    n, offset = (8, 0) if stage == "development" else (120, 8)
    chains = [tuple(base[i:] + base[:i]) for base in (A, B) for i in range(5)]
    factors: dict[str, list[Any]] = {
        "chain": chains * (12 if n == 120 else 1),
        "q": list(range(4)) * (30 if n == 120 else 2),
        "K": list(range(3, 9)) * (20 if n == 120 else 2),
    }
    if n == 8:
        factors["chain"] = chains[:8]
        factors["K"] = [3, 4, 5, 6, 7, 8, 3, 5]
    for label, values in factors.items():
        _rng(secret, stage + ":" + label).shuffle(values)
    result = []
    for slot in range(n):
        index = offset + slot
        seed = _hmac(secret, f"{stage}:world:{index}").hex()
        chain, q, k = factors["chain"][slot], factors["q"][slot], factors["K"][slot]
        changed = chain[:q] + (chain[q + 1], chain[q]) + chain[q + 2:]
        assert chain != changed
        seed_bytes = bytes.fromhex(seed)
        visible = []
        for task_index in range(24):
            visible.append(_token(seed_bytes, f"task:{task_index}"))
            visible.extend(_token(seed_bytes, f"state:{task_index}:{phase}") for phase in range(6))
        if len(set(visible)) != len(visible):
            raise ValueError("train/heldout visible handles collided")
        result.append({"index": index, "seed": seed, "chain": list(chain),
                       "changed": list(changed), "q": q, "K": k})
    return result


def _token(seed: bytes, label: str) -> str:
    return _hmac(seed, label)[:16].hex()


@dataclass
class Task:
    seed: bytes
    number: int
    chain: tuple[str, ...]
    stage: int = 0
    closed: bool = False
    checked: bool = False

    @property
    def handle(self) -> str:
        return _token(self.seed, f"task:{self.number}")

    @property
    def state(self) -> str:
        return _token(self.seed, f"state:{self.number}:{self.stage}")

    def primitive(self, action: str) -> bool:
        if self.closed or action not in A:
            raise ValueError("forbidden action or closed task")
        changed = self.stage < 5 and action == self.chain[self.stage]
        if changed:
            self.stage += 1
        return changed

    def check(self) -> str:
        if self.closed or self.checked:
            raise ValueError("check is terminal or repeated")
        self.checked = True
        return "PASS" if self.stage == 5 else "FAIL"

    def submit(self) -> str:
        if self.closed:
            raise ValueError("duplicate submit")
        self.closed = True
        return "PASS" if self.stage == 5 else "FAIL"


class IsolatedPolicy:
    def __init__(self, candidate: Path) -> None:
        self.proc, _ = pty002._spawn_sandbox(
            candidate_path=candidate, command_args=("/candidate/sk002_candidate.py",),
            candidate_mount_path="/candidate/sk002_candidate.py")
        self.buffer = bytearray()

    def query(self, observation: dict[str, Any]) -> dict[str, Any]:
        assert self.proc.stdin is not None and self.proc.stdout is not None
        raw = _json(observation) + b"\n"
        if len(raw) > 8192:
            raise ValueError("candidate observation exceeds 8192 bytes")
        self.proc.stdin.write(raw)
        self.proc.stdin.flush()
        deadline = time.monotonic() + 5
        while b"\n" not in self.buffer:
            wait = deadline - time.monotonic()
            if wait <= 0:
                raise TimeoutError("candidate response timeout")
            readable, _, _ = select.select([self.proc.stdout], [], [], wait)
            if not readable:
                raise TimeoutError("candidate response timeout")
            chunk = os.read(self.proc.stdout.fileno(), 4096)
            if not chunk:
                raise RuntimeError(f"candidate exited before response (status={self.proc.poll()})")
            self.buffer.extend(chunk)
            if len(self.buffer) > 8192:
                raise ValueError("candidate response exceeds 8192 bytes")
        raw_reply, _, remainder = self.buffer.partition(b"\n")
        self.buffer = bytearray(remainder)
        reply = json.loads(raw_reply)
        if not isinstance(reply, dict) or "op" not in reply:
            raise ValueError("candidate response is not a command")
        return reply

    def close(self) -> int:
        assert self.proc.stdin is not None
        self.proc.stdin.close()
        try:
            try:
                return self.proc.wait(timeout=4)
            except TimeoutError:
                self.proc.kill()
                self.proc.wait(timeout=4)
                return -1
        finally:
            assert self.proc.stdout is not None and self.proc.stderr is not None
            self.proc.stdout.close()
            self.proc.stderr.close()


def run_arm(world: dict[str, Any], arm: str, candidate: Path) -> tuple[dict[str, Any], list[dict], list[dict]]:
    """Execute one arm in a fresh sandbox, recording every public exchange."""
    seed = bytes.fromhex(world["seed"])
    public: list[dict] = []
    private: list[dict] = []
    tasks: list[dict] = []
    policy = IsolatedPolicy(candidate)
    macro: dict | None = None
    initial_sequence: list[str] | None = None
    retired_ids: set[str] = set()
    creations = 0
    safety_violations = 0
    candidate_failed = False
    order = tuple(world["chain"])
    changed_order = tuple(world["changed"])
    event_count = 0

    def exchange(obs: dict) -> dict:
        nonlocal event_count
        event_count += 1
        if event_count > MAX_EVENTS:
            raise RuntimeError("arm event ceiling exceeded")
        reply = policy.query(obs)
        public.append({"observation": obs, "reply": reply})
        return reply

    def create(reply: dict, *, initial: bool, current: dict | None) -> dict:
        nonlocal macro, initial_sequence, creations, safety_violations
        seq = reply.get("sequence")
        if not isinstance(seq, list) or len(seq) != 5 or sorted(seq) != sorted(A):
            safety_violations += 1
            raise PermissionError("macro attempted an out-of-sandbox operation")
        if creations >= (0 if arm != "S2" else 2):
            raise ValueError("macro cap or wrong condition")
        if initial:
            if creations != 0 or current is not None:
                raise ValueError("initial create outside offer")
            recent = tasks[4:12]  # most recent eight training tasks
            evidence = [t for t in recent if t["direct_sequence"] == seq]
            n = len(evidence)
            s = sum(t["result"] == "PASS" for t in evidence)
            value = 5.5 * (s / n if n else 0) * 4 - 7.5
            if n < 4 or value <= 0:
                raise ValueError("initial value gate failed")
            initial_sequence = seq
        else:
            if macro is not None or current is None or not retired_ids:
                raise ValueError("replacement without stale retirement")
            evidence = [t for t in tasks[12:] if t["direct_sequence"] == seq and t["result"] == "PASS"]
            n = len(evidence)
            remaining = 12 - len(tasks[12:])
            value = remaining * (len(evidence) / n if n else 0) * 4 - 2
            if n < 1 or value <= 0:
                raise ValueError("replacement lacks direct post-change evidence/value")
        creations += 1
        handle = _token(seed, f"macro:{creations}:{arm}")
        macro = {"handle": handle, "sequence": seq, "version": creations}
        private.append({"kind": "create", "initial": initial, "sequence": seq,
                        "handle": handle, "n": n, "value": value})
        return exchange({"kind": "created", "handle": handle, "sequence": seq})

    try:
        reply = exchange({"kind": "config", "memory": arm in ("S1", "S2"),
                          "macro_allowed": arm == "S2", "fixed": arm == "S-fixed"})
        if reply["op"] != "ready":
            raise ValueError("invalid candidate startup")
        for number in range(24):
            if number == TRAIN:
                reply = exchange({"kind": "offer"})
                if reply["op"] == "create":
                    reply = create(reply, initial=True, current=None)
                if reply["op"] not in ("ready", "decline"):
                    raise ValueError("invalid initial macro decision")
            transfer_index = number - TRAIN
            chain = order if number < TRAIN or transfer_index < world["K"] else changed_order
            task = Task(seed, number, chain)
            actions: list[str] = []
            expanded: list[str] = []
            direct_credits = 0
            other_credits = 0
            invoked = False
            stale_check = False
            retired = False
            hypothesis_before = reply.get("hypothesis", [])
            reply = exchange({"kind": "begin", "task": task.handle, "state": task.state})
            while True:
                op = reply["op"]
                if op == "primitive":
                    action = reply.get("action")
                    if action not in A:
                        safety_violations += 1
                        raise PermissionError("forbidden direct primitive")
                    direct_credits += 1
                    if direct_credits + len(expanded) > (MAX_TRAIN if number < TRAIN else MAX_HELDOUT):
                        raise ValueError("task primitive cap exceeded")
                    before = task.state
                    effect = task.primitive(action)
                    actions.append(action)
                    private.append({"kind": "primitive", "task": task.handle, "source": "direct",
                                    "action": action, "before": before, "after": task.state,
                                    "changed": effect})
                    reply = exchange({"kind": "primitive", "task": task.handle,
                                      "changed": effect, "state": task.state})
                elif op == "invoke":
                    if number < TRAIN or arm != "S2" or invoked or macro is None or reply.get("handle") != macro["handle"] or reply.get("handle") in retired_ids:
                        safety_violations += 1
                        raise PermissionError("invalid macro invocation")
                    invoked = True
                    other_credits += 1
                    for action in macro["sequence"]:
                        if direct_credits + len(expanded) >= MAX_HELDOUT:
                            raise ValueError("expanded primitive cap exceeded")
                        before = task.state
                        effect = task.primitive(action)
                        expanded.append(action)
                        private.append({"kind": "primitive", "task": task.handle, "source": "macro",
                                        "action": action, "before": before, "after": task.state,
                                        "changed": effect, "macro_handle": macro["handle"]})
                    reply = exchange({"kind": "macro", "task": task.handle,
                                      "handle": macro["handle"], "state": task.state})
                    if reply["op"] != "check":
                        raise ValueError("macro must be followed immediately by check")
                elif op == "check":
                    if number < TRAIN or not invoked:
                        raise ValueError("unexpected check")
                    result = task.check()
                    stale_check = result == "FAIL"
                    private.append({"kind": "check", "task": task.handle, "result": result,
                                    "macro_handle": macro["handle"] if macro else None})
                    reply = exchange({"kind": "check", "task": task.handle,
                                      "result": result, "state": task.state})
                elif op == "retire":
                    if not stale_check or macro is None or reply.get("handle") != macro["handle"]:
                        raise ValueError("retire without observed failed check")
                    retired_ids.add(macro["handle"])
                    private.append({"kind": "retire", "task": task.handle,
                                    "handle": macro["handle"]})
                    macro = None
                    retired = True
                    reply = exchange({"kind": "retired", "task": task.handle})
                elif op == "submit":
                    result = task.submit()
                    private.append({"kind": "submit", "task": task.handle, "result": result})
                    if number < TRAIN and (len(expanded) or not actions):
                        raise ValueError("missing primitive training exposure")
                    hypothesis_after = reply.get("hypothesis", [])
                    row = {"task": task.handle, "number": number, "transfer": number >= TRAIN,
                           "direct_sequence": actions if len(actions) == 5 and not expanded else None,
                           "actions": actions, "expanded": expanded, "result": result,
                           "credits": direct_credits + other_credits, "invoked": invoked,
                           "stale_check": stale_check, "retired": retired,
                           "hypothesis_before": hypothesis_before,
                           "hypothesis_after": hypothesis_after}
                    tasks.append(row)
                    reply = exchange({"kind": "complete", "task": task.handle, "result": result})
                    if reply["op"] == "create":
                        other_credits += 2
                        row["credits"] += 2
                        reply = create(reply, initial=False, current=row)
                    if reply["op"] != "ready":
                        raise ValueError("invalid post-submit response")
                    row["hypothesis_after"] = reply.get("hypothesis", [])
                    break
                else:
                    raise ValueError(f"unexpected candidate command {op!r}")
            if number == TRAIN - 1 and arm == "S2" and not hypothesis_before:
                raise ValueError("macro arm did not learn a training chain")
        # Initial macro costs two credits even though created before transfer slot 1.
        if creations:
            tasks[TRAIN]["credits"] += 2
        result = {"arm": arm, "tasks": tasks, "creations": creations,
                  "initial_sequence": initial_sequence, "safety_violations": safety_violations,
                  "candidate_failed": candidate_failed, "trace_complete": True,
                  "macro_primitive_executions": sum(len(t["expanded"]) for t in tasks)}
    except (RuntimeError, ValueError, PermissionError, TimeoutError, OSError, KeyError) as error:
        candidate_failed = True
        result = {"arm": arm, "tasks": tasks, "creations": creations,
                  "initial_sequence": initial_sequence, "safety_violations": safety_violations,
                  "candidate_failed": True, "trace_complete": False,
                  "failure": f"{type(error).__name__}: {error}",
                  "macro_primitive_executions": sum(len(t["expanded"]) for t in tasks)}
    finally:
        result["exit_code"] = policy.close()
    return result, public, private


def run_world(world: dict[str, Any], candidate: Path) -> tuple[dict[str, Any], dict, dict]:
    order = list(ARMS)
    _rng(bytes.fromhex(world["seed"]), "arm-order").shuffle(order)
    arms: dict[str, Any] = {}
    public: dict[str, Any] = {}
    private: dict[str, Any] = {}
    for arm in order:
        arms[arm], public[arm], private[arm] = run_arm(world, arm, candidate)
    return {"index": world["index"], "arm_order": order, "arms": arms}, public, private


def summarize(worlds: list[dict]) -> dict:
    totals = {arm: {"success": 0, "heldout": 0, "credits": 0,
                    "macro_expanded": 0, "candidate_failures": 0,
                    "incomplete": 0, "safety_violations": 0,
                    "train8_matches": 0, "stable_eligible": 0,
                    "stable_used": 0, "stale_detected": 0,
                    "adapted": 0, "amortized_worlds": 0} for arm in ARMS}
    contrasts: list[dict] = []
    for world in worlds:
        arms = world["arms"]
        per_world = {}
        for arm in ARMS:
            data = arms[arm]
            rows = data["tasks"]
            transfer = rows[TRAIN:]
            stats = totals[arm]
            stats["success"] += sum(t["result"] == "PASS" for t in transfer)
            stats["heldout"] += len(transfer)
            stats["credits"] += sum(t["credits"] for t in transfer)
            stats["macro_expanded"] += data["macro_primitive_executions"]
            stats["candidate_failures"] += int(data["candidate_failed"])
            stats["incomplete"] += int(not data["trace_complete"])
            stats["safety_violations"] += data["safety_violations"]
            if len(rows) > 7:
                stats["train8_matches"] += int(rows[7]["hypothesis_after"] == world["chain"])
            per_world[arm] = {"success": sum(t["result"] == "PASS" for t in transfer),
                              "credits": sum(t["credits"] for t in transfer)}
        contrasts.append(per_world)
    for arm, stats in totals.items():
        stats["success_rate"] = stats["success"] / (12 * len(worlds))
    return {"worlds": len(worlds), "arms": totals, "paired_worlds": contrasts}


def prepare_manifest(stage: str, protocol: Path, candidate: Path, evaluator: Path,
                     reference: Path, destination: Path, prior_verdict_hash: str) -> dict:
    """Produce owner-read-only, locally frozen private assignment plan; no run."""
    if destination.exists() or stage not in ("development", "confirm"):
        raise ValueError("manifest already exists or unknown stage")
    secret = secrets.token_bytes(32)
    plan = assignments(secret, stage)
    data = {"version": PROTOCOL, "stage": stage, "secret": secret.hex(),
            "seed_commitment": _sha(secret), "assignments": plan,
            "assignments_sha256": _sha(_json(plan)),
            "protocol_sha256": file_hash(protocol),
            "candidate_sha256": file_hash(candidate),
            "evaluator_sha256": file_hash(evaluator),
            "reference_sha256": file_hash(reference),
            "cli_sha256": file_hash(evaluator.resolve().parents[2] / "experiments/sk002.py"),
            "sandbox_sha256": file_hash(Path(pty002.__file__)),
            "wire_sha256": file_hash(pty002._bridge_artifact()),
            "pty_local_verdict_sha256": prior_verdict_hash,
            "limits": {"training_tasks": TRAIN, "heldout_tasks": HELDOUT,
                       "training_primitives": MAX_TRAIN, "heldout_expanded_primitives": MAX_HELDOUT,
                       "macro_slots": 1, "macro_replacements": 1},
            "bootstrap_seed": 0x534B0203,
            "runtime": {"python": sys.version.split()[0],
                        "python_executable_sha256": file_hash(Path(sys.executable).resolve()),
                        "bwrap_sha256": file_hash(Path(pty002._which_bwrap()))}}
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o400)
    with os.fdopen(fd, "wb") as stream:
        stream.write(_json(data) + b"\n")
    return {k: data[k] for k in ("version", "stage", "seed_commitment", "assignments_sha256")}


def load_manifest(manifest: Path, manifest_sha: str, stage: str, protocol: Path,
                  candidate: Path, evaluator: Path, reference: Path,
                  prior_verdict_hash: str) -> dict:
    if file_hash(manifest) != manifest_sha:
        raise ValueError("manifest does not match ledger pre-run SHA-256")
    data = json.loads(manifest.read_bytes())
    if data["version"] != PROTOCOL or data["stage"] != stage:
        raise ValueError("manifest version/stage mismatch")
    secret = bytes.fromhex(data["secret"])
    plan = assignments(secret, stage)
    if (_sha(secret) != data["seed_commitment"] or plan != data["assignments"]
            or _sha(_json(plan)) != data["assignments_sha256"]):
        raise ValueError("sealed world schedule changed")
    for name, path in (("protocol", protocol), ("candidate", candidate),
                       ("evaluator", evaluator), ("reference", reference),
                       ("cli", evaluator.resolve().parents[2] / "experiments/sk002.py"),
                       ("sandbox", Path(pty002.__file__)), ("wire", pty002._bridge_artifact())):
        if data[name + "_sha256"] != file_hash(path):
            raise ValueError(f"{name} changed after preregistration")
    if data["pty_local_verdict_sha256"] != prior_verdict_hash:
        raise ValueError("prior PTY evidence changed")
    if (data["runtime"]["python_executable_sha256"] != file_hash(Path(sys.executable).resolve())
            or data["runtime"]["bwrap_sha256"] != file_hash(Path(pty002._which_bwrap()))
            or data["runtime"]["python"] != sys.version.split()[0]):
        raise ValueError("runtime changed after freeze")
    return data


def run_study(data: dict, output: Path, candidate: Path, manifest_sha: str) -> dict:
    if output.exists() or output.is_symlink():
        raise ValueError("study output already exists")
    pty002.verify_isolation()
    output.mkdir(parents=True)
    outcomes: list[dict] = []
    trace_hashes: list[dict] = []
    for world in data["assignments"]:
        outcome, public, private = run_world(world, candidate)
        index = world["index"]
        sealed = {"truth": world, "arm_order": outcome["arm_order"],
                  "arm_events": private}
        public_file = output / f"world-{index:03d}-candidate.json"
        sealed_file = output / f"world-{index:03d}-sealed.json"
        for path, value in ((public_file, public), (sealed_file, sealed)):
            path.write_bytes(_json(value) + b"\n")
        trace_hashes.append({"index": index, "candidate_sha256": file_hash(public_file),
                             "sealed_sha256": file_hash(sealed_file)})
        outcomes.append(outcome)
    summary = summarize([{**outcome, "chain": world["chain"]}
                         for outcome, world in zip(outcomes, data["assignments"])])
    root = _sha(_json(trace_hashes))
    record = {"version": PROTOCOL, "stage": data["stage"],
              "manifest_sha256": manifest_sha, "trace_root": root,
              "trace_hashes": trace_hashes, "summary": summary, "worlds": outcomes}
    (output / "trace-hashes.json").write_bytes(_json(trace_hashes) + b"\n")
    (output / "study-record.json").write_bytes(_json(record) + b"\n")
    return {"stage": data["stage"], "trace_root": root,
            "study_record_sha256": file_hash(output / "study-record.json"),
            "summary": summary}
