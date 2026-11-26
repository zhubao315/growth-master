#!/usr/bin/env python3
"""Collect verifiable facts from a local repository. Stdlib only.

Usage:
  python3 scripts/collect_facts.py --repo /path/to/repo --out facts.json
  GITHUB_TOKEN=... python3 scripts/collect_facts.py --repo . --api owner/repo
"""
import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def run_git(repo: Path, *args: str) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True, stderr=subprocess.DEVNULL).strip()
    except Exception:
        return ""


def collect(repo: Path, api_repo: str | None) -> dict:
    facts: dict = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "repo_path": str(repo),
        "evidence": [],
    }

    readme = repo / "README.md"
    facts["readme_exists"] = readme.exists()
    if readme.exists():
        text = readme.read_text(encoding="utf-8", errors="replace")
        facts["readme_first_heading"] = next((m.group(1) for m in re.finditer(r"^#\s+(.+)$", text, re.M)), "")
        facts["evidence"].append({"claim": "README exists", "source": "README.md"})

    license_file = repo / "LICENSE"
    facts["license"] = license_file.read_text(encoding="utf-8", errors="replace").splitlines()[0] if license_file.exists() else "UNKNOWN"

    version = ""
    for candidate in [repo / "pyproject.toml", repo / "package.json"]:
        if candidate.exists():
            text = candidate.read_text(encoding="utf-8", errors="replace")
            m = re.search(r'"version"\s*:\s*"([^"]+)"', text) or re.search(r'^version\s*=\s*"([^"]+)"', text, re.M)
            if m:
                version = m.group(1)
                break
    facts["package_version"] = version or "UNVERIFIED"

    tags = run_git(repo, "tag", "--sort=-version:refname").splitlines()
    facts["git_tags"] = tags[:10]

    tests = 0
    for path in (repo / "tests").rglob("test_*.py") if (repo / "tests").exists() else []:
        tests += len(re.findall(r"^\s*def test_", path.read_text(encoding="utf-8", errors="replace"), re.M))
    facts["test_functions"] = tests
    facts["test_count_note"] = "static count; run pytest to verify passing count"

    facts["last_commit"] = run_git(repo, "log", "-1", "--format=%H %ad %s", "--date=short")

    if api_repo and __import__("os").environ.get("GITHUB_TOKEN"):
        import urllib.request

        req = urllib.request.Request(
            f"https://api.github.com/repos/{api_repo}",
            headers={"Authorization": f"Bearer {__import__('os').environ['GITHUB_TOKEN']}", "Accept": "application/vnd.github+json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.load(resp)
            facts["github"] = {
                "description": data.get("description"),
                "topics": data.get("topics"),
                "stars": data.get("stargazers_count"),
                "forks": data.get("forks_count"),
                "license": (data.get("license") or {}).get("spdx_id"),
                "homepage": data.get("homepage"),
                "pushed_at": data.get("pushed_at"),
            }
            facts["evidence"].append({"claim": "GitHub metadata", "source": f"api.github.com/repos/{api_repo}", "date": datetime.now(timezone.utc).date().isoformat()})
        except Exception as exc:
            facts["github_error"] = str(exc)
    else:
        facts["github"] = "UNAVAILABLE — set GITHUB_TOKEN and --api to collect"

    return facts


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--api", help="owner/repo; requires GITHUB_TOKEN")
    parser.add_argument("--out")
    args = parser.parse_args()
    result = collect(Path(args.repo).resolve(), args.api)
    payload = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(payload, encoding="utf-8")
        print(f"[facts] wrote {args.out}")
    else:
        print(payload)


if __name__ == "__main__":
    main()
