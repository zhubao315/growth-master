#!/usr/bin/env python3
"""Propagate the canonical analytics SDK to every site copy, and mirror the registry.

Single source of truth:
  growth-data/sdk/zhubao-analytics.js
  growth-data/registry/websites.yaml

Usage:
  python3 scripts/sync_sdk.py --data-root /path/to/growth-data --check
  python3 scripts/sync_sdk.py --data-root /path/to/growth-data --apply
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import data_root  # noqa: E402

DESTINATIONS = (
    Path("site/public/js/zhubao-analytics.js"),
    Path("repos/uRead/public/js/zhubao-analytics.js"),
    Path("repos/uSkill/docs/js/zhubao-analytics.js"),
    Path("repos/uWise/docs/javascripts/zhubao-analytics.js"),
    Path("repos/zhuocheng-terminal/docs/zhubao-analytics.js"),
    Path("repos/mbti64/public/js/zhubao-analytics.js"),
    Path("repos/health/dashboard/js/zhubao-analytics.js"),
    Path("repos/running/public/js/zhubao-analytics.js"),
    Path("repos/cycling/public/js/zhubao-analytics.js"),
    Path("repos/hiking/public/js/zhubao-analytics.js"),
)
REGISTRY_MIRROR = Path("docs/analytics/02-website-registry.yaml")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--workspace", type=Path, default=Path("/oc"))
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--apply", action="store_true")
    args = parser.parse_args()

    root = data_root(args.data_root)
    canonical = root / "sdk" / "zhubao-analytics.js"
    if not canonical.exists():
        print(f"canonical SDK missing: {canonical}", file=sys.stderr)
        return 2
    expected = sha256(canonical)
    problems = 0
    for rel in DESTINATIONS:
        path = args.workspace / rel
        if not path.exists():
            print(f"MISSING {rel}")
            problems += 1
            if args.apply:
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(canonical, path)
                print(f"  created {rel}")
            continue
        current = sha256(path)
        if current != expected:
            print(f"DRIFT {rel} {current[:12]} != {expected[:12]}")
            problems += 1
            if args.apply:
                shutil.copyfile(canonical, path)
                print(f"  synced {rel}")
        else:
            print(f"OK {rel}")

    registry = root / "registry" / "websites.yaml"
    mirror = args.workspace / REGISTRY_MIRROR
    if registry.exists() and mirror.exists() and registry.read_bytes() != mirror.read_bytes():
        print("DRIFT registry mirror")
        problems += 1
        if args.apply:
            shutil.copyfile(registry, mirror)
            print("  synced registry mirror")

    if args.check:
        print(f"check: {problems} problem(s)")
        return 1 if problems else 0
    print(f"apply: {problems} item(s) changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
