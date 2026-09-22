#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path

from folunar.ei_basin003_decision import classify


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("summary", type=Path)
    args = parser.parse_args()

    payload = json.loads(args.summary.read_text(encoding="utf-8"))
    decision = classify(payload)
    print(json.dumps(decision.as_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
