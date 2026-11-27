#!/usr/bin/env python3
"""Thin wrapper around the canonical collector in the private growth-data repo.

This Skill package never stores credentials or raw traffic itself. If the private
data repo is unavailable, it writes an explicit DATA_GAP result and exits 0.
Stdlib only.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, common_fields, data_root, safe_dump,
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    parser.add_argument("passthrough", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    root = data_root(args.data_root)
    script = root / "scripts" / "collect_github_traffic.py"
    if not script.exists():
        result = common_fields("github_collector_wrapper")
        result["status"] = DATA_GAP
        result["reason"] = f"canonical collector not found at {script}"
        if args.out:
            print(safe_dump(Path(args.out), result))
        else:
            import json
            print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    command = [sys.executable, str(script), *args.passthrough]
    return subprocess.run(command, check=False).returncode


if __name__ == "__main__":
    raise SystemExit(main())
