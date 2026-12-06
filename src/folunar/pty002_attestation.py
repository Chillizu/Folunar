"""Fail-closed PTY-002 Sigstore evidence creation and verification.

Signatures and transparency proofs are verified by cosign against its default
Sigstore TUF trust root. This module validates the signed payload and stage
chain; it does not implement cryptography.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import tempfile
from typing import Any

REPOSITORY = "Chillizu/Folunar"
REF = "refs/heads/dev"
WORKFLOW_PATH = ".github/workflows/pty002-attestation.yml"
OIDC_ISSUER = "https://token.actions.githubusercontent.com"
SCHEMA = "folunar.pty002.attestation.v1"
BUNDLE_MEDIA_TYPE = "application/vnd.dev.sigstore.bundle.v0.3+json"
PREREGISTRATION_PATH = "docs/experiments/PTY-002-raw-stream-falsification-proposed-v1.md"
LEDGER_PATH = "docs/experiments/RESEARCH-ITERATION-LEDGER.md"
SOURCE_PATHS = (
    "experiments/pty002_train_adaptive.py",
    "src/folunar/pty002.py",
    "src/folunar/pty002_wire.py",
    "src/folunar/pty002_adaptive_candidate.py",
)
TRAINING_NAMESPACE = "PTY002-ADAPTIVE-THETA-TRAIN-V1"
TRAINING_WORLDS = 256
ROWS_PER_WORLD = 64
TRAINING_ROWS = TRAINING_WORLDS * ROWS_PER_WORLD
OPTIMIZER_ITERATIONS = 200
RUNTIME_PINS = {"python": "3.12.8", "numpy": "2.2.2", "torch": "2.6.0"}
PHASE_WORLDS = {"development": 16, "confirmatory": 48}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_IDENTIFIER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]{0,79}$")


class AttestationError(ValueError):
    """The supplied evidence is absent, malformed, untrusted, or out of order."""


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _duplicate_rejector(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise AttestationError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _decode_json(raw: bytes, label: str) -> Any:
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_duplicate_rejector)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AttestationError(f"{label} is not valid UTF-8 JSON: {exc}") from exc


def _read_bytes(path: Path, label: str, *, maximum: int = 16 * 1024 * 1024) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise AttestationError(f"{label} is missing or is not a regular file: {path}")
    data = path.read_bytes()
    if len(data) > maximum:
        raise AttestationError(f"{label} exceeds the {maximum}-byte limit")
    return data


def _require_keys(value: Any, required: set[str], label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise AttestationError(f"{label} must be a JSON object")
    actual = set(value)
    if actual != required:
        missing = sorted(required - actual)
        extra = sorted(actual - required)
        raise AttestationError(f"{label} keys mismatch (missing={missing}, extra={extra})")
    return value


def _require_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value or "\x00" in value:
        raise AttestationError(f"{label} must be a non-empty string")
    return value


def _require_sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise AttestationError(f"{label} must be a lowercase SHA-256 hex digest")
    return value


def _require_commit(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _COMMIT.fullmatch(value):
        raise AttestationError(f"{label} must be a full 40-character commit SHA")
    return value


def _require_int(value: Any, label: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise AttestationError(f"{label} must be an integer >= {minimum}")
    return value


def _validate_source_hashes(value: Any, label: str) -> dict[str, str]:
    hashes = _require_keys(value, set(SOURCE_PATHS), label)
    for path in SOURCE_PATHS:
        _require_sha(hashes[path], f"{label}.{path}")
    return hashes


def _validate_reservations(value: Any) -> dict[str, dict[str, Any]]:
    reservations = _require_keys(value, set(PHASE_WORLDS), "reservations")
    validated: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    for phase, worlds in PHASE_WORLDS.items():
        row = _require_keys(reservations[phase], {"iteration_id", "world_count"}, f"reservations.{phase}")
        iteration_id = _require_text(row["iteration_id"], f"reservations.{phase}.iteration_id")
        if not _IDENTIFIER.fullmatch(iteration_id) or iteration_id in seen:
            raise AttestationError(f"reservations.{phase}.iteration_id is invalid or duplicated")
        seen.add(iteration_id)
        if _require_int(row["world_count"], f"reservations.{phase}.world_count", minimum=1) != worlds:
            raise AttestationError(f"reservations.{phase}.world_count must be {worlds}")
        validated[phase] = {"iteration_id": iteration_id, "world_count": worlds}
    return validated


def validate_manifest(
    value: Any,
    *,
    stage: str | None = None,
    expected_commit_sha: str | None = None,
) -> dict[str, Any]:
    """Validate the closed, non-secret JSON schema for one evidence stage."""
    if not isinstance(value, dict):
        raise AttestationError("manifest must be a JSON object")
    stage_value = value.get("stage")
    if stage is not None and stage_value != stage:
        raise AttestationError(f"expected stage {stage!r}, got {stage_value!r}")
    common = {"schema", "stage", "study_id", "repository", "ref", "commit_sha", "workflow_path"}
    fields: dict[str, set[str]] = {
        "precommit": {
            "preregistration_sha256",
            "ledger_sha256",
            "reservations",
            "source_sha256",
            "workflow_sha256",
            "attestation_module_sha256",
            "runtime_pins",
        },
        "training_receipt": {
            "precommit_manifest_sha256",
            "preregistration_sha256",
            "ledger_sha256",
            "source_sha256",
            "training",
            "trainer",
            "checkpoint_sha256",
            "checkpoint_bytes",
        },
        "preseed": {
            "phase",
            "iteration_id",
            "world_count",
            "precommit_manifest_sha256",
            "training_receipt_sha256",
            "training_bundle_sha256",
            "checkpoint_sha256",
            "preregistration_sha256",
            "ledger_sha256",
            "seed_vector_commitment_sha256",
        },
        "postrun": {
            "phase",
            "iteration_id",
            "world_count",
            "preseed_manifest_sha256",
            "training_receipt_sha256",
            "checkpoint_sha256",
            "preregistration_sha256",
            "ledger_sha256",
            "seed_vector_commitment_sha256",
            "trace_sha256",
            "record_root_sha256",
            "record_count",
        },
    }
    if stage_value not in fields:
        raise AttestationError(f"unknown attestation stage: {stage_value!r}")
    manifest = _require_keys(value, common | fields[stage_value], "manifest")
    if manifest["schema"] != SCHEMA:
        raise AttestationError(f"manifest schema must be {SCHEMA!r}")
    if manifest["study_id"] != "PTY-002" or manifest["repository"] != REPOSITORY:
        raise AttestationError("manifest must identify PTY-002 in Chillizu/Folunar")
    if manifest["ref"] != REF or manifest["workflow_path"] != WORKFLOW_PATH:
        raise AttestationError("manifest ref or workflow path is not the pinned dev identity")
    commit_sha = _require_commit(manifest["commit_sha"], "commit_sha")
    if expected_commit_sha is not None:
        expected = _require_commit(expected_commit_sha, "expected_commit_sha")
        if commit_sha != expected:
            raise AttestationError("manifest commit SHA does not match the independently pinned SHA")

    if stage_value == "precommit":
        _require_sha(manifest["preregistration_sha256"], "preregistration_sha256")
        _require_sha(manifest["ledger_sha256"], "ledger_sha256")
        _validate_reservations(manifest["reservations"])
        _validate_source_hashes(manifest["source_sha256"], "source_sha256")
        _require_sha(manifest["workflow_sha256"], "workflow_sha256")
        _require_sha(manifest["attestation_module_sha256"], "attestation_module_sha256")
        pins = _require_keys(manifest["runtime_pins"], set(RUNTIME_PINS), "runtime_pins")
        if pins != RUNTIME_PINS:
            raise AttestationError("training runtime pins differ from the frozen values")
    elif stage_value == "training_receipt":
        for key in ("precommit_manifest_sha256", "preregistration_sha256", "ledger_sha256", "checkpoint_sha256"):
            _require_sha(manifest[key], key)
        _validate_source_hashes(manifest["source_sha256"], "source_sha256")
        checkpoint_bytes = _require_int(manifest["checkpoint_bytes"], "checkpoint_bytes", minimum=1)
        if checkpoint_bytes > 16 * 1024 * 1024:
            raise AttestationError("checkpoint_bytes exceeds the receipt limit")
        training = _require_keys(
            manifest["training"],
            {"namespace", "world_count", "rows_per_world", "example_count", "optimizer_iterations_completed", "seed_list_sha256", "torch_version"},
            "training",
        )
        if training["namespace"] != TRAINING_NAMESPACE:
            raise AttestationError("training namespace is not the canonical namespace")
        if _require_int(training["world_count"], "training.world_count", minimum=1) != TRAINING_WORLDS:
            raise AttestationError("canonical training requires exactly 256 worlds")
        if _require_int(training["rows_per_world"], "training.rows_per_world", minimum=1) != ROWS_PER_WORLD:
            raise AttestationError("canonical training requires exactly 64 rows per world")
        if _require_int(training["example_count"], "training.example_count", minimum=1) != TRAINING_ROWS:
            raise AttestationError("canonical training requires exactly 16,384 examples")
        if _require_int(training["optimizer_iterations_completed"], "training.optimizer_iterations_completed", minimum=1) != OPTIMIZER_ITERATIONS:
            raise AttestationError("canonical training requires exactly 200 optimizer iterations")
        _require_sha(training["seed_list_sha256"], "training.seed_list_sha256")
        if not _require_text(training["torch_version"], "training.torch_version").startswith(RUNTIME_PINS["torch"]):
            raise AttestationError("trainer used a Torch version other than the frozen runtime")
        trainer = _require_keys(
            manifest["trainer"],
            {"command", "stdout", "stderr", "exit_code", "wall_time_ns", "cpu_user_ns", "cpu_system_ns", "max_rss_bytes", "python_version", "numpy_version"},
            "trainer",
        )
        expected_command = ["python3", SOURCE_PATHS[0], "--output", "attestation-output/pty002-theta.json"]
        if trainer["command"] != expected_command:
            raise AttestationError("training command is not the frozen canonical invocation")
        if trainer["exit_code"] != 0:
            raise AttestationError("training receipt records a failed training command")
        if trainer["python_version"] != RUNTIME_PINS["python"] or trainer["numpy_version"] != RUNTIME_PINS["numpy"]:
            raise AttestationError("trainer runtime differs from the frozen Python/NumPy versions")
        for key in ("wall_time_ns", "cpu_user_ns", "cpu_system_ns", "max_rss_bytes"):
            _require_int(trainer[key], f"trainer.{key}", minimum=1)
        for key in ("stdout", "stderr"):
            log = trainer[key]
            if not isinstance(log, str) or len(log.encode("utf-8")) > 64 * 1024:
                raise AttestationError(f"trainer.{key} must be text no larger than 64 KiB")
    elif stage_value in {"preseed", "postrun"}:
        phase = manifest["phase"]
        if phase not in PHASE_WORLDS:
            raise AttestationError("phase must be development or confirmatory")
        worlds = PHASE_WORLDS[phase]
        if _require_int(manifest["world_count"], "world_count", minimum=1) != worlds:
            raise AttestationError(f"{phase} phase must contain exactly {worlds} worlds")
        if not _IDENTIFIER.fullmatch(_require_text(manifest["iteration_id"], "iteration_id")):
            raise AttestationError("iteration_id is malformed")
        digest_fields = {
            "precommit_manifest_sha256" if stage_value == "preseed" else "preseed_manifest_sha256",
            "training_receipt_sha256",
            "checkpoint_sha256",
            "preregistration_sha256",
            "ledger_sha256",
            "seed_vector_commitment_sha256",
        }
        if stage_value == "preseed":
            digest_fields.add("training_bundle_sha256")
        else:
            digest_fields.update({"trace_sha256", "record_root_sha256"})
            _require_int(manifest["record_count"], "record_count", minimum=0)
        for key in digest_fields:
            _require_sha(manifest[key], key)
    return manifest


def _load_manifest(path: Path, *, stage: str | None = None, expected_commit_sha: str | None = None) -> tuple[bytes, dict[str, Any]]:
    raw = _read_bytes(path, "manifest", maximum=1024 * 1024)
    manifest = validate_manifest(_decode_json(raw, "manifest"), stage=stage, expected_commit_sha=expected_commit_sha)
    return raw, manifest


def _file_sha256(root: Path, relative: str) -> str:
    path = root / relative
    if path.is_symlink() or not path.is_file():
        raise AttestationError(f"required frozen source is missing or not a regular file: {relative}")
    return sha256_bytes(path.read_bytes())


def _parse_ledger_reservations(text: str) -> dict[str, dict[str, Any]]:
    reservations: dict[str, dict[str, Any]] = {}
    for line in text.splitlines():
        if not line.startswith("|") or "PTY-002" not in line:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) != 6:
            continue
        phase = next((name for name in PHASE_WORLDS if name in cells[2].lower()), None)
        if phase is None:
            continue
        if phase in reservations:
            raise AttestationError(f"ledger has more than one PTY-002 {phase} reservation")
        iteration = cells[1]
        if not iteration.isdecimal() or not 1 <= int(iteration) <= 64:
            raise AttestationError(f"PTY-002 {phase} ledger row needs a reserved iteration number")
        row_text = " ".join(cells).lower()
        if "reserv" not in row_text or "preseed" not in row_text:
            raise AttestationError(f"PTY-002 {phase} ledger row is not an explicit preseed reservation")
        reservations[phase] = {"iteration_id": f"iteration-{int(iteration)}", "world_count": PHASE_WORLDS[phase]}
    if set(reservations) != set(PHASE_WORLDS):
        missing = sorted(set(PHASE_WORLDS) - set(reservations))
        raise AttestationError(f"ledger lacks independently recorded PTY-002 preseed reservations: {missing}")
    return reservations


def _require_frozen_protocol(text: str) -> None:
    status_lines = [line for line in text.splitlines() if line.lower().startswith("status:")]
    if not status_lines:
        raise AttestationError("PTY-002 preregistration has no explicit status line")
    status = status_lines[0].upper()
    if "FROZEN" not in status or "NOT FROZEN" in status or "PROPOSED" in status:
        raise AttestationError("PTY-002 preregistration is not frozen; precommit cannot be anchored")


def create_precommit_manifest(root: Path, commit_sha: str) -> dict[str, Any]:
    """Create a workflow-generated snapshot only after the preregistration and ledger freeze."""
    root = root.resolve()
    _require_commit(commit_sha, "commit_sha")
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=root, check=True, capture_output=True, text=True, timeout=10
    ).stdout.strip()
    if head != commit_sha:
        raise AttestationError("checked-out Git HEAD differs from the immutable workflow commit SHA")
    prereg_raw = _read_bytes(root / PREREGISTRATION_PATH, "PTY-002 preregistration", maximum=2 * 1024 * 1024)
    ledger_raw = _read_bytes(root / LEDGER_PATH, "global iteration ledger", maximum=2 * 1024 * 1024)
    _require_frozen_protocol(prereg_raw.decode("utf-8"))
    reservations = _parse_ledger_reservations(ledger_raw.decode("utf-8"))
    sources = {path: _file_sha256(root, path) for path in SOURCE_PATHS}
    workflow_sha = _file_sha256(root, WORKFLOW_PATH)
    module_sha = _file_sha256(root, "src/folunar/pty002_attestation.py")
    return {
        "schema": SCHEMA,
        "stage": "precommit",
        "study_id": "PTY-002",
        "repository": REPOSITORY,
        "ref": REF,
        "commit_sha": commit_sha,
        "workflow_path": WORKFLOW_PATH,
        "preregistration_sha256": sha256_bytes(prereg_raw),
        "ledger_sha256": sha256_bytes(ledger_raw),
        "reservations": reservations,
        "source_sha256": sources,
        "workflow_sha256": workflow_sha,
        "attestation_module_sha256": module_sha,
        "runtime_pins": dict(RUNTIME_PINS),
    }


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    encoded = (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")
    if path.exists() or path.is_symlink():
        raise AttestationError(f"refusing to overwrite existing evidence file: {path}")
    path.write_bytes(encoded)


def _parse_bundle(path: Path) -> dict[str, Any]:
    raw = _read_bytes(path, "Sigstore bundle", maximum=16 * 1024 * 1024)
    bundle = _decode_json(raw, "Sigstore bundle")
    if not isinstance(bundle, dict) or bundle.get("mediaType") != BUNDLE_MEDIA_TYPE:
        raise AttestationError("bundle must use Sigstore's v0.3 format")
    material = bundle.get("verificationMaterial")
    if not isinstance(material, dict):
        raise AttestationError("bundle is missing verificationMaterial")
    certificate = material.get("certificate")
    if not isinstance(certificate, dict) or not isinstance(certificate.get("rawBytes"), str):
        raise AttestationError("bundle is missing its Fulcio certificate")
    try:
        if not base64.b64decode(certificate["rawBytes"], validate=True):
            raise ValueError("empty certificate")
    except Exception as exc:
        raise AttestationError("bundle Fulcio certificate is not valid base64 DER") from exc
    entries = material.get("tlogEntries")
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        raise AttestationError("bundle must contain exactly one Rekor transparency-log entry")
    entry = entries[0]
    log_id = entry.get("logId")
    if not isinstance(log_id, dict) or not isinstance(log_id.get("keyId"), str) or not log_id["keyId"]:
        raise AttestationError("Rekor entry has no log ID")
    try:
        raw_index = entry["logIndex"]
        raw_time = entry["integratedTime"]
        if not isinstance(raw_index, str) or not raw_index.isdecimal() or not isinstance(raw_time, str) or not raw_time.isdecimal():
            raise ValueError("non-decimal tlog fields")
        log_index = int(raw_index)
        integrated_time = int(raw_time)
    except (KeyError, TypeError, ValueError) as exc:
        raise AttestationError("Rekor entry has no valid log index or integration time") from exc
    if log_index < 0 or integrated_time < 1:
        raise AttestationError("Rekor entry log index or integration time is invalid")
    promise = entry.get("inclusionPromise")
    if not isinstance(promise, dict) or not isinstance(promise.get("signedEntryTimestamp"), str) or not promise["signedEntryTimestamp"]:
        raise AttestationError("Rekor entry has no Signed Entry Timestamp")
    proof = entry.get("inclusionProof")
    if not isinstance(proof, dict) or not isinstance(proof.get("hashes"), list):
        raise AttestationError("Rekor entry has no Merkle inclusion proof")
    if any(not isinstance(value, str) or not _SHA256.fullmatch(value) for value in proof["hashes"]):
        raise AttestationError("Rekor inclusion proof contains an invalid sibling hash")
    checkpoint = proof.get("checkpoint")
    if not isinstance(checkpoint, dict) or not isinstance(checkpoint.get("envelope"), str) or not checkpoint["envelope"]:
        raise AttestationError("Rekor entry has no signed checkpoint")
    root_hash = proof.get("rootHash")
    raw_tree_size = proof.get("treeSize")
    if not isinstance(root_hash, str) or not _SHA256.fullmatch(root_hash) or not isinstance(raw_tree_size, str) or not raw_tree_size.isdecimal():
        raise AttestationError("Rekor inclusion proof lacks a valid tree root or size")
    tree_size = int(raw_tree_size)
    if tree_size <= log_index:
        raise AttestationError("Rekor inclusion proof tree does not contain its log entry")
    signature = bundle.get("messageSignature")
    if not isinstance(signature, dict) or not isinstance(signature.get("signature"), str) or not signature["signature"]:
        raise AttestationError("bundle has no message signature")
    message_digest = signature.get("messageDigest")
    if not isinstance(message_digest, dict) or message_digest.get("algorithm") != "SHA2_256" or not isinstance(message_digest.get("digest"), str):
        raise AttestationError("bundle message signature has no SHA-256 digest")
    return {"log_id": log_id["keyId"], "log_index": log_index, "integrated_time": integrated_time}


def _cosign_environment() -> dict[str, str]:
    env = dict(os.environ)
    for name in tuple(env):
        if name.startswith("COSIGN_") or name.startswith("SIGSTORE_"):
            env.pop(name, None)
    return env


def verify_blob(manifest_path: Path, bundle_path: Path, expected_commit_sha: str) -> dict[str, Any]:
    """Verify one exact-byte manifest with cosign's TUF-managed public-good root."""
    expected_sha = _require_commit(expected_commit_sha, "expected_commit_sha")
    raw, manifest = _load_manifest(manifest_path, expected_commit_sha=expected_sha)
    entry = _parse_bundle(bundle_path)
    identity = f"https://github.com/{REPOSITORY}/{WORKFLOW_PATH}@{REF}"
    command = [
        "cosign", "verify-blob",
        "--new-bundle-format",
        "--bundle", str(bundle_path),
        "--certificate-identity", identity,
        "--certificate-oidc-issuer", OIDC_ISSUER,
        "--certificate-github-workflow-repository", REPOSITORY,
        "--certificate-github-workflow-ref", REF,
        "--certificate-github-workflow-sha", expected_sha,
        "--certificate-github-workflow-trigger", "workflow_dispatch",
        str(manifest_path),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=120, env=_cosign_environment())
    except FileNotFoundError as exc:
        raise AttestationError("cosign is required; install the pinned Sigstore cosign CLI") from exc
    except subprocess.TimeoutExpired as exc:
        raise AttestationError("cosign verification timed out") from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()[-2000:]
        raise AttestationError(f"cosign rejected the Sigstore bundle: {detail}")
    return {"manifest_sha256": sha256_bytes(raw), "stage": manifest["stage"], **entry}


def _load_verified_precommit(root: Path, manifest_path: Path, bundle_path: Path, commit_sha: str) -> tuple[bytes, dict[str, Any], dict[str, Any]]:
    raw, manifest = _load_manifest(manifest_path, stage="precommit", expected_commit_sha=commit_sha)
    entry = verify_blob(manifest_path, bundle_path, commit_sha)
    _assert_current_sources(root, manifest)
    return raw, manifest, entry


def _assert_current_sources(root: Path, precommit: dict[str, Any]) -> None:
    expected = _validate_source_hashes(precommit["source_sha256"], "source_sha256")
    for path in SOURCE_PATHS:
        if _file_sha256(root, path) != expected[path]:
            raise AttestationError(f"frozen training source changed after precommit: {path}")


def _validate_checkpoint(checkpoint_path: Path, receipt: dict[str, Any]) -> dict[str, Any]:
    checkpoint = _read_bytes(checkpoint_path, "theta checkpoint", maximum=16 * 1024 * 1024)
    if sha256_bytes(checkpoint) != receipt["checkpoint_sha256"]:
        raise AttestationError("checkpoint exact-byte SHA-256 differs from the signed training receipt")
    if len(checkpoint) != receipt["checkpoint_bytes"]:
        raise AttestationError("checkpoint byte count differs from the signed training receipt")
    payload = _decode_json(checkpoint, "theta checkpoint")
    if not isinstance(payload, dict) or payload.get("format") != "folunar-pty002-adaptive-theta" or payload.get("version") != 1:
        raise AttestationError("checkpoint format or version is not canonical PTY-002 theta")
    provenance = payload.get("provenance")
    if not isinstance(provenance, dict):
        raise AttestationError("checkpoint has no training provenance")
    expected = {
        "training_namespace": TRAINING_NAMESPACE,
        "world_count": TRAINING_WORLDS,
        "example_count": TRAINING_ROWS,
        "rows_per_world": ROWS_PER_WORLD,
        "optimizer_iterations_completed": OPTIMIZER_ITERATIONS,
        "dataset": "offline make_world and evaluator _background_events truth",
    }
    for key, value in expected.items():
        if provenance.get(key) != value:
            raise AttestationError(f"checkpoint provenance {key} is not canonical")
    optimizer = provenance.get("optimizer")
    if not isinstance(optimizer, dict) or optimizer.get("name") != "torch.optim.LBFGS" or optimizer.get("iterations") != OPTIMIZER_ITERATIONS:
        raise AttestationError("checkpoint does not record the required 200-iteration L-BFGS optimizer")
    if provenance.get("seed_list_sha256") != receipt["training"]["seed_list_sha256"]:
        raise AttestationError("checkpoint training-seed commitment differs from the signed receipt")
    if provenance.get("torch_version") != receipt["training"]["torch_version"]:
        raise AttestationError("checkpoint Torch version differs from the signed receipt")
    return payload


def _validate_receipt_with_precommit(
    receipt_path: Path,
    checkpoint_path: Path,
    precommit_raw: bytes,
    precommit: dict[str, Any],
    *,
    expected_commit_sha: str,
) -> tuple[bytes, dict[str, Any]]:
    receipt_raw, receipt = _load_manifest(receipt_path, stage="training_receipt", expected_commit_sha=expected_commit_sha)
    if receipt["precommit_manifest_sha256"] != sha256_bytes(precommit_raw):
        raise AttestationError("training receipt is not bound to the exact precommit manifest bytes")
    for key in ("preregistration_sha256", "ledger_sha256"):
        if receipt[key] != precommit[key]:
            raise AttestationError(f"training receipt {key} differs from the signed precommit")
    if receipt["source_sha256"] != precommit["source_sha256"]:
        raise AttestationError("training receipt source hashes differ from the signed precommit")
    _validate_checkpoint(checkpoint_path, receipt)
    return receipt_raw, receipt


def _phase_binding(manifest: dict[str, Any], precommit: dict[str, Any]) -> None:
    phase = manifest["phase"]
    reservation = _validate_reservations(precommit["reservations"])[phase]
    if manifest["iteration_id"] != reservation["iteration_id"] or manifest["world_count"] != reservation["world_count"]:
        raise AttestationError("stage manifest does not match its frozen ledger reservation")
    for key in ("preregistration_sha256", "ledger_sha256"):
        if manifest[key] != precommit[key]:
            raise AttestationError(f"stage manifest {key} differs from the precommit")


def _assert_log_order(entries: list[dict[str, Any]]) -> None:
    if len(entries) < 2:
        return
    log_ids = {entry["log_id"] for entry in entries}
    if len(log_ids) != 1:
        raise AttestationError("stage bundles do not use the same public Rekor log")
    indices = [entry["log_index"] for entry in entries]
    if any(later <= earlier for earlier, later in zip(indices, indices[1:])):
        raise AttestationError("Sigstore transparency-log entries are not in required stage order")


def verify_training_inputs(
    root: Path,
    commit_sha: str,
    precommit_manifest_path: Path,
    precommit_bundle_path: Path,
    receipt_path: Path,
    checkpoint_path: Path,
    *,
    training_bundle_path: Path | None = None,
) -> dict[str, Any]:
    """Verify the precommit and independently validate a trainer-produced receipt/checkpoint."""
    precommit_raw, precommit, precommit_entry = _load_verified_precommit(root, precommit_manifest_path, precommit_bundle_path, commit_sha)
    receipt_raw, receipt = _validate_receipt_with_precommit(
        receipt_path, checkpoint_path, precommit_raw, precommit, expected_commit_sha=commit_sha
    )
    entries = [precommit_entry]
    if training_bundle_path is not None:
        entries.append(verify_blob(receipt_path, training_bundle_path, commit_sha))
        _assert_log_order(entries)
    return {"precommit": precommit, "receipt": receipt, "receipt_sha256": sha256_bytes(receipt_raw), "checkpoint_sha256": receipt["checkpoint_sha256"]}


def verify_preseed_inputs(
    root: Path,
    commit_sha: str,
    precommit_manifest_path: Path,
    precommit_bundle_path: Path,
    receipt_path: Path,
    training_bundle_path: Path,
    checkpoint_path: Path,
    preseed_manifest_path: Path,
) -> dict[str, Any]:
    precommit_raw, precommit, precommit_entry = _load_verified_precommit(root, precommit_manifest_path, precommit_bundle_path, commit_sha)
    receipt_raw, receipt = _validate_receipt_with_precommit(
        receipt_path, checkpoint_path, precommit_raw, precommit, expected_commit_sha=commit_sha
    )
    training_entry = verify_blob(receipt_path, training_bundle_path, commit_sha)
    preseed_raw, preseed = _load_manifest(preseed_manifest_path, stage="preseed", expected_commit_sha=commit_sha)
    if preseed["precommit_manifest_sha256"] != sha256_bytes(precommit_raw):
        raise AttestationError("preseed does not bind the exact signed precommit bytes")
    if preseed["training_receipt_sha256"] != sha256_bytes(receipt_raw):
        raise AttestationError("preseed does not bind the exact trainer-generated receipt bytes")
    if preseed["training_bundle_sha256"] != sha256_bytes(_read_bytes(training_bundle_path, "training receipt bundle")):
        raise AttestationError("preseed training bundle digest does not match the verified bundle")
    if preseed["checkpoint_sha256"] != receipt["checkpoint_sha256"]:
        raise AttestationError("preseed checkpoint digest differs from the independently validated checkpoint")
    _phase_binding(preseed, precommit)
    if preseed["seed_vector_commitment_sha256"] == "0" * 64:
        raise AttestationError("preseed cannot use an empty seed-vector commitment")
    _assert_log_order([precommit_entry, training_entry])
    return {"precommit": precommit, "receipt": receipt, "preseed": preseed, "preseed_sha256": sha256_bytes(preseed_raw)}


def verify_postrun_inputs(
    root: Path,
    commit_sha: str,
    precommit_manifest_path: Path,
    precommit_bundle_path: Path,
    receipt_path: Path,
    training_bundle_path: Path,
    checkpoint_path: Path,
    preseed_manifest_path: Path,
    preseed_bundle_path: Path,
    postrun_manifest_path: Path,
    *,
    postrun_bundle_path: Path | None = None,
) -> dict[str, Any]:
    preseed_result = verify_preseed_inputs(
        root, commit_sha, precommit_manifest_path, precommit_bundle_path, receipt_path,
        training_bundle_path, checkpoint_path, preseed_manifest_path,
    )
    preseed_raw, preseed = _load_manifest(preseed_manifest_path, stage="preseed", expected_commit_sha=commit_sha)
    preseed_entry = verify_blob(preseed_manifest_path, preseed_bundle_path, commit_sha)
    postrun_raw, postrun = _load_manifest(postrun_manifest_path, stage="postrun", expected_commit_sha=commit_sha)
    if postrun["preseed_manifest_sha256"] != sha256_bytes(preseed_raw):
        raise AttestationError("postrun does not bind the exact preseed manifest bytes")
    for key in ("training_receipt_sha256", "checkpoint_sha256", "preregistration_sha256", "ledger_sha256", "seed_vector_commitment_sha256", "phase", "iteration_id", "world_count"):
        if postrun[key] != preseed[key]:
            raise AttestationError(f"postrun {key} differs from its preseed")
    entries = [
        verify_blob(precommit_manifest_path, precommit_bundle_path, commit_sha),
        verify_blob(receipt_path, training_bundle_path, commit_sha),
        preseed_entry,
    ]
    _assert_log_order(entries)
    if postrun_bundle_path is not None:
        postrun_entry = verify_blob(postrun_manifest_path, postrun_bundle_path, commit_sha)
        _assert_log_order([*entries, postrun_entry])
    return {**preseed_result, "postrun": postrun, "postrun_sha256": sha256_bytes(postrun_raw)}


def run_canonical_training(
    root: Path,
    commit_sha: str,
    precommit_manifest_path: Path,
    precommit_bundle_path: Path,
    output_dir: Path,
) -> tuple[Path, Path]:
    """Run the pinned trainer after TUF verification of the precommit; write its signed-ready receipt."""
    root = root.resolve()
    precommit_raw, precommit, _ = _load_verified_precommit(root, precommit_manifest_path, precommit_bundle_path, commit_sha)
    _assert_current_sources(root, precommit)
    try:
        numpy_version = importlib.metadata.version("numpy")
    except importlib.metadata.PackageNotFoundError as exc:
        raise AttestationError("the pinned NumPy runtime is required for canonical training") from exc
    python_version = ".".join(str(part) for part in sys.version_info[:3])
    if python_version != RUNTIME_PINS["python"] or numpy_version != RUNTIME_PINS["numpy"]:
        raise AttestationError("canonical training runtime differs from the frozen Python/NumPy pins")
    relative_output = Path("attestation-output/pty002-theta.json")
    output_dir = output_dir if output_dir.is_absolute() else root / output_dir
    output_dir = output_dir.resolve()
    if output_dir != root / "attestation-output":
        raise AttestationError("training output directory must be the fixed attestation-output directory")
    if output_dir.exists() or output_dir.is_symlink():
        raise AttestationError("refusing to reuse an existing training output directory")
    output_dir.mkdir(parents=True)
    command = ["python3", SOURCE_PATHS[0], "--output", str(relative_output)]
    env = dict(os.environ)
    env["PYTHONPATH"] = str(root / "src")
    env["OMP_NUM_THREADS"] = "1"
    env["MKL_NUM_THREADS"] = "1"
    env["OPENBLAS_NUM_THREADS"] = "1"
    stdout, stderr, returncode, elapsed_ns, cpu_user_ns, cpu_system_ns, max_rss_bytes = _run_measured_trainer(root, command, env)
    if returncode != 0:
        detail = (stderr or stdout).strip()[-2000:]
        raise AttestationError(f"canonical trainer failed: {detail}")
    checkpoint_path = root / relative_output
    checkpoint_bytes = _read_bytes(checkpoint_path, "trainer-produced checkpoint", maximum=16 * 1024 * 1024)
    stdout_json = _decode_json(stdout.encode("utf-8"), "trainer stdout")
    if not isinstance(stdout_json, dict):
        raise AttestationError("trainer did not emit its required JSON summary")
    provenance = _decode_json(checkpoint_bytes, "theta checkpoint").get("provenance", {})
    training = {
        "namespace": provenance.get("training_namespace"),
        "world_count": provenance.get("world_count"),
        "rows_per_world": provenance.get("rows_per_world"),
        "example_count": provenance.get("example_count"),
        "optimizer_iterations_completed": provenance.get("optimizer_iterations_completed"),
        "seed_list_sha256": provenance.get("seed_list_sha256"),
        "torch_version": provenance.get("torch_version"),
    }
    receipt = {
        "schema": SCHEMA,
        "stage": "training_receipt",
        "study_id": "PTY-002",
        "repository": REPOSITORY,
        "ref": REF,
        "commit_sha": commit_sha,
        "workflow_path": WORKFLOW_PATH,
        "precommit_manifest_sha256": sha256_bytes(precommit_raw),
        "preregistration_sha256": precommit["preregistration_sha256"],
        "ledger_sha256": precommit["ledger_sha256"],
        "source_sha256": precommit["source_sha256"],
        "training": training,
        "trainer": {
            "command": command,
            "stdout": stdout,
            "stderr": stderr,
            "exit_code": returncode,
            "wall_time_ns": elapsed_ns,
            "cpu_user_ns": cpu_user_ns,
            "cpu_system_ns": cpu_system_ns,
            "max_rss_bytes": max_rss_bytes,
            "python_version": python_version,
            "numpy_version": numpy_version,
        },
        "checkpoint_sha256": sha256_bytes(checkpoint_bytes),
        "checkpoint_bytes": len(checkpoint_bytes),
    }
    validate_manifest(receipt, stage="training_receipt", expected_commit_sha=commit_sha)
    _validate_checkpoint(checkpoint_path, receipt)
    if stdout_json.get("training_namespace") != training["namespace"] or stdout_json.get("world_count") != training["world_count"] or stdout_json.get("example_count") != training["example_count"] or stdout_json.get("seed_list_sha256") != training["seed_list_sha256"] or stdout_json.get("torch_version") != training["torch_version"]:
        raise AttestationError("trainer stdout summary differs from its checkpoint metadata")
    receipt_path = output_dir / "training-receipt.json"
    _write_json(receipt_path, receipt)
    return receipt_path, checkpoint_path


def _json_digest(path: Path, label: str) -> str:
    return sha256_bytes(_read_bytes(path, label))


def _wait4(pid: int, options: int) -> tuple[int, int, Any]:
    while True:
        try:
            return os.wait4(pid, options)
        except InterruptedError:
            continue


def _run_measured_trainer(
    root: Path, command: list[str], env: dict[str, str], *, timeout_seconds: int = 1800
) -> tuple[str, str, int, int, int, int, int]:
    """Capture one trainer child's exit status and wait4 resource usage exactly."""
    started_ns = time.perf_counter_ns()
    with tempfile.TemporaryFile() as stdout_file, tempfile.TemporaryFile() as stderr_file:
        pid = os.fork()
        if pid == 0:
            try:
                os.setsid()
                os.chdir(root)
                os.dup2(stdout_file.fileno(), 1)
                os.dup2(stderr_file.fileno(), 2)
                os.execvpe(command[0], command, env)
            except BaseException as error:
                try:
                    os.write(2, f"pty002 trainer launch failed: {error}\n".encode("utf-8", errors="replace"))
                finally:
                    os._exit(127)

        deadline = time.monotonic() + timeout_seconds
        timed_out = False
        waited, status, usage = _wait4(pid, os.WNOHANG)
        while waited == 0:
            if time.monotonic() >= deadline:
                timed_out = True
                try:
                    os.killpg(pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                grace_deadline = time.monotonic() + 10
                while True:
                    waited, status, usage = _wait4(pid, os.WNOHANG)
                    if waited == pid:
                        break
                    if time.monotonic() >= grace_deadline:
                        try:
                            os.killpg(pid, signal.SIGKILL)
                        except ProcessLookupError:
                            pass
                        waited, status, usage = _wait4(pid, 0)
                        break
                    time.sleep(0.05)
                break
            time.sleep(0.05)
            waited, status, usage = _wait4(pid, os.WNOHANG)

        elapsed_ns = time.perf_counter_ns() - started_ns
        stdout_file.seek(0)
        stderr_file.seek(0)
        stdout_bytes = stdout_file.read(64 * 1024 + 1)
        stderr_bytes = stderr_file.read(64 * 1024 + 1)
        if timed_out:
            raise AttestationError("canonical PTY-002 training exceeded the 30-minute limit")
        if len(stdout_bytes) > 64 * 1024 or len(stderr_bytes) > 64 * 1024:
            raise AttestationError("trainer logs exceeded the bounded receipt size")
        try:
            stdout = stdout_bytes.decode("utf-8")
            stderr = stderr_bytes.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise AttestationError("trainer logs are not valid UTF-8") from exc
        return (
            stdout,
            stderr,
            os.waitstatus_to_exitcode(status),
            elapsed_ns,
            max(1, int(usage.ru_utime * 1_000_000_000)),
            max(1, int(usage.ru_stime * 1_000_000_000)),
            max(1, int(usage.ru_maxrss * (1024 if sys.platform.startswith("linux") else 1))),
        )



def _add_expected_sha(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--commit-sha", required=True, help="independently pinned full commit SHA")


def _add_precommit_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--precommit-manifest", type=Path, required=True)
    parser.add_argument("--precommit-bundle", type=Path, required=True)


def _add_training_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--training-receipt", type=Path, required=True)
    parser.add_argument("--training-bundle", type=Path, required=True)
    parser.add_argument("--checkpoint", type=Path, required=True)


def _cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    precommit = commands.add_parser("precommit")
    precommit.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(precommit)
    precommit.add_argument("--output", type=Path, required=True)
    verify = commands.add_parser("verify")
    verify.add_argument("--manifest", type=Path, required=True)
    verify.add_argument("--bundle", type=Path, required=True)
    verify.add_argument("--stage", choices=("precommit", "training_receipt", "preseed", "postrun"), required=True)
    _add_expected_sha(verify)
    train = commands.add_parser("train")
    train.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(train)
    _add_precommit_args(train)
    train.add_argument("--output-dir", type=Path, required=True)
    verify_training = commands.add_parser("verify-training")
    verify_training.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(verify_training)
    _add_precommit_args(verify_training)
    verify_training.add_argument("--receipt", type=Path, required=True)
    verify_training.add_argument("--checkpoint", type=Path, required=True)
    verify_preseed = commands.add_parser("verify-preseed")
    verify_preseed.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(verify_preseed)
    _add_precommit_args(verify_preseed)
    _add_training_args(verify_preseed)
    verify_preseed.add_argument("--preseed-manifest", type=Path, required=True)
    verify_postrun = commands.add_parser("verify-postrun")
    verify_postrun.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(verify_postrun)
    _add_precommit_args(verify_postrun)
    _add_training_args(verify_postrun)
    verify_postrun.add_argument("--preseed-manifest", type=Path, required=True)
    verify_postrun.add_argument("--preseed-bundle", type=Path, required=True)
    verify_postrun.add_argument("--postrun-manifest", type=Path, required=True)
    chain = commands.add_parser("verify-chain")
    chain.add_argument("--root", type=Path, default=Path.cwd())
    _add_expected_sha(chain)
    _add_precommit_args(chain)
    _add_training_args(chain)
    chain.add_argument("--preseed-manifest", type=Path, required=True)
    chain.add_argument("--preseed-bundle", type=Path, required=True)
    chain.add_argument("--postrun-manifest", type=Path, required=True)
    chain.add_argument("--postrun-bundle", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _cli().parse_args(argv)
    try:
        if args.command == "precommit":
            manifest = create_precommit_manifest(args.root, args.commit_sha)
            validate_manifest(manifest, stage="precommit", expected_commit_sha=args.commit_sha)
            _write_json(args.output, manifest)
            print(f"precommit manifest sha256={_json_digest(args.output, 'precommit manifest')}")
        elif args.command == "verify":
            entry = verify_blob(args.manifest, args.bundle, args.commit_sha)
            if entry["stage"] != args.stage:
                raise AttestationError(f"expected stage {args.stage!r}, got {entry['stage']!r}")
            print(f"verified {entry['stage']} manifest_sha256={entry['manifest_sha256']} rekor_log_index={entry['log_index']}")
        elif args.command == "train":
            receipt, checkpoint = run_canonical_training(
                args.root, args.commit_sha, args.precommit_manifest, args.precommit_bundle, args.output_dir
            )
            print(f"trainer receipt sha256={_json_digest(receipt, 'training receipt')}")
            print(f"checkpoint sha256={_json_digest(checkpoint, 'theta checkpoint')}")
        elif args.command == "verify-training":
            result = verify_training_inputs(
                args.root, args.commit_sha, args.precommit_manifest, args.precommit_bundle,
                args.receipt, args.checkpoint,
            )
            print(f"validated canonical training receipt sha256={result['receipt_sha256']}")
        elif args.command == "verify-preseed":
            result = verify_preseed_inputs(
                args.root, args.commit_sha, args.precommit_manifest, args.precommit_bundle,
                args.training_receipt, args.training_bundle, args.checkpoint, args.preseed_manifest,
            )
            print(f"validated preseed sha256={result['preseed_sha256']}")
        elif args.command == "verify-postrun":
            result = verify_postrun_inputs(
                args.root, args.commit_sha, args.precommit_manifest, args.precommit_bundle,
                args.training_receipt, args.training_bundle, args.checkpoint,
                args.preseed_manifest, args.preseed_bundle, args.postrun_manifest,
            )
            print(f"validated postrun sha256={result['postrun_sha256']}")
        elif args.command == "verify-chain":
            result = verify_postrun_inputs(
                args.root, args.commit_sha, args.precommit_manifest, args.precommit_bundle,
                args.training_receipt, args.training_bundle, args.checkpoint,
                args.preseed_manifest, args.preseed_bundle, args.postrun_manifest,
                postrun_bundle_path=args.postrun_bundle,
            )
            print(f"verified complete {result['postrun']['phase']} evidence chain")
        return 0
    except (AttestationError, OSError, subprocess.SubprocessError) as exc:
        print(f"pty002-attestation: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
