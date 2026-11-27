# Repository metrics reference

Source: GitHub REST traffic endpoints + repository metadata. Snapshot owner: private `growth-data`.

| Field | Definition | Source | Caveat |
|---|---|---|---|
| `views` | repository page views in the trailing 14 days | `/traffic/views` | not website visits |
| `unique_visitors` | unique visitors in the same window | `/traffic/views` | GitHub's own definition |
| `clones` | clone events in 14 days | `/traffic/clones` | includes CI / sync automation |
| `unique_cloners` | unique cloners | `/traffic/clones` | not people-to-product conversion |
| `referrers` | top referrer domains | `/traffic/popular/referrers` | only top sources |
| `popular_paths` | popular content paths | `/traffic/popular/paths` | repository pages, not site pages |
| `stars` / `forks` / `watchers` | current counters | `/repos/{owner}/{repo}` | 2 / 0 across all public repos as of 2026-11-27 |
| `open_issues` | open issue count | same | includes upstream forks |
| `releases` | release count (capped at 100) | `/repos/.../releases` | cap noted in record |
| `pushed_at` | last push UTC | repo metadata | activity proxy, not quality |

## 14-day problem

Traffic data is only retained for 14 days by GitHub. Daily snapshots are the only way to build a trend. Each snapshot is keyed by `repo_id + date`; re-running a day updates that day only; earlier dates are never overwritten.

## Status values

`ok` · `partial` · `unavailable` · `rate_limited` · `forbidden` · `not_found` · `error`

A failed endpoint produces `null` values and an explicit note. **Never `0`.**

## Baseline (2026-11-27, 14-day window 11-14 → 11-27)

68 public repos, 405 views, 9,559 clones, 2 stars, 0 forks; 35 repos with views, 55 with clones. Largest views: `running` 66; largest clones: `uRead` 5,535 (automation-heavy).
