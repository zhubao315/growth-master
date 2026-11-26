---
name: growth-master
description: ZHUBAO Growth Master — audit project facts, plan SEO/GEO, create evidence-backed content, package releases, adapt distribution, monitor search and AI citations, and run monthly growth reviews for zhubao315's personal brand and open-source projects. Use for growth/SEO/GEO/content/release operations. Do NOT use for writing product code, publishing externally without approval, or fabricating metrics.
license: MIT
metadata:
  version: 1.0.0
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

## Core workflow (never skip)

1. **Collect facts** from README, source, tests, Releases/tags, docs and live pages. Use `scripts/collect_facts.py` where possible.
2. **Separate fact / inference / estimate / unavailable.** Mark every unverified number as `UNVERIFIED`.
3. **Select a mode** from the table and load only the relevant reference/template (progressive disclosure).
4. **Draft** using a template. Every claim must point to an evidence path or URL.
5. **Validate** with `scripts/validate_output.py`; check freshness with `scripts/check_freshness.py`.
6. **Human review gate.** No external publish happens automatically. Write local Markdown only.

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

## Scripts

- `scripts/collect_facts.py` — collect repo facts from local files and GitHub API (token from `GITHUB_TOKEN`, never hardcoded).
- `scripts/validate_output.py` — validate a deliverable's required sections and evidence markers.
- `scripts/check_freshness.py` — flag stale verification dates.
- `scripts/build_index.py` — build a local Markdown content index.

All scripts are stdlib-only and require human review before any output is used externally.
