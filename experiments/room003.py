#!/usr/bin/env python3
"""Prepare, execute once, or independently replay ROOM-003 local splits."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar import room003, room003_truth_reference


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
        result = room003.prepare(args.stage, args.manifest, repo)
        print(json.dumps(result, sort_keys=True))
        return 0
    if not args.manifest_sha256 or args.output is None:
        parser.error("run/replay require --manifest-sha256 and --output")
    config = room003.load_manifest(args.manifest, args.manifest_sha256, args.stage, repo)
    if args.command == "run":
        result = room003.run_study(config, args.output, repo / "experiments/room003_candidate.py",
                                   args.manifest_sha256)
        print(json.dumps(result, sort_keys=True))
        return 0 if result["summary"]["passes"] else 1
    result = room003_truth_reference.replay(args.manifest, args.manifest_sha256, args.output)
    target = args.output.parent / f"{args.output.name}-independent-verdict.json"
    with target.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")
    print(json.dumps({"verdict": str(target), "verdict_sha256": room003.file_hash(target),
                      **result}, sort_keys=True))
    return 0 if result["summary"]["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
