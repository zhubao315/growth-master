# Metrics and event conventions

Baseline first. Do not set growth targets before one month of real data.

| Dimension | Metric | Source | Caveat |
|---|---|---|---|
| Search | impressions, clicks, CTR, queries | GSC | Impressions ≠ ranking |
| Index | indexed URLs, landing pages | GSC / Bing | Sitemap inclusion ≠ indexation |
| AI search | cited pages, grounding queries | Bing AI Performance | Citations ≠ recommendation |
| Brand | referrals, branded queries | analytics / GSC | Adapt channel, not volume |
| GitHub | stars, forks, watchers, issues | GitHub Insights | Stars ≠ users |
| Conversion | docs view, install copy, demo open, download | own events | No health/assessment data to third parties |
| Content | articles, refresh rate, internal links | local records | Quality over count |

Event names:

```
view_project, click_github, click_docs, open_demo,
copy_install_command, download_asset, start_assessment,
share_result, submit_feedback
```

Privacy rule: never send personal health data, movement traces or assessment answers to third-party analytics. Only aggregate, necessary events.
