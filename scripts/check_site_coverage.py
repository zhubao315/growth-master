#!/usr/bin/env python3
"""Verify that live sites actually serve the unified analytics loader.

Usage:
  python3 scripts/check_site_coverage.py [--data-root PATH] [--out PATH] [--offline]

Read-only: HTTP GET only, no writes to any website.
"""
from __future__ import annotations

import argparse
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    UNAVAILABLE, common_fields, data_root, safe_dump,
)


def registry_entries(root: Path) -> list[dict[str, str]]:
    path = root / "registry" / "websites.yaml"
    if not path.exists():
        return []
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  - site_id:"):
            if current:
                entries.append(current)
            current = {"site_id": line.split(":", 1)[1].strip()}
        elif line.startswith(("    url:", "    analytics_current:")) and current:
            key = "url" if line.startswith("    url:") else "analytics_current"
            current[key] = line.split(":", 1)[1].strip().strip('"\'')
    if current:
        entries.append(current)
    return [e for e in entries if e.get("url")]


def probe(url: str) -> dict[str, Any]:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "zhubao-growth-check/1.0"})
        with urllib.request.urlopen(request, timeout=15) as response:
            html = response.read(400000).decode("utf-8", "ignore")
            return {
                "http_status": response.status,
                "analytics_script": "zhubao-analytics.js" in html,
                "referrer_policy": "strict-origin-when-cross-origin" in html,
                "checked_at": datetime.now(timezone.utc).isoformat(),
            }
    except Exception as exc:  # noqa: BLE001 - a network probe must never crash the report
        return {
            "http_status": UNAVAILABLE,
            "analytics_script": False,
            "referrer_policy": False,
            "error": f"{type(exc).__name__}: {exc}"[:200],
            "checked_at": datetime.now(timezone.utc).isoformat(),
        }


def check(root: Path, offline: bool = False) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("check_site_coverage")
    sites = []
    for entry in registry_entries(root):
        result = dict(entry)
        if offline:
            result["probe"] = {"http_status": "OFFLINE", "analytics_script": UNAVAILABLE}
        else:
            result["probe"] = probe(entry["url"])
        sites.append(result)
    payload["sites"] = sites
    payload["summary"] = {
        "registered": len(sites),
        "declared_integrated": sum(1 for s in sites if "PostHog" in s.get("analytics_current", "")),
        "live_with_script": sum(1 for s in sites if s["probe"].get("analytics_script") is True),
        "http_200": sum(1 for s in sites if s["probe"].get("http_status") == 200),
    }
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    root = data_root(args.data_root)
    result = check(root, args.offline)
    if args.out:
        print(safe_dump(Path(args.out), result))
    else:
        import json
        print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
