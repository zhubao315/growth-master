import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True, text=True,
    )


def snapshot(root, date, views, clones, stars=0, pushed="2026-11-20T00:00:00Z"):
    path = root / "metrics" / "github" / date[:4] / date[5:7] / f"{date}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({
        "date": date, "repo_count": 1, "status": "ok",
        "repositories": [{
            "repo_id": "zhubao315/demo", "views": views, "unique_visitors": max(1, views // 2),
            "clones": clones, "unique_cloners": 1, "stars": stars, "forks": 0,
            "pushed_at": pushed,
            "sources": {"traffic/views": "ok", "traffic/clones": "ok"},
            "notes": [],
        }],
    }), encoding="utf-8")


def fixture(tmp_path):
    root = tmp_path / "growth-data"
    (root / "registry").mkdir(parents=True)
    (root / "registry" / "repositories.json").write_text(json.dumps({
        "repositories": [{"repo_id": "zhubao315/demo", "growth_tier": "B",
                          "pushed_at": "2026-11-20T00:00:00Z"}],
    }), encoding="utf-8")
    snapshot(root, "2026-11-26", 10, 100)
    snapshot(root, "2026-11-27", 20, 200, stars=2)
    return root


def test_analytics_audit_reports_data_gaps(tmp_path):
    result = run("analytics_audit.py", "--data-root", str(tmp_path / "empty"),
                 "--out", str(tmp_path / "audit.json"))
    assert result.returncode == 0, result.stderr
    data = json.loads((tmp_path / "audit.json").read_text())
    assert data["github_snapshot"]["status"] == "UNAVAILABLE"
    assert any("GSC" in gap for gap in data["data_gaps"])


def test_normalize_deduplicates_by_source_date_entity(tmp_path):
    root = fixture(tmp_path)
    result = run("normalize_analytics.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "unified.json").read_text())
    assert data["counts"] == {"github": 2, "search": 0, "geo": 0}


def test_search_rows_get_site_id_from_one_property(tmp_path):
    root = fixture(tmp_path)
    (root / "registry" / "websites.yaml").write_text(
        "sites:\n"
        "  - site_id: home\n"
        "    url: https://zhubao315.github.io/\n"
        "  - site_id: uRead\n"
        "    url: https://zhubao315.github.io/uRead/\n"
        "  - site_id: uSkill\n"
        "    url: https://zhubao315.github.io/uSkill/\n",
        encoding="utf-8",
    )
    search_dir = root / "metrics" / "search" / "gsc"
    search_dir.mkdir(parents=True)
    (search_dir / "2026-11-27.json").write_text(json.dumps({
        "status": "ok", "period_end": "2026-11-27", "rows": [
            {"date": "2026-11-27", "page": "https://zhubao315.github.io/uRead/books/",
             "query": "reading", "impressions": 10, "clicks": 1, "ctr": 0.1,
             "average_position": 5.0},
            {"date": "2026-11-27", "page": "https://zhubao315.github.io/about/",
             "query": "zhubao", "impressions": 4, "clicks": 0, "ctr": 0.0,
             "average_position": 9.0},
        ],
    }), encoding="utf-8")
    result = run("normalize_analytics.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "unified.json").read_text())
    sites = {row["site_id"] for row in data["search"]}
    assert sites == {"uRead", "home"}
    assert data["site_attribution"]["mapped"] == 2


def test_analyze_traffic_computes_delta(tmp_path):
    root = fixture(tmp_path)
    result = run("analyze_traffic.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "traffic-analysis.json").read_text())
    row = data["repos"][0]
    assert row["views"] == 20
    assert row["views_delta"] == 10
    assert "automation" in data["note"]


def test_rank_projects_never_invents_missing_dimensions(tmp_path):
    root = fixture(tmp_path)
    (root / "registry" / "websites.yaml").write_text(
        "sites:\n"
        "  - site_id: demo\n"
        "    repo: zhubao315/demo\n"
        "    url: https://zhubao315.github.io/demo/\n"
        "    http_status: 200\n"
        '    analytics_current: "PostHog live"\n',
        encoding="utf-8",
    )
    run("analyze_traffic.py", "--data-root", str(root))
    result = run("rank_projects.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "project-ranking.json").read_text())
    item = data["projects"][0]
    assert item["scores"]["key_conversion"] is None
    assert "key_conversion" in item["data_gaps"]
    assert item["scores"]["content_quality"] == 10.0
    assert item["coverage"] == 0.52


def test_detect_opportunities_rule(tmp_path):
    root = fixture(tmp_path)
    processed = root / "processed"
    processed.mkdir(exist_ok=True)
    (processed / "traffic-analysis.json").write_text(json.dumps({"repos": [
        {"repo_id": "zhubao315/demo", "views": 20, "clones": 2, "views_delta": 10},
    ]}), encoding="utf-8")
    result = run("detect_growth_opportunities.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((processed / "growth-opportunities.json").read_text())
    kinds = [o["kind"] for o in data["opportunities"]]
    assert "traffic_without_site" in kinds


def test_conversion_no_input_is_data_gap_and_csv_filters_pii(tmp_path):
    root = fixture(tmp_path)
    result = run("analyze_conversion.py", "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "conversion-analysis.json").read_text())
    assert data["status"] == "DATA_GAP"

    csv_path = tmp_path / "events.csv"
    csv_path.write_text("event,site_id\npage_view,uSkill\nopen_demo,uSkill\n", encoding="utf-8")
    result = run("analyze_conversion.py", "--events-csv", str(csv_path), "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "conversion-analysis.json").read_text())
    assert data["status"] == "ok"
    assert data["forbidden_properties_dropped"] == 0
    assert data["sites"][0]["page_views"] == 1

    bad_csv = tmp_path / "bad-events.csv"
    bad_csv.write_text("event,site_id,email\npage_view,uSkill,a@b.c\n", encoding="utf-8")
    result = run("analyze_conversion.py", "--events-csv", str(bad_csv), "--data-root", str(root))
    assert result.returncode == 0, result.stderr
    data = json.loads((root / "processed" / "conversion-analysis.json").read_text())
    assert data["forbidden_properties_dropped"] == 1
    assert data["status"] == "DATA_GAP"


def test_sync_sdk_detects_and_fixes_drift(tmp_path):
    sys.path.insert(0, str(SCRIPTS))
    import sync_sdk
    root = tmp_path / "growth-data"
    (root / "sdk").mkdir(parents=True)
    (root / "registry").mkdir()
    canonical = root / "sdk" / "zhubao-analytics.js"
    canonical.write_text("new sdk\n", encoding="utf-8")
    (root / "registry" / "websites.yaml").write_text("sites: []\n", encoding="utf-8")
    workspace = tmp_path / "ws"
    dest = workspace / sync_sdk.DESTINATIONS[0]
    dest.parent.mkdir(parents=True)
    dest.write_text("old sdk\n", encoding="utf-8")
    mirror = workspace / sync_sdk.REGISTRY_MIRROR
    mirror.parent.mkdir(parents=True)
    mirror.write_text("sites: []\n", encoding="utf-8")

    common = ["--data-root", str(root), "--workspace", str(workspace)]
    assert run("sync_sdk.py", *common, "--check").returncode == 1
    assert run("sync_sdk.py", *common, "--apply").returncode == 0
    assert dest.read_text() == "new sdk\n"
    assert run("sync_sdk.py", *common, "--check").returncode == 0


def test_site_coverage_extracts_script_url():
    sys.path.insert(0, str(SCRIPTS))
    import check_site_coverage as coverage
    html = '<script src="/uRead/js/zhubao-analytics.js" async></script>'
    assert coverage.script_url(html, 'https://zhubao315.github.io/uRead/') == \
        'https://zhubao315.github.io/uRead/js/zhubao-analytics.js'


def test_site_coverage_offline_reads_registry(tmp_path):
    root = fixture(tmp_path)
    (root / "registry" / "websites.yaml").write_text(
        "sites:\n"
        "  - site_id: home\n"
        "    url: https://zhubao315.github.io/\n"
        "    analytics_current: \"PostHog live\"\n"
        "  - site_id: uRead\n"
        "    url: https://zhubao315.github.io/uRead/\n"
        "    analytics_current: none\n",
        encoding="utf-8",
    )
    result = run("check_site_coverage.py", "--data-root", str(root), "--offline",
                 "--out", str(tmp_path / "coverage.json"))
    assert result.returncode == 0, result.stderr
    data = json.loads((tmp_path / "coverage.json").read_text())
    assert data["summary"]["registered"] == 2
    assert data["summary"]["declared_integrated"] == 1


def test_refresh_analysis_runs_full_chain(tmp_path):
    root = fixture(tmp_path)
    (root / "registry" / "websites.yaml").write_text(
        "sites:\n  - site_id: demo\n    repo: zhubao315/demo\n"
        "    url: https://zhubao315.github.io/demo/\n    http_status: 200\n"
        '    analytics_current: "PostHog live"\n',
        encoding="utf-8",
    )
    result = run("refresh_analysis.py", "--data-root", str(root), "--week", "2026-W48")
    assert result.returncode == 0, result.stderr
    for name in ("analytics-audit", "unified", "traffic-analysis", "project-ranking",
                 "growth-opportunities", "dashboard-data"):
        assert (root / "processed" / f"{name}.json").exists()
    assert (root / "reports" / "weekly" / "2026-W48.md").exists()


def test_weekly_report_has_review_gate(tmp_path):
    root = fixture(tmp_path)
    for script in ("analytics_audit.py", "analyze_traffic.py", "rank_projects.py",
                   "detect_growth_opportunities.py"):
        assert run(script, "--data-root", str(root)).returncode == 0, script
    result = run("build_weekly_report.py", "--data-root", str(root),
                 "--week", "2026-W48", "--out", str(tmp_path / "week.md"))
    assert result.returncode == 0, result.stderr
    text = (tmp_path / "week.md").read_text()
    for heading in ("## Evidence", "## Unverified", "## Review gate"):
        assert heading in text
