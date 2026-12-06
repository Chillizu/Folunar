#!/usr/bin/env python3
"""IND-002 local-v2 paired-readaptation study. Never reuse v1 or spent v2 roots."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar import ind003, ind003_truth_reference as reference, room002


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "run", "replay"))
    parser.add_argument("--stage", choices=("development", "confirm"), required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    if args.command == "prepare":
        print(json.dumps(ind003.prepare(args.stage, args.manifest, repo), sort_keys=True))
        return 0
    if not args.manifest_sha256 or args.output is None:
        parser.error("run/replay require --manifest-sha256 and --output")
    frozen = ind003.load_manifest(args.manifest, args.manifest_sha256, args.stage, repo)
    if args.command == "run":
        outcome = ind003.run_study(frozen, args.output, args.manifest_sha256)
        print(json.dumps(outcome, sort_keys=True))
        return 0 if outcome["summary"]["passes"] else 1
    outcome = reference.replay(args.manifest, args.manifest_sha256, args.output)
    verdict = args.output.parent / f"{args.output.name}-independent-verdict.json"
    with verdict.open("x", encoding="utf-8") as stream:
        json.dump(outcome, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")
    print(json.dumps({"verdict": str(verdict), "verdict_sha256": room002.file_hash(verdict),
                      **outcome}, sort_keys=True))
    return 0 if outcome["summary"]["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
