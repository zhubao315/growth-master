#!/usr/bin/env python3
"""Build a weekly growth report from local processed data only.

Usage: python3 scripts/build_weekly_report.py [--data-root PATH] [--week YYYY-WW] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, UNAVAILABLE, common_fields, data_root, safe_dump, safe_load,
)


def fmt(value: Any) -> str:
    return DATA_GAP if value is None or value == DATA_GAP else str(value)


def build(root: Path, week: str) -> str:
    audit = safe_load(root / "processed" / "analytics-audit.json") or {}
    traffic = safe_load(root / "processed" / "traffic-analysis.json") or {}
    ranking = safe_load(root / "processed" / "project-ranking.json") or {}
    opps = safe_load(root / "processed" / "growth-opportunities.json") or {}
    conversion = safe_load(root / "processed" / "conversion-analysis.json") or {}
    score_by_repo = {p["repo_id"]: p for p in (ranking.get("projects") or [])}
    lines = [
        f"# Weekly growth report — {week}",
        "",
        f"Generated: {datetime.now(timezone.utc).isoformat()}",
        "",
        "## Brand overview",
        f"- GitHub snapshot status: {fmt(traffic.get('status'))}",
        f"- Window: {fmt(traffic.get('window_start'))} → {fmt(traffic.get('window_end'))}",
        f"- Repositories with traffic data: {len(traffic.get('repos', []))}",
        f"- Website events: {fmt(conversion.get('status'))}",
        "",
        "## Project traffic ranking",
        "| Rank | Project | Views | Δ views | Clones | Score | Tier |",
        "|---:|---|---:|---:|---:|---:|---|",
    ]
    for i, row in enumerate((traffic.get("repos") or [])[:15], 1):
        scored = score_by_repo.get(row["repo_id"], {})
        lines.append(f"| {i} | {row['repo_id']} | {fmt(row.get('views'))} | "
                     f"{fmt(row.get('views_delta'))} | {fmt(row.get('clones'))} | "
                     f"{fmt(scored.get('score'))} | {scored.get('suggested_tier', '—')} |")
    lines += ["", "## Project score ranking", "| Rank | Project | Score | Coverage | Suggested tier | DATA_GAP dims |",
              "|---:|---|---:|---:|---|---|"]
    for i, row in enumerate((ranking.get("projects") or [])[:15], 1):
        lines.append(f"| {i} | {row['repo_id']} | {fmt(row.get('score'))} | {fmt(row.get('coverage'))} | "
                     f"{row.get('suggested_tier')} | {', '.join(row.get('data_gaps', []))[:80]} |")
    lines += ["", "## Top 3 opportunities"]
    for opp in (opps.get("opportunities") or [])[:3]:
        lines.append(f"- {opp.get('kind')}: {opp.get('evidence') or opp.get('observation')} → {opp.get('action')} "
                     f"(confidence: {opp.get('confidence')}, cost: {opp.get('cost')}, status: {opp.get('status')})")
    lines += ["", "## Evidence",
              "- GitHub traffic: `growth-data/metrics/github/YYYY/MM/DD.json` (UTC snapshots)",
              "- Website events: PostHog project 771113 (verify in Live Events before use)",
              "- Search: `growth-data/metrics/search/*` and `metrics/geo/*`",
              "", "## Unverified",
              f"- GSC credentials: {fmt(audit.get('search', {}).get('gsc', {}).get('status'))}",
              f"- Bing AI citations: {fmt(audit.get('search', {}).get('bing_geo', {}).get('status'))}",
              "- Browser event verification: NOT_RUN",
              "", "## Review gate",
              "- [ ] human review",
              "- [ ] external publish approved (default: no)",
              ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--week")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    week = args.week or f"{date.today().isocalendar().year}-W{date.today().isocalendar().week:02d}"
    text = build(root, week)
    out = Path(args.out) if args.out else root / "reports" / "weekly" / f"{week}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
