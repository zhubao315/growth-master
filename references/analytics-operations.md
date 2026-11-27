# Analytics operations

## Schedules

| Workflow | Repo | Cron (UTC) | Collects |
|---|---|---|---|
| `collect-traffic.yml` | growth-data | 02:17 daily | GitHub views / clones / referrers / paths / metadata |
| `collect-search.yml` | growth-data | 03:47 daily | GSC search analytics, Bing webmaster data |

Both support `workflow_dispatch`. Secrets live only in the private repo.

## Daily checks

1. Both workflows show `success`.
2. Snapshot files exist for the expected UTC date.
3. `status` is `ok` or `partial`; never silently `0` on failure.
4. Repo count in GitHub snapshot equals the registry count (68 public as of 2026-11-27).
5. `site_id` values in PostHog match the website registry.
6. No forbidden properties in any event.

## Failure modes

| Symptom | Meaning | Action |
|---|---|---|
| `rate_limited` | GitHub/GSC/Bing quota hit | workflow retries; inspect next day's snapshot |
| `forbidden` | token lacks permission | rotate / re-scope token |
| `unavailable` | credentials or API missing | record stays empty, fix config |
| empty rows with `ok` | measured zero / new property | wait ~48h for Bing, check GSC property |
| duplicate snapshots | rerun same day | idempotent merge, older dates untouched |

## Secret rotation

1. Generate new token / API key.
2. Update the Actions Secret with `gh secret set`.
3. Trigger both workflows manually.
4. Confirm new records are `ok`; revoke old credential.

The Bing key was shared once in chat on 2026-11-27 and should be rotated when convenient.

## Reprocessing

Historical GitHub data cannot be recovered beyond 14 days. Re-running a collector only refreshes the current window; never overwrite past dates.
