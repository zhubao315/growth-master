#!/usr/bin/env python3
"""Normalize local GitHub / search snapshots into one deduplicated dataset.

Usage: python3 scripts/normalize_analytics.py [--data-root PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    common_fields, data_root, safe_dump, safe_load, snapshot_files,
)


def site_map(root: Path) -> list[dict[str, str]]:
    """Read site_id -> url pairs from the website registry without a YAML dependency."""
    path = root / "registry" / "websites.yaml"
    if not path.exists():
        return []
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  - site_id:"):
            if current:
                entries.append(current)
            current = {"site_id": line.split(":", 1)[1].strip().strip('"\'')}
        elif line.startswith("    url:") and current:
            current["url"] = line.split(":", 1)[1].strip().strip('"\'')
    if current:
        entries.append(current)
    return [entry for entry in entries if entry.get("url")]


def resolve_site(page: str, sites: list[dict[str, str]]) -> str:
    target = (page or "").split("?", 1)[0].rstrip("/")
    for site in sorted(sites, key=lambda s: len(s["url"]), reverse=True):
        base = site["url"].rstrip("/")
        if target == base or target.startswith(base + "/"):
            return site["site_id"]
    return "unknown"


def dedupe(rows: list[dict[str, Any]], key) -> list[dict[str, Any]]:
    seen: set[Any] = set()
    out = []
    for row in rows:
        marker = key(row)
        if marker in seen:
            continue
        seen.add(marker)
        out.append(row)
    return out


def normalize(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("normalize_analytics")
    sites = site_map(root)
    payload["site_registry_count"] = len(sites)
    github: list[dict[str, Any]] = []
    for path in snapshot_files(root, "metrics/github/**/*.json"):
        data = safe_load(path) or {}
        for record in data.get("repositories", []):
            github.append({
                "date": data.get("date"), "repo_id": record.get("repo_id"),
                "views": record.get("views"), "unique_visitors": record.get("unique_visitors"),
                "clones": record.get("clones"), "unique_cloners": record.get("unique_cloners"),
                "stars": record.get("stars"), "forks": record.get("forks"),
                "pushed_at": record.get("pushed_at"),
                "sources": record.get("sources"), "status": record.get("status", data.get("status")),
                "notes": record.get("notes", []),
            })
    payload["github"] = dedupe(github, lambda r: (r["date"], r["repo_id"]))

    search: list[dict[str, Any]] = []
    for pattern, source in (("metrics/search/gsc/*.json", "gsc"),
                            ("metrics/search/bing/*.json", "bing")):
        for path in snapshot_files(root, pattern):
            data = safe_load(path) or {}
            for row in data.get("rows", []):
                search.append({
                    "source": source,
                    "period_end": data.get("period_end"),
                    "site_id": resolve_site(str(row.get("page", "")), sites),
                    **row,
                })
    payload["search"] = dedupe(search, lambda r: (
        r["source"], r.get("date"), r.get("page"), r.get("query")))

    geo: list[dict[str, Any]] = []
    for path in snapshot_files(root, "metrics/geo/bing/*.json"):
        data = safe_load(path) or {}
        for row in data.get("rows", []):
            page = str(row.get("cited_page", ""))
            geo.append({
                "source": "bing_geo",
                "period_end": data.get("period_end"),
                "site_id": resolve_site(page, sites),
                **row,
            })
        if not data.get("rows"):
            payload.setdefault("data_gaps", []).append(
                f"bing_geo {data.get('period_end')}: {data.get('status')}")
    payload["geo"] = dedupe(geo, lambda r: (
        r.get("date"), r.get("cited_page"), r.get("grounding_query")))

    payload["counts"] = {k: len(payload[k]) for k in ("github", "search", "geo")}
    attributed = payload["search"] + payload["geo"]
    payload["site_attribution"] = {
        "mapped": sum(1 for row in attributed if row.get("site_id") != "unknown"),
        "unknown": sum(1 for row in attributed if row.get("site_id") == "unknown"),
        "note": "one GSC/Bing property covers all paths; site_id is derived from the page URL",
    }
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    result = normalize(root)
    out = Path(args.out) if args.out else root / "processed" / "unified.json"
    print(safe_dump(out, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
