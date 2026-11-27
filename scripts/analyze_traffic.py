#!/usr/bin/env python3
"""Compare GitHub snapshot windows and report deltas without fake history.

Usage: python3 scripts/analyze_traffic.py [--data-root PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, common_fields, data_root, safe_dump, safe_load, snapshot_files,
)

FIELDS = ("views", "unique_visitors", "clones", "unique_cloners", "stars", "forks")


def delta(current: Any, previous: Any) -> Any:
    if current is None or previous is None:
        return DATA_GAP
    return current - previous


def analyze(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("analyze_traffic")
    files = snapshot_files(root, "metrics/github/**/*.json")
    if not files:
        payload["status"] = DATA_GAP
        payload["reason"] = "no GitHub snapshots"
        payload["repos"] = []
        return payload
    first, last = safe_load(files[0]) or {}, safe_load(files[-1]) or {}
    prev = {r["repo_id"]: r for r in first.get("repositories", [])}
    curr = {r["repo_id"]: r for r in last.get("repositories", [])}
    rows = []
    for repo_id, record in curr.items():
        before = prev.get(repo_id)
        row: dict[str, Any] = {"repo_id": repo_id}
        for field in FIELDS:
            row[field] = record.get(field)
            row[field + "_delta"] = delta(record.get(field), before.get(field)) if before else DATA_GAP
        row["pushed_at"] = record.get("pushed_at")
        row["sources"] = record.get("sources")
        rows.append(row)
    rows.sort(key=lambda r: (r.get("views") or 0), reverse=True)
    payload["status"] = "ok" if prev else "partial"
    payload["window_start"] = first.get("date")
    payload["window_end"] = last.get("date")
    payload["snapshot_count"] = len(files)
    payload["note"] = ("Only one snapshot: trend fields are DATA_GAP. "
                       "GitHub retains traffic for 14 days only; Clones include automation.")
    payload["repos"] = rows
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    result = analyze(root)
    out = Path(args.out) if args.out else root / "processed" / "traffic-analysis.json"
    print(safe_dump(out, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
