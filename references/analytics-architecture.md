# Analytics architecture (2.0)

## Loop

COLLECT → NORMALIZE → ANALYZE → PRIORITIZE → EXECUTE → MEASURE

Growth Master owns rules, scoring, reports and action plans. It does **not** own raw data storage or the browser SDK.

## Responsibility split

| Component | Owns | Does not own |
|---|---|---|
| `growth-master` | metric definitions, scoring, reports, experiments, review gates | raw event storage, SDK code, GitHub snapshots |
| `growth-data` (private) | raw responses, daily snapshots, normalized datasets, schemas | growth strategy, public publishing |
| PostHog `ZHUBAO-PORTFOLIO` | website pageviews, events, UTM properties, conversion paths | GitHub traffic, GSC/Bing data |
| GitHub Traffic API | repository views / clones / referrers / paths | website traffic, user identity |
| GitHub Actions | scheduled collection, snapshot commits | analysis conclusions |
| GSC / Bing Webmaster | search impressions, clicks, queries, AI citations | product conversions |

## Reality constraints (verified 2026-11-27)

- The 19 live sites are **independent GitHub Pages repositories**, not routes of one Astro app. Integration must be per repository. `site_id` is the unifying key inside one PostHog project.
- GitHub traffic endpoints expose only the trailing **14 days**; history must be accumulated from daily snapshots. Past months cannot be recovered.
- Bing AI Performance has **no public API**; it needs a manual CSV export.
- GSC API needs OAuth2, not a usable "API key".
- Stars across all 68 public repos: 2; forks: 0. Stars are not a primary growth signal.

## Data flow

```
PostHog ─┐
GitHub  ─┼─> growth-data/raw ─> growth-data/metrics ─> normalize_analytics.py
GSC/Bing ┤                                          ─> analyze_traffic.py
UTM CSV ─┘                                          ─> rank_projects.py
                                                    ─> build_weekly_report.py
                                                    ─> detect_growth_opportunities.py
```

## Non-negotiables

- Every record carries `source`, `collected_at`, `period_start`, `period_end`, `timezone`, `status`, `data_version`.
- Missing data is `DATA_GAP` / `UNAVAILABLE`, never `0`, never an estimate presented as measured.
- Clones include CI / automation; never add Clones to Views as "traffic".
- No health metrics, GPS traces, assessment answers, personal stories or emails to any third-party analytics.
- External publish and product changes always require human approval.
