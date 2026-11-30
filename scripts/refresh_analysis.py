#!/usr/bin/env python3
"""Run the full analysis chain in order and write fresh processed artifacts.

Usage:
  python3 scripts/refresh_analysis.py [--data-root PATH] [--week YYYY-WW]

Steps: analytics_audit -> normalize -> traffic -> rank -> opportunities
       -> dashboard -> weekly report. No network calls; reads local snapshots.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent

CHAIN = (
    ("analytics_audit.py", "analytics-audit.json"),
    ("normalize_analytics.py", "unified.json"),
    ("analyze_traffic.py", "traffic-analysis.json"),
    ("rank_projects.py", "project-ranking.json"),
    ("detect_growth_opportunities.py", "growth-opportunities.json"),
    ("build_growth_dashboard_data.py", "dashboard-data.json"),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--week")
    args = parser.parse_args()
    root = Path(args.data_root).resolve() if args.data_root else HERE.parent.parent / "growth-data"

    processed = root / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    for script, filename in CHAIN:
        print(f"→ {script}", flush=True)
        result = subprocess.run(
            [sys.executable, str(HERE / script), "--data-root", str(root),
             "--out", str(processed / filename)],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print(result.stderr[-1500:], file=sys.stderr)
            return result.returncode

    week = args.week or f"{date.today().isocalendar().year}-W{date.today().isocalendar().week:02d}"
    print(f"→ build_weekly_report.py ({week})", flush=True)
    result = subprocess.run(
        [sys.executable, str(HERE / "build_weekly_report.py"), "--data-root", str(root),
         "--week", week],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        print(result.stderr[-1500:], file=sys.stderr)
        return result.returncode
    print("refresh OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
