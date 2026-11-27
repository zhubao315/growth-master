# Conversion framework

## Funnel stages

```
page_view → view_project → click_docs / open_demo → copy_install_command / download_asset → feedback
```

Stage rates are computed only from events that actually exist. A missing stage is `DATA_GAP`, not a zero-rate conclusion.

## Definitions

| Stage | Event | Reads as |
|---|---|---|
| Reach | `page_view` | page opened |
| Interest | `view_project`, `click_docs` | project / docs examined |
| Trial | `open_demo` | demo opened |
| Adoption intent | `copy_install_command`, `download_asset` | user tried to install |
| Feedback | `submit_feedback` | user gave signal |

For `uRead` the adoption intent events are `open_book`, `start_reading`, `start_listening`. For `mbti64` only `start_assessment` → `complete_assessment` → `share_result` are allowed, with no content payload.

## Privacy boundary

Never send health metrics, movement traces, assessment answers/results, personal stories, email or phone. Only behavioural facts and pre-approved properties.

## Reporting rules

- Show numerator, denominator and window for every rate.
- If only `page_view` exists, report `DATA_GAP` for all conversion stages.
- Do not infer "conversion" from GitHub Clones; clones include automation.
- Compare products by stage coverage, not raw traffic volume.
