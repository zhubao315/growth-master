#!/usr/bin/env python3
"""Flag stale verification dates in Markdown/TS sources. Stdlib only.

Usage:
  python3 scripts/check_freshness.py --path /oc/site/src/data/projects.ts --days 180
  python3 scripts/check_freshness.py --path docs --days 180 --strict
"""
import argparse
import re
import sys
from datetime import date, datetime
from pathlib import Path

PATTERNS = [
    re.compile(r"lastVerified:\s*'(\d{4}-\d\d-\d\d)'"),
    re.compile(r"last_verified['\"]?\s*[:=]\s*['\"]?(\d{4}-\d\d-\d\d)"),
    re.compile(r"(?:核验|verified)[^0-9]{0,12}(\d{4}-\d\d-\d\d)", re.I),
]


def find_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(p for p in path.rglob("*") if p.suffix in {".md", ".ts", ".json", ".astro"})


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", required=True)
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--strict", action="store_true", help="exit 1 when stale dates are found")
    args = parser.parse_args()

    today = date.today()
    stale: list[str] = []
    files = find_files(Path(args.path))
    for file in files:
        text = file.read_text(encoding="utf-8", errors="replace")
        for pattern in PATTERNS:
            for m in pattern.finditer(text):
                try:
                    d = datetime.strptime(m.group(1), "%Y-%m-%d").date()
                except ValueError:
                    continue
                age = (today - d).days
                if age > args.days:
                    stale.append(f"{file}: {m.group(1)} ({age} days old)")

    print(f"[freshness] scanned {len(files)} files; stale entries: {len(stale)}")
    for item in stale[:40]:
        print(f"  - {item}")
    return 1 if (stale and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
