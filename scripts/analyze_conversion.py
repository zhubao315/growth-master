#!/usr/bin/env python3
"""Compute a conversion funnel from an event CSV or normalized event JSON.

Usage:
  python3 scripts/analyze_conversion.py [--events-csv PATH] [--data-root PATH] [--out PATH]

No input means DATA_GAP — never a fabricated 0% funnel.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, common_fields, data_root, safe_dump, safe_load,
)

FORBIDDEN = {"health_metrics", "gps_trace", "assessment_answers", "assessment_result",
             "email", "phone", "password", "token", "authorization"}
STAGES = ("page_view", "view_project", "click_docs", "open_demo",
          "copy_install_command", "download_asset", "submit_feedback")


def load_events(csv_path: Path | None, root: Path) -> list[dict[str, Any]]:
    if csv_path:
        with open(csv_path, newline="", encoding="utf-8-sig") as handle:
            return [dict(row) for row in csv.DictReader(handle)]
    normalized = safe_load(root / "processed" / "events.json")
    if isinstance(normalized, list):
        return normalized
    return []


def analyze(events: list[dict[str, Any]]) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("analyze_conversion")
    clean = []
    dropped = 0
    for event in events:
        if FORBIDDEN.intersection(event.keys()):
            dropped += 1
            continue
        clean.append(event)
    payload["forbidden_properties_dropped"] = dropped
    if not clean:
        payload["status"] = DATA_GAP
        payload["reason"] = "no events supplied"
        payload["sites"] = []
        return payload

    by_site: dict[str, dict[str, int]] = {}
    for event in clean:
        site = str(event.get("site_id") or "unknown")
        name = str(event.get("event") or "")
        by_site.setdefault(site, {}).setdefault(name, 0)
        by_site[site][name] += 1
    sites = []
    for site, counts in by_site.items():
        base = counts.get("page_view", 0)
        stages = []
        previous = None
        for name in STAGES:
            count = counts.get(name)
            stages.append({
                "event": name, "count": count,
                "step_rate": round(count / previous, 4) if count is not None and previous else DATA_GAP,
                "overall_rate": round(count / base, 4) if count is not None and base else DATA_GAP,
                "status": "ok" if count is not None else DATA_GAP,
            })
            if count is not None:
                previous = count
        sites.append({"site_id": site, "page_views": base, "stages": stages})
    payload["status"] = "ok"
    payload["sites"] = sites
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events-csv", type=Path)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    result = analyze(load_events(args.events_csv, root))
    out = Path(args.out) if args.out else root / "processed" / "conversion-analysis.json"
    print(safe_dump(out, result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
