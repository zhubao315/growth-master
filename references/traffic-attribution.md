# Traffic attribution reference

## UTM contract

Every externally published link must carry:

```
?utm_source=<channel>&utm_medium=<type>&utm_campaign=<campaign>&utm_content=<asset>
```

| Parameter | Meaning | Examples |
|---|---|---|
| `utm_source` | channel | x, zhihu, juejin, v2ex, bilibili, devto, hackernews, github, gsc, ai_search |
| `utm_medium` | type | social, article, community, referral |
| `utm_campaign` | campaign | uskill_v2_launch |
| `utm_content` | asset | profile_post, tutorial_01 |

The browser SDK strips all other query parameters before sending `$current_url`. UTMs are copied into event properties.

## Attribution channels to track

GitHub · X · 知乎 · 掘金 · V2EX · B站 · Dev.to · Hacker News · personal homepage · Google organic · Bing organic · AI search referrals.

## Current state (2026-11-27)

GitHub referrers show mostly `github.com` and `zhubao315.github.io`, with one `Bing` referral on `uSkill`. There is **no measurable social-channel history**; channel attribution is `DATA_GAP` until UTM-tagged links are published.

## Rules

- A click is not a conversion. Attribute at least to `open_demo`, `download_asset`, `copy_install_command` or `start_assessment`.
- Do not compare channels with different exposure volumes without showing the denominator.
- If UTM is absent, label the row `UNTAGGED`, never guess a source.
- Attribution windows: 7 days for campaign decisions, 30 days for content decisions; state which is used.
