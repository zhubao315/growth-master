#!/usr/bin/env python3
"""Audit analytics coverage from local data only. Stdlib only.

Usage: python3 scripts/analytics_audit.py [--data-root PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, UNAVAILABLE, common_fields, count_text, data_root, latest, safe_dump, safe_load,
)


def audit(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("analytics_audit")
    repos = safe_load(root / "registry" / "repositories.json")
    payload["repository_registry_count"] = len(repos.get("repositories", [])) if repos else DATA_GAP

    gh = latest(root, "metrics/github/**/*.json")
    gh_data = safe_load(gh) if gh else None
    payload["github_snapshot"] = {
        "path": str(gh) if gh else DATA_GAP,
        "date": gh_data.get("date") if gh_data else DATA_GAP,
        "repo_count": gh_data.get("repo_count") if gh_data else DATA_GAP,
        "status": gh_data.get("status") if gh_data else UNAVAILABLE,
    }

    sites = root / "registry" / "websites.yaml"
    payload["website_registry_count"] = count_text(sites, "site_id:") if sites.exists() else DATA_GAP
    payload["sdk_integrated_count"] = count_text(sites, 'analytics_current: "PostHog') if sites.exists() else DATA_GAP
    payload["sdk_source_present"] = (root / "sdk" / "zhubao-analytics.js").exists()

    search: dict[str, Any] = {}
    for name, pattern in (
        ("gsc", "metrics/search/gsc/*.json"),
        ("bing", "metrics/search/bing/*.json"),
        ("bing_geo", "metrics/geo/bing/*.json"),
    ):
        path = latest(root, pattern)
        data = safe_load(path) if path else None
        search[name] = {
            "status": data.get("status") if data else UNAVAILABLE,
            "rows": len(data.get("rows", [])) if data else DATA_GAP,
        }
    payload["search"] = search

    gaps: list[str] = []
    if not gh_data:
        gaps.append("no GitHub traffic snapshot")
    if str(search["gsc"]["status"]).lower() == UNAVAILABLE.lower():
        gaps.append("GSC credentials unavailable (OAuth2 refresh token)")
    if str(search["bing_geo"]["status"]).lower() == UNAVAILABLE.lower():
        gaps.append("Bing AI Performance has no API; CSV export required")
    if not payload["sdk_source_present"]:
        gaps.append("unified browser SDK source missing")
    # Freshness: a workflow can report success while writing no new snapshot.
    today = datetime.now().date()
    freshness: dict[str, Any] = {}
    for name, path in (("github", gh), ("gsc", latest(root, "metrics/search/gsc/*.json")),
                       ("bing", latest(root, "metrics/search/bing/*.json"))):
        day = (safe_load(path) or {}).get("date") or (safe_load(path) or {}).get("period_end") if path else None
        if not day:
            freshness[name] = {"latest": DATA_GAP, "age_days": DATA_GAP, "status": UNAVAILABLE}
            continue
        try:
            age = (today - date.fromisoformat(day)).days
        except ValueError:
            age = None
        limit = 2 if name in ("github", "bing") else 5
        freshness[name] = {
            "latest": day, "age_days": age,
            "status": "ok" if age is not None and age <= limit else "STALE",
            "max_age_days": limit,
        }
        if freshness[name]["status"] == "STALE":
            gaps.append(f"{name} snapshot stale: latest {day}, {age} day(s) old")
    payload["freshness"] = freshness

    payload["data_gaps"] = gaps
    payload["browser_verification"] = "NOT_RUN — requires deployed pages and PostHog live events"
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    result = audit(root)
    if args.out:
        print(safe_dump(Path(args.out), result))
    else:
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
