# growth-master · ZHUBAO Growth Intelligence OS

An executable, verifiable growth-operations Skill for the ZHUBAO personal brand and open-source project matrix. Built on the uSkill two-layer convention (open-standard `SKILL.md` + enhanced `uskill.yaml`). Version 2.0 keeps all 1.0 behaviour and adds a data-driven analytics loop.

## Modes

Original (unchanged): `audit` · `project-seo` · `project-geo` · `keyword-research` · `content-create` · `release-marketing` · `distribution` · `monitor` · `monthly-report` · `content-refresh`

Added in 2.0: `analytics-audit` · `analytics-setup` · `traffic-analysis` · `attribution-analysis` · `project-ranking` · `conversion-analysis` · `seo-monitor` · `geo-monitor` · `weekly-growth` · `growth-opportunity` · `experiment-review`

`monthly-report` is upgraded to consume processed analytics data; its output path and review contract are unchanged.

## Structure

```
growth-master/
├── SKILL.md              # open-standard entry point (v2.0.0)
├── uskill.yaml           # enhanced contract: 21 modes, approval gate, permissions
├── references/           # 20 guidance files (9 original + 11 analytics)
├── templates/            # 15 deliverable templates (8 original + 7 analytics)
├── scripts/              # 17 stdlib-only scripts (4 original + 11 analytics + helpers)
├── assets/               # visual specs and OG template
├── evals/dataset.json    # 14 trigger / scenario cases
└── tests/                # structural, script and analytics tests
```

## Analytics data source

The Skill does not store credentials or raw traffic. Scripts read from the private sibling repo `growth-data` by default:

```
GROWTH_DATA_DIR=/path/to/growth-data python3 scripts/analytics_audit.py
```

If the data repo is missing, every script reports `DATA_GAP` / `UNAVAILABLE` rather than inventing numbers. Run `scripts/analyze_traffic.py` → `rank_projects.py` → `detect_growth_opportunities.py` → `build_weekly_report.py` in that order.

## Run the checks

```
python3 -m pytest -q
python3 scripts/validate_output.py docs/growth/01-full-audit.md
python3 scripts/check_freshness.py --path ../site/src/data/projects.ts --days 180
python3 scripts/analytics_audit.py
python3 scripts/check_site_coverage.py --offline   # omit --offline to probe live URLs
python3 scripts/refresh_analysis.py --data-root /path/to/growth-data   # full chain
```

## Design rules

- Facts must carry a source and date; unverified items are labelled `UNVERIFIED` / `DATA_GAP`.
- No fabricated search volumes, citations, stars, reviews or endorsements.
- GitHub Clones include automation; never treat them as visitors or add them to views.
- Stars are not users; 68 public repos have 2 stars as of 2026-11-27.
- No health metrics, movement traces, assessment answers/results, personal stories, email or phone to third-party analytics.
- Writes local Markdown only; external publishing always requires explicit human approval.
- Original / Modified / Upstream Research are never conflated.
- OAI-SearchBot (search discovery) and GPTBot (training) policies stay separate.

Status: published Skill package, version 2.0.0 (`github.com/zhubao315/growth-master`). Raw data lives in the private `zhubao315/growth-data` repository; website events live in PostHog project `ZHUBAO-PORTFOLIO`.
