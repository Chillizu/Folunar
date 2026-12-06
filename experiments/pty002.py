#!/usr/bin/env python3
"""Run PTY-002 fixtures or a locally frozen study manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar.pty002 import run_fixture_smoke, run_study, world_to_dict


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("fixture-smoke", "development", "confirm"), required=True)
    parser.add_argument("--seed", type=int, default=0x50545932, help="fixed fixture-smoke seed only")
    parser.add_argument("--manifest", type=Path, help="read-only local frozen manifest; local provenance only")
    parser.add_argument("--manifest-sha256", help="exact SHA256 of the read-only manifest bytes")
    parser.add_argument(
        "--checkpoint",
        type=Path,
        help="exact canonical 256-world adaptive theta checkpoint used for this study",
    )
    parser.add_argument("--protocol-sha256", help="SHA256 of the frozen protocol document")
    parser.add_argument("--output", type=Path, help="new output directory; existing paths are refused")
    parser.add_argument("--bwrap", help="bubblewrap executable used for the local sandbox")
    args = parser.parse_args()

    if args.mode == "fixture-smoke":
        if any(
            (
                args.manifest,
                args.manifest_sha256,
                args.protocol_sha256,
                args.output,
                args.checkpoint,
            )
        ):
            parser.error("fixture-smoke does not accept manifest, checkpoint, or output options")
        outcome = run_fixture_smoke(args.seed, bwrap_override=args.bwrap)
        print(json.dumps(world_to_dict(outcome, include_traces=False), sort_keys=True))
        return 0

    if args.output is None:
        parser.error("development/confirm require a new --output directory")
    if args.checkpoint is None:
        parser.error("development/confirm require the exact --checkpoint path")
    if args.manifest is None:
        parser.error("development/confirm require a read-only --manifest path")
    if args.manifest_sha256 is None:
        parser.error("development/confirm require the exact --manifest-sha256")
    if args.protocol_sha256 is None:
        parser.error("development/confirm require the frozen --protocol-sha256")
    record = run_study(
        mode=args.mode,
        manifest_path=args.manifest,
        manifest_sha256=args.manifest_sha256,
        protocol_sha256=args.protocol_sha256,
        output_dir=args.output,
        checkpoint_path=args.checkpoint,
        bwrap_override=args.bwrap,
    )
    print(json.dumps(record["summary"], sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
