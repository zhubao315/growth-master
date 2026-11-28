#!/usr/bin/env python3
"""Rank projects from available data only; missing dimensions stay DATA_GAP.

Usage: python3 scripts/rank_projects.py [--data-root PATH] [--out PATH]
"""
from __future__ import annotations

import argparse
import math
import sys
from datetime import date, datetime
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics_lib import (  # noqa: E402
    DATA_GAP, common_fields, data_root, safe_dump, safe_load,
)

WEIGHTS = {
    "effective_visits": 0.12, "visit_growth": 0.10, "github_activity": 0.08,
    "search_exposure_growth": 0.10, "product_feature_use": 0.15,
    "key_conversion": 0.15, "return_visits": 0.08, "content_quality": 0.08,
    "update_activity": 0.07, "strategic_importance": 0.07,
}
STRATEGIC = {"A": 9.0, "B": 6.0, "C": 3.0}


def scale(value: Any, ceiling: float) -> float | None:
    if not isinstance(value, (int, float)) or ceiling <= 0:
        return None
    return min(10.0, max(0.0, round(float(value) / ceiling * 10, 2)))


def recency(pushed_at: Any, today: date) -> float | None:
    if not isinstance(pushed_at, str):
        return None
    try:
        pushed = datetime.fromisoformat(pushed_at.replace("Z", "+00:00")).date()
    except ValueError:
        return None
    days = (today - pushed).days
    if days < 0:
        return None
    return round(max(0.0, 10.0 - days / 30), 2)


def site_quality_scores(root: Path) -> dict[str, float]:
    """Observable website signal: live Pages + unified SDK. No content guess."""
    path = root / "registry" / "websites.yaml"
    if not path.exists():
        return {}
    scores: dict[str, float] = {}
    current: dict[str, str] = {}

    def commit() -> None:
        repo = current.get("repo", "")
        if not repo:
            return
        if current.get("http_status") == "200":
            scores[repo] = 10.0 if "PostHog" in current.get("analytics_current", "") else 6.0
        else:
            scores[repo] = 0.0

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("  - site_id:"):
            commit()
            current = {}
        elif line.startswith("    repo:"):
            current["repo"] = line.split(":", 1)[1].strip()
        elif line.startswith("    http_status:"):
            current["http_status"] = line.split(":", 1)[1].strip()
        elif line.startswith("    analytics_current:"):
            current["analytics_current"] = line.split(":", 1)[1].strip()
    commit()
    return scores


def rank(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("rank_projects")
    registry = safe_load(root / "registry" / "repositories.json") or {}
    repos = registry.get("repositories", [])
    traffic = safe_load(root / "processed" / "traffic-analysis.json") or {}
    by_id = {r["repo_id"]: r for r in traffic.get("repos", [])}
    site_scores = site_quality_scores(root)
    today = datetime.now().date()
    max_views = max((r.get("views") or 0 for r in by_id.values()), default=0) or 1

    items = []
    for repo in repos:
        rid = repo["repo_id"]
        t = by_id.get(rid, {})
        visits = scale(t.get("views"), max_views)
        growth = scale(t.get("views_delta"), max(1, max_views / 4)) if t.get("views_delta") != DATA_GAP else None
        activity = scale(t.get("views"), max_views)
        updated = recency(t.get("pushed_at") or repo.get("pushed_at"), today)
        strategic = STRATEGIC.get(repo.get("growth_tier", "C"))
        scores = {
            "effective_visits": visits,
            "visit_growth": growth,
            "github_activity": activity,
            "search_exposure_growth": None,
            "product_feature_use": None,
            "key_conversion": None,
            "return_visits": None,
            "content_quality": site_scores.get(rid),
            "update_activity": updated,
            "strategic_importance": strategic,
        }
        gaps = [name for name, value in scores.items() if value is None]
        available = {k: v for k, v in scores.items() if v is not None}
        weight_sum = sum(WEIGHTS[k] for k in available)
        total = round(sum(v * WEIGHTS[k] for k, v in available.items()) / weight_sum, 2) if weight_sum else None
        coverage = round(weight_sum, 2)
        if total is None or coverage < 0.30:
            tier = "C (DATA_GAP)"
        elif total >= 7:
            tier = "A"
        elif total >= 4:
            tier = "B"
        else:
            tier = "C"
        items.append({
            "repo_id": rid, "growth_tier_audit": repo.get("growth_tier"),
            "scores": scores, "data_gaps": gaps, "coverage": coverage,
            "score": total, "suggested_tier": tier,
            "note": "weights: " + ", ".join(f"{k}={v}" for k, v in WEIGHTS.items()),
        })
    items.sort(key=lambda x: (x["score"] is None, -(x["score"] or 0)))
    payload["weights"] = WEIGHTS
    payload["dimension_sources"] = {
        "effective_visits": "github_repo_views_proxy — NOT website unique visitors",
        "visit_growth": "github snapshot delta (DATA_GAP with one snapshot)",
        "github_activity": "github views + metadata",
        "update_activity": "pushed_at recency",
        "strategic_importance": "existing asset audit tier (manual)",
        "content_quality": "website registry: live Pages + unified SDK (observable, not content quality judgement)",
    }
    payload["coverage_note"] = "score is a weighted mean over available dimensions only"
    payload["caveat"] = "PostHog-based dimensions (usage, conversion, return visits) are DATA_GAP until events are verified"
    payload["projects"] = items
    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-root")
    parser.add_argument("--out")
    args = parser.parse_args()
    root = data_root(args.data_root)
    out = Path(args.out) if args.out else root / "processed" / "project-ranking.json"
    print(safe_dump(out, rank(root)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
