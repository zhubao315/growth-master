#!/usr/bin/env python3
"""Shared helpers for growth-master analytics scripts. Stdlib only."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATA_GAP = "DATA_GAP"
UNAVAILABLE = "UNAVAILABLE"


def skill_root() -> Path:
    return Path(__file__).resolve().parent.parent


def data_root(explicit: str | None = None) -> Path:
    if explicit:
        return Path(explicit).resolve()
    env = os.environ.get("GROWTH_DATA_DIR")
    if env:
        return Path(env).resolve()
    return skill_root().parent / "growth-data"


def safe_load(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def safe_dump(path: Path, payload: Any) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                   encoding="utf-8")
    tmp.replace(path)
    return path


def snapshot_files(root: Path, pattern: str) -> list[Path]:
    return sorted(root.glob(pattern))


def latest(root: Path, pattern: str) -> Path | None:
    files = snapshot_files(root, pattern)
    return files[-1] if files else None


def common_fields(source: str) -> dict[str, Any]:
    return {
        "source": source,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "timezone": "UTC",
        "data_version": "1.0",
    }


def count_text(path: Path, needle: str) -> int:
    try:
        return path.read_text(encoding="utf-8").count(needle)
    except OSError:
        return 0


def status_of(record: Any) -> str:
    if not isinstance(record, dict):
        return UNAVAILABLE
    return str(record.get("status", UNAVAILABLE))
