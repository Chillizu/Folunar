#!/usr/bin/env python3
"""SK-002 local study: fixture, manifest freeze, run, independent replay."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar import pty002, sk002, sk002_truth_reference

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = ROOT / "docs/experiments/SK-002-local-frozen-v2.md"
CANDIDATE = ROOT / "experiments/sk002_candidate.py"
EVALUATOR = ROOT / "src/folunar/sk002.py"
REFERENCE = ROOT / "src/folunar/sk002_truth_reference.py"
PTY_VERDICT = ROOT / "runs/pty002-local-2026-09-25/confirm-v2-independent-verdict.json"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("fixture", "prepare", "run", "verify"))
    parser.add_argument("--stage", choices=("development", "confirm"))
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--record-sha256")
    parser.add_argument("--trace-hashes-sha256")
    parser.add_argument("--verdict", type=Path)
    args = parser.parse_args()
    if args.command == "fixture":
        if any((args.stage, args.manifest, args.manifest_sha256, args.output, args.verdict)):
            parser.error("fixture accepts no study arguments")
        pty002.verify_isolation()
        world = sk002.assignments(b"non-study-fixture-seed-00000000000"[:32], "development")[0]
        data, _, _ = sk002.run_world(world, CANDIDATE)
        print(json.dumps({"fixture": True, "arms": {arm: {"failure": row.get("failure"),
              "heldout_success": sum(t["result"] == "PASS" for t in row["tasks"][12:]),
              "heldout_credits": sum(t["credits"] for t in row["tasks"][12:])}
              for arm, row in data["arms"].items()}}, sort_keys=True))
        return 0
    if args.stage is None or args.manifest is None:
        parser.error("prepare/run/verify require --stage and --manifest")
    prior = sk002.file_hash(PTY_VERDICT)
    if args.command == "prepare":
        if any((args.manifest_sha256, args.output, args.record_sha256, args.verdict)):
            parser.error("prepare creates only one private manifest")
        frozen = sk002.prepare_manifest(args.stage, PROTOCOL, CANDIDATE, EVALUATOR,
                                        REFERENCE, args.manifest, prior)
        print(json.dumps({**frozen, "manifest_sha256": sk002.file_hash(args.manifest)}, sort_keys=True))
        return 0
    if not args.manifest_sha256 or args.output is None:
        parser.error("run/verify require --manifest-sha256 and --output")
    data = sk002.load_manifest(args.manifest, args.manifest_sha256, args.stage,
                               PROTOCOL, CANDIDATE, EVALUATOR, REFERENCE, prior)
    if args.command == "run":
        if any((args.record_sha256, args.trace_hashes_sha256, args.verdict)):
            parser.error("run cannot accept unverified result fields")
        receipt = sk002.run_study(data, args.output, CANDIDATE, args.manifest_sha256)
        print(json.dumps({k: v for k, v in receipt.items() if k != "summary"}, sort_keys=True))
        return 0
    if not args.record_sha256 or not args.trace_hashes_sha256 or args.verdict is None:
        parser.error("verify requires pinned --record-sha256, --trace-hashes-sha256 and --verdict")
    if args.verdict.exists() or args.verdict.is_symlink():
        parser.error("verdict output already exists")
    verdict = sk002_truth_reference.verify_persisted_study(
        args.manifest, args.manifest_sha256, args.output, args.record_sha256,
        args.trace_hashes_sha256)
    args.verdict.write_bytes(sk002._json(verdict) + b"\n")
    print(json.dumps({"local_gate_go": verdict["local_gate_go"],
                      "worlds": verdict["worlds"], "verdict_sha256": sk002.file_hash(args.verdict)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
