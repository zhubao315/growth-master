import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def run(script: str, *args: str):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
    )


def test_package_structure():
    assert (ROOT / "SKILL.md").exists()
    assert (ROOT / "uskill.yaml").exists()
    assert (ROOT / "README.md").exists()
    for name in ["references", "templates", "scripts", "assets", "tests", "evals"]:
        assert (ROOT / name).is_dir(), name
    assert len(list((ROOT / "references").glob("*.md"))) >= 9
    assert len(list((ROOT / "templates").glob("*.md"))) >= 8
    assert len(list((ROOT / "scripts").glob("*.py"))) >= 4


def test_skill_frontmatter_and_modes():
    text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---")
    assert "name: growth-master" in text
    for mode in [
        "audit", "project-seo", "project-geo", "keyword-research", "content-create",
        "release-marketing", "distribution", "monitor", "monthly-report", "content-refresh",
    ]:
        assert mode in text, mode
    assert "Do NOT use" in text


def test_eval_dataset():
    data = json.loads((ROOT / "evals" / "dataset.json").read_text(encoding="utf-8"))
    assert data["version"] == "2.0.0"
    assert len(data["cases"]) >= 14
    assert any(c["should_trigger"] is False for c in data["cases"])


def test_validate_output_accepts_valid_deliverable(tmp_path):
    good = tmp_path / "good.md"
    good.write_text(
        "# Plan\n\nContent here.\n\n## Evidence\n- claim: README.md, 2026-11-26\n\n"
        "## Unverified\n- volume: UNVERIFIED — needs GSC\n\n"
        "## Review gate\n- [ ] human review\n- [ ] external publish approved (default: no)\n",
        encoding="utf-8",
    )
    result = run("validate_output.py", str(good))
    assert result.returncode == 0, result.stdout + result.stderr


def test_validate_output_rejects_missing_sections(tmp_path):
    bad = tmp_path / "bad.md"
    bad.write_text("# Plan\n\nNo sections at all.", encoding="utf-8")
    result = run("validate_output.py", str(bad))
    assert result.returncode == 1
    assert "missing section" in result.stdout


def test_check_freshness_flags_old_dates(tmp_path):
    old = tmp_path / "old.ts"
    old.write_text("lastVerified: '2020-01-01',\n", encoding="utf-8")
    result = run("check_freshness.py", "--path", str(old), "--days", "180", "--strict")
    assert result.returncode == 1
    assert "2020-01-01" in result.stdout


def test_check_freshness_accepts_recent_dates(tmp_path):
    fresh = tmp_path / "fresh.ts"
    fresh.write_text("lastVerified: '2026-11-26',\n", encoding="utf-8")
    result = run("check_freshness.py", "--path", str(fresh), "--days", "180", "--strict")
    assert result.returncode == 0


def test_collect_facts_local_only(tmp_path):
    repo = tmp_path / "demo"
    (repo / "tests").mkdir(parents=True)
    (repo / "README.md").write_text("# Demo\n\nA demo project.\n", encoding="utf-8")
    (repo / "tests" / "test_demo.py").write_text(
        "def test_one(): pass\ndef test_two(): pass\n", encoding="utf-8"
    )
    out = tmp_path / "facts.json"
    result = run("collect_facts.py", "--repo", str(repo), "--out", str(out))
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["readme_first_heading"] == "Demo"
    assert data["test_functions"] == 2
    assert data["github"] == "UNAVAILABLE — set GITHUB_TOKEN and --api to collect"


def test_build_index(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "a.md").write_text("# Alpha\n\n## Evidence\n- x: y\n", encoding="utf-8")
    out = tmp_path / "index.json"
    result = run("build_index.py", "--root", str(docs), "--out", str(out))
    assert result.returncode == 0, result.stderr
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["count"] == 1
    assert data["entries"][0]["title"] == "Alpha"
    assert data["entries"][0]["has_evidence"] is True
