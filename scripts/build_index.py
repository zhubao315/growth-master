#!/usr/bin/env python3
"""Build a local Markdown index for content/keyword operations. Stdlib only.

Usage: python3 scripts/build_index.py --root docs/growth --out docs/growth/index.json
"""
import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    entries = []
    root = Path(args.root)
    for path in sorted(root.rglob("*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        h1 = next((m.group(1).strip() for m in re.finditer(r"^#\s+(.+)$", text, re.M)), path.stem)
        entry = {
            "path": str(path),
            "title": h1,
            "has_evidence": "## Evidence" in text,
            "has_unverified": "## Unverified" in text,
            "has_review_gate": "## Review gate" in text,
            "keywords": re.findall(r"\*\*(.+?)\*\*", text)[:10],
        }
        entries.append(entry)

    out = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "count": len(entries),
        "entries": entries,
    }
    Path(args.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[index] wrote {args.out} ({len(entries)} documents)")


if __name__ == "__main__":
    main()
