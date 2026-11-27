# Event taxonomy v1.0

Inherited from `references/metrics.md`; `page_view` is the only added base event.

## Base events (10)

| Event | Category | Meaning |
|---|---|---|
| `page_view` | navigation | one per loaded page / SPA route, deduplicated by URL |
| `view_project` | engagement | project detail opened |
| `click_github` | conversion | GitHub repository link clicked |
| `click_docs` | engagement | documentation opened |
| `open_demo` | conversion | online demo opened |
| `copy_install_command` | conversion | install command copied |
| `download_asset` | conversion | asset / release downloaded |
| `start_assessment` | conversion | assessment started |
| `share_result` | social | result shared |
| `submit_feedback` | conversion | feedback submitted |

## Common properties

`site_id`, `site_group`, `repo`, `page_type`, `event_category`, `campaign`, `environment`, `schema_version`. UTM keys `utm_source`, `utm_medium`, `utm_campaign`, `utm_content` are allowed; `campaign` must be `none` when absent.

## Project-specific events

- `uRead`: `open_book`, `start_reading`, `start_listening`, `change_reading_mode`, `open_booklist`
- `mbti64`: `complete_assessment` — fact of completion only; never answers or result type
- `health`: `open_health_dashboard`
- `running` / `cycling` / `hiking`: `open_running_calendar`, `open_activity_detail`, `open_route_map`

## Forbidden properties (denied at SDK send time)

`health_metrics`, `gps_trace`, `assessment_answers`, `assessment_result`, `email`, `phone`, `password`, `token`, `authorization`, plus all non-UTM query parameters.

## Validation rules

1. `site_id` must exist in the site registry.
2. Base event names are fixed; project events never redefine them.
3. `page_type` ∈ `home | project | documentation | article | dashboard | demo | landing | assessment`.
4. `event_category` ∈ `navigation | engagement | conversion | social`.
5. One `page_view` per URL; repeated initialization and repeated capture are suppressed.
6. Development/preview environments send nothing.
