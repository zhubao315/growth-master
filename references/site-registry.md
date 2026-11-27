# Site registry reference

Canonical source: `growth-data/registry/websites.yaml` (generated from the 2026-11-27 audit).

## Rule

A repository is not automatically a website. Only deployed Pages URLs with HTTP 200 belong here. As of 2026-11-27: 20 candidates, 19 live, 4 with the unified SDK in production (`home`, `uRead`, `uSkill`, `zhuocheng-terminal`).

## Required fields

| Field | Meaning |
|---|---|
| `site_id` | stable key used in PostHog and reports |
| `site_group` | BUILD / THINK / MEASURE / CREATE |
| `repo` | `owner/name` |
| `url` | canonical Pages URL |
| `http_status` | last verified HTTP status |
| `framework` | Astro / Vite+React / Next.js / MkDocs / static HTML / Python dashboard |
| `analytics_current` | none / posthog / stub |
| `data_sensitivity` | low / medium / high |
| `proposed_events` | event names allowed for this site |

## Current mapping (abridged)

| site_id | group | repo | notes |
|---|---|---|---|
| `home` | BUILD | zhubao315/zhubao315.github.io | Astro, SDK live |
| `uRead` | THINK | zhubao315/uRead | Vite SPA, SDK live, route-change pageview |
| `uSkill` | BUILD | zhubao315/uSkill | MkDocs, SDK live |
| `zhuocheng-terminal` | BUILD | zhubao315/zhuocheng-terminal | static, SDK live |
| `mbti64` | CREATE | zhubao315/mbti64 | Next.js; **no answers/results to analytics** |
| `health` | MEASURE | zhubao315/health | **no health data** |
| `running` / `cycling` / `hiking` | MEASURE | same names | Vite SPA; **no traces/records** |
| `memoir` | CREATE | zhubao315/memoir | **no personal stories** |
| `uWise` | THINK | zhubao315/uWise | MkDocs |
| `profile` + 8 static pages | BUILD/THINK/CREATE | see registry | static |

## How search data maps to sites

GSC and Bing return pages under the single verified root property. Match each page URL against registry `url` values, longest prefix first (e.g. `/uRead/` before the root), and attach the resulting `site_id`. This keeps one verification but still produces per-site SEO/GEO statistics. PostHog needs per-repository SDK injection; search engines do not.

## Excluded

- `uRepo` — `has_pages=true` but HTTP 404; not a site.
- `investment-discipline` — no Pages / homepage; GitHub metrics only.
- `growth-master` — Skill package, not a website.
- `uVision` — no longer exists on GitHub (404).

## Failure mode to watch

Multiple sites accidentally sharing one `site_id` invalidates comparisons. Validate `site_id` against this registry before any ranking or report.
