#!/usr/bin/env python3
"""Verify that live sites actually serve the unified analytics loader.

Usage:
  python3 scripts/check_site_coverage.py [--data-root PATH] [--out PATH] [--offline]

Read-only: HTTP GET only, no writes to any website.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import urllib.parse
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


def script_url(html: str, page_url: str) -> str | None:
    match = re.search(r'<script[^>]+src=["\']([^"\']*zhubao-analytics\.js[^"\']*)["\']', html, re.I)
    return urllib.parse.urljoin(page_url, match.group(1)) if match else None


def fetch_hash(url: str) -> str | None:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "zhubao-growth-check/1.0"})
        with urllib.request.urlopen(request, timeout=15) as response:
            return hashlib.sha256(response.read()).hexdigest()
    except Exception:  # noqa: BLE001 - network failure is reported as a gap
        return None


def probe(url: str, expected_hash: str | None = None) -> dict[str, Any]:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "zhubao-growth-check/1.0"})
        with urllib.request.urlopen(request, timeout=15) as response:
            html = response.read(400000).decode("utf-8", "ignore")
            src = script_url(html, url)
            served_hash = fetch_hash(src) if src else None
            return {
                "http_status": response.status,
                "analytics_script": src is not None,
                "referrer_policy": "strict-origin-when-cross-origin" in html,
                "script_url": src,
                "sdk_hash_ok": (served_hash == expected_hash) if expected_hash and served_hash else None,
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
    sdk = root / "sdk" / "zhubao-analytics.js"
    expected = hashlib.sha256(sdk.read_bytes()).hexdigest() if sdk.exists() else None
    payload["canonical_sdk_sha256"] = expected or UNAVAILABLE
    sites = []
    for entry in registry_entries(root):
        result = dict(entry)
        if offline:
            result["probe"] = {"http_status": "OFFLINE", "analytics_script": UNAVAILABLE}
        else:
            result["probe"] = probe(entry["url"], expected)
        sites.append(result)
    payload["sites"] = sites
    payload["summary"] = {
        "registered": len(sites),
        "declared_integrated": sum(1 for s in sites if "PostHog" in s.get("analytics_current", "")),
        "live_with_script": sum(1 for s in sites if s["probe"].get("analytics_script") is True),
        "http_200": sum(1 for s in sites if s["probe"].get("http_status") == 200),
        "sdk_hash_ok": sum(1 for s in sites if s["probe"].get("sdk_hash_ok") is True),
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
