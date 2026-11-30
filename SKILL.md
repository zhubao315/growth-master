---
name: growth-master
description: ZHUBAO Growth Intelligence OS — audit facts and analytics, plan SEO/GEO, collect and normalize traffic data, rank projects, detect conversion and growth opportunities, run weekly/monthly growth reviews, and create evidence-backed content for zhubao315's personal brand and open-source project matrix. Use for growth/analytics/SEO/GEO/content/release operations. Do NOT use for writing product code, publishing externally without approval, or fabricating metrics.
license: MIT
metadata:
  version: 2.0.0
  owner: ZHUBAO
---

# Growth Master

## When to use

- Auditing a repository or the whole `zhubao315` project matrix.
- Planning SEO / GEO for one project or the personal brand homepage.
- Researching keywords and AI-search questions with evidence boundaries.
- Writing an original technical article grounded in real code and test results.
- Turning a real Release into a promotion pack.
- Adapting content for GitHub / 知乎 / 掘金 / V2EX / B站 / Dev.to / Hacker News.
- Running a monthly SEO / GEO review.

**Do NOT use for**: writing product code, auto-publishing to external platforms, inventing search volumes, user counts, testimonials, AI citations, or claiming tests that were not run.

## Operating modes

| Mode | Command form | Deliverable |
|---|---|---|
| `audit` | `/audit [repo or all]` | 4 audit docs under `docs/growth/` |
| `project-seo` | `/project-seo <repo>` | Positioning report + keyword map + page plan |
| `project-geo` | `/project-geo <repo>` | 20+ question map + entity/FAQ plan |
| `keyword-research` | `/keywords <topic>` | Candidate intent map; volumes left empty until verified |
| `content-create` | `/content <repo> <topic>` | Original article with evidence and CTA |
| `release-marketing` | `/release <repo> <from> <to>` | Release pack A–O |
| `distribution` | `/distribute <artifact> <channel>` | Channel-adapted version, never blind copy |
| `monitor` | `/monitor` | Measurement checklist and UTM/event conventions |
| `monthly-report` | `/report <YYYY-MM>` | `docs/growth/monthly-reports/YYYY-MM.md` |
| `content-refresh` | `/refresh <path>` | Refresh plan with freshness and evidence checks |
| `analytics-audit` | `/analytics-audit` | Coverage and DATA_GAP report for all data sources |
| `analytics-setup` | `/analytics-setup <site>` | Site integration plan from the real registry |
| `traffic-analysis` | `/traffic` | Website/GitHub traffic deltas from snapshots |
| `attribution-analysis` | `/attribution <campaign>` | UTM channel attribution with denominators |
| `project-ranking` | `/rank` | 10-dimension project ranking; DATA_GAP preserved |
| `conversion-analysis` | `/conversion <site>` | Funnel counts and step rates |
| `seo-monitor` | `/seo-monitor` | GSC impressions / clicks / CTR / queries |
| `geo-monitor` | `/geo-monitor` | Bing AI citations and grounded pages (CSV path) |
| `weekly-growth` | `/weekly` | `docs/growth/weekly-reports/YYYY-WW.md` |
| `growth-opportunity` | `/opportunity` | Ranked opportunities with evidence and cost |
| `experiment-review` | `/experiment <id>` | Single-variable experiment review |

`monthly-report` is upgraded in 2.0 to consume the normalized analytics dataset; the original report path and contract are unchanged.

## Core workflow (never skip)

1. **Collect facts** from README, source, tests, Releases/tags, docs and live pages. Use `scripts/collect_facts.py` where possible.
2. **Separate fact / inference / estimate / unavailable.** Mark every unverified number as `UNVERIFIED`.
3. **Select a mode** from the table and load only the relevant reference/template (progressive disclosure).
4. **Draft** using a template. Every claim must point to an evidence path or URL.
5. **Validate** with `scripts/validate_output.py`; check freshness with `scripts/check_freshness.py`.
6. **Human review gate.** No external publish happens automatically. Write local Markdown only.

## Analytics loop (2.0)

1. **Collect** — `scripts/collect_github_traffic.py` delegates to the private `growth-data` collector; GSC / Bing collectors live there too. No credentials in this package.
2. **Normalize** — `scripts/normalize_analytics.py` deduplicates by source + date + entity and writes `processed/unified.json`.
3. **Analyze** — `scripts/analyze_traffic.py`, `scripts/analyze_conversion.py`, `scripts/rank_projects.py` read only processed data.
4. **Prioritize** — `scripts/detect_growth_opportunities.py` produces evidence-backed opportunities; max three experiments per week.
5. **Report** — `scripts/build_weekly_report.py` and the upgraded `monthly-report` use templates and keep the Evidence / Unverified / Review gate contract.
6. **Measure** — after human-approved execution, compare against the recorded baseline.

Never turn `DATA_GAP` into a number. Never present GitHub Clones as visitors or Stars as users. All calculations must be reproducible from local snapshots.

## Non-negotiable rules

- Original / Modified / Upstream Research must be distinguished. Never present upstream features as original work.
- No fabricated ratings, reviews, prices, download counts, user numbers, or institutional endorsements.
- No fake GitHub Stars, comment campaigns, or irrelevant-community spam.
- No search-volume numbers without a named data source.
- No claim that a page is indexed, cited by AI, or ranking without tool evidence.
- GPTBot (training) and OAI-SearchBot (search discovery) are separate policies.
- `llms.txt` is optional, never a substitute for web pages or sitemap.

## Output contract

Every deliverable must end with:

```markdown
## Evidence
- <claim>: <file path or URL, plus date>

## Unverified
- <item>: UNVERIFIED — <what tool/access is needed>

## Review gate
- [ ] human review
- [ ] external publish approved (default: no)
```

## References

- `references/brand-entity.md` — brand, author and project entity definitions.
- `references/project-priorities.md` — tiering rules for the project matrix.
- `references/keyword-framework.md` — four keyword classes and candidate intent map.
- `references/seo-checklist.md` — L1 technical checks.
- `references/geo-checklist.md` — AI-search readiness checks.
- `references/distribution-playbook.md` — channel adaptation rules.
- `references/evidence-boundaries.md` — what may and may not be claimed.
- `references/schema-guidance.md` — structured-data rules.
- `references/metrics.md` — KPI definitions and event naming.
- `references/analytics-architecture.md` — component responsibilities and data flow.
- `references/site-registry.md` — website keys, groups and exclusions.
- `references/repository-metrics.md` — GitHub metric definitions and 14-day limit.
- `references/event-taxonomy.md` — 10 base events, properties and forbidden fields.
- `references/traffic-attribution.md` — UTM contract and channel rules.
- `references/conversion-framework.md` — funnel stages and privacy boundary.
- `references/growth-prioritization.md` — weighted 10-dimension model and tiers.
- `references/growth-experiments.md` — one-variable experiment rules.
- `references/seo-geo-measurement.md` — GSC / Bing / AI citation limits.
- `references/privacy-governance.md` — data that must never be collected.
- `references/analytics-operations.md` — schedules, failure modes, secret rotation.

## Scripts

- `scripts/collect_facts.py` — collect repo facts from local files and GitHub API (token from `GITHUB_TOKEN`, never hardcoded).
- `scripts/validate_output.py` — validate a deliverable's required sections and evidence markers.
- `scripts/check_freshness.py` — flag stale verification dates.
- `scripts/build_index.py` — build a local Markdown content index.
- `scripts/analytics_lib.py` — shared stdlib helpers for the new analytics scripts.
- `scripts/analytics_audit.py` — coverage / DATA_GAP audit.
- `scripts/collect_github_traffic.py` — wrapper to the private canonical collector.
- `scripts/normalize_analytics.py` — deduplicated unified dataset.
- `scripts/analyze_traffic.py` — snapshot deltas.
- `scripts/rank_projects.py` — weighted project scoring.
- `scripts/analyze_conversion.py` — funnel from event CSV / JSON.
- `scripts/build_weekly_report.py` — weekly report with review gate.
- `scripts/build_growth_dashboard_data.py` — dashboard JSON.
- `scripts/detect_growth_opportunities.py` — rule-based opportunities.
- `scripts/check_site_coverage.py` — probes live pages for the analytics loader and SDK hash.
- `scripts/sync_sdk.py` — propagates the canonical SDK and registry mirror to all site copies.
- `scripts/refresh_analysis.py` — runs the full analysis chain in one command.

All scripts are stdlib-only and require human review before any output is used externally.
