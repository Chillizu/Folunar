#!/usr/bin/env python3
"""Run one persistent, offline PTY/Room Folunar individual; no host workspace access."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import time

from folunar import lifetime


def root_path(value: str) -> Path:
    path = Path(value).absolute()
    allowed = lifetime.ROOT / "runs"
    if path.is_symlink() or path.resolve().parent != allowed.resolve() or not path.name.startswith("folunar-lifetime"):
        raise ValueError("lifetime must be a new direct child of Folunar/runs")
    return path


def status(root: Path) -> dict:
    manifest, state = lifetime.load(root)
    elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(manifest["created_utc"])).total_seconds()
    return {"identity": manifest["identity"], "version": manifest["version"],
            "session": state["session"], "seq": state["seq"],
            "elapsed_wall_seconds": round(elapsed, 3),
            "paused": (root / "pause").exists(), "workspace": str(root / "workspace"),
            "safety_scope": manifest["safety_scope"],
            "phi": state["candidate"]["phi"] if state["candidate"] else {}}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("new", "tick", "serve", "pause", "resume", "status"))
    parser.add_argument("--run", default="runs/folunar-lifetime")
    parser.add_argument("--interval", type=int, default=3600)
    args = parser.parse_args()
    root = root_path(args.run)
    if args.command == "new":
        attempts = list((lifetime.ROOT / "runs").glob("folunar-lifetime*/manifest.json"))
        if len(attempts) >= 16:
            raise RuntimeError("16 new A-phase lifetime attempts already exist; stop and report")
        result = lifetime.create(root)
    elif args.command == "status":
        result = status(root)
    elif args.command == "pause":
        lifetime.load(root)
        (root / "pause").touch(exist_ok=True)
        result = status(root)
    elif args.command == "resume":
        lifetime.load(root)
        (root / "pause").unlink(missing_ok=True)
        result = status(root)
    elif args.command == "tick":
        if (root / "pause").exists():
            raise RuntimeError("lifetime is paused")
        result = lifetime.tick(root)
    else:
        if args.interval < 60:
            raise ValueError("unattended tick interval must be at least 60 seconds")
        while True:
            if not (root / "pause").exists():
                result = lifetime.tick(root)
                print(json.dumps(result, sort_keys=True), flush=True)
            time.sleep(args.interval if not (root / "pause").exists() else 60)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
