#!/usr/bin/env python3
"""Build a dashboard-ready JSON summary from local processed data.

Usage: python3 scripts/build_growth_dashboard_data.py [--data-root PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, common_fields, data_root, safe_dump, safe_load,
)


def build(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("build_growth_dashboard_data")
    traffic = safe_load(root / "processed" / "traffic-analysis.json") or {}
    ranking = safe_load(root / "processed" / "project-ranking.json") or {}
    audit = safe_load(root / "processed" / "analytics-audit.json") or {}
    repos = traffic.get("repos", [])
    payload["totals"] = {
        "repos": len(repos),
        "views": sum(r.get("views") or 0 for r in repos),
        "clones": sum(r.get("clones") or 0 for r in repos),
        "stars": sum(r.get("stars") or 0 for r in repos),
    }
    payload["top_repos"] = [
        {"repo_id": r["repo_id"], "views": r.get("views"), "clones": r.get("clones")}
        for r in repos[:10]
    ]
    payload["rankings"] = [
        {"repo_id": p["repo_id"], "score": p.get("score"), "tier": p.get("suggested_tier")}
        for p in (ranking.get("projects") or [])[:10]
    ]
    payload["status"] = {
        "github": traffic.get("status", DATA_GAP),
        "gsc": (audit.get("search") or {}).get("gsc", {}).get("status", DATA_GAP),
        "bing": (audit.get("search") or {}).get("bing", {}).get("status", DATA_GAP),
        "geo": (audit.get("search") or {}).get("bing_geo", {}).get("status", DATA_GAP),
    }
    payload["data_gaps"] = audit.get("data_gaps", [])
    payload["caveats"] = [
        "GitHub traffic is repository traffic, not website traffic",
        "Clones include automation; never add to views",
        "No score is shown for DATA_GAP dimensions",
    ]
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    out = Path(args.out) if args.out else root / "processed" / "dashboard-data.json"
    print(safe_dump(out, build(root)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
