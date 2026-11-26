#!/usr/bin/env python3
"""Validate a growth deliverable's evidence and review-gate contract. Stdlib only.

Usage: python3 scripts/validate_output.py docs/growth/plan.md [more.md ...]
Exit 1 when required sections are missing or forbidden claims are unconditional.
"""
import argparse
import re
import sys
from pathlib import Path

REQUIRED = ["## Evidence", "## Unverified", "## Review gate"]
RISKY = [
    (r"\b100%\s*(accurate|guaranteed|correct)\b", "unconditional accuracy claim"),
    (r"\branked\s*#?\s*1\b", "ranking claim"),
    (r"\b\d[\d,]*\s*(users|downloads|stars)\b", "numeric social proof"),
    (r"\bguaranteed\b", "guarantee"),
]


def validate(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    problems: list[str] = []
    for heading in REQUIRED:
        if heading not in text:
            problems.append(f"missing section: {heading}")

    evidence = text.split("## Evidence", 1)[-1].split("## ", 1)[0] if "## Evidence" in text else ""
    bullets = [line for line in evidence.splitlines() if line.strip().startswith("- ") and len(line.strip()) > 3]
    if len(bullets) < 1:
        problems.append("Evidence section has no bullet with a claim and source")

    unverified = text.split("## Unverified", 1)[-1].split("## ", 1)[0] if "## Unverified" in text else ""
    if not re.search(r"UNVERIFIED", unverified):
        problems.append("Unverified section does not label any item UNVERIFIED")

    gate = text.split("## Review gate", 1)[-1] if "## Review gate" in text else ""
    if gate.count("- [ ]") < 2:
        problems.append("Review gate must contain two unchecked items")

    for pattern, label in RISKY:
        for m in re.finditer(pattern, text, re.I):
            # Allow when the same line is inside Unverified section.
            if m.group(0).lower() in unverified.lower():
                continue
            problems.append(f"forbidden or unverified claim ({label}): {m.group(0)!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    failed = False
    for raw in args.files:
        path = Path(raw)
        if not path.exists():
            print(f"[validate] MISSING: {raw}")
            failed = True
            continue
        issues = validate(path)
        if issues:
            failed = True
            print(f"[validate] FAIL: {raw}")
            for issue in issues:
                print(f"  - {issue}")
        else:
            print(f"[validate] OK: {raw}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
