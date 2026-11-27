#!/usr/bin/env python3
"""Rule-based growth opportunity detection from normalized local data.

Usage: python3 scripts/detect_growth_opportunities.py [--data-root PATH] [--out PATH]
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


def add(items: list[dict[str, Any]], **kwargs: Any) -> None:
    items.append({
        "id": f"opp-{len(items) + 1:02d}",
        "status": "ok",
        "confidence": kwargs.get("confidence", "low"),
        "cost": kwargs.get("cost", "low"),
        **kwargs,
    })


def detect(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("detect_growth_opportunities")
    items: list[dict[str, Any]] = []
    traffic = safe_load(root / "processed" / "traffic-analysis.json") or {}
    unified = safe_load(root / "processed" / "unified.json") or {}
    ranking = safe_load(root / "processed" / "project-ranking.json") or {}

    repos = traffic.get("repos", [])
    for row in repos:
        views = row.get("views")
        if isinstance(views, (int, float)) and views >= 10 and (row.get("clones") or 0) <= 5:
            add(items, kind="interest_not_adopted", repo_id=row["repo_id"],
                observation=f"views={views}, clones={row.get('clones')}",
                action="Add a clear demo/install CTA and track the conversion event",
                confidence="medium", cost="low")
        if row.get("views_delta") == DATA_GAP:
            add(items, kind="trend_unavailable", repo_id=row["repo_id"],
                observation="only one traffic snapshot",
                action="Keep daily collection; do not infer a trend", confidence="high", cost="low")

    search_rows = unified.get("search", [])
    gsc = [r for r in search_rows if r.get("source") == "gsc"]
    for row in gsc:
        if row.get("impressions", 0) >= 100 and row.get("clicks", 0) <= 2:
            add(items, kind="impressions_without_clicks", page=row.get("page"),
                query=row.get("query"),
                observation=f"impressions={row['impressions']}, clicks={row['clicks']}",
                action="Rewrite title/description for the top query", confidence="medium", cost="low")

    if not items:
        add(items, kind="no_signal", observation="no data supported an opportunity rule",
            action="Continue collection; do not guess", confidence="high", cost="low")
        items[0]["status"] = DATA_GAP

    payload["opportunities"] = items
    payload["guardrails"] = [
        "no fabricated traffic, stars or citations",
        "no external publishing without human approval",
        "one variable per experiment",
    ]
    payload["ranking_available"] = bool(ranking.get("projects"))
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    out = Path(args.out) if args.out else root / "processed" / "growth-opportunities.json"
    print(safe_dump(out, detect(root)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
