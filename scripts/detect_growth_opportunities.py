#!/usr/bin/env python3
"""Rule-based growth opportunity detection from normalized local data.

Usage: python3 scripts/detect_growth_opportunities.py [--data-root PATH] [--out PATH]

Every opportunity carries evidence, confidence and cost. Missing data becomes
an explicit `data_gap` item, never a guessed signal.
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


def add(items: list[dict[str, Any]], kind: str, evidence: str, action: str,
        confidence: str, cost: str, **extra: Any) -> None:
    items.append({
        "id": f"opp-{len(items) + 1:02d}", "kind": kind, "status": "ok",
        "evidence": evidence, "action": action, "confidence": confidence,
        "cost": cost, **extra,
    })


def detect(root: Path) -> dict[str, Any]:
    payload: dict[str, Any] = common_fields("detect_growth_opportunities")
    items: list[dict[str, Any]] = []
    traffic = safe_load(root / "processed" / "traffic-analysis.json") or {}
    audit = safe_load(root / "processed" / "analytics-audit.json") or {}
    repos = traffic.get("repos", [])
    registry = safe_load(root / "registry" / "repositories.json") or {}
    by_id = {r["repo_id"]: r for r in registry.get("repositories", [])}

    declining = []
    automation = []
    no_site = []
    for row in repos:
        rid = row["repo_id"]
        views, clones = row.get("views") or 0, row.get("clones") or 0
        delta = row.get("views_delta")
        if isinstance(delta, (int, float)) and delta <= -20:
            declining.append((rid, delta))
        if views >= 10 and clones >= views * 20:
            automation.append((rid, views, clones))
        meta = by_id.get(rid, {})
        if views >= 20 and not meta.get("pages_live_http_200"):
            no_site.append((rid, views))

    for rid, delta in sorted(declining, key=lambda x: x[1])[:3]:
        add(items, "declining_views", f"{rid}: Δviews={delta} over {traffic.get('window_start')}→{traffic.get('window_end')}",
            f"检查 {rid} 的近期内容更新与外部引流；不要把单日波动当作长期趋势",
            "low", "low", repo_id=rid)
    for rid, views, clones in sorted(automation, key=lambda x: x[2], reverse=True)[:3]:
        add(items, "automation_heavy_clones", f"{rid}: clones={clones} vs views={views}",
            f"核对 {rid} 的 clone 来源；不要把这些 clone 当作用户需求或安装转化",
            "high", "low", repo_id=rid)
    for rid, views in no_site[:3]:
        add(items, "traffic_without_site", f"{rid}: 14d views={views}, no live Pages",
            f"为 {rid} 增加一个最小落地页或演示页，并埋 page_view / open_demo 事件",
            "medium", "medium", repo_id=rid)

    gaps = audit.get("data_gaps", [])
    for gap in gaps:
        if "GSC" in gap:
            add(items, "data_gap_gsc", gap, "配置 GSC OAuth refresh token 后重跑 collect_gsc.py",
                "high", "low")
        if "Bing AI" in gap:
            add(items, "data_gap_geo", gap, "从 Bing Webmaster Tools 导出 AI Performance CSV 后用 ingest_search_export.py 导入",
                "high", "low")

    if not items:
        items.append({"id": "opp-01", "kind": "no_signal", "status": DATA_GAP,
                      "evidence": "no rule matched available data",
                      "action": "继续采集；不要猜测机会", "confidence": "high", "cost": "low"})

    payload["opportunities"] = items
    payload["guardrails"] = [
        "no fabricated traffic, stars or citations",
        "no external publishing without human approval",
        "one variable per experiment",
    ]
    payload["counts"] = {"signal": sum(1 for i in items if i["status"] == "ok"),
                         "data_gap": sum(1 for i in items if i["status"] != "ok")}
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
