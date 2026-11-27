# Growth prioritization model

Score 0–10 per dimension. **No data → `DATA_GAP`, never a fabricated score.** Final score is a weighted mean over available dimensions only; show coverage.

| # | Dimension | Weight | Definition | Source |
|---|---|---:|---|---|
| 1 | Effective visits | 0.12 | unique visitors / sessions, not raw PV | PostHog |
| 2 | Visit growth | 0.10 | change vs previous comparable window | PostHog / GitHub |
| 3 | GitHub activity | 0.08 | views + recent pushes + releases | GitHub API |
| 4 | Search exposure growth | 0.10 | impressions / clicks change | GSC |
| 5 | Product feature use | 0.15 | project-specific events | PostHog |
| 6 | Key conversion | 0.15 | demo / install / download / assessment | PostHog |
| 7 | Return visits | 0.08 | returning visitor share | PostHog |
| 8 | Content asset quality | 0.08 | articles, freshness, internal links | local records |
| 9 | Update activity | 0.07 | days since last meaningful update | git / GitHub |
| 10 | Strategic importance | 0.07 | manual, reason required | owner decision |

Total weight = 1.00.

## Why these weights

Traffic-only ranking rewards pages that are easy to visit but never used. Dimensions 5–7 (35%) measure real usage and return behaviour; dimension 6 alone is 15% because it is the closest available signal to value delivered. Exposure and activity together are 28%, so an active but unconverting project cannot dominate.

## Tiers

- **A** — focus growth: high conversion or high strategic value with real data.
- **B** — maintain: stable, positive signals, limited investment.
- **C** — research / fork / archive: upstream mirrors, prototypes, stale projects.

Tiers must not be assigned from views alone. A project with `DATA_GAP` on conversion and usage gets `C` only if it is also stale or upstream; otherwise mark `B (DATA_GAP)`.
