#!/usr/bin/env python3
"""IND-002 local blinded developmental-state study CLI."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar import ind002, ind002_truth_reference as reference, room002


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("prepare", "run", "replay"))
    parser.add_argument("--stage", choices=("development", "confirm"), required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    if args.command == "prepare":
        print(json.dumps(ind002.prepare(args.stage, args.manifest, root), sort_keys=True))
        return 0
    if not args.manifest_sha256 or args.output is None:
        parser.error("run/replay require manifest SHA-256 and --output")
    frozen = ind002.load_manifest(args.manifest, args.manifest_sha256, args.stage, root)
    if args.command == "run":
        result = ind002.run_study(frozen, args.output, args.manifest_sha256)
        print(json.dumps(result, sort_keys=True))
        return 0 if result["summary"]["passes"] else 1
    result = reference.replay(args.manifest, args.manifest_sha256, args.output)
    target = args.output.parent / f"{args.output.name}-independent-verdict.json"
    with target.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, sort_keys=True, separators=(",", ":"))
        stream.write("\n")
    print(json.dumps({"verdict": str(target), "verdict_sha256": room002.file_hash(target),
                      **result}, sort_keys=True))
    return 0 if result["summary"]["passes"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
